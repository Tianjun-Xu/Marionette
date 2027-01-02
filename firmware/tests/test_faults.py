"""Every fault, at start-up, while closing, while holding and while releasing.

There are two kinds. After a fault that leaves the motors usable, the grip must
end at once and the glove must let go WITH the motors, because a loaded pawl
can't be lifted without them. After any other fault every output must go off
and stay off.

Run from the firmware folder:  python -m unittest discover -s tests -v
"""

import os
import unittest

from sim import Rig

# Everything fitted that the README recommends, and the wiring as drawn.
FULL = dict(SENSOR_PARALLEL_OHMS=220000, PIN_DRIVER_FAULT=19,
            PIN_BUZZER=18)
DRAWN = dict()
QUICK = bool(os.environ.get("GLOVE_QUICK"))     # used by break_it.py

slowest = {}                    # fault -> (ms, when), printed at the end


def tearDownModule():
    print("\nTime from the fault to the grip ended; for the faults marked * that")
    print("means all motor outputs off (simulated):")
    for name, (ms, when, limit) in sorted(slowest.items()):
        print("  %-28s %5d ms, limit %4d  (%s)" % (name, ms, limit, when))


def sensor(kind, *which):
    def put(rig):
        for k in which:
            rig.hw.sensor_fault[k] = kind

    def clear(rig):
        rig.hw.sensor_fault.clear()
        rig.hw.stuck_at.clear()
    return put, clear


def attribute(name, bad, good):
    return (lambda rig: setattr(rig.hw, name, bad),
            lambda rig: setattr(rig.hw, name, good))


def pull_tab(rig):
    rig.hw.supply_on = False
    rig.hw.tab_slack_mm = 14.0


def reset_tab(rig):
    rig.hw.supply_on = True
    rig.hw.tab_slack_mm = 0.0


# name: (put it in, take it away, names it may get, limit in ms, needs FULL)
FAULTS = {
    "palm sensor open": sensor("open", 1) + ({"SENSOR_OPEN"}, 100, True),
    "tip sensor open": sensor("open", 6) + ({"SENSOR_OPEN"}, 100, True),
    "loose sensor wire": sensor("loose", 2) + ({"SENSOR_OPEN"}, 200, True),
    "palm sensor shorted": sensor("short", 0) + ({"SENSOR_SHORT"}, 100, False),
    "tip sensor shorted": sensor("short", 7) + ({"SENSOR_SHORT"}, 100, False),
    "sensor out of range": sensor("range", 2) + ({"SENSOR_RANGE"}, 100, False),
    "palm sensor stuck": sensor("stuck", 1) + ({"SENSOR_STUCK"}, 1060, True),
    "tip sensors stuck": sensor("stuck", 4, 5, 6, 7) + ({"SENSOR_STUCK"}, 1060, True),
    "fingers disagree, palm": sensor("high", 3) + ({"FINGERS_DISAGREE"}, 400, False),
    # (Once locked, an uneven load is not a fault: see test_behaviour.py.)
    "fingers disagree, tip": sensor("high", 4) + ({"FINGERS_DISAGREE"}, 360, False),
    "battery empty": attribute("battery_ocv", 5.6, 7.8) + ({"BATTERY_EMPTY", "BATTERY_LOW"}, 380, False),
    "battery wire broken": attribute("battery_shown", 0.0, None)
    + ({"BATTERY_READING"}, 380, False),
    "battery low": attribute("battery_shown", 6.3, None) + ({"BATTERY_LOW"}, 360, False),
    "battery reading impossible": attribute("battery_shown", 9.9, None)
    + ({"BATTERY_READING"}, 360, False),
    "red lever flipped": (pull_tab, reset_tab, {"MOTOR_SUPPLY_LOST"}, 100, False),
    "driver fault (nFAULT)": attribute("nfault_low", True, False)
    + ({"DRIVER_FAULT"}, 100, True),
    "loop overrun": attribute("delay_ms", 80, 0) + ({"LOOP_OVERRUN"}, 150, False),
    "exception reading sensors": attribute("raise_in", "read_sensors", None)
    + ({"EXCEPTION", "WATCHDOG_RESET"}, 60, False),
    "exception driving motors": attribute("raise_in", "set_motors", None)
    + ({"EXCEPTION", "WATCHDOG_RESET"}, 60, False),
    "program frozen": attribute("delay_ms", 10 ** 6, 0) + ({"WATCHDOG_RESET"}, 260, False),
}

# After these the motors must stay off.
MOTORS_OFF = ("battery empty", "red lever flipped", "driver fault (nFAULT)", "loop overrun",
              "exception reading sensors", "exception driving motors", "program frozen")


