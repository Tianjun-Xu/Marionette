"""What a safety review found: ways in which a hand could stay clamped, and a
simulator that hid them. Each test failed on the program before that review.
"""

import os
import random
import unittest

from sim import Rig, SimHardware, settings, with_ratchet
import settings_check          # after sim, which adds the program folder to the path

FULL = dict(SENSOR_PARALLEL_OHMS=220000, PIN_DRIVER_FAULT=19,
            PIN_BUZZER=18)
# (Can the line turn a stopped motor? Does one stiff plate lift all four pawls?)
MACHINES = [(back, plate) for back in (False, True) for plate in (False, True)]
if os.environ.get("GLOVE_QUICK"):                    # used by break_it.py
    MACHINES = [(False, False), (True, True)]


def lines(rig):
    return [rig.hw.tension(i) for i in range(4)]


def held(newtons=15.0, back=True, plate=True, **changes):
    """A locked grip, with the hand still pressing."""
    rig = Rig(backdrivable=back, **dict(FULL, **changes))
    rig.hw.one_plate = plate
    rig.go_holding(newtons)
    rig.run(1000)
    assert rig.state == "HOLDING" and max(lines(rig)) > 4.0
    return rig


def squeeze_and_open(rig, newtons=6.0, ms=400):
    """How a wearer asks for a release when nothing else is going on."""
    rig.squeeze(newtons)
    rig.run(ms)
    rig.open_hand()


class Base(unittest.TestCase):
    def assertFreed(self, rig, ms, what=""):
        self.assertTrue(rig.run(ms, lambda: max(lines(rig)) < 1.0),
                        (what, [round(n) for n in lines(rig)], rig.state, rig.ctl.events[-6:]))

    def assertStaysOff(self, rig, ms=8000):
        rig.hw.last_on_ms = None
        rig.run(ms)
        self.assertIsNone(rig.hw.last_on_ms, rig.ctl.events[-4:])

    def pattern(self, rig, ms=4000):
        """The buzzer as text, one letter for each 20 ms."""
        heard = []
        rig.watch = lambda: heard.append("#" if rig.hw.alarm else ".")
        rig.run(ms)
        rig.watch = None
        return "".join(heard)


class TheSimulatorItself(unittest.TestCase):
    """Finding C: a pawl lifted whenever its motor was on, at any load."""

    def locked(self, newtons, duty=0.0, plate=True):
        hw = SimHardware(settings(), backdrivable=True)
        hw.one_plate = plate
        hw.wound_mm = [28.0] * 4                     # exactly on a tooth
        hw.object_mm = [40.0] * 4
        hw.object_mm[1] = 28.0 - newtons / hw.stiffness
        hw.start_watchdog()
        hw.watchdog_due = 10 ** 9
        if duty:
            hw.wake_drivers()
            hw.set_motors([0.0, duty, 0.0, 0.0])
        hw.set_servo(hw.c.SERVO_LIFT_US)
        hw.advance(400)
        return hw

    @with_ratchet
    def test_the_servo_can_not_lift_a_loaded_pawl(self):
        self.assertEqual(self.locked(1.0).pawl_up, [True] * 4)
        self.assertFalse(any(self.locked(4.0).pawl_up))
        self.assertGreater(self.locked(20.0).servo_on_load_ms, 100)
        self.assertEqual(self.locked(20.0, plate=False).pawl_up, [True, False, True, True])

    @with_ratchet
    def test_a_motor_frees_only_what_it_can_carry(self):
        self.assertEqual(self.locked(25.0, 0.8).pawl_up, [True] * 4)
        self.assertFalse(any(self.locked(25.0, 0.2).pawl_up))       # too weak a pull
        self.assertFalse(any(self.locked(48.0, 1.0).pawl_up))       # above its limit

    def test_the_motor_limit_is_about_37_newtons(self):
        rig = Rig(MAX_DUTY=0.9)
        rig.hw.object_mm = [5.0] * 4
        rig.hw.wake = rig.ctl.arm()
        rig.hw.wake_drivers()
        rig.hw.set_motors([1.0] * 4)
        rig.hw.watchdog_due = 10 ** 9
        rig.hw.advance(6000)
        self.assertAlmostEqual(max(lines(rig)), 37.3, delta=0.5)

    def test_a_heavy_object_adds_to_the_line(self):
        rig = held()
        before = lines(rig)
        rig.hw.load_n = [10.0, 0.0, 0.0, 0.0]
        self.assertAlmostEqual(lines(rig)[0], before[0] + 10.0)
        self.assertEqual(lines(rig)[1:], before[1:])


