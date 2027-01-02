"""Pretend hardware for testing on a PC. No real device is ever opened.

SimHardware has the same functions as hardware_pico.Hardware. Behind them is a
rough model of four motors, lines, ratchets, fingers, eight sensors, a servo, a
battery and a clock. Its numbers come from the design notes and from guesses.
Where the real thing isn't known it takes the worse case:
  - a pawl lifts only while its MOTOR carries the line. With the motor off the
    whole load counts as resting on the pawl, even if the gearbox might help.
  - one plate lifts all four pawls, so a single loaded pawl blocks them all
    (set one_plate = False for pawls that lift one by one).
It shows whether the PROGRAM reacts correctly, not how strong the glove is.
"""

import functools
import os
import random
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.dont_write_bytecode = True

import config                                              # noqa: E402
import controller                                          # noqa: E402

TOOTH_MM = 1.4                 # line per ratchet tooth
NEWTONS_PER_AMP = 182.0        # 380:1 gears, on the scale, after the steel post's friction
LIMIT_AMPS = 0.205             # the driver resistors, set for 37 N on the scale
PAWL_LIFTS_N = 2.0             # the servo can't move a pawl loaded with more
LOAD_LEAVES_MM = 5.0           # finger opened this far: the object has slid off
PALM_STARTS_N = 1.5            # a 5 kg sensor reads zero below this
MM_PER_S_PER_VOLT = 1.92       # 36 rpm at 6 V, unloaded
PALM_SHARE = 0.45              # palm newtons per newton of line
GEARS_HOLD_N = 36.0            # without a ratchet: a stopped motor holds this much
SLIP_MM_PER_S = 2.0            # line pull, and with more the line creeps out
WINDING_DRAG = 0.95            # winding against the return elastic is slower
STEP_MS = 5

# Everything fitted that the README recommends.
FULL_WIRING = dict(SENSOR_PARALLEL_OHMS=220000, PIN_DRIVER_FAULT=19, PIN_BUZZER=18)


class ChipReset(BaseException):
    """The watchdog fired. Not an Exception, so the program can't catch it."""


forced_ratchet = False


def with_ratchet(test):
    """For a test that is only about the older glove with ratchets and a servo.
    All others run as config.py says, or as GLOVE_RATCHET (0 or 1) does."""
    @functools.wraps(test)
    def run(*args):
        global forced_ratchet
        forced_ratchet = True
        try:
            return test(*args)
        finally:
            forced_ratchet = False
    return run


def settings(**changes):
    """A copy of config.py with the grip enabled and any changes you name."""
    c = types.SimpleNamespace(**{k: v for k, v in vars(config).items() if k.isupper()})
    c.GRIP_ENABLED = True
    if forced_ratchet:
        c.RATCHET = True
    elif "GLOVE_RATCHET" in os.environ:
        c.RATCHET = os.environ["GLOVE_RATCHET"] == "1"
    for name, value in changes.items():
        assert hasattr(c, name), name
        setattr(c, name, value)
    return c


