# controller.py - decides what the glove does. It never touches a pin itself:
# it asks `hw` (hardware_pico.py on the glove, tests/sim.py on a PC).
#
#   OFF       motors off, drivers asleep. Left by itself once, after power-on,
#             when every sensor has been relaxed for a while. After that only by
#             a deliberate start: three squeezes, or the typed word.
#   READY     waiting for the wearer to press with the fingertips
#   CLOSING   motors winding, each finger stopping at its own aim
#   HOLDING   motors off, the gears hold the lines. If a line slips, its motor
#             pulls it tight again
#   RELEASING pay the lines out
#   BENCH     one motor at a time, by typed command, no hand in the glove
#   FAULT     motors off; no grip until the power has been off and on, or a
#             typed reset and a start
#
# RATCHET in config.py is False for the glove without a ratchet and servo. True
# is the older glove: there the ratchets hold, and RELEASING first takes the
# load with the motors, then lifts the pawls with the servo, then pays out.
#
# After a fault that leaves the motors usable, the glove goes through RELEASING
# once more (fault_name is set then) before it rests in FAULT. If a release
# fails it rests in FAULT and tries again from there.
#
# There are no buttons. Opening the hand is the way to ask for a release, in
# every state in which a line may be locked: see HandWatch and hand_wants_out.

import settings_check
from calibrate import Measure, Cycle, better_credit, CYCLE_V, MM_PER_S_PER_V
from motors import Motors
from sensing import Senses, HandWatch, OwnSqueeze, FINGERS

OFF = "OFF"
READY = "READY"
CLOSING = "CLOSING"
HOLDING = "HOLDING"
RELEASING = "RELEASING"
BENCH = "BENCH"
FAULT = "FAULT"

# The watchdog is fed only when all five parts of a trip were completed.
DID_TIMING = 1
DID_SENSORS = 2
DID_POWER = 4
DID_REQUESTS = 8
DID_OUTPUTS = 16
DID_ALL = 31

# After these faults the motors, drivers and supply still work, so they may help
# to let go. After any other fault they stay off until a deliberate reset.
MOTORS_USABLE = ("BATTERY_LOW", "BATTERY_READING", "SENSOR_OPEN", "SENSOR_SHORT",
                 "SENSOR_RANGE", "SENSOR_STUCK", "SENSOR_JUMP", "FINGERS_DISAGREE",
                 "RELEASE_FAILED", "TOO_HEAVY")

TOO_HEAVY = "Too heavy to let go: set the object down or flip the red lever"

# After these faults the servo is left alone: its settings may be the problem,
# or someone is flipping the red lever, which moves the same plate the other way.
NO_LIFT_FAULTS = ("SETTINGS", "MOTOR_SUPPLY_LOST")

HELP = ("start release confirm reset status sensors log stream | "
        "bench 1-4, then: low full measure cycle moved trim out freeze off")


STREAM_MS = 200                # one line of the table every so often
STREAM_HEAD = ("seconds,state,band1,band2,band3,band4,tip1,tip2,tip3,tip4,"
               "squeeze,help,battery")


class SqueezeCounter:
    """Counts deliberate squeezes: the force rises, then falls again."""

    def __init__(self, c):
        self.c = c
        self.clear()

    def clear(self):
        self.count = 0
        self.pressed = False
        self.edge = None               # lowest force when open, highest when pressed
        self.first_ms = 0

    def update(self, force, now):
        if self.edge is None:
            self.edge = force
        if self.pressed:
            self.edge = max(self.edge, force)
            if force < self.edge - self.c.SQUEEZE_FALL_N:
                self.pressed = False
                self.edge = force
                self.count += 1
        else:
            self.edge = min(self.edge, force)
            if force > self.edge + self.c.SQUEEZE_RISE_N:
                if self.count == 0:
                    self.first_ms = now
                self.pressed = True
                self.edge = force
        if (self.count or self.pressed) and now - self.first_ms > self.c.SQUEEZE_WINDOW_MS:
            self.clear()
        return self.count


class StrongSqueezes(SqueezeCounter):
    """The same for much clearer squeezes: three of them in a grip let go."""

    def update(self, force, now):
        c = self.c
        if self.edge is None:
            self.edge = self.low = force
        if self.pressed:
            self.edge = max(self.edge, force)
            if force < self.edge - c.STRONG_FALL * (self.edge - self.low):
                self.pressed = False
                self.edge = self.low = force
                self.count += 1
        else:
            self.edge = self.low = min(self.edge, force)
            if force > self.low + max(c.STRONG_RISE_N, c.STRONG_SHARE * self.low):
                if self.count == 0:
                    self.first_ms = now
                self.pressed = True
                self.edge = force
        if (self.count or self.pressed) and now - self.first_ms > c.STRONG_WINDOW_MS:
            self.clear()
        return self.count