class LettingGoAfterAFault(Base):
    """Finding A: these faults left all four lines tight for ever."""

    FAULTS = {
        "low battery": lambda hw: setattr(hw, "battery_shown", 6.4),
        "palm open": lambda hw: hw.sensor_fault.update({1: "open"}),
        "palm short": lambda hw: hw.sensor_fault.update({0: "short"}),
        "palm stuck": lambda hw: hw.sensor_fault.update({2: "stuck"}),
        "tip open": lambda hw: hw.sensor_fault.update({6: "open"}),
        "tip short": lambda hw: hw.sensor_fault.update({4: "short"}),
        "tip far too high": lambda hw: hw.sensor_fault.update({7: "range"}),
        "all palm sensors": lambda hw: hw.sensor_fault.update({k: "open" for k in range(4)}),
        "all sensors": lambda hw: hw.sensor_fault.update({k: "open" for k in range(8)}),
    }

    def test_lets_go_with_the_motors_while_the_hand_still_presses(self):
        for name, put in self.FAULTS.items():
            for back, plate in MACHINES:
                rig = held(12.0, back, plate)
                put(rig.hw)
                self.assertFreed(rig, 5000, (name, back, plate))
                self.assertTrue(rig.run(12000, lambda: rig.state == "FAULT"), name)
                self.assertFalse(rig.ctl.clamped)
                self.assertLess(max(rig.hw.wound_mm), 10.0)
                # Never a new grip: not by pressing, opening, or start alone.
                for newtons in (8.0, 0.0, 8.0, 0.0):
                    rig.squeeze(newtons)
                    self.assertStaysOff(rig, 1500)
                rig.type("start")
                self.assertEqual(rig.state, "FAULT")

    def test_a_really_weak_battery_can_still_let_go(self):
        for level in (6.55, 6.4, 6.3):
            for back, plate in MACHINES:
                rig = held(12.0, back, plate)
                rig.hw.battery_ocv = level
                self.assertFreed(rig, 4000, level)
                self.assertEqual(rig.ctl.fault_name, "BATTERY_LOW")

    def test_a_broken_palm_sensor_on_the_finger_with_the_load(self):
        for back, plate in MACHINES:
            for kind in ("open", "short", "stuck"):
                rig = held(6.0, back, plate)
                rig.hw.load_n = [0.0, 6.0, 0.0, 0.0]
                rig.run(200)
                rig.hw.sensor_fault[1] = kind
                self.assertFreed(rig, 9000, (back, plate, kind))
                self.assertTrue(rig.run(9000, lambda: rig.said("CHECK the middle finger")))

    def test_a_finger_nobody_can_feel_gets_a_harder_second_try(self):
        rig = held(6.0, plate=False)
        pull = rig.ctl.motors.last_pull[1] / 18.5 * 182.0
        rig.hw.load_n[1] = 1.1 * pull + 2.0 - lines(rig)[1]      # just too much
        rig.hw.sensor_fault[1] = "open"
        self.assertFreed(rig, 9000)

    def test_a_fault_just_after_tightening_began(self):
        # The motor has hardly begun to pull again, but the pawl holds plenty.
        rig = held(9.0, FORCE_MAX_N=15.0)
        rig.squeeze(14.0)
        self.assertTrue(rig.run(3000, lambda: rig.state == "CLOSING"))
        rig.hw.sensor_fault[1] = "open"
        self.assertFreed(rig, 2000)

    def test_a_fault_in_the_middle_of_a_release_does_not_stop_it(self):
        for name, put in self.FAULTS.items():
            for moment in (20, 120, 260, 420, 700):
                rig = held(12.0)
                rig.open_hand()
                rig.run_to("RELEASING")
                rig.run(moment)
                put(rig.hw)
                self.assertFreed(rig, 7000, (name, moment))
                rig.run(20000)
                self.assertEqual(rig.state, "FAULT", (name, moment))

    def test_a_band_sensor_that_jumps_during_a_release(self):
        # A false 45 N must not look like a motor that turns the wrong way.
        for finger in range(4):
            for moment in (20, 120, 260, 420, 500, 700, 1500):
                rig = held(12.0)
                rig.open_hand()
                rig.run_to("RELEASING")
                rig.run(moment)
                rig.hw.sensor_fault[finger] = "high"
                self.assertFreed(rig, 9000, (finger, moment))
                rig.run(20000)
                self.assertIsNone(rig.ctl.no_motors, (finger, moment))

    def test_a_slack_finger_whose_sensor_jumps_during_a_release(self):
        for moment in (600, 800):
            rig = Rig(backdrivable=True, **FULL)
            rig.hw.object_mm[3] = 200.0                  # it holds nothing
            rig.go_holding(8.0)
            rig.open_hand()
            rig.run_to("RELEASING")
            rig.run(moment)
            rig.hw.sensor_fault[3] = "high"
            self.assertFreed(rig, 5000, moment)
            rig.run(9000)
            self.assertIsNone(rig.ctl.no_motors, moment)
            self.assertEqual(rig.ctl.fault_name, "SENSOR_JUMP")

    def test_after_a_stall_or_run_time_limit_the_motors_still_let_go(self):
        for changes in (dict(FORCE_MAX_N=18.0), dict(RUN_MAX_MS=5200)):
            rig = held(4.0, **changes)
            rig.squeeze(20.0)
            rig.run(9000)
            self.assertTrue(rig.said("time limit"), changes)
            self.assertEqual(rig.state, "HOLDING")
            rig.open_hand()
            self.assertFreed(rig, 4000, changes)

    def test_a_typed_word_and_an_open_hand_work_in_fault(self):
        for ask in ("typed", "hand"):
            for back, plate in MACHINES:
                rig = held(12.0, back, plate, FAULT_LOCK="hold")
                rig.hw.battery_shown = 6.4
                rig.run(3000)
                self.assertEqual(rig.state, "FAULT")
                self.assertGreater(min(lines(rig)), 10.0)       # as "hold" says
                self.assertStaysOff(rig, 3000)
                if ask == "typed":
                    rig.type("release")
                else:
                    rig.open_hand()
                self.assertFreed(rig, 4000, ask)
                self.assertTrue(rig.run(9000, lambda: rig.state == "FAULT"))

    def test_faults_that_forbid_the_motors_keep_them_off(self):
        for name, put, undo in (
                ("tab", lambda hw: setattr(hw, "supply_on", False),
                 lambda hw: setattr(hw, "supply_on", True)),
                ("empty", lambda hw: setattr(hw, "battery_ocv", 5.7),
                 lambda hw: setattr(hw, "battery_ocv", 7.8)),
                ("slow", lambda hw: setattr(hw, "delay_ms", 80),
                 lambda hw: setattr(hw, "delay_ms", 0)),
                ("error", lambda hw: setattr(hw, "raise_in", "read_sensors"),
                 lambda hw: setattr(hw, "raise_in", None))):
            rig = held()
            put(rig.hw)
            self.assertStaysOff(rig, 3000)
            self.assertEqual(rig.state, "FAULT")
            undo(rig.hw)                             # it comes back: still off
            self.assertStaysOff(rig)
            squeeze_and_open(rig)
            self.assertStaysOff(rig)
            self.assertGreater(max(lines(rig)), 10.0)
            self.assertIn("#" * 80, self.pattern(rig), name)    # "you are stuck"
            # A deliberate reset, and then the hand, still let go.
            rig.type("reset")
            self.assertEqual(rig.state, "OFF", name)
            self.assertStaysOff(rig, 2000)
            squeeze_and_open(rig)
            self.assertFreed(rig, 5000, name)

    def test_battery_falls_too_far_during_the_release(self):
        rig = held()
        rig.hw.battery_shown = 6.4
        self.assertTrue(rig.run(2000, lambda: rig.state == "RELEASING"))
        rig.hw.battery_shown = None
        rig.hw.battery_ocv = 5.6
        rig.run(500)
        self.assertStaysOff(rig)
        self.assertEqual(rig.ctl.fault_name, "BATTERY_LOW")     # the cause
        self.assertEqual(rig.ctl.no_motors, "BATTERY_EMPTY")

    @with_ratchet
    def test_the_red_tab_ends_all_tries_for_good(self):
        rig = held()
        rig.hw.load_n = [15.0] * 4
        rig.open_hand()
        rig.run_to("FAULT")
        rig.hw.supply_on = False
        rig.hw.tab_slack_mm = 14.0
        rig.run(200)
        rig.hw.supply_on = True                      # pushed back in
        self.assertStaysOff(rig, 60000)
        self.assertNotIn("#" * 80, self.pattern(rig))

    def test_open_hand_after_reset_frees_what_the_fault_left(self):
        rig = held()
        rig.hw.delay_ms = 80
        rig.run(300)
        rig.hw.delay_ms = 0
        rig.run(8000)
        rig.type("reset")
        self.assertStaysOff(rig, 1000)
        rig.open_hand()
        self.assertFreed(rig, 5000)

    def test_after_a_restart_with_a_locked_hand(self):
        # The Pico lost power: it no longer knows what is wound, or how hard.
        for back, plate in MACHINES:
            rig = held(12.0, back, plate)
            rig.power_cycle()
            self.assertStaysOff(rig, 2000)
            rig.open_hand()
            self.assertStaysOff(rig, 3000)               # and no start either
            squeeze_and_open(rig)
            self.assertFreed(rig, 6000, (back, plate))
            rig.run_to("OFF")
            rig.run(20000)
            self.assertEqual(rig.state, "OFF")           # it has let go: no new start

    def test_a_release_has_its_own_time_limit(self):
        rig = held()
        rig.ctl.pay_out = lambda: setattr(rig.ctl, "want", [-0.1, 0.0, 0.0, 0.0])
        rig.c.RUN_MAX_MS = 10 ** 6
        rig.open_hand()
        rig.run_to("RELEASING")
        self.assertTrue(rig.run(rig.c.RELEASE_LIMIT_MS + 40, lambda: rig.state == "FAULT"))
        self.assertTrue(rig.said("it took too long"))
        self.assertTrue(rig.all_off())