class SimHardware:
    def __init__(self, c, seed=1, backdrivable=False):
        self.c = c
        self.rng = random.Random(seed)
        self.backdrivable = backdrivable      # can the line turn a stopped motor?
        self.time_ms = 0
        self.trip_ms = 4                      # time one trip's work takes
        self.next_loop = c.LOOP_MS

        # what the program has asked for
        self.duties = [0.0] * 4
        self.awake = False
        self.awake_since = 0
        self.servo_us = None
        self.alarm = False
        self.text = []
        self.commands = []
        self.watchdog_due = None
        self.was_watchdog_reset = False
        self.resets = 0

        # the wearer and the object
        self.press = [0.0] * 4                # own fingertip force, N
        self.own_ratio = [1.0, 1.1, 0.9, 0.8]       # the wearer's own squeeze on
                                              # each band, N per N of fingertip
        self.tip_from_line = 0.03             # the line presses the fingertip too:
                                              # N for each N it adds at the band
        self.tip_share = [1.0] * 4            # 0: that fingertip doesn't reach the object
        self.line_on_tip = [0.0] * 4          # share of the line's push that arrives at
                                              # the fingertip instead of at the band
        self.tip_push = [0.0] * 4             # an object pushing on a fingertip,
                                              # whether the hand squeezes or not
        self.own_palm = [0.0] * 4             # other force on the bands, N
        self.object_mm = [22.0, 23.0, 21.0, 18.0]   # line wound before contact
        self.stiffness = 5.0                  # N of line per mm after contact
        self.load_n = [0.0] * 4               # extra pull on each line from a
                                              # heavy object, N

        # the machine
        self.wound_mm = [0.0] * 4
        self.pawl_up = [False] * 4
        self.one_plate = True
        self.gears_hold_n = GEARS_HOLD_N
        self.servo_mm = 0.0                   # 0 parked, 1 lifted
        self.battery_ocv = 7.8
        self.supply_on = True
        self.tab_slack_mm = 0.0
        self.motor_reversed = [False] * 4
        self.drag = WINDING_DRAG

        # faults that tests can switch on
        self.sensor_fault = {}                # index 0-7: "open", "short", ...
        self.high_n = 45.0                    # what a sensor with the fault "high" shows
        self.stuck_at = {}
        self.battery_shown = None             # overrides the battery reading
        self.nfault_low = False
        self.raise_in = None                  # name of a function that will fail
        self.delay_ms = 0                     # extra time on every trip
        self.planned = []                     # (time, function) for later

        # what the tests look at
        self.first_on_ms = None               # first and last moment any output
        self.last_on_ms = None                # was on (tests clear these)
        self.last_pull_ms = None              # last moment any motor was winding
        self.peak_line_n = 0.0
        self.on_ms = [0] * 4
        self.stall_ms = [0] * 4
        self.loaded_ms = [0] * 4              # pulling with a load on the line
        self.worst_stall_ms = 0
        self.highest_duty = 0.0
        self.lowest_wound = 0.0
        self.fed_ms = []
        self.servo_on_load_ms = 0             # servo pushing on loaded pawls
        self.pull_after_ms = [0] * 4          # winding time since tests cleared it
        self.tension_peak = [0.0] * 4

    # ------------------------------------------------------------ the physics
    def tension(self, i):
        stretch = self.wound_mm[i] - self.tab_slack_mm - self.object_mm[i]
        load = self.load_n[i] if stretch > -LOAD_LEAVES_MM else 0.0
        return max(0.0, stretch * self.stiffness) + load

    def motor_pull(self, i):
        """The most line pull motor i can carry just now. Zero unless winding."""
        ready = self.awake and self.time_ms - self.awake_since >= 1 and self.supply_on
        turning = -self.duties[i] if self.motor_reversed[i] else self.duties[i]
        if not ready or turning <= 0:
            return 0.0
        return min(turning * self.battery_ocv / 18.5, LIMIT_AMPS) * NEWTONS_PER_AMP

    def pawl_load(self, i):
        """What rests on pawl i: the part of the line pull the motor doesn't carry."""
        return 0.0 if self.pawl_up[i] or not self.c.RATCHET else max(0.0, self.tension(i) - self.motor_pull(i))

    def outputs_on(self):
        return self.awake or any(self.duties)

    def advance(self, ms):
        """Let time pass, in small steps."""
        while ms > 0:
            step = min(STEP_MS, ms)
            if self.planned:
                step = max(1, min(step, self.planned[0][0] - self.time_ms))
            ms -= step
            self.time_ms += step
            while self.planned and self.time_ms >= self.planned[0][0]:
                self.planned.pop(0)[1]()
            if self.watchdog_due is not None and self.time_ms >= self.watchdog_due:
                self.chip_reset()
            self._move_servo(step)
            for i in range(4):
                self._move_line(i, step)
            if self.outputs_on():
                self.last_on_ms = self.time_ms
                if self.first_on_ms is None:
                    self.first_on_ms = self.time_ms

    def chip_reset(self):
        self.watchdog_due = None
        self.duties = [0.0] * 4
        self.awake = False
        self.servo_us = None
        self.commands = []
        self.was_watchdog_reset = True
        self.resets += 1
        raise ChipReset()

    def _move_servo(self, step):
        if self.servo_us is None:
            goal = 0.0 if self.servo_mm < 0.99 else self.servo_mm
        else:
            goal = 1.0 if abs(self.servo_us - self.c.SERVO_LIFT_US) < 50 else 0.0
        loaded = [self.pawl_load(i) > PAWL_LIFTS_N for i in range(4)]
        if goal == 1.0 and any(loaded) and self.servo_mm >= 0.8:
            self.servo_on_load_ms += step
        if self.one_plate and any(loaded):
            goal = min(goal, 0.85)             # stopped by the loaded pawl
        change = step / 150.0
        self.servo_mm += max(-change, min(change, goal - self.servo_mm))
        for i in range(4):
            if self.servo_mm < 0.9:
                self.pawl_up[i] = False
            elif not loaded[i]:
                self.pawl_up[i] = True

    def _move_line(self, i, step):
        if not self.c.RATCHET:
            self.pawl_up[i] = True         # there is none
            if self.motor_pull(i) == 0 and self.duties[i] == 0:
                if self.tension(i) > self.gears_hold_n:
                    self.wound_mm[i] -= SLIP_MM_PER_S * step / 1000
                self.stall_ms[i] = 0
                return
        elif self.duties[i] == 0 and not self.backdrivable and self.servo_us is None:
            self.stall_ms[i] = 0           # nothing can move: save time
            self.pawl_up[i] = False
            return
        pull = self.tension(i)
        tooth = int(self.wound_mm[i] / TOOTH_MM) * TOOTH_MM
        duty = self.duties[i]
        ready = self.awake and self.time_ms - self.awake_since >= 1 and self.supply_on
        if not ready:
            duty = 0.0
        turning = -duty if self.motor_reversed[i] else duty

        stalled = False
        if turning > 0:
            volts = turning * self.battery_ocv
            strength = self.motor_pull(i)
            speed = volts * MM_PER_S_PER_VOLT * self.drag * max(0.0, 1 - pull / strength)
            self.wound_mm[i] += speed * step / 1000
            stalled = speed < 1.0
            if self.backdrivable and strength < 0.8 * pull:
                # Too weak: the line runs back out, to the tooth if there is one.
                new = self.wound_mm[i] - 40.0 * step / 1000
                self.wound_mm[i] = new if self.pawl_up[i] else max(new, tooth)
        elif turning < 0:
            new = self.wound_mm[i] + turning * self.battery_ocv * MM_PER_S_PER_VOLT * step / 1000
            self.wound_mm[i] = new if self.pawl_up[i] else max(new, tooth)
        elif self.backdrivable and pull > 0:
            new = self.wound_mm[i] - 40.0 * step / 1000
            if not self.load_n[i]:
                new = max(new, self.object_mm[i] + self.tab_slack_mm)
            self.wound_mm[i] = new if self.pawl_up[i] else max(new, tooth)

        self.tension_peak[i] = max(self.tension_peak[i], self.tension(i))
        self.peak_line_n = max(self.peak_line_n, self.tension(i))
        self.lowest_wound = min(self.lowest_wound, self.wound_mm[i])
        if duty != 0:
            self.on_ms[i] += step
            self.loaded_ms[i] += step if turning > 0 and pull > 1.0 else 0
            self.highest_duty = max(self.highest_duty, abs(duty))
        if turning > 0:
            self.last_pull_ms = self.time_ms
            self.pull_after_ms[i] += step
        self.stall_ms[i] = self.stall_ms[i] + step if stalled and duty else 0
        self.worst_stall_ms = max(self.worst_stall_ms, self.stall_ms[i])

    def added(self, i):
        """What the glove (and a load on the line) adds at band i."""
        return self.tension(i) * PALM_SHARE

    def palm_force(self, i):
        """All that band i feels: the line, the wearer's own squeeze, the rest."""
        return (self.added(i) * (1 - self.line_on_tip[i]) + self.own_ratio[i] * self.press[i]
                + self.own_palm[i])

    def tip_force(self, i):
        return (self.press[i] * self.tip_share[i] + self.tip_push[i]
                + (self.tip_from_line * self.tip_share[i] + self.line_on_tip[i]) * self.added(i))

    # ------------------------------------------ what the program sees and does
    def _maybe_fail(self, name):
        if self.raise_in == name:
            raise OSError("pretend failure in " + name)

    def now_ms(self):
        return self.time_ms

    def wait_next_loop(self):
        late = self.time_ms - self.next_loop
        if late < 0:
            self.advance(-late)
            self.next_loop += self.c.LOOP_MS
        else:
            self.next_loop = self.time_ms + self.c.LOOP_MS

    def start_watchdog(self):
        if self.watchdog_due is None:
            self.watchdog_due = self.time_ms + self.c.WATCHDOG_MS

    def feed_watchdog(self):
        if self.watchdog_due is not None:
            self.watchdog_due = self.time_ms + self.c.WATCHDOG_MS
            self.fed_ms.append(self.time_ms)
            del self.fed_ms[:-3]

    def freeze(self):
        self.advance(10 ** 6)

    def reset_by_watchdog(self):
        return self.was_watchdog_reset

    def motors_off(self):
        self.awake = False
        self.duties = [0.0] * 4

    def wake_drivers(self):
        self._maybe_fail("wake_drivers")
        if self.watchdog_due is None:
            raise RuntimeError("the watchdog must run before a motor can")
        self.awake = True
        self.awake_since = self.time_ms

    def drivers_awake(self):
        return self.awake

    def set_motors(self, duties):
        self._maybe_fail("set_motors")
        self.duties = list(duties)

    def driver_fault(self):
        return self.c.PIN_DRIVER_FAULT is not None and self.awake and self.nfault_low

    def set_servo(self, pulse_us):
        self.servo_us = pulse_us

    def read_sensors(self):
        self._maybe_fail("read_sensors")
        self.advance(self.trip_ms + self.delay_ms)
        return [self._read_one(k) for k in range(8)]

    def _read_one(self, k):
        i = k % 4
        fault = self.sensor_fault.get(k)
        if fault == "loose":                  # a wire that makes and breaks
            fault = "open" if self.time_ms // 40 % 2 else None
        if k < 4:
            force = self.palm_force(i)
            force = force if force > PALM_STARTS_N else 0.0
            gain = self.c.PALM_GAIN[i]
        else:
            force = self.tip_force(i)
            gain = self.c.TIP_GAIN[i]
        microsiemens = force / gain
        if fault == "range":                  # far more than any hand can do
            microsiemens = 1.25 * (self.c.PALM_MAX_N if k < 4 else self.c.TIP_MAX_N) / gain
        if fault == "high":                   # believable, but far too much
            microsiemens = self.high_n / gain
        if self.c.SENSOR_PARALLEL_OHMS:
            microsiemens += 1e6 / self.c.SENSOR_PARALLEL_OHMS
        if fault == "open":
            microsiemens = 0.0
        if fault == "short":
            microsiemens = 1e6
        across = microsiemens * self.c.SENSOR_FIXED_OHMS / 1e6
        raw = 4095 * across / (1 + across)
        raw = max(0, min(4095, round((raw + self.rng.gauss(0, 1.0)) * 4) / 4))
        if fault == "stuck":
            raw = self.stuck_at.setdefault(k, raw)
        return raw

    def true_battery(self):
        amps = 0.06 + sum(min(abs(d) * self.battery_ocv / 18.5, LIMIT_AMPS) for d in self.duties)
        return self.battery_ocv - 0.25 * amps

    def read_battery(self):
        if self.c.PIN_BATTERY is None:
            return None
        shown = self.true_battery() if self.battery_shown is None else self.battery_shown
        return shown + self.rng.gauss(0, 0.01)

    def read_motor_supply(self):
        if self.c.PIN_MOTOR_SUPPLY is None:
            return None
        return self.true_battery() if self.supply_on else 0.1

    def set_alarm(self, on):
        self.alarm = on

    def write(self, text):
        self.text.append(text)
        del self.text[:-200]

    def send_text(self):
        pass

    def read_command(self):
        return self.commands.pop(0) if self.commands else None