def closing_free(rig):
    rig.go_closing(ms=1200)


def closing_touching(rig):
    rig.make_ready()
    rig.squeeze(6.0)
    assert rig.run(8000, lambda: rig.ctl.touching[1] and rig.ctl.touching[3])
    rig.run(100)
    assert rig.state == "CLOSING" and any(rig.hw.duties)


def holding(rig):
    rig.go_holding()
    rig.run(1000)


def releasing(rig):
    rig.go_releasing()
    assert any(d < 0 for d in rig.hw.duties)


SITUATIONS = (("closing, nothing touched yet", closing_free),
              ("closing, touching", closing_touching),
              ("holding", holding), ("releasing", releasing))


class FaultWhileRunning(unittest.TestCase):
    """Built below: one test for each fault, situation and wiring."""

    def check(self, fault, when, get_there, wiring, backdrivable=False):
        put, clear, names, limit, _ = FAULTS[fault]
        rig = Rig(backdrivable=backdrivable, **wiring)
        get_there(rig)
        hw = rig.hw
        hw.first_on_ms = hw.last_on_ms = None
        # Just after the sensors were read: the worst moment for the program.
        started = hw.time_ms + rig.hw.trip_ms + 1
        hw.planned.append((started, lambda: put(rig)))
        if fault == "program frozen":          # it thaws: the chip has restarted
            rig.trip()
            rig.trip()
            clear(rig)
        if fault in MOTORS_OFF:
            took = self.all_goes_off(rig, fault, when, names, started, limit)
            if took is None:
                return                         # stayed asleep: nothing to see
        else:
            took = self.lets_go(rig, fault, when, names, started, limit)
        label = fault + (" *" if fault in MOTORS_OFF else "")
        if took > slowest.get(label, (-1,))[0]:
            slowest[label] = (took, when, limit)

        # 2. nothing restarts, whatever the wearer's fingers do
        hw.last_on_ms = None
        rig.squeeze(8.0)
        rig.run(3000)
        self.assertIn(rig.state, ("FAULT",), rig.ctl.events[-3:])
        clear(rig)
        for _ in range(4):
            rig.squeeze(8.0)
            rig.run(500)
            rig.open_hand()
            rig.run(500)
        self.assertEqual(rig.state, "FAULT")
        self.assertIsNone(hw.last_on_ms, "a motor started by itself")

        # 3. a start alone is not enough; a reset and then a start is
        rig.type("start")
        self.assertEqual(rig.state, "FAULT")
        if fault in MOTORS_OFF:
            hw.wound_mm = [0.0] * 4            # someone freed the lines
            rig.ctl.motors.wound = [0.0] * 4
        rig.run(200)
        rig.type("reset")
        self.assertEqual(rig.state, "OFF", rig.ctl.events[-3:])
        self.assertIsNone(hw.last_on_ms, "the reset itself moved a motor")
        rig.go_holding()
        self.assertEqual(rig.state, "HOLDING")


    def all_goes_off(self, rig, fault, when, names, started, limit):
        """Everything off, in time, with the right name."""
        hw = rig.hw
        rig.run(3000)
        unseen = (fault.startswith("driver") or fault.startswith("exception driving"))
        if when == "holding" and unseen:       # shows only once the drivers wake
            started = hw.first_on_ms or started
        took = (hw.last_on_ms or started) - started
        self.assertTrue(rig.all_off())
        self.assertLessEqual(took, limit, "%s took %d ms" % (fault, took))
        if when == "holding" and unseen and hw.last_on_ms is None:
            return None
        self.assertEqual(rig.state, "FAULT", rig.ctl.events[-3:])
        self.assertIn(rig.ctl.fault_name, names)
        return took

    def lets_go(self, rig, fault, when, names, started, limit):
        """The grip ends in time. Then the motors help to let go, within their
        limits, and go off for good."""
        hw = rig.hw
        while hw.time_ms < started:
            rig.trip()
        self.assertTrue(rig.run(limit + 40, lambda: rig.ctl.fault_name is not None), fault)
        took = hw.time_ms - started
        self.assertLessEqual(took, limit, "%s took %d ms" % (fault, took))
        self.assertIn(rig.ctl.fault_name, names)
        self.assertIn(rig.state, ("RELEASING", "FAULT"))
        ended = hw.time_ms
        before = [max(hw.tension(i), 5.0) for i in range(4)]
        hw.tension_peak = [0.0] * 4
        hw.pull_after_ms = [0] * 4
        hw.worst_stall_ms = 0
        rig.watch = lambda: self.assertIn(rig.state, ("RELEASING", "FAULT"))
        # Not one line may stay tight, whichever sensor is broken.
        self.assertTrue(rig.run(4000, lambda: max(hw.tension(i) for i in range(4)) < 1.0),
                        (fault, [hw.tension(i) for i in range(4)], rig.ctl.events[-5:]))
        self.assertTrue(rig.run(20000, lambda: rig.state == "FAULT"), rig.ctl.events[-5:])
        rig.watch = None
        self.assertLessEqual(hw.time_ms - ended, 2 * rig.c.RELEASE_LIMIT_MS)
        rig.run(1000)
        self.assertTrue(rig.all_off())
        self.assertIsNone(hw.servo_us)
        self.assertLess(max(hw.wound_mm), 10.0)
        self.assertLessEqual(max(hw.pull_after_ms), 2 * (rig.c.NUDGE_LIMIT_MS + rig.c.LIFT_MS))
        self.assertLessEqual(hw.worst_stall_ms, rig.c.STALL_MAX_MS + 20)
        self.assertLessEqual(hw.highest_duty, rig.c.MAX_DUTY)
        # It squeezed only a little harder, and never beyond the motor's limit.
        grew = max(hw.tension_peak[i] - before[i] for i in range(4))
        self.assertLess(grew, 18.0, "%s: a line went up by %.1f N" % (fault, grew))
        return took