class TooHeavy(Base):
    """More on a line than its motor can carry: say so, and keep trying."""

    def heavy(self, load, back=True, plate=True):
        rig = held(15.0, back, plate)
        rig.hw.load_n = list(load)
        rig.run(300)
        rig.open_hand()
        rig.run_to("RELEASING")
        self.assertTrue(rig.run(4000, lambda: rig.state == "FAULT"), rig.ctl.events[-5:])
        return rig

    @with_ratchet
    def test_says_so_and_lets_go_when_it_is_set_down(self):
        for back in (False, True):
            for load in ([15.0] * 4, [0.0, 0.0, 20.0, 0.0]):
                rig = self.heavy(load, back)
                self.assertEqual(rig.ctl.fault_name, "TOO_HEAVY")
                self.assertTrue(rig.said("Too heavy to let go: set the object down"
                                         " or flip the red lever"))
                self.assertGreater(max(lines(rig)), 32.0)
                self.assertIn("#" * 80, self.pattern(rig))
                rig.run(20000)
                rig.hw.load_n = [0.0] * 4
                self.assertFreed(rig, 10000, load)
                self.assertTrue(rig.run(9000, lambda: rig.said("let go. Cause")))
                self.assertNotIn("#" * 80, self.pattern(rig))
                for newtons in (8.0, 0.0, 8.0):
                    rig.squeeze(newtons)
                    self.assertStaysOff(rig, 1500)

    @with_ratchet
    def test_opening_the_hand_again_does_not_have_to_wait(self):
        rig = self.heavy([15.0] * 4)
        rig.run(15000)
        self.assertTrue(rig.run(20000, lambda: rig.state == "RELEASING"))
        self.assertTrue(rig.run(9000, lambda: rig.state == "FAULT"))
        rig.hw.load_n = [0.0] * 4
        squeeze_and_open(rig)
        self.assertFreed(rig, 2500)

    @with_ratchet
    def test_tries_are_gentle_and_end(self):
        rig = self.heavy([15.0] * 4)
        hw = rig.hw
        hw.worst_stall_ms = 0
        hw.pull_after_ms = [0] * 4
        start, hottest, most = hw.time_ms, [0.0], [0.0]

        def watch():
            hottest.append(max(rig.ctl.motors.heat_ms))
            most.append(max(lines(rig)))
        rig.watch = watch
        rig.run(rig.c.RETRY_FOR_MS + 15000)
        rig.watch = None
        self.assertTrue(rig.said("stopped trying"))
        self.assertLessEqual(max(hottest), rig.c.HEAT_MAX_MS)
        self.assertLess(max(hw.pull_after_ms) / (hw.time_ms - start), 0.30)
        self.assertLessEqual(hw.worst_stall_ms, rig.c.STALL_MAX_MS)
        self.assertLessEqual(max(most), max(lines(rig)) + 7.5)       # one tooth
        self.assertStaysOff(rig, 60000)
        self.assertIn("#" * 80, self.pattern(rig))                   # still stuck
        # Set down, and the hand pressed and opened again: that is a new request.
        rig.hw.load_n = [0.0] * 4
        rig.squeeze(6.0)
        self.assertStaysOff(rig, 1000)
        rig.open_hand()
        self.assertFreed(rig, 4000)

    @with_ratchet
    def test_tries_wait_for_motors_that_are_too_warm(self):
        rig = self.heavy([15.0] * 4)
        rig.ctl.motors.heat_ms = [13500.0] * 4
        hottest = [0.0]
        rig.watch = lambda: hottest.append(max(rig.ctl.motors.heat_ms))
        rig.run(60000)
        self.assertLessEqual(max(hottest), rig.c.HEAT_MAX_MS)
        rig.watch = None
        rig.hw.load_n = [0.0] * 4
        self.assertFreed(rig, 40000)

    def test_a_load_that_came_after_the_lock(self):
        # The last pull of the grip isn't enough then, but the motor has more.
        for back, plate in MACHINES:
            for newtons, load in ((4.0, [15.0] * 4), (6.0, [10.0] * 4), (12.0, [5.0] * 4),
                                  (4.0, [15.0, 0.0, 0.0, 0.0])):
                rig = held(newtons, back, plate)
                rig.hw.load_n = list(load)
                rig.run(300)
                rig.open_hand()
                self.assertFreed(rig, 3000, (back, plate, newtons, load))

    def test_a_lightly_loaded_finger_does_not_block_the_plate(self):
        rig = held(6.0)
        rig.hw.object_mm[3] = rig.hw.wound_mm[3] - 0.7       # 3.5 N: the band
        rig.run(300)                                         # feels it as nothing
        self.assertLess(rig.hw.added(3), rig.c.CONTACT_N)
        self.assertGreater(lines(rig)[3], 3.0)
        rig.open_hand()
        self.assertFreed(rig, 3000)

    @with_ratchet
    def test_a_shifting_load_does_not_lock_the_motors_out(self):
        rng = random.Random(3)
        for _ in range(6):
            rig = self.heavy([15.0] * 4)
            for _ in range(40):
                rig.hw.load_n = [rng.uniform(8.0, 22.0) for _ in range(4)]
                rig.run(rng.randint(50, 600))
            rig.hw.load_n = [0.0] * 4
            self.assertFreed(rig, 15000)