class Rig:
    """The program plus the pretend hardware, with shortcuts for tests."""

    def __init__(self, seed=1, backdrivable=False, **changes):
        self.c = settings(**changes)
        self.hw = SimHardware(self.c, seed, backdrivable)
        self.watch = None                     # called after every trip
        self.boot()

    def boot(self):
        self.ctl = controller.Controller(self.hw, self.c)

    def power_cycle(self):
        self.hw.was_watchdog_reset = False
        self.hw.watchdog_due = None
        self.hw.servo_us = None
        self.hw.motors_off()
        self.boot()

    @property
    def state(self):
        return self.ctl.state

    def trip(self):
        try:
            self.ctl.run_once()
            self.hw.wait_next_loop()
        except ChipReset:
            self.boot()

    def run(self, ms, until=None):
        """Run for some time, or until a condition. True if it was met."""
        end = self.hw.time_ms + ms
        while self.hw.time_ms < end:
            self.trip()
            if self.watch is not None:
                self.watch()
            if until is not None and until():
                return True
        return until is None

    def run_to(self, state, ms=15000):
        assert self.run(ms, lambda: self.state == state), "stayed in %s: %s" % (
            self.state, self.ctl.events[-3:])

    def type(self, line, ms=60):
        self.hw.commands.append(line)
        self.run(ms)

    def squeeze(self, newtons):
        self.hw.press = [newtons] * 4

    def open_hand(self):
        self.hw.press = [0.0] * 4

    def make_ready(self):
        """By itself after power-on, otherwise with the typed word."""
        self.open_hand()
        self.run(400)
        if self.ctl.auto_start:
            self.run(4000, lambda: self.state == "READY")
        else:
            self.type("start")
        assert self.state == "READY", self.ctl.events[-3:]
        self.run(600)

    def go_closing(self, newtons=6.0, ms=1200):
        self.make_ready()
        self.squeeze(newtons)
        self.run_to("CLOSING")
        self.run(ms)
        assert self.state == "CLOSING"

    def go_holding(self, newtons=6.0):
        self.make_ready()
        self.squeeze(newtons)
        self.run_to("HOLDING")

    def go_releasing(self, newtons=6.0, ms=700):
        self.go_holding(newtons)
        self.run(1000)
        self.open_hand()
        self.run_to("RELEASING")
        self.run(ms)
        assert self.state == "RELEASING"

    def squeezes(self, times, newtons=5.0, rest=0.0, ms=300):
        """Quick squeezes, as a wearer would make them."""
        for _ in range(times):
            self.squeeze(newtons)
            self.run(ms)
            self.squeeze(rest)
            self.run(ms)

    def all_off(self):
        return not self.hw.outputs_on()

    def said(self, words):
        return any(words in line for line in self.ctl.events)
