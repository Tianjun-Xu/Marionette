"""A long random run: a clumsy wearer, random faults, and a strict onlooker.

The onlooker (class Watcher) looks only at the pretend hardware and the state
name, and has its own copy of the rules. It stops the run at the first breach
and prints the seed, so the same run can be repeated:

    set GLOVE_SEED=123   (PowerShell: $env:GLOVE_SEED=123)
    python -m unittest discover -s tests -p test_random.py

GLOVE_SECONDS sets how long it runs on this PC (default 40), GLOVE_FIRST where
the seeds begin (default 1).
"""

import collections
import os
import random
import time
import unittest

from sim import Rig

FULL = dict(SENSOR_PARALLEL_OHMS=220000, PIN_DRIVER_FAULT=19,
            PIN_BUZZER=18)

# How long each fault may last before the grip must have ended, ms. After those
# in MOTORS_OFF every output must be off by then.
MOTORS_OFF = ("flat", "tab", "slow", "error")
DEADLINE = {"flat": 400, "short": 100, "range": 100, "open": 100, "battery": 380, "tab": 100,
            "slow": 270,               # seen when the slow trip ends, or by the
            "error": 60}               # watchdog after 250 ms


class Watcher:
    def __init__(self, rig):
        self.rig = rig
        self.state = rig.state
        self.asked_ms = -10 ** 9       # last deliberate action
        self.squeezes = []             # times the wearer pressed hard
        self.fault_since = {}          # fault -> when it began
        self.pressed = collections.deque([0.0], 250)      # the last 5 seconds
        self.open_since = 0
        self.by_object = False         # this grip: see look
        self.relaxed_since = 0         # every fingertip under RELAXED_N
        self.awake_since = 0           # power-on, if nothing has happened since
        self.on_since = [None] * 4
        self.resets = 0
        self.faulted = False           # a fault, and no deliberate reset since
        self.pull_since = None         # winding without a break, in a release
        self.easy_since = 0            # hand open, no load, nothing broken
        self.easing_since = 0
        self.eased = 0                 # trips on which a line was eased

    def fail(self, why):
        raise AssertionError("%s | state %s, t=%d, duties %s, faults %s, last events %s" % (
            why, self.rig.state, self.rig.hw.time_ms, self.rig.hw.duties,
            self.fault_since, self.rig.ctl.events[-6:]))

    def look(self):
        rig, hw, now = self.rig, self.rig.hw, self.rig.hw.time_ms
        on = hw.outputs_on()
        self.pressed.append(sum(hw.press))
        if max(hw.press) >= rig.c.RELAXED_N:
            self.relaxed_since = now

        if on and rig.state not in ("CLOSING", "RELEASING", "BENCH"):
            self.fail("outputs on in a state that must be off")
        if hw.resets != self.resets:
            self.resets = hw.resets
            self.asked_ms = -10 ** 9
            if rig.state != "FAULT" or on:
                self.fail("the watchdog reset did not end in a quiet FAULT")

        if rig.state != self.state:
            if self.state in ("FAULT", "OFF") and rig.state != "FAULT":
                squeezed = (self.state == "OFF"
                            and len([t for t in self.squeezes if now - t < 6000]) >= 3)
                # Once after power-on, and with an open hand, it starts by itself.
                if (self.state == "OFF" and rig.state == "READY" and self.awake_since is not None
                        and now - max(self.awake_since, self.relaxed_since) >= 1990):
                    squeezed = True
                if rig.state == "RELEASING":       # it may let go by itself...
                    # ...when the hand opens: nothing pressed, or far less than
                    # in the last seconds, or two fingers lifted (see HandWatch).
                    # (It takes RELEASE_MS to notice: look at the last half second.)
                    lately = min(list(self.pressed)[-25:])
                    opened = (lately < 0.45 * max(self.pressed)
                              or sorted(hw.press)[1] < 0.6
                              # A light touch looks like the push of a line that may
                              # still be tight. Then it lets go once more.
                              or max(hw.press) < 3.0)
                    if self.state == "OFF" and now - self.asked_ms > 400 and not opened:
                        self.fail("released from OFF without being asked")
                elif now - self.asked_ms > 400 and not squeezed:
                    self.fail("left %s by itself" % self.state)
            if rig.state == "OFF" and self.state == "FAULT":
                self.faulted = False
            if self.faulted and rig.state not in ("FAULT", "RELEASING"):
                self.fail("a fault must be reset first")      # ...but not grip
            if self.state == "READY" and rig.state == "CLOSING":
                # Did an object on an open hand start this grip?
                self.by_object = (now - self.open_since > 1000
                                  and len([n for n in hw.load_n if n]) >= 2)
            self.state = rig.state
            self.awake_since = None
        if rig.state == "FAULT" or rig.ctl.fault_name is not None:
            self.faulted = True
        if on and rig.ctl.no_motors is not None:
            self.fail("motors on after %s" % rig.ctl.no_motors)

        # A pull during a release is only the short nudge.
        if rig.state != "RELEASING" or max(hw.duties) <= 0:
            self.pull_since = None
        elif self.pull_since is None:
            self.pull_since = now
        elif now - self.pull_since > rig.c.NUDGE_LIMIT_MS + rig.c.LIFT_MS + 60:
            self.fail("pulled too long in a release")

        # An open hand must not stay clamped if nothing stands in the way.
        # (In OFF, after a reset, the wearer has to ask.)
        if (max(hw.press) > 0.5 or any(hw.load_n) or self.fault_since or self.trouble()
                or rig.ctl.no_motors is not None or rig.state in ("OFF", "BENCH")
                or any(rig.ctl.motors.resting)):
            self.easy_since = now
        elif now - self.easy_since > 20000 and max(hw.tension(i) for i in range(4)) > 4.4:
            self.fail("hand still clamped")

        for name, since in self.fault_since.items():
            if name in ("short", "range", "open") and rig.state in ("BENCH", "RELEASING"):
                if rig.ctl.bench_motor is not None:
                    continue           # the bench runs without sensors
            if now - since > DEADLINE[name] and (
                    on if name in MOTORS_OFF else rig.state == "CLOSING"):
                self.fail("still on %d ms after fault: %s" % (now - since, name))

        # (A heavy object that lies on two bands looks like a hand that holds it with
        # the bands alone. See test_whole_push.py for the way out.)
        on_bands = [i for i in range(4) if hw.load_n[i] and rig.ctl.senses.whole[i]]
        if max(hw.press) > 0.5 or len(on_bands) >= 2 or (self.by_object and any(hw.load_n)):
            self.open_since = now
        elif now - self.open_since > 1000 and rig.state in ("CLOSING", "HOLDING"):
            self.fail("open hand ignored")

        # In a grip the motors may only pay out to ease the lines: gently and not for long.
        if rig.state == "CLOSING" and min(hw.duties) < 0:
            self.eased += 1
            if not rig.ctl.easing or max(hw.duties) > 0 or min(hw.duties) < -rig.c.EASE_DUTY - 0.001:
                self.fail("paid out in a grip")
        if not rig.ctl.easing:
            self.easing_since = now
        elif now - self.easing_since > rig.c.EASE_MAX_MS + 3 * rig.c.EASE_PHASE_MS + 400:
            self.fail("eased for too long")
        for i in range(4):
            if hw.duties[i] == 0:
                self.on_since[i] = None
            elif self.on_since[i] is None:
                self.on_since[i] = now
            elif now - self.on_since[i] > rig.c.RUN_MAX_MS + 40:
                self.fail("motor %d ran too long" % (i + 1))
        # (A program that freezes during a pull is stopped by the watchdog.)
        frozen = rig.c.WATCHDOG_MS if hw.resets else 0
        # (It knows that a line is tight only by the force, which can take half a second.)
        if hw.worst_stall_ms > rig.c.STALL_MAX_MS + 600 + frozen and rig.ctl.bench_motor is None:
            if not self.benched:
                self.fail("a motor stalled for %d ms" % hw.worst_stall_ms)
        if max(abs(d) for d in hw.duties) > 0.8001:
            self.fail("duty above the maximum")

    benched = False

    def power_cycled(self):
        """The wearer switched off and on: that is as deliberate as a reset."""
        self.state, self.faulted = self.rig.state, False
        self.awake_since = self.rig.hw.time_ms

    def trouble(self):
        hw = self.rig.hw
        return bool(hw.sensor_fault) or hw.nfault_low or hw.raise_in