class LowBattery(Base):
    """Finding B: only the console said so, and new grips still started."""

    def test_no_new_grip_and_an_audible_warning(self):
        rig = Rig(**FULL)
        rig.hw.battery_ocv = 6.75
        rig.run(1000)
        rig.type("start")
        self.assertEqual(rig.state, "OFF")
        self.assertIn("#", self.pattern(rig, 10000))
        # It gets low while the glove is waiting for a grip.
        rig = Rig(**FULL)
        rig.make_ready()
        rig.hw.battery_ocv = 6.9
        self.assertTrue(rig.run(8000, lambda: rig.ctl.senses.battery_getting_low))
        rig.hw.last_on_ms = None
        rig.squeeze(8.0)
        self.assertIn("#", self.pattern(rig))
        self.assertEqual(rig.state, "READY")
        self.assertIsNone(rig.hw.last_on_ms)
        self.assertTrue(rig.said("grip refused: the battery is low"))

    def test_the_dip_of_a_pull_does_not_count(self):
        rig = Rig(**FULL)
        rig.hw.battery_ocv = 7.08                    # about 6.8 V with four motors
        rig.make_ready()
        lowest = [9.0]
        rig.watch = lambda: lowest.append(rig.hw.true_battery())
        for _ in range(3):
            rig.squeeze(12.0)
            rig.run_to("HOLDING")
            rig.run(3000)
            rig.open_hand()
            rig.run_to("READY")
            rig.run(500)
        self.assertLess(min(lowest), 6.9)
        self.assertFalse(rig.ctl.senses.battery_getting_low)

    def test_in_a_hold_it_warns_first_and_lets_go_in_time(self):
        for slope in (0.005, 0.02, 0.04):            # volts per second
            rig = held(12.0)
            rig.hw.battery_ocv = 7.1
            began = rig.hw.time_ms
            warned, freed = [], []

            def watch():
                rig.hw.battery_ocv = 7.1 - slope * (rig.hw.time_ms - began) / 1000
                if rig.hw.alarm and not warned:
                    warned.append(rig.hw.time_ms)
                if rig.state != "HOLDING" and not freed:
                    freed.append((rig.hw.time_ms, rig.hw.battery_ocv))
            rig.watch = watch
            self.assertFreed(rig, 120000, slope)
            self.assertGreaterEqual(freed[0][0] - warned[0], 5000 if slope > 0.03 else 9000)
            self.assertGreater(freed[0][1], 6.55)
            if slope < 0.01:                         # in good time, not as a fault
                self.assertIsNone(rig.ctl.fault_name)
                self.assertTrue(rig.said("RELEASING: battery low"))
                rig.run_to("OFF")

    def test_a_low_battery_does_not_tighten_a_grip(self):
        rig = held(4.0)
        rig.hw.battery_ocv = 6.95
        self.assertTrue(rig.run(12000, lambda: rig.ctl.senses.battery_getting_low))
        rig.squeeze(10.0)
        self.assertStaysOff(rig, 4000)
        self.assertEqual(rig.state, "HOLDING")

    @with_ratchet
    def test_every_warning_sounds_different(self):
        heard = {}
        rig = held()
        rig.hw.battery_ocv = 6.95
        rig.run(12000)
        heard["battery"] = self.pattern(rig)
        rig = Rig(HOLD_WARN_MS=5000, **FULL)
        rig.go_holding()
        self.assertTrue(rig.run(9000, lambda: rig.ctl.warning))
        heard["hold limit"] = self.pattern(rig)
        rig = held()
        rig.hw.battery_shown = 6.4
        rig.run(9000)
        heard["fault"] = self.pattern(rig)
        rig = held()
        rig.hw.load_n = [15.0] * 4
        rig.open_hand()
        rig.run(20000)
        heard["stuck"] = self.pattern(rig)
        share = {name: text.count("#") / len(text) for name, text in heard.items()}
        self.assertTrue(0.03 < share["battery"] < 0.10, share)
        self.assertTrue(0.25 < share["fault"] < 0.35, share)
        self.assertTrue(0.45 < share["hold limit"] < 0.55, share)
        self.assertTrue(0.80 < share["stuck"] < 0.90, share)

    def test_a_broken_divider_wire_is_not_an_empty_battery(self):
        rig = held()
        rig.hw.battery_shown = 0.0
        self.assertFreed(rig, 4000)
        self.assertEqual(rig.ctl.fault_name, "BATTERY_READING")

    def test_the_levels_must_be_in_order(self):
        for name, value in (("BATTERY_CRITICAL_V", 6.7), ("BATTERY_LET_GO_V", 7.1),
                            ("BATTERY_CRITICAL_V", 5.0), ("LET_GO_SHARE", 0.9),
                            ("NUDGE_LIMIT_MS", 2400), ("LOAD_TAKEN_N", 3.5)):
            self.assertTrue(settings_check.find_problems(settings(**{name: value})), name)