class FaultAtStartUp(unittest.TestCase):
    def check(self, fault, wiring):
        put, clear, _, _, _ = FAULTS[fault]
        rig = Rig(**wiring)
        put(rig)
        rig.power_cycle()
        if fault == "program frozen":
            rig.type("start")                  # the freeze starts here
            clear(rig)
        rig.run(1500)
        rig.type("start")
        rig.run(1500)
        for _ in range(3):
            rig.squeeze(8.0)
            rig.run(1500)
            rig.open_hand()
            rig.run(400)
        driver_only = fault in ("driver fault (nFAULT)", "exception driving motors")
        if driver_only:                        # can only show once a motor is asked for
            self.assertEqual(rig.state, "FAULT", rig.ctl.events[-3:])
            self.assertLess(max(rig.hw.on_ms), 101)
        else:
            self.assertIn(rig.state, ("OFF", "FAULT", "RELEASING"), rig.ctl.events[-3:])
            self.assertFalse(rig.said("CLOSING"), rig.ctl.events)
            if fault == "fingers disagree, palm":
                # One band that feels a lot looks just like a line that was locked
                # before the power failed. So opening the hand may run the motors,
                # but only to let go.
                rig.run(6000 if rig.c.RATCHET else 12000)
                self.assertEqual(rig.state, "FAULT")
                self.assertTrue(rig.said("RELEASING: hand opened"))
            else:
                self.assertNotEqual(rig.state, "RELEASING")
                self.assertEqual(max(rig.hw.on_ms), 0)
        self.assertTrue(rig.all_off())
        # The fault goes away: still no start by itself, however long the hand
        # stays open. (A slow loop is only waited out: nothing has moved yet. And
        # one fingertip that feels a lot looks just like a pressed object, which
        # is waited out too.)
        before, pulled = list(rig.hw.on_ms), rig.hw.last_pull_ms
        clear(rig)
        rig.squeeze(8.0)
        rig.run(5000)
        self.assertEqual(rig.hw.last_pull_ms, pulled)
        if rig.c.RATCHET or fault != "fingers disagree, palm":
            self.assertEqual(rig.hw.on_ms, before)       # (else it may still let go)
        if fault not in ("loop overrun", "fingers disagree, tip"):
            rig.open_hand()
            rig.run(10000)
            self.assertIn(rig.state, ("OFF", "FAULT"), rig.ctl.events[-3:])


def add_tests():
    for fault, row in FAULTS.items():
        words = "".join(ch if ch.isalnum() else "_" for ch in fault)
        for wiring_name, wiring in (("full", FULL), ("drawn", DRAWN)):
            if wiring_name == "drawn" and (row[4] or QUICK):
                continue

            def at_start(self, fault=fault, wiring=wiring):
                self.check(fault, wiring)
            setattr(FaultAtStartUp, "test_%s_%s" % (words, wiring_name), at_start)

            for when, get_there in SITUATIONS:
                if fault == "fingers disagree, palm" and not when.startswith("closing"):
                    continue
                for loose in (False,) if QUICK else (False, True):
                    def running(self, fault=fault, when=when, get_there=get_there,
                                wiring=wiring, loose=loose):
                        self.check(fault, when, get_there, wiring, loose)
                    setattr(FaultWhileRunning, "test_%s__%s_%s_%s" % (
                        words, when.replace(",", "").replace(" ", "_"), wiring_name,
                        "backdrivable" if loose else "geared"), running)


add_tests()

if __name__ == "__main__":
    unittest.main()