class Controller:
    def __init__(self, hw, c):
        self.hw = hw
        self.c = c
        self.events = []               # the last 100 events
        self.now = hw.now_ms()
        self.last_ms = self.now
        self.state = OFF
        self.state_ms = 0              # time spent in this state
        self.motors = Motors(hw, c, self.log)       # this also switches them off
        self.senses = Senses(hw, c)
        self.hand = HandWatch(c)
        self.hand_open = False
        self.dropped = False           # it seems to open just now, during a pull
        self.squeezes = SqueezeCounter(c)
        self.strong = StrongSqueezes(c)
        self.fault_name = None         # the first one: it is the cause
        self.no_motors = None          # the fault that forbids using the motors
        self.own = OwnSqueeze(c)
        self.line = [0.0] * 4          # band force that the lines make, newtons
        self.press = [0.0] * 4         # what the wearer presses with, each finger
        self.intent = 0.0              # the second-hardest of those
        self.tip_floor = [float("inf")] * 4    # see split_forces
        self.held = False              # lines may be wound and locked
        self.unsure = True             # nobody knows if a line is locked: the
                                       # power may have failed during a grip
        self.relaxed_ms = 0            # every sensor relaxed for this long
        self.beep_until = 0
        self.clamped = False           # a release failed: the hand may be stuck
        self.tries = 0                 # failed tries in this release
        self.rises = 0                 # tries in which the force went up
        self.retry_ms = 0              # when to try again...
        self.give_up_ms = 0            # ...and when to stop trying
        self.stuck = [False] * 4
        self.power_problem = None      # a fault, unless we are OFF
        self.sensor_problem = None
        self.dt = 0
        self.feel_again = False        # let go only to feel the squeeze again
        self.to_feel = False           # the last release was only for that
        self.opened = False            # did the last release start with an open hand?
        self.suspect = False           # a line didn't give, while the hand went on holding
        self.doubt_ms = 0              # how long a band has felt a push since a release
        self.line_out = [False] * 4    # lines that have surely come out in the last release
        self.enough = 0.0              # least squeeze that then gets help again
        self.rest = None               # what the hand feels then, before it squeezes harder
        self.lifting = False
        self.lift_next = 0
        self.did = 0
        self.want = [0.0] * 4          # duty each motor should have
        self.servo_off_at = None
        self.slowest_ms = 0
        self.reset_grip()
        self.bench_motor = None
        self.measure = None            # a measurement going on, see calibrate.py
        self.measured = {}             # motor -> what it gave
        self.cycle = None              # winding back and forth, see calibrate.py
        self.credits = {}              # motor -> the WIND_CREDIT that came out
        self.trimming = False          # moving a line's start by a few millimetres
        self.stream_at = None          # when to print the next line of the table
        self.grips = 0
        self.after_release = OFF
        self.lift_tries = 0
        self.warned_battery = False
        self.battery_ms = 0            # how long a hold has gone on after that
        self.auto_start = True         # only once: the first go() ends it
        self.settings_problems = settings_check.find_problems(c)
        if self.settings_problems:
            for line in self.settings_problems:
                self.log("SETTINGS: " + line)
            self.fault("SETTINGS", "fix config.py and restart")
            return
        for line in settings_check.find_missing(c):
            self.log("NOT WIRED: " + line)
        if hw.reset_by_watchdog():
            self.fault("WATCHDOG_RESET", "the program froze and the chip restarted")
        else:
            self.log("OFF. Motors are off. Open the hand to start. Type help for commands.")

    # ------------------------------------------------------------ the main loop
    def run_once(self):
        """One trip round the loop. True if every check was completed."""
        self.did = 0
        try:
            self.step()
        except Exception as error:
            self.motors.stop_all()
            self.fault("EXCEPTION", repr(error))
            self.hw.set_alarm(True)    # the normal beeps may not be reached
            self.hw.read_command()     # throw away what was typed meanwhile, so
                                       # an old "start" can't act later
            return False               # not fed: if this goes on, the chip resets
        if self.did != DID_ALL:
            return False
        self.hw.feed_watchdog()
        return True

    def step(self):
        self.now = self.hw.now_ms()
        self.dt = self.now - self.last_ms
        self.last_ms = self.now
        self.state_ms += self.dt
        self.want = [0.0] * 4

        self.check_timing()
        self.check_sensors()
        self.check_power()
        self.hand_open = ((self.held or self.unsure) and self.state != RELEASING
                          and self.watch_hand())
        self.handle_requests()

        if self.state == OFF:
            self.do_off()
        elif self.state == READY:
            self.do_ready()
        elif self.state == CLOSING:
            self.do_closing()
        elif self.state == HOLDING:
            self.do_holding()
        elif self.state == RELEASING:
            self.do_releasing()
        elif self.state == BENCH:
            self.do_bench()
        elif self.state == FAULT:
            self.do_fault()

        self.set_outputs()

    def go(self, state, why=""):
        self.log(state + (": " + why if why else ""))
        self.state = state
        self.state_ms = 0
        self.want = [0.0] * 4
        self.squeezes.clear()
        self.auto_start = False        # whatever happened, now it takes a person

    # ------------------------------------------------------------------ checks
    def check_timing(self):
        self.slowest_ms = max(self.slowest_ms, self.dt)
        if self.dt > self.c.LOOP_OVERRUN_MS and self.state not in (OFF, FAULT):
            self.fault("LOOP_OVERRUN", "%d ms" % self.dt)
        self.did |= DID_TIMING

    def check_sensors(self):
        self.senses.read(self.dt)
        if self.state not in (CLOSING, HOLDING, RELEASING):
            # Only in READY is it sure that no line pulls on anything.
            self.senses.judge(self.state == READY and not self.unsure)
        self.split_forces()
        gripping = self.state in (CLOSING, HOLDING, RELEASING)
        self.sensor_problem = self.senses.sensor_problem(
            self.dt, gripping, self.state == CLOSING,
            [self.own.least_line_force(i, self.senses.palm[i], self.senses.tip[i])
             for i in range(4)])
        # Bench mode is used before the glove's sensors are fitted.
        if self.sensor_problem and self.bench_motor is None:
            if self.state not in (OFF, FAULT):
                self.fault(*self.sensor_problem)
        self.did |= DID_SENSORS

    def split_forces(self):
        """Which part of each reading is the wearer, and which part the lines?"""
        palm, tip = self.senses.palm, self.senses.tip
        relaxed = self.senses.all_relaxed() and self.dt <= self.c.LOOP_OVERRUN_MS
        self.relaxed_ms = self.relaxed_ms + self.dt if relaxed else 0
        if self.unsure:
            # After power-on a locked line may press on the fingertips. So the
            # lowest force seen counts as the line, and only more as the hand.
            self.tip_floor = [min(self.tip_floor[i], tip[i]) for i in range(4)]
            if self.relaxed_ms >= self.c.REARM_MS:
                self.unsure = False    # nothing is tight
        if self.relaxed_ms >= self.c.REARM_MS and self.state in (OFF, FAULT):
            self.own.new_grip()        # no line presses on anything
        if not self.unsure:
            self.tip_floor = [0.0] * 4
        self.line = [self.own.line_force(i, palm[i], tip[i]) for i in range(4)]
        self.press = [max(0.0, part - floor) for part, floor in zip(
            self.own.press(tip, self.c.TIP_FROM_LINE), self.tip_floor)]
        self.intent = sorted(self.press)[2]

    def check_power(self):
        self.power_problem = self.senses.power_problem(self.dt)
        if self.power_problem and self.state not in (OFF, FAULT):
            self.fault(*self.power_problem)
        low = self.senses.battery_getting_low
        if low and not self.warned_battery:
            self.log("battery getting low: %.2f V. No new grips: charge it"
                     % self.senses.rest_v)
        self.warned_battery = low
        self.did |= DID_POWER

    def watch_hand(self):
        trust = self.senses.believed()
        self.dropped = any(self.touching) and not self.easing and self.own.dropped(
            self.senses.tip, trust, self.state == CLOSING and not self.topping_up, self.dt)
        return self.hand.update(self.press, trust, self.intent, self.dt, self.dropped)

    def forget_hand(self, pressing=False):
        """What the fingertips did before this doesn't count any more."""
        self.hand.restart(pressing)
        self.hand_open = False
        if not pressing:
            self.own.forget_press()

    def can_let_go(self):
        """May the motors be used to let go, even in FAULT?"""
        problem = self.power_problem
        return (self.c.GRIP_ENABLED is True and self.no_motors is None
                and self.dt <= self.c.LOOP_OVERRUN_MS
                and not self.senses.supply_lost and not self.senses.driver_fault
                and (problem is None or problem[0] in MOTORS_USABLE))

    def fault(self, name, detail=""):
        """The grip is over, and no other starts until a deliberate reset (the
        power switch, or the typed word).

        Motors off at once. Then, if they can still be trusted, they help once
        more to let go: see begin_release.
        """
        usable = name in MOTORS_USABLE
        if usable and self.state == RELEASING and self.bench_motor is None:
            # Already letting go: that is the right answer. Rest in FAULT after.
            if self.fault_name is None:
                self.fault_name = name
                self.after_release = FAULT
                self.log("FAULT: " + name + " " + detail + ". Still letting go")
            return
        self.motors.stop_all()
        if not usable and self.no_motors is None:
            self.no_motors = name
            self.plan_lifts(name)
            if self.lifting:           # not for the rest of the minute
                self.servo_off_at = min(self.servo_off_at, self.now + self.c.FAULT_LIFT_MS)
            if self.fault_name is not None:
                self.log("motors stay off: " + name + " " + detail)
        if self.state == FAULT:
            return
        gripping = self.state in (CLOSING, HOLDING)
        self.easing = self.motors.easing = False
        if self.fault_name is None:
            self.fault_name = name
        self.warning = False
        self.end_bench_work()
        self.bench_motor = None
        self.plan_lifts(name)
        if gripping and self.can_let_go() and self.c.FAULT_LOCK == "release":
            self.log("FAULT: " + name + " " + detail)
            self.begin_release("because of the fault", FAULT)
        else:
            self.go(FAULT, name + " " + detail)

    def plan_lifts(self, name):
        """How often the servo alone pushes the pawls, if the motors can't help."""
        self.lift_tries = 0
        self.lift_next = self.now
        if name in NO_LIFT_FAULTS or self.c.FAULT_LOCK == "hold":
            self.lift_tries = self.c.FAULT_LIFT_TRIES      # none left

    # ---------------------------------------------------------------- requests
    def handle_requests(self):
        """Typed words. (What the hand asks for is seen in each state.)"""
        command = self.hw.read_command()
        if command in ("release", "r", "stop"):
            self.ask_release()
        elif command:
            self.do_command(command)
        self.did |= DID_REQUESTS

    def do_command(self, command):
        words = command.split()
        first = words[0] if words else ""
        if first == "start":
            self.try_start()
        elif first == "confirm":
            self.confirm_hold()
        elif first == "reset":
            self.try_reset()
        elif first == "status":
            self.print_status()
        elif first == "sensors":
            for i in range(4):
                self.hw.write("%-6s palm %4d %5.1f N   tip %4d %5.1f N\n" % (
                    FINGERS[i], self.senses.raw[i], self.senses.palm[i],
                    self.senses.raw[i + 4], self.senses.tip[i]))
        elif first == "log":
            for line in self.events:
                self.hw.write(line + "\n")
        elif first == "stream":
            self.stream_at = self.now if self.stream_at is None else None
            if self.stream_at is not None:
                self.hw.write(STREAM_HEAD + "\n")
        elif first == "bench":
            self.enter_bench(words)
        elif self.state == BENCH:
            self.bench_command(first, words[1:])
        else:
            self.hw.write(HELP + "\n")

    def try_start(self):
        """Every start comes through here. Refuses unless everything looks right."""
        why = None
        if self.state != OFF:
            why = "not in OFF"
        elif self.c.GRIP_ENABLED is not True:
            why = "GRIP_ENABLED is False in config.py (finish the bench steps)"
        elif self.dt > self.c.LOOP_OVERRUN_MS:
            why = "the loop is slow"
        elif self.power_problem or self.sensor_problem:
            why = " ".join(self.power_problem or self.sensor_problem)
        elif self.senses.battery_getting_low:
            why = "the battery is low (%.2f V). Charge it" % self.senses.rest_v
        elif not self.senses.all_relaxed():
            why = "open the hand first (or a sensor is stuck)"
        elif self.grips >= self.c.LINE_CHECK_GRIPS:
            why = "check the line marks, then switch off and on"
        if why:
            self.log("start refused: " + why)
            return
        self.arm()
        self.held = self.unsure = False        # nothing pulls on any band
        self.own.new_grip()
        self.go(READY, "press with two fingertips to grip")
        self.beep_until = self.now + self.c.START_BEEP_MS

    def start_by_itself(self):
        """Once after power-on: when nothing is wrong and the hand has been open
        for a while. Anything wrong ends it: then it takes three squeezes."""
        problem = self.power_problem or self.sensor_problem
        if problem or self.senses.battery_getting_low:
            self.auto_start = False
            self.log("won't start by itself: " + " ".join(problem or ("the battery is low",)))
        elif self.relaxed_ms >= self.c.START_RELAXED_MS:
            self.auto_start = False
            self.try_start()

    def arm(self):
        """From here on a frozen program resets the chip."""
        self.hw.start_watchdog()
        self.park_servo()

    def try_reset(self):
        if self.state != FAULT:
            return
        problem = self.power_problem or self.sensor_problem
        if self.dt > self.c.LOOP_OVERRUN_MS:
            problem = ("the loop is slow",)
        if self.fault_name == "SETTINGS":
            self.log("reset refused: fix config.py and restart")
        elif problem:
            self.log("reset refused: " + " ".join(problem))
        else:
            self.senses.forget()
            self.motors.new_run()
            self.fault_name = None
            self.no_motors = None
            self.clamped = False
            self.park_servo()
            self.forget_hand(False)
            self.go(OFF, "fault cleared. Start again when ready")
            if self.held or self.unsure:
                self.log("a line may still be locked: squeeze, then open the hand to let go")

    def ask_release(self):
        """A typed command. Afterwards the glove is switched off."""
        if self.state == RELEASING:
            if self.bench_motor is None and self.fault_name is None:
                self.after_release = OFF
        elif self.state == BENCH:
            self.leave_bench("release asked")
        elif self.state not in (OFF, FAULT):
            self.begin_release("asked", OFF)
        elif self.can_let_go():
            self.release_again("asked while " + self.state)
        elif self.state == OFF:
            why = "GRIP_ENABLED is False: use bench mode"
            if self.c.GRIP_ENABLED is True:
                why = " ".join(self.power_problem or ("no motor supply",)) + ". Use the red lever"
                if self.dt > self.c.LOOP_OVERRUN_MS:
                    why = "the loop is slow. Ask again, or use the red lever"
            self.log("release refused: " + why)
        elif self.may_lift():
            self.lift_again()

    def lift_again(self):
        self.lift_tries = 0                # motors stay off; try the pawls again
        self.lift_next = self.now

    def hand_wants_out(self):
        """The hand has opened, and a line may still be locked from before: after
        a fault, a failed release, or a power cut (then only if a band still
        feels more than the fingertips explain)."""
        if not self.hand_open:
            return False
        felt, tip = self.band_felt(), self.senses.tip
        if self.to_feel and not self.held and self.holds_on():
            # That line came out, and its band still feels a push: it is the hand, which
            # holds on with the bands alone. (Should another line be stuck, it still shows
            # when the hand really opens.)
            return False
        return self.held or (self.unsure and max([
            felt[i] - self.c.OWN_RATIO * tip[i] for i in range(4)]) >= self.c.RELAXED_N)

    def holds_on(self):
        """A line that has surely come out, and its band still feels a push: the hand."""
        felt = self.band_felt()
        return any([self.line_out[i] and felt[i] > self.c.CONTACT_N for i in range(4)])

    def release_again(self, why):
        """Let go from OFF, READY or FAULT, where nothing else is going on."""
        if self.clamped and self.motors.too_warm_to_retry():
            self.forget_hand(False)
            self.log("trying again when the motors have cooled. Or flip the red lever")
            self.retry_ms = self.now
            self.give_up_ms = self.now + self.c.RETRY_FOR_MS
            return
        self.begin_release(why, self.state)

    # ----------------------------------------------------------- the grip itself
    def reset_grip(self):
        self.done = [False] * 4        # this finger has finished pulling
        self.touching = [False] * 4
        self.duty = [0.0] * 4
        self.boost = [0.0] * 4         # extra duty while still short of the aim
        self.pull_ms = [0] * 4         # how long each motor has pulled on a tight line
        self.evened = False            # all have pulled together at the end
        self.aim = 0.0                 # force to add at each band, newtons
        self.wanted = 0.0              # where the aim is growing to
        self.locked_aim = 0.0          # the aim when the grip was last locked
        self.added = [0.0] * 4         # force each motor had added when it stopped
        self.missed = False            # locked with far less force than aimed for
        self.made_up = False           # has tightened once, or more
        self.open_tip = [0.0] * 4      # felt by the fingertips of an OPEN hand
        self.two_touching_ms = 0
        self.press_ms = 0
        self.open_ms = 0
        self.retighten_ms = 0
        self.hold_ms = 0               # time since this grip started
        self.confirms = 0
        self.battery_ms = 0
        self.warning = False
        self.slip_ms = [0] * 4         # how long each line has been too loose
        self.slips = 0                 # how often one was pulled tight again
        self.topping_up = False        # pulling only to make up for a slip
        self.easing = False            # paying out a little, because the wearer eased off
        self.ease_ms = 0               # how long the squeeze has been clearly lighter
        self.hardest = 0.0             # the wearer's hardest squeeze in this grip
        self.faint_ms = 0              # how long it has been too light for any help
        self.drop_ms = 0               # how long it has seemed to open during this pull
        self.lock_palm = [0.0] * 4     # what they felt when each motor stopped
        self.lock_tip = [0.0] * 4
        self.strong.clear()            # strong squeezes in this grip

    def do_off(self):
        self.feel_again = False
        if not self.sensor_problem:
            self.senses.bad = [False] * 8      # it has recovered by itself
        if self.hand_wants_out() and self.can_let_go():
            self.release_again("hand opened")
            return
        if self.auto_start:
            self.start_by_itself()
        if self.state != OFF or self.c.GRIP_ENABLED is not True:
            return
        # Asleep: three squeezes of the fingertips wake it.
        if self.squeezes.update(self.intent, self.now) >= self.c.SQUEEZES_TO_START:
            if self.senses.all_relaxed():
                self.squeezes.clear()
                self.try_start()

    def do_ready(self):
        c = self.c
        if self.hand_wants_out():
            self.release_again("a band is still tight")
            return
        if self.suspect and not self.holds_on():
            # The hand has let go. Now the line that didn't give can be told from it.
            self.suspect, self.unsure = False, True
            self.forget_hand(True)
        self.ask_about_a_tight_line()
        if self.state_ms > c.READY_TIMEOUT_MS:
            self.go(OFF, "asleep: not used for a while. Three squeezes wake it")
            return
        # The hand must have been open before each new grip, except when the glove let
        # go only to feel the squeeze again.
        if self.feel_again:
            self.feel_again = False
            self.own.new_grip()
            self.open_ms = c.REARM_MS
        if self.intent < c.RELEASE_N:
            self.open_ms += self.dt
            self.press_ms = 0
            self.own.new_grip()
            if self.open_ms >= c.REARM_MS:
                self.enough = 0.0      # really open: this was the end of that grip
                self.rest = None
        elif self.intent > c.DEADBAND_N and self.open_ms >= c.REARM_MS:
            self.press_ms += self.dt
            self.own.learn(self.senses.palm, self.senses.tip, True)
        else:
            self.press_ms = 0
        if self.press_ms < c.PRESS_MS:
            return
        # A light touch is left alone, and so is what may be an object on an open hand.
        effort = self.own.effort(self.senses.tip, 1.0)
        if self.enough:
            self.rest = effort if self.rest is None else min(self.rest, effort)
            if effort < max(self.enough, 1.3 * self.rest + 1.0):
                return
        if effort < c.HELP_FROM_N:
            return
        # Wait until the squeeze has stopped growing, but not for long: with the
        # motors off, all that is felt is surely the wearer's.
        if self.own.settled_ms < c.SETTLED_MS and self.press_ms < c.START_WAIT_MS:
            return
        why = None
        if self.senses.battery_getting_low:
            why = "the battery is low"
        elif self.motors.too_warm_to_start():
            why = "a motor needs a rest"
        if why:
            self.log("grip refused: " + why)
            self.open_ms = 0
            self.press_ms = 0
            return
        self.enough, self.rest = 0.0, None
        self.reset_grip()
        self.line_out = [False] * 4
        self.suspect = False
        self.doubt_ms = 0
        self.motors.new_run()
        self.motors.forget_pulls()
        self.forget_hand(True)
        self.held = True
        self.unsure = False
        self.grips += 1
        self.own.judged_whole(self.senses.whole)
        self.go(CLOSING)

    def ask_about_a_tight_line(self):
        """After a release a band still feels a push. It is most likely the hand, which goes
        on holding. But a hand that moved during the release can hide a line that is still
        tight, and only the wearer can tell. Ask once. If the hand had opened, ask again and
        again until the push is gone: then it is more likely a line."""
        if not self.doubt_ms or max(self.band_felt()) < self.c.RELAXED_N:
            self.doubt_ms = 0
            return
        self.doubt_ms += self.dt
        if self.doubt_ms > self.c.DOUBT_MS:
            self.doubt_ms = 1 if self.opened else 0
            self.log("a band still feels %.1f N. If your hand is open, flip the red lever"
                     % max(self.band_felt()))
            self.beep_until = self.now + 1000

    def update_aim(self):
        """Aim to add a share of what the wearer squeezes with, but grow slowly.

        While a motor pulls on something the wanted force can only fall. The
        pull presses the fingertips as well, and must not ask for more pull. For
        the same reason all of their rise during a pull counts as the line's, up
        to what the motor can have added."""
        c = self.c
        effort = self.own.effort(self.senses.tip, 1.0)
        self.hardest = max(self.hardest, effort)
        wanted = min(c.FORCE_MAX_N, c.HELP_SHARE * effort)
        if self.state == CLOSING and any(self.touching):
            wanted = min(wanted, self.wanted)
        self.wanted = wanted
        self.aim = min(self.wanted, self.aim + c.TARGET_RAMP_N_PER_S * self.dt / 1000)

    def do_closing(self):
        c = self.c
        if self.hand_open:
            self.begin_release("hand opened", READY)
            return
        if self.squeezed_to_let_go() or self.hold_time_up():
            return
        if self.easing:
            self.ease_lines()
            return
        self.drop_ms = self.drop_ms + self.dt if self.dropped and not c.RATCHET else 0
        if self.drop_ms >= c.DROP_MS or self.hardly_squeezes():
            self.let_go_to_feel(c.FEEL_AGAIN)
            return
        if self.dropped or self.hand.maybe:
            return                     # motors off until it is clear: more pull
                                       # would press the fingertips again
        too_long = self.hold_ms > c.APPROACH_MAX_MS
        if self.own.learning:
            self.own.learn(self.senses.palm, self.senses.tip, False)
            too_long = self.hold_ms > c.LEARN_MAX_MS
            if too_long or any(self.touching) or (
                    self.hold_ms > c.LEARN_MS and self.own.settled_ms > c.SETTLED_MS):
                self.own.learning = False
        if not self.topping_up:
            self.update_aim()
        step = c.DUTY_RAMP_PER_S * self.dt / 1000
        # The motor's own limit for this aim. It doesn't depend on the bands.
        limit = max(self.aim, c.CONTACT_N) / c.PALM_N_PER_VOLT / self.motors.volts()
        if not self.made_up or self.topping_up:
            limit = max(c.CONTACT_DUTY, c.PULL_MARGIN * limit)
        # (No margin when tightening: the lines are tight already then, and it is
        # less certain how much of the band force they make.)
        for i in range(4):
            if self.done[i]:
                continue
            tip, palm, line = self.senses.tip[i], self.senses.palm[i], self.line[i]
            if not self.touching[i] and not self.own.learning:
                self.own.still_slack(i, palm, tip)
            if not self.touching[i] and (line > c.CONTACT_N
                                         or (too_long and palm > c.CONTACT_N)):
                self.touching[i] = True
                self.duty[i] = min(self.duty[i], c.CONTACT_DUTY)      # ease off
                self.motors.perhaps_slack[i] = True
            if line > c.CONTACT_N:
                self.motors.perhaps_slack[i] = False
            if self.motors.stopped[i] or palm >= c.TOTAL_MAX_N:
                self.finish(i)
                continue
            if self.touching[i]:
                self.own.watch_pull(i, tip, self.duty[i] * self.motors.volts() * c.PALM_N_PER_VOLT)
                self.pull_ms[i] += self.dt
                missing = max(self.aim, c.CONTACT_N) - line
                enough = missing <= c.FORCE_BAND_N
                if self.senses.whole[i]:
                    # While the lines pull, force moves from finger to finger, and in
                    # such a finger that can't be told from the line. So go by the
                    # motor: these volts for this long make the force that is wanted.
                    # (For little help the motor still needs enough to turn. Then it stops
                    # as soon as the push has grown by what is wanted.)
                    gentle = c.PULL_MARGIN * self.aim < c.CONTACT_DUTY * self.motors.volts() * c.PALM_N_PER_VOLT
                    enough = self.pull_ms[i] >= c.PULL_TIME_MS or (
                        gentle and missing <= c.FORCE_BAND_N)
                    missing = c.MAX_DUTY / c.DUTY_PER_N
                # Not finished while the aim itself is still growing.
                if enough and self.aim >= self.wanted:
                    self.finish(i)
                    continue
                top = c.CONTACT_DUTY + c.DUTY_PER_N * missing + self.boost[i]
                if self.duty[i] >= top and missing > c.FORCE_BAND_N:
                    # The motor has all it may get and it isn't enough: allow
                    # a little more, so that it doesn't strain just short of
                    # the aim until the stall limit ends the pull.
                    self.boost[i] = min(c.MAX_DUTY,
                                        self.boost[i] + c.BOOST_PER_S * self.dt / 1000)
                # Never backwards: that would pay the line out while closing.
                top = max(0.0, min(c.MAX_DUTY, limit, top))
            else:
                # Taking up the slack. Not every line shows when it gets tight, so
                # a gentle squeeze gets a slower motor, which also pulls less.
                top = min(c.APPROACH_DUTY, (c.APPROACH_V + c.APPROACH_V_PER_N * self.aim)
                          / self.motors.volts())
            self.duty[i] = min(top, self.duty[i] + step)
            self.want[i] = self.duty[i]
        self.stop_fingers_without_contact()
        if all(self.done) and not self.evened and any(self.senses.whole):
            self.even_out()
        if all(self.done):
            self.topping_up = False
            self.locked_aim = self.aim
            self.own.level = list(self.senses.tip)
            self.motors.remember_lock()
            self.go(HOLDING)

    def even_out(self):
        """One finger's line can go slack again while the others still close. So at the
        end pull all of them once more, together and for a short time."""
        self.evened = True
        self.motors.new_run()          # (the heat still counts)
        for i in range(4):
            if self.senses.whole[i] and self.touching[i] and not self.motors.resting[i]:
                self.done[i] = False
                self.duty[i] = self.c.CONTACT_DUTY
                self.pull_ms[i] = self.c.PULL_TIME_MS - self.c.EVEN_OUT_MS

    def second_look(self, i):
        return self.own.second_look(i, self.senses.palm[i], self.senses.tip[i])

    def finish(self, i):
        self.done[i] = True
        self.added[i] = self.line[i]
        whole = self.senses.whole[i] and self.touching[i]
        if whole:
            self.added[i] = min(self.aim, self.duty[i] * self.motors.volts() * self.c.PALM_N_PER_VOLT)
        self.lock_palm[i] = self.senses.palm[i]
        self.lock_tip[i] = self.senses.tip[i]
        # If the wearer squeezed harder during the pull, that was taken for the
        # line. So look again now, before the ratchet settles on a tooth, and
        # make up for it in the hold, once in a grip.
        if (self.touching[i] and not whole and not self.made_up
                and self.aim > self.second_look(i) + self.c.RETIGHTEN_N):
            self.missed = True

    def stop_fingers_without_contact(self):
        """Others have been touching for a while and this one has not: its line
        may have nothing to pull on, or its sensor may be dead. Stop pulling."""
        if sum(self.touching) >= 2:
            self.two_touching_ms += self.dt
        if self.two_touching_ms < self.c.NO_CONTACT_STOP_MS:
            return
        for i in range(4):
            if not self.touching[i] and not self.done[i]:
                self.finish(i)
                self.want[i] = 0.0
                self.log("%s stopped: no contact felt" % FINGERS[i])

    def do_holding(self):
        c = self.c
        if self.hand_open:
            self.begin_release("hand opened", READY)
            return
        if self.squeezed_to_let_go() or self.hold_time_up() or self.battery_time_up():
            return
        if self.hardly_squeezes():
            self.let_go_to_feel(c.FEEL_AGAIN)
            return
        # Press clearly harder than at the last lock to tighten. The force itself
        # is no reason: it drops a little when the ratchet settles on a tooth,
        # and chasing that would never end. (Easing off can't loosen a ratchet.
        # Without one the lines are eased too: see wants_less.)
        slipped = self.watch_slips()
        if any(slipped):
            self.top_up(slipped)
            return
        if self.wants_less():
            self.start_ease()
            return
        self.update_aim()
        self.own.follow_press(self.senses.tip, self.dt)
        harder = self.aim > self.locked_aim + c.RETIGHTEN_N
        # (The motors' own limit makes this lower estimate safe: see do_closing.)
        added = [self.added[i] if self.senses.whole[i] else
                 min(self.added[i], self.second_look(i)) for i in range(4)]
        harder = harder or self.missed
        weak = [harder and self.aim > added[i] + c.FORCE_BAND_N and self.touching[i]
                and self.motors.stopped[i] is None for i in range(4)]
        if (any(weak) and not self.warning and not any(self.motors.resting)
                and not self.senses.battery_getting_low):
            self.retighten_ms += self.dt
        else:
            self.retighten_ms = 0
        if self.retighten_ms >= c.RETIGHTEN_MS:
            self.retighten_ms = 0
            for i in range(4):
                self.done[i] = not weak[i]
                self.duty[i] = self.boost[i] = 0.0
                self.pull_ms[i] = 0
                self.own.tighten(i, self.senses.palm[i], self.senses.tip[i], added[i])
            self.made_up = True
            self.missed = False
            self.go(CLOSING, "tighten")

    def hardly_squeezes(self):
        """The hand may be open, or it squeezes so lightly that it would get no help. While
        the lines pull, these two look the same. (A ratchet may not come free at once, so the
        older glove doesn't try this.)"""
        c = self.c
        if c.RATCHET:
            return False
        good = [i for i in range(4) if self.senses.believed()[i]]
        faint = (any(self.touching) and not self.own.learning
                 and self.own.least_effort(self.senses.tip, good) < c.FAINT_N)
        self.faint_ms = self.faint_ms + self.dt if faint else 0
        return self.faint_ms >= c.FAINT_MS or self.hand.three_ms >= c.RELEASE_MS

    def wants_less(self):
        """Has the wearer clearly eased off for a while? Then the glove must not go on
        squeezing for two. Counted in the wearer's favor: only as much of the
        fingertip's rise as is usual is taken for the line's."""
        c = self.c
        if c.RATCHET or self.warning or self.senses.battery_getting_low:
            self.ease_ms = 0
            return False
        help_now = c.HELP_SHARE * self.own.effort(self.senses.tip, c.TIP_FROM_LINE)
        less = (self.locked_aim > c.CONTACT_N + c.FORCE_BAND_N
                and help_now < c.EASE_BELOW * self.locked_aim)
        self.ease_ms = self.ease_ms + self.dt if less else 0
        return self.ease_ms >= c.EASE_MS

    def start_ease(self):
        c = self.c
        effort = self.own.effort(self.senses.tip, c.TIP_FROM_LINE)
        aim = max(c.CONTACT_N, c.HELP_SHARE * effort)
        self.ease_ms = 0
        if effort < c.HELP_FROM_N or aim < c.EASE_LEAST * self.locked_aim:
            self.let_go_to_feel()
            return
        self.ease_left = aim / self.locked_aim      # share of the pull that stays
        self.hardest = effort
        palm = self.senses.palm
        self.ease_added = [max(c.CONTACT_N, self.added[i]) for i in range(4)]
        self.ease_from = list(palm)
        self.ease_last = list(palm)                 # felt on the last trip
        self.ease_own = [max(c.FORCE_BAND_N, palm[i] - self.ease_added[i]) for i in range(4)]
        self.ease_lost = [0.0] * 4                  # what the hand itself has lost since
        self.ease_cycle = 0
        self.aim = self.wanted = self.locked_aim = aim
        self.own.remember_ease()
        self.motors.new_run()                       # (the heat still counts)
        self.motors.easing = True
        self.done = [not self.touching[i] for i in range(4)]
        self.easing = True
        self.made_up = True
        self.missed = False
        self.go(CLOSING, "you eased off: easing the lines to %.0f %%" % (100 * self.ease_left))

    def squeezed_to_let_go(self):
        """Three strong squeezes in a row, each followed by opening the hand: the wearer wants
        out, whatever the object still presses on."""
        if self.strong.update(self.senses.intent, self.now) < self.c.SQUEEZES_TO_LET_GO:
            return False
        self.hand_open = True          # what the fingertips feel now is the object
        self.begin_release("%d strong squeezes: letting go" % self.c.SQUEEZES_TO_LET_GO, READY)
        return True

    def let_go_to_feel(self, least=0.0):    # least: see FEEL_AGAIN
        """Nothing tells a much lighter squeeze from an open hand while the lines pull.
        So let go completely, and help again only if the hand still squeezes."""
        enough, self.rest = least * self.hardest, None
        self.begin_release("letting go to feel your squeeze again", READY)
        self.feel_again = self.to_feel = True
        self.enough = enough
        for i in range(4):
            self.motors.wound[i] += self.c.BLIND_PAYOUT_MS * self.c.PAYOUT_DUTY

    def ease_lines(self):
        """Pay out until each band has lost its share, and never for long.

        An opening hand also makes the bands lose force, and must not be taken for lines
        that give. So this goes in cycles of three equal phases: pay out, let it settle, and
        only watch. What is lost while watching, times three, is the hand's, and so is
        whatever goes faster than a motor could do it."""
        c = self.c
        palm = self.senses.palm
        cycle, phase = divmod(self.state_ms // c.EASE_PHASE_MS, 3)
        most = c.EASE_FALL_N_PER_S * self.dt / 1000
        for i in range(4):
            fell = self.ease_last[i] - palm[i]
            self.ease_last[i] = palm[i]
            if phase == 2:
                self.ease_lost[i] += 3 * fell
            elif fell > most:
                self.ease_lost[i] += fell
        if cycle > self.ease_cycle:                 # a whole cycle has been seen
            self.ease_cycle = cycle
            lost = [self.ease_lost[i] / self.ease_own[i] for i in range(4) if self.touching[i]]
            if (len([x for x in lost if x > c.EASE_OPENS]) >= 2
                    and sum(self.ease_lost) > c.EASE_OPENS * sum(self.ease_own)):
                self.let_go_to_feel()
                return
            for i in range(4):
                if self.done[i]:
                    continue
                gave = max(0.0, self.ease_from[i] - palm[i] - max(0.0, self.ease_lost[i]))
                left = max(self.ease_left, 1 - gave / self.ease_added[i])
                self.own.eased(i, left)
                if (left <= self.ease_left or self.state_ms >= c.EASE_MAX_MS
                        or self.motors.stopped[i]):
                    self.done[i] = True
                    self.added[i] = self.ease_added[i] * left
                    self.own.after_ease(i, palm[i], self.senses.tip[i], self.added[i])
                    self.lock_palm[i] = palm[i]
                    self.lock_tip[i] = self.senses.tip[i]
        if all(self.done):
            self.easing = self.motors.easing = False
            self.motors.remember_lock()
            self.go(HOLDING)
        elif phase == 0:
            self.want = [0.0 if self.done[i] else -c.EASE_DUTY for i in range(4)]

    def watch_slips(self):
        """Without a ratchet only the gears hold a line, and a heavy load can pull
        it slowly out. Which bands have lost force for a while?"""
        c = self.c
        if (c.RATCHET or self.warning or any(self.motors.resting) or self.dropped
                or self.senses.battery_getting_low or self.slips >= c.SLIP_TRIES):
            self.slip_ms = [0] * 4
            return [False] * 4
        for i in range(4):
            # (A motor that ended at its stall limit may try again: it has rested, and
            # its heat is counted separately.)
            loose = (self.touching[i] and self.senses.trust[i] and self.senses.trust[i + 4]
                     and self.motors.stopped[i] in (None, "stall time limit")
                     and self.lost_force(i) > c.SLIP_N)
            self.slip_ms[i] = self.slip_ms[i] + self.dt if loose else 0
        return [ms >= c.SLIP_MS for ms in self.slip_ms]

    def lost_force(self, i):
        """How much a band has lost since the lock that easing the squeeze can't
        explain. The 1.1 allows for an error in what was learned about the hand."""
        eased = max(0.0, self.lock_tip[i] - self.senses.tip[i])
        return self.lock_palm[i] - self.senses.palm[i] - 1.1 * self.own.ratio[i] * eased

    def top_up(self, slipped):
        """Pull these lines back to the force they had, and no further."""
        self.slips += 1
        self.slip_ms = [0] * 4
        self.motors.new_run()          # (the heat still counts)
        # The others may be on their way too: take them along.
        slipped = [slipped[i] or (self.touching[i] and self.lost_force(i) > self.c.SLIP_N / 2)
                   for i in range(4)]
        for i in range(4):
            self.done[i] = not slipped[i]
            self.duty[i] = self.boost[i] = 0.0
            self.pull_ms[i] = 0
            if slipped[i]:
                self.own.tighten(i, self.senses.palm[i], self.senses.tip[i],
                                 max(0.0, self.added[i] - self.lost_force(i)))
        self.aim = self.wanted = self.locked_aim
        self.topping_up = True
        self.made_up = True
        self.missed = False
        if self.slips == self.c.SLIP_TRIES:
            self.log("the lines keep slipping: the load is too heavy. Set it down")
            self.beep_until = self.now + 1000
        self.go(CLOSING, "a line slipped: pulling it tight again")

    def battery_time_up(self):
        """Warn when the battery gets low in a hold, and let go while there is
        still enough left to do it. (The chirp is made in set_outputs.)"""
        c = self.c
        if not self.senses.battery_getting_low:
            self.battery_ms = 0
            return False
        if self.battery_ms == 0:
            self.log("battery low: set the object down. The glove lets go at %.1f V"
                     % c.BATTERY_LET_GO_V)
        self.battery_ms += self.dt
        if self.battery_ms >= c.BATTERY_GRACE_MS and self.senses.rest_v < c.BATTERY_LET_GO_V:
            self.begin_release("battery low", OFF)
            return True
        return False

    def hold_time_up(self):
        """After a few minutes warn, then let go unless the wearer answers."""
        c = self.c
        self.hold_ms += self.dt
        if self.hold_ms < c.HOLD_WARN_MS:
            return False
        if not self.warning:
            self.warning = True
            self.squeezes.clear()
            self.log("held for a long time: %d squeezes to keep holding"
                     % c.SQUEEZES_TO_CONFIRM)
        if self.squeezes.update(self.intent, self.now) >= c.SQUEEZES_TO_CONFIRM:
            self.confirm_hold()
            if not self.warning:
                return False
        if self.hold_ms >= c.HOLD_WARN_MS + c.HOLD_GRACE_MS:
            self.begin_release("held too long", OFF)
            return True
        return False

    def confirm_hold(self):
        if not self.warning:
            return
        if self.confirms >= self.c.HOLD_CONFIRMS_MAX:
            self.log("can't extend again: letting go soon")
            return
        self.confirms += 1
        self.hold_ms = 0
        self.warning = False
        self.log("hold confirmed")

    # ----------------------------------------------------------------- release
    def begin_release(self, why, after, again=False):
        """Start letting go. `again` is one more try of the same release."""
        c = self.c
        self.hw.start_watchdog()       # no motor may run without it
        self.after_release = after
        self.easing = False
        self.feel_again = False        # help again afterwards without an open hand?
        self.to_feel = False           # is this release only for feeling the squeeze?
        if not again:
            self.tries = 0
            self.rises = 0
            # An open hand squeezes nothing, whatever its fingertips feel.
            self.open_tip = list(self.senses.tip) if self.hand_open else [0.0] * 4
            self.opened = self.hand_open
            self.first_palm = max(self.palm_felt())
            self.give_up_ms = self.now + c.RETRY_FOR_MS
            self.extra_ms = [c.EXTRA_PAYOUT_MS] * 4
        self.may_need_extra = again or self.unsure or self.state in (OFF, FAULT)
        self.forget_hand(False)
        self.motors.stop_all()
        self.motors.new_run(releasing=True)
        # On the bench only one motor is released, otherwise all four.
        self.paying = [self.bench_motor in (None, i) for i in range(4)]
        self.stuck = [False] * 4
        if self.state == OFF or self.unsure:
            blind = c.BLIND_PAYOUT_MS * c.PAYOUT_DUTY
            for i in range(4):
                self.motors.wound[i] = max(self.motors.wound[i], blind)
        self.warning = False
        self.held = self.held or self.bench_motor is None
        self.plan_nudge()
        self.phase = "nudge"
        self.phase_ms = 0
        if not c.RATCHET:
            self.start_payout()        # nothing to lift: the motors just unwind
        elif not any(self.nudge):
            self.start_lift()          # no load on any pawl
        self.go(RELEASING, why)

    def plan_nudge(self):
        """How hard each motor starts to pull (in volts), to take its line's load
        off the pawl. The servo can't lift a loaded pawl, and one plate moves
        all four, so not one of them may be forgotten."""
        c = self.c
        palm, last = self.palm_felt(), self.motors.last_pull
        gentle = c.CONTACT_DUTY * self.motors.volts()
        self.nudge = [0.0] * 4
        self.search = [False] * 4      # may pull harder until the band feels it
        self.taken = [False] * 4       # the band felt it: the motor has the load
        self.lowest = list(palm)
        self.blind = [False] * 4       # held, but its band sensor is broken
        if self.bench_motor is not None:
            self.nudge[self.bench_motor] = last[self.bench_motor]
            return
        for i in range(4):
            if self.senses.trust[i] and palm[i] > c.CONTACT_N:
                self.touching[i] = True
            self.blind[i] = self.touching[i] and not self.senses.trust[i]
        if not any(self.touching):
            return                     # a finger closing on nothing stops at once
        for i in range(4):
            if self.blind[i]:
                # Its last pull, and a little more after each failed try.
                self.nudge[i] = max(gentle, last[i]) * (1 + 0.2 * min(self.tries, 2))
            elif palm[i] > c.CONTACT_N:
                self.nudge[i] = max(gentle, last[i])
                self.search[i] = True
            else:
                # Hardly any load, as far as we can feel. If a try has failed,
                # perhaps this sensor is dead without looking broken.
                self.nudge[i] = max(gentle, last[i]) if self.tries in (1, 2) else gentle

    def nudge_now(self):
        """The duties that take the load, from what the bands feel."""
        c = self.c
        volts = self.motors.volts()
        felt = self.palm_felt()
        most = self.motors.max_duty() * volts
        ready = True
        want = [0.0] * 4
        for i in range(4):
            if not self.nudge[i]:
                continue
            ease = 1.0
            if self.bench_motor is None and self.senses.trust[i]:
                palm = felt[i]
                self.lowest[i] = min(self.lowest[i], palm)
                rise = palm - self.lowest[i]
                if rise >= c.LOAD_TAKEN_N:
                    # Enough. Ease off, so that it squeezes little harder: to
                    # nothing if the force has grown by RELEASE_RISE_N.
                    self.taken[i] = True
                    ease = max(0.0, (c.RELEASE_RISE_N - rise) / (c.RELEASE_RISE_N - c.LOAD_TAKEN_N))
                elif self.search[i] and not self.taken[i] and self.nudge[i] < most:
                    ready = False
                    if self.phase == "nudge" and self.phase_ms > c.NUDGE_MS:
                        self.nudge[i] += c.NUDGE_RAMP_V_PER_S * self.dt / 1000
            want[i] = min(self.nudge[i], most) * ease / volts
        self.load_taken = ready
        return want

    def start_lift(self):
        self.lift_servo(60000)         # do_releasing parks it again
        self.next_phase("lift")

    def start_payout(self):
        self.start_palm = self.half_palm = self.last_palm = self.palm_felt()
        self.start_trust = self.senses.trust[:4]
        self.jumped = [False] * 4
        self.start_wound = list(self.motors.wound)
        self.start_extra = list(self.extra_ms)
        # Each line that should make this band's force fall when it is paid out:
        self.had_line = [self.touching[i] and max(self.added[i], self.line[i]) >= self.c.CONTACT_N
                         for i in range(4)]
        self.line_out = [False] * 4    # has given, and gives no more: surely slack now
        self.still_falls = [None] * 4  # not known yet
        self.fall_from = [self.senses.band[i] + self.senses.pad[i] for i in range(4)]
        self.fall_ms = [0] * 4
        # Without a ratchet there is no pawl that could be stuck.
        self.checked = self.bench_motor is not None or not self.c.RATCHET
        self.next_phase("payout")

    def next_phase(self, name):
        self.phase = name
        self.phase_ms = 0

    def band_felt(self):
        """The band forces, without the sensors that can't be believed."""
        return [self.senses.palm[i] if self.senses.trust[i] else 0.0 for i in range(4)]

    def palm_felt(self):
        """The same without the wearer's own squeeze, as far as it is known. Used
        for letting go: a hand that still squeezes, or squeezes again, must not
        look like a line that is still tight."""
        felt = self.band_felt()
        for i in range(4):
            tip = self.senses.tip[i] if self.senses.trust[i + 4] else self.senses.intent
            felt[i] = max(0.0, felt[i] - self.own.ratio[i] * max(0.0, tip - self.open_tip[i]))
        return felt

    def do_releasing(self):
        c = self.c
        self.phase_ms += self.dt
        self.open_tip = [min(self.open_tip[i], self.senses.tip[i]) for i in range(4)]
        if self.state_ms > c.RELEASE_LIMIT_MS:
            self.release_failed("RELEASE_FAILED", "it took too long")
        elif self.phase == "nudge":
            self.want = self.nudge_now()
            if self.phase_ms >= c.NUDGE_MS and (self.load_taken
                                                or self.phase_ms >= c.NUDGE_LIMIT_MS):
                self.start_lift()
        elif self.phase == "lift":
            # Keep pulling until the servo has had time to lift the pawls.
            if self.phase_ms >= c.LIFT_MS:
                self.start_payout()
            else:
                self.want = self.nudge_now()
        elif self.phase == "payout":
            self.pay_out()
        elif self.phase == "check":
            palm = self.palm_felt()
            most = max(palm)
            if self.bench_motor is not None or (most < c.RELEASE_OK_N and not any(self.stuck)):
                self.park_servo()
                self.next_phase("park")
            elif any(self.stuck):
                self.release_failed("TOO_HEAVY", TOO_HEAVY)
            elif self.phase_ms < c.RELEASE_CHECK_MS:
                pass                   # give it a moment
            elif self.hand_explains_it():
                self.park_servo()      # see also release_done
                self.next_phase("park")
            elif self.feel_again:
                # The lines are out, and this hand still squeezes. It can't be told from
                # a line that is still tight, so help again only after the hand has opened.
                self.feel_again = False
                self.log("open your hand once for more help")
                self.park_servo()
                self.next_phase("park")
            elif self.start_palm[palm.index(most)] <= c.CONTACT_N:
                self.force_went_up(palm)
            else:
                self.release_failed("RELEASE_FAILED", "still %.1f N. Flip the red lever" % most)
        elif self.phase_ms >= c.PARK_MS:
            self.release_done()

    def no_give(self):
        """Lines that were paid out and yet took no force off their finger. A motor or its
        wire may be broken, and the line still tight."""
        felt = self.band_felt()
        return [self.had_line[i] and self.still_falls[i] is False and not self.line_out[i]
                and felt[i] >= self.c.RELEASE_OK_N for i in range(4)]

    def hand_explains_it(self):
        """The lines came back, and what the bands still feel is no more than a
        hand that goes on pressing would make."""
        if self.opened and any(self.no_give()):
            return False
        felt, tip = self.band_felt(), self.senses.tip
        return all([felt[i] - 1.2 * self.own.ratio[i] * tip[i] < self.c.RELEASE_OK_N
                    for i in range(4)])

    def pay_out(self):
        c = self.c
        palm = self.palm_felt()
        for i in range(4):
            if palm[i] > self.last_palm[i] + c.RELEASE_RISE_N:
                self.jumped[i] = True      # no motor is that quick
        self.last_palm = palm
        # Wait a little longer than for a bad sensor, which looks the same.
        # (When it lets go only to feel again, the hand goes on squeezing, and may well
        # squeeze harder as the help goes. These motors have just proven their direction.)
        rising = (max(palm) > max(self.start_palm) + c.RELEASE_RISE_N
                  and not self.feel_again)
        if self.bench_motor is None and self.senses.persist.lasted(
                "rising", rising, self.dt, 2 * c.SENSOR_BAD_MS):
            self.force_went_up(palm)
            return
        if self.phase_ms <= c.FREE_CHECK_MS / 2:
            self.half_palm = palm
        elif self.phase_ms >= c.FREE_CHECK_MS and not self.checked:
            self.checked = True
            self.find_stuck_pawls(palm)
        self.watch_fall()
        for i in range(4):
            # (What looks like the hand's share may be the line's push on the fingertip, and a
            # line taken for slack too early stays tight. So the band must feel next to
            # nothing, or what it feels must have stopped falling.)
            if self.touching[i] and self.senses.trust[i] and palm[i] < c.CONTACT_N and (
                    self.senses.palm[i] < c.CONTACT_N or self.still_falls[i] is False):
                # The line has just gone slack, so it is back where it was
                # when the finger first touched. Use that better number.
                self.touching[i] = False
                self.motors.wound[i] = self.motors.wound_free[i]
                if self.still_falls[i] is False:      # ...so it was slack this long ago
                    self.motors.wound[i] -= c.FALL_MS * c.PAYOUT_DUTY
                if self.may_need_extra:        # ...which may not be known
                    self.motors.wound[i] = max(self.motors.wound[i],
                                               c.BLIND_PAYOUT_MS * c.PAYOUT_DUTY)
            if not self.paying[i] or self.motors.stopped[i] or self.stuck[i]:
                continue
            if self.motors.wound[i] > 0:
                self.want[i] = -c.PAYOUT_DUTY
            elif self.extra_ms[i] > 0 and (
                    self.still_falls[i] and self.senses.palm[i] > c.RELAXED_N
                    or self.may_need_extra and palm[i] > c.CONTACT_N):
                self.extra_ms[i] -= self.dt
                self.want[i] = -c.PAYOUT_DUTY
        if not any(self.want) and (self.checked or max(palm) < c.CONTACT_N):
            self.next_phase("check")

    def watch_fall(self):
        """Does paying out still make a finger's force fall? Then its line is still tight,
        whatever the count of the line says. If not, what is felt is no line."""
        c = self.c
        for i in range(4):
            push = self.senses.band[i] + self.senses.pad[i]
            if self.motors.driven[i] < 0:
                self.fall_ms[i] += self.dt
            if self.fall_ms[i] >= c.FALL_MS:
                fell = self.fall_from[i] - push > c.FALL_N
                self.line_out[i] = not fell and (self.line_out[i] or self.still_falls[i] is True)
                self.still_falls[i] = fell
                self.fall_from[i], self.fall_ms[i] = push, 0

    def force_went_up(self, palm):
        """Paying out made it tighter. Once can be the object shifting. A second
        time, or on a line that was slack, means that the motors do it: from
        then on they stay off, because every new try would squeeze harder."""
        i = palm.index(max(palm))
        if self.jumped[i] and self.start_trust[i]:
            self.senses.distrust(i)        # and carry on without this sensor
            self.fault("SENSOR_JUMP", "palm %s" % FINGERS[i])
            return
        self.rises += 1
        if self.rises >= 2 or (self.start_trust[i] and self.start_palm[i] <= self.c.CONTACT_N):
            self.fault("FORCE_WENT_UP", "force went up: motor leads swapped? Flip the red lever")
        else:
            self.release_failed("RELEASE_FAILED", "force went up")

    def find_stuck_pawls(self, palm):
        """A freed finger's band force keeps falling. If it doesn't, its pawl
        is still down, and the line that was "paid out" has not moved."""
        c = self.c
        for i in range(4):
            self.stuck[i] = (palm[i] > c.CONTACT_N and palm[i] > self.start_palm[i] * 2 / 3
                             and palm[i] > self.half_palm[i] - c.FREE_DROP_N)
        if not any(self.stuck):
            return
        for i in range(4):
            # What nobody can feel probably didn't move either: one plate lifts
            # all the pawls. But don't believe that for ever.
            unseen = self.start_palm[i] <= c.CONTACT_N and self.tries < 3
            if self.stuck[i] or unseen:
                self.motors.wound[i] = self.start_wound[i]
                self.extra_ms[i] = self.start_extra[i]
                self.motors.heat_ms[i] += self.phase_ms      # it was straining
                self.stuck[i] = True

    def release_done(self):
        blind = [i for i in range(4) if self.blind[i]]
        if blind and self.bench_motor is None and self.tries == 0:
            # Nothing can tell whether these fingers are free. Once more, with
            # a slightly harder nudge.
            self.tries = 1
            self.touching = list(self.blind)
            if self.c.RATCHET:             # its pawl may not have lifted: pay out enough
                for i in blind:            # for the object to come free
                    self.motors.wound[i] = max(self.motors.wound[i],
                                               2 * self.c.BLIND_PAYOUT_MS * self.c.PAYOUT_DUTY)
            self.begin_release("again: %s can't be felt" % FINGERS[blind[0]],
                               self.after_release, again=True)
            return
        # A hand that still squeezes hides what a line does. If a band is still
        # tight when that hand opens, let go again: see hand_wants_out.
        # (When it let go only to feel again, it has paid out more than was wound. Then that
        # is only needed if a line didn't give at all.)
        no_give = self.bench_motor is None and any(self.no_give())
        self.suspect = no_give and self.to_feel and self.holds_on()
        self.unsure = (self.bench_motor is None and max(self.band_felt()) >= self.c.RELAXED_N
                       and (no_give and not self.suspect or (
                           self.senses.intent > self.c.DEADBAND_N and not self.feel_again)))
        self.doubt_ms = 1 if max(self.band_felt()) >= self.c.CONTACT_N else 0
        self.reset_grip()
        self.own.new_grip()
        self.forget_hand(self.unsure)
        if self.bench_motor is not None:
            self.go(BENCH, "motor %d" % (self.bench_motor + 1))
            return
        self.held = False
        self.clamped = False
        if self.fault_name is not None:
            why = "let go. Cause: " + self.fault_name
            if blind:
                why += ". CHECK the %s finger: its band sensor is broken" % FINGERS[blind[0]]
            self.go(FAULT, why)
        elif self.grips >= self.c.LINE_CHECK_GRIPS:
            self.go(OFF, "check the line marks on the spools, then switch off and on")
        else:
            self.go(self.after_release)

    def release_failed(self, name, detail):
        """Motors off, tell the wearer, and plan another try (see do_fault)."""
        self.motors.stop_all()
        self.park_servo()
        self.tries += 1
        if max(self.palm_felt()) <= self.first_palm + self.c.RELEASE_RISE_N:
            self.rises = 0             # no tighter than at first: it was the object
        self.clamped = True
        rest = self.c.FAULT_PARK_MS if self.tries < self.c.FAULT_LIFT_TRIES else self.c.RETRY_REST_MS
        self.retry_ms = self.now + self.c.PARK_MS + rest
        if self.fault_name is None:
            self.fault_name = name
        self.go(FAULT, detail)

    # ------------------------------------------------------------------- fault
    def may_lift(self):
        return (self.c.RATCHET and self.no_motors not in NO_LIFT_FAULTS
                and self.c.FAULT_LOCK == "release"
                and not self.senses.supply_lost)

    def do_fault(self):
        """Motors off. While the hand may still be held, try again to let go,
        with the motors if they are usable and with the servo alone if not."""
        problem = self.power_problem
        if problem and problem[0] not in MOTORS_USABLE:
            self.fault(*problem)       # from now on without the motors
        if self.senses.supply_lost and self.lifting:
            self.park_servo()          # the red lever needs the plate to be free
        if self.can_let_go():
            if self.hand_wants_out():
                self.release_again("hand opened")
            elif self.clamped and self.now >= self.give_up_ms > 0:
                self.give_up_ms = 0
                self.log("stopped trying. Squeeze and open the hand to try again,"
                         " or flip the red lever")
            elif (self.clamped and self.now >= self.retry_ms and self.now < self.give_up_ms
                    and not self.motors.too_warm_to_retry()):
                self.begin_release("try %d" % (self.tries + 1), FAULT, again=True)
            return
        if self.hand_wants_out():
            self.open_tip = list(self.senses.tip)
            self.forget_hand(False)
            if self.may_lift():
                self.lift_again()          # it may be easier now
        # The motors must stay off, so a line under load stays locked. Say so.
        tight = (max(self.palm_felt()) > self.c.CONTACT_N
                 or (self.held and not all(self.senses.trust[:4])))
        if tight and not self.clamped:
            self.log("a line is locked and the motors must stay off: flip the red lever")
        self.clamped = tight
        if (self.lift_tries < self.c.FAULT_LIFT_TRIES and self.may_lift()
                and self.now >= self.lift_next):
            self.lift_tries += 1
            self.lift_servo(self.c.FAULT_LIFT_MS)
            self.lift_next = self.now + self.c.FAULT_LIFT_MS + self.c.FAULT_PARK_MS

    # ------------------------------------------------------------------- bench
    def enter_bench(self, words):
        """bench 2: choose motor 2. This alone moves nothing."""
        number = words[1] if len(words) > 1 else ""
        if self.state not in (OFF, BENCH) or number not in ("1", "2", "3", "4"):
            self.log("bench refused: type bench 1 to bench 4 while OFF")
        elif self.power_problem:
            self.log("bench refused: " + " ".join(self.power_problem))
        else:
            self.end_bench_work()
            self.bench_motor = int(number) - 1
            self.arm()
            self.go(BENCH, "motor %s, NO HAND IN THE GLOVE. low full out off" % number)

    def bench_command(self, word, more=()):
        if word == "freeze":
            # Hang on purpose, with the motor still on, to see the watchdog work.
            self.hw.freeze()
        self.state_ms = 0
        self.end_bench_work()          # any other word stops the motor
        if word in ("low", "full"):
            self.motors.new_run()
            self.motors.forget_pulls()
            self.bench_left_ms = self.c.BENCH_PULL_MS
            self.bench_duty = self.c.BENCH_DUTY if word == "low" else self.c.MAX_DUTY
            self.log("motor %d pulling: %s" % (self.bench_motor + 1, word))
        elif word == "measure":
            i = self.bench_motor
            if not (self.senses.trust[i] and self.senses.trust[i + 4]):
                self.log("measure refused: check the sensors of the %s finger" % FINGERS[i])
                return
            self.motors.new_run()
            self.motors.forget_pulls()
            self.measure = Measure(self.c)
            self.log("measuring motor %d: keep the weight on the dummy still" % (i + 1))
        elif word in ("cycle", "trim") and self.c.RATCHET:
            self.log(word + " is not for a glove with ratchets: they keep the line from going back")
        elif word == "cycle":
            self.motors.new_run()
            self.motors.wound[self.bench_motor] = 0.0
            self.cycle = Cycle()
            self.log("motor %d winds and pays out ten times" % (self.bench_motor + 1))
        elif word in ("moved", "trim"):
            self.bench_number(word, more)
        elif word == "out":
            self.begin_release("bench", BENCH)
        elif word in ("lift", "park") and not self.c.RATCHET:
            self.log("this glove has no servo")
        elif word == "lift":
            self.lift_servo(3000)
        elif word == "park":
            self.park_servo()
        elif word == "off":
            self.leave_bench("done")
        else:
            self.hw.write(HELP + "\n")

    def end_bench_work(self):
        """Stop what the bench motor is doing. A trim counts as far as it got."""
        if self.trimming:
            self.motors.wound[self.bench_motor] = 0.0      # the line starts from here now
        self.trimming = False
        self.measure = self.cycle = None
        self.bench_left_ms = 0

    def leave_bench(self, why):
        self.end_bench_work()
        self.bench_motor = None
        self.park_servo()
        self.go(OFF, why)

    def do_measure(self):
        """One trip of a measurement. Afterwards the line is paid out again."""
        i, m = self.bench_motor, self.measure
        volts = m.update(self.senses.band[i], self.senses.pad[i], self.dt)
        self.want[i] = volts / max(1.0, self.motors.volts())
        self.touching[i] = m.phase == "pull"      # a tight line is hardly wound any further
        if not (self.senses.trust[i] and self.senses.trust[i + 4]):
            m.give_up("a sensor failed")
        if not m.done:
            return
        self.want[i] = 0.0
        self.measure = None
        if m.problem:
            self.log("not measured: " + m.problem)
        else:
            self.measured[i] = m.result()
            self.log("motor %d: %.1f N per volt at the band, %.2f of it at the fingertip" % (
                (i + 1,) + self.measured[i]))
            many = [self.measured[k] for k in sorted(self.measured)]
            self.hw.write("for config.py, from motor %s:\nPALM_N_PER_VOLT = %.1f\nTIP_FROM_LINE = %.2f\n" % (
                " ".join([str(k + 1) for k in sorted(self.measured)]),
                max([a for a, b in many]), min(1.0, max([b for a, b in many]) + 0.1)))
        self.begin_release("bench", BENCH)

    def bench_number(self, word, more):
        """"moved 6": that much line has come out in the ten cycles. "trim 3": pay out 3 mm,
        and call that the start from now on. Minus is the other way."""
        i = self.bench_motor
        try:
            mm = float(more[0])
        except (IndexError, ValueError):
            mm = None
        if mm is None or not abs(mm) <= 40:      # (not a number, either)
            self.log("type it with millimetres, such as: %s -3" % word)
        elif word == "moved":
            self.credits[i] = better_credit(self.motors.credit(i), mm)
            now = [self.credits.get(k, self.motors.credit(k)) for k in range(4)]
            self.hw.write("for config.py, from motor %s:\nWIND_CREDIT = (%s)\n" % (
                " ".join([str(k + 1) for k in sorted(self.credits)]), ", ".join(["%.3f" % x for x in now])))
        else:
            self.motors.new_run()
            self.motors.forget_pulls()
            self.bench_duty = (-1 if mm > 0 else 1) * min(self.c.MAX_DUTY, CYCLE_V / max(1.0, self.motors.volts()))
            self.bench_left_ms = abs(mm) / (CYCLE_V * MM_PER_S_PER_V) * 1000
            self.trimming = True
            self.log("motor %d: %.1f mm %s" % (i + 1, abs(mm), "out" if mm > 0 else "in"))

    def do_cycle(self):
        i = self.bench_motor
        way = self.cycle.update(self.motors.wound[i], self.c.PAYOUT_DUTY * self.c.LOOP_MS / 2, self.dt)
        if way == "wind":
            self.want[i] = CYCLE_V / max(1.0, self.motors.volts())
        elif way == "out":
            self.want[i] = -self.c.PAYOUT_DUTY
        elif self.cycle.phase == "pause":
            self.motors.new_run()
        if self.motors.stopped[i] or self.motors.resting[i]:
            self.cycle = None
            self.log("cycle ended early: %s" % (self.motors.stopped[i] or "the motor is warm"))
        elif self.cycle.done:
            self.cycle = None
            self.hw.write("Measure how far the mark on the line has moved. Type moved 6 if it has come "
                          "out by 6 mm, moved -6 if it has gone in\n")

    def do_bench(self):
        if self.trimming and self.bench_left_ms <= 0:
            self.end_bench_work()
        if self.measure is not None:
            self.do_measure()
        elif self.cycle is not None:
            self.do_cycle()
        elif self.bench_left_ms > 0:
            self.bench_left_ms -= self.dt
            self.want[self.bench_motor] = self.bench_duty
        elif self.state_ms > self.c.BENCH_TIMEOUT_MS:
            self.leave_bench("bench mode unused")

    # ----------------------------------------------------------------- outputs
    def lift_servo(self, for_ms):
        if not self.c.RATCHET:
            return                     # this glove has no servo
        self.lifting = True
        self.hw.set_servo(self.c.SERVO_LIFT_US)
        self.servo_off_at = self.now + for_ms

    def park_servo(self):
        self.lifting = False
        if not self.c.RATCHET:
            return
        self.hw.set_servo(self.c.SERVO_PARK_US)
        self.servo_off_at = self.now + self.c.PARK_MS

    def set_outputs(self):
        # The last gate: only these three states may ever turn a motor.
        if self.state in (CLOSING, RELEASING, BENCH):
            self.motors.drive(self.want, self.dt, self.touching, self.senses.volts)
        else:
            self.motors.drive([0.0] * 4, self.dt, self.touching, self.senses.volts)

        if self.servo_off_at is not None and self.now >= self.servo_off_at:
            if self.lifting:
                self.park_servo()
            else:
                self.hw.set_servo(None)      # no signal: the servo rests
                self.servo_off_at = None

        self.hw.set_alarm(self.alarm_now())
        if self.stream_at is not None and self.now >= self.stream_at:
            self.stream_at = self.now + STREAM_MS
            self.print_stream()
        self.hw.send_text()
        self.did |= DID_OUTPUTS

    def alarm_now(self):
        """The buzzer patterns, the most urgent first."""
        beat = self.now % 1000
        if self.clamped:                         # long tones: the hand is stuck
            return self.now % 2000 < 1700
        if self.fault_name is not None:          # two short beeps every second
            return beat < 150 or 300 <= beat < 450
        if self.warning:                         # half on, half off: hold limit
            return beat < 500
        if self.senses.battery_getting_low:      # a chirp now and then
            return self.now % (10000 if self.state == OFF else 2000) < 100
        return self.now < self.beep_until        # one short beep: ready

    def print_stream(self):
        """One line of the table that "stream" switches on and off."""
        s = self.senses
        self.hw.write(",".join(["%.2f" % (self.now / 1000), self.state]
                               + ["%.1f" % x for x in s.band + s.pad]
                               + ["%.1f" % self.own.effort(s.tip, self.c.TIP_FROM_LINE),
                                  "%.1f" % self.locked_aim, "%.2f" % (s.volts or 0.0)]) + "\n")

    def print_status(self):
        s = self.senses
        problem = self.power_problem or self.sensor_problem
        self.hw.write("now: %s\n" % (" ".join(problem) if problem else "no problem seen"))
        self.hw.write("%s %s | battery %s | supply %s | slowest trip %d ms | grips %d\n" % (
            self.state, self.fault_name or "", s.battery_v, s.supply_v,
            self.slowest_ms, self.grips))
        if s.rest_v is not None:
            self.hw.write("battery at rest %.2f V%s\n" % (
                s.rest_v, ", LOW" if s.battery_getting_low else ""))
        self.hw.write("wound %s heat %s\n" % (
            [int(w) for w in self.motors.wound], [int(h) for h in self.motors.heat_ms]))
        self.hw.write("your squeeze %.1f N a finger, help aims for %.1f N\n" % (
            self.own.effort(s.tip, self.c.TIP_FROM_LINE), self.locked_aim))
        self.hw.write("added %s N, last pull %s V\n" % (
            [round(n, 1) for n in self.added], [round(v, 1) for v in self.motors.last_pull]))
        self.slowest_ms = 0

    def log(self, text):
        line = "%.2f %s" % (self.hw.now_ms() / 1000, text)
        self.events.append(line)
        if len(self.events) > 100:
            self.events.pop(0)
        self.hw.write(line + "\n")