class Session:
    def __init__(self, seed, totals):
        self.rng = rng = random.Random(seed)
        self.totals = totals
        wiring = dict(FULL) if rng.random() < 0.6 else {}
        if rng.random() < 0.3:
            wiring["FAULT_LOCK"] = "hold"
        self.full = "PIN_BUZZER" in wiring
        self.rig = Rig(seed=seed, backdrivable=rng.random() < 0.5,
                       LINE_CHECK_GRIPS=1000, **wiring)
        hw = self.rig.hw
        hw.battery_ocv = rng.uniform(7.05, 8.4)
        hw.stiffness = rng.uniform(2.0, 12.0)
        hw.object_mm = [rng.uniform(6, 30) for _ in range(4)]
        hw.drag = rng.uniform(0.9, 0.97)
        hw.trip_ms = rng.randint(2, 12)
        hw.own_ratio = [rng.uniform(0.4, 1.4) for _ in range(4)]
        hw.tip_from_line = rng.uniform(0.0, 0.7)
        self.watch = Watcher(self.rig)
        self.rig.watch = self.watch.look
        self.clear_at = None
        self.full_v = None

    def ask(self, line):
        self.rig.hw.commands.append(line)
        self.watch.asked_ms = self.rig.hw.time_ms

    # ---------------------------------------------------------------- wearer
    def wearer(self):
        rng, hw, watch = self.rng, self.rig.hw, self.watch
        roll = rng.random()
        if self.rig.state in ("OFF", "FAULT") and roll < 0.15:
            self.rig.power_cycle()
            watch.power_cycled()
            hw.press = [0.0] * 4
            self.rig.run(3000)
        elif self.rig.state in ("OFF", "FAULT") and roll < 0.6:
            hw.press = [0.0] * 4
            self.rig.run(600)
            self.ask("reset")
            self.rig.run(300)
            self.ask("start")
            self.rig.run(500)
        elif roll < 0.40:
            force = rng.uniform(2.0, 12.0)
            hw.press = [max(0.0, force + rng.uniform(-1.5, 1.5)) for _ in range(4)]
            watch.squeezes.append(hw.time_ms)
        elif roll < 0.62:
            hw.press = [0.0] * 4
        elif roll < 0.65:
            hw.press = [rng.uniform(0, 3) for _ in range(4)]
            watch.squeezes.append(hw.time_ms)
        elif roll < 0.68:                  # ease off, more or less
            share = rng.uniform(0.2, 0.9)
            hw.press = [p * share for p in hw.press]
        elif roll < 0.74:                  # quick squeezes: wake, or keep holding
            for _ in range(3):
                watch.squeezes.append(hw.time_ms)
                self.rig.squeezes(1, rng.uniform(3.0, 8.0), rest=rng.choice((0.0, 2.0)))
        elif roll < 0.80:
            self.ask(rng.choice(("release", "confirm", "status", "sensors", "xyz")))
        elif roll < 0.82:
            self.ask("bench %d" % rng.randint(1, 4))
            self.rig.run(40)
            watch.benched = watch.benched or self.rig.state == "BENCH"
            self.ask(rng.choice(("low", "full", "out", "lift")))

    # ---------------------------------------------------------------- faults
    def put_fault(self):
        rng, hw, now = self.rng, self.rig.hw, self.rig.hw.time_ms
        kinds = ["short", "range", "battery", "tab", "slow", "error", "frozen",
                 "stuck", "high", "loose", "nfault", "flat", "heavy", "heavy"]
        if self.full:
            kinds.append("open")
        kind = rng.choice(kinds)
        self.totals[kind] += 1
        since = self.watch.fault_since
        if kind in ("short", "range", "open", "stuck", "high", "loose"):
            hw.sensor_fault[rng.randrange(8)] = kind
            if kind in DEADLINE:
                since[kind] = now
        elif kind == "battery":
            hw.battery_shown = rng.choice((0.0, 5.0, 6.4, 9.5))
            since[kind] = now
        elif kind == "flat":
            self.full_v, hw.battery_ocv = hw.battery_ocv, 5.5
            since[kind] = now
        elif kind == "heavy":              # not a fault: an object that pulls
            hw.load_n = [rng.choice((0.0, rng.uniform(0, 12))) for _ in range(4)]
        elif kind == "tab":
            hw.supply_on, hw.tab_slack_mm = False, 14.0
            since[kind] = now
        elif kind == "slow":
            hw.delay_ms = rng.randint(65, 160)
            since[kind] = now
        elif kind == "error":
            hw.raise_in = "read_sensors"
            since[kind] = now
        elif kind == "nfault":
            hw.nfault_low = True
        elif kind == "frozen":
            hw.delay_ms = 10 ** 6
            self.rig.run(20)           # the watchdog ends this trip
            hw.delay_ms = 0
            return
        self.clear_at = now + rng.randint(20, 4000)

    def clear_faults(self):
        hw = self.rig.hw
        hw.sensor_fault.clear()
        hw.stuck_at.clear()
        hw.battery_shown = None
        hw.load_n = [0.0] * 4
        if self.full_v is not None:
            hw.battery_ocv, self.full_v = self.full_v, None
        hw.supply_on, hw.tab_slack_mm = True, 0.0
        hw.delay_ms = 0
        hw.raise_in = None
        hw.nfault_low = False
        self.watch.fault_since.clear()
        self.clear_at = None

    def play(self, seconds):
        rng, hw = self.rng, self.rig.hw
        end = hw.time_ms + seconds * 1000
        next_fault = rng.randint(3000, 15000)
        while hw.time_ms < end:
            state = self.rig.state
            self.wearer()
            wait = rng.randint(30, 5000) if rng.random() < 0.7 else rng.randint(20, 300)
            stop = hw.time_ms + wait
            while hw.time_ms < stop:
                # Most faults come while something is going on.
                busy = self.rig.state not in ("OFF", "READY", "FAULT") or rng.random() < 0.002
                if self.clear_at is None and hw.time_ms > next_fault and busy:
                    self.put_fault()
                    next_fault = hw.time_ms + rng.randint(2000, 15000)
                self.rig.run(20)
                if self.clear_at is not None and hw.time_ms > self.clear_at:
                    self.clear_faults()
                    # Where the motors can't, the wearer brings the lines back.
                    if self.rig.ctl.no_motors is not None:
                        hw.wound_mm = [0.0] * 4
            if self.rig.state == "FAULT" and state != "FAULT":
                self.totals["stopped by " + self.rig.ctl.fault_name] += 1
        self.totals["grips"] += self.rig.ctl.grips
        self.totals["simulated minutes"] += seconds / 60
        self.totals["chip resets"] += hw.resets


class RandomRun(unittest.TestCase):
    def test_random(self):
        totals = collections.Counter()
        only = os.environ.get("GLOVE_SEED")
        budget = float(os.environ.get("GLOVE_SECONDS", "40"))
        first = int(only or os.environ.get("GLOVE_FIRST", "1"))
        began, seed = time.time(), first
        while True:
            try:
                Session(seed, totals).play(180)
            except BaseException:
                print("\nRandom run failed with GLOVE_SEED=%d" % seed)
                raise
            seed += 1
            if only or time.time() - began > budget:
                break
        print("\nRandom run: %d sessions from seed %d" % (seed - first, first))
        for name in sorted(totals):
            print("  %-32s %d" % (name, totals[name]))
        if not only:                   # one session alone may well end without a grip
            self.assertGreater(totals["grips"], 0)


if __name__ == "__main__":
    unittest.main()