class ObjectPressesTheFingertips(Base):
    """Finding D: an opened hand kept its grip if two fingertips felt the object."""

    def test_two_tips_still_pressed_and_the_hand_opens(self):
        for grip in (4.0, 6.0, 12.0):
            for push in (3.0, 5.0, 7.0, 10.0):
                for tips in ((0, 1), (1, 2), (0, 3)):
                    for added in (False, True):      # did it press on them before?
                        rig = held(grip)
                        after = [push if i in tips else 0.0 for i in range(4)]
                        if added:
                            rig.hw.tip_push = after
                            rig.run(3500)
                            rig.run_to("HOLDING")
                        opened = rig.hw.time_ms
                        rig.open_hand()
                        rig.hw.tip_push = after
                        self.assertFreed(rig, 4000, (grip, push, tips, added))
                        self.assertLess(rig.hw.time_ms - opened, 2700)

    def test_a_soft_push_on_all_four_tips(self):
        rig = held(6.0)
        rig.open_hand()
        rig.hw.tip_push = [1.5, 2.0, 1.2, 1.8]
        self.assertFreed(rig, 3000)

    def test_normal_changes_of_grip_do_not_drop_the_load(self):
        rng = random.Random(5)
        for grip in (4.0, 6.0, 12.0):
            for period in (300, 1000, 3000):
                rig = held(grip)
                rig.watch = lambda: self.assertIn(rig.state, ("HOLDING", "CLOSING"))
                for k in range(40000 // period):     # 30 % less, all at once
                    rig.squeeze(grip * (0.7 if k % 2 else 1.0))
                    rig.run(period)
                for _ in range(40):                  # each finger by itself
                    rig.hw.press = [grip * rng.uniform(0.7, 1.0) for _ in range(4)]
                    rig.run(rng.randint(50, 900))

    def test_relaxing_or_moving_one_finger_does_not_drop_the_load(self):
        rig = held(12.0)
        rig.watch = lambda: self.assertIn(rig.state, ("HOLDING", "CLOSING"))
        for newtons in (6.0, 4.0, 3.0):              # the ratchet holds: relax
            rig.squeeze(newtons)
            rig.run(3000)
        for finger in range(4):                      # lift one finger for a while
            rig.squeeze(4.0)
            rig.run(2000)
            rig.hw.press[finger] = 0.0
            rig.run(4000)
        rig.squeeze(4.0)
        rig.run(2000)
        rig.hw.press = [4.0, 4.0, 0.0, 0.0]          # two, for a moment
        rig.run(600)
        rig.squeeze(4.0)
        rig.run(3000)

    def test_a_two_finger_grip_is_not_an_open_hand(self):
        rig = Rig(**FULL)
        rig.make_ready()
        rig.hw.press = [6.0, 6.0, 0.0, 0.0]
        rig.run_to("HOLDING")
        rig.run(20000)
        self.assertEqual(rig.state, "HOLDING")
        rig.open_hand()
        self.assertFreed(rig, 3000)


if __name__ == "__main__":
    unittest.main()
