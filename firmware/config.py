# config.py - every pin, level and number the glove program uses.
#
# This is the only file you should need to edit.
#   MEASURE = a guess. Measure it on your own parts before you trust it.
#   None    = "this is not wired".
#
# Fingers are always in this order: index, middle, ring, little.

# ---------------------------------------------------------------- permission
# Leave this False until bench steps 1 to 3 in README.md have passed.
# While it is False only bench mode can turn a motor.
GRIP_ENABLED = False

# ------------------------------------------------------------- pins, as drawn
# Two pins for each motor. If a motor turns the wrong way, swap its two pins.
MOTOR_PINS = ((2, 3), (4, 5), (6, 7), (8, 9))      # DRV8833 IN1/IN2 pairs
PIN_DRIVER_SLEEP = 10          # both nSLEEP pins: high = awake, low = asleep
PIN_SERVO = 11
MUX_SELECT_PINS = (12, 13, 14, 15)                 # S0, S1, S2, S3
PIN_MUX_SIGNAL = 26                                # ADC pin

# Multiplexer channel of each sensor. The drawing doesn't say; check yours.
PALM_CHANNELS = (0, 1, 2, 3)   # palm side of the bands
TIP_CHANNELS = (4, 5, 6, 7)    # fingertips

# ------------------------------------------- pins of the safety parts, as wired
# These match the wiring tables in Build it. If one of these is set here but
# not wired, the program should refuse to start or stop with a fault. Set it to None if you leave
# that part out: the program then runs without that protection and says so.
PIN_BATTERY = 27               # ADC: battery through a divider
BATTERY_DIVIDER = 4.03         # (100k + 33k) / 33k. MEASURE with a multimeter
PIN_MOTOR_SUPPLY = 28          # ADC: motor supply AFTER the red lever's switch
MOTOR_SUPPLY_DIVIDER = 4.03    # MEASURE

PIN_BUZZER = 18                # through a transistor. High = sound
PIN_DRIVER_FAULT = 19          # both nFAULT pins: low = fault
PIN_LED = 25                   # the Pico 2's own light (hidden in the box)

# ------------------------------------------------------- what a fault does
# The grip always ends. This chooses what happens to a hand that is held.
#   "release": let go. A held load may drop. If the motors, drivers and supply
#              still work (low battery, one bad sensor) the motors help, because
#              a loaded pawl can't be lifted without them. After any other
#              fault the motors stay off and only the servo pushes, which
#              frees nothing that is under load.
#   "hold":    the lock stays as it is until you open the hand or pull the
#              red lever.
# "release" is the default because a dropped load is usually the smaller harm,
# and because a dying battery can't let go later. The red lever is the real way out.
FAULT_LOCK = "release"
FAULT_LIFT_MS = 1500           # motors not usable: push the pawls this long...
FAULT_PARK_MS = 700            # ...rest the servo (it also blocks the red lever)
FAULT_LIFT_TRIES = 3           # also: this many quick tries when a release fails

# ------------------------------------------------------------ loop and watchdog
LOOP_MS = 20                   # one trip round the loop
LOOP_OVERRUN_MS = 60           # a trip longer than this is a fault
WATCHDOG_MS = 250              # no healthy trip for this long: chip resets

# ------------------------------------------------------------------- sensors
SENSOR_FIXED_OHMS = 10000      # the resistor from each channel to ground
SENSOR_PARALLEL_OHMS = 220000  # across each sensor, at the finger end. Set it
                               # to None if you leave them out. Without it a broken wire looks
                               # exactly like an unpressed sensor.
# Newtons per microsiemens for each sensor. MEASURE each with a known weight.
# The bands use the 5 kg type and the fingertips the 2 kg type. Never swap them:
# a 5 kg one feels nothing below about 1.5 N, so the glove would let go.
PALM_GAIN = (0.15, 0.15, 0.15, 0.15)
TIP_GAIN = (0.06, 0.06, 0.06, 0.06)
RAW_SHORT = 3900               # at or above this (of 4095): shorted
RAW_OPEN = 90                  # at or below this: broken wire (needs the
                               # parallel resistor; unpressed then reads ~178)
PALM_MAX_N = 120.0             # above this a band's reading is not believable. The
                               # sensor is made for 49 N and reads too low above
                               # that, but a hard squeeze is not a fault
TIP_MAX_N = 100.0              # the same for a fingertip. The sensor itself
                               # stops near 20 N: pressing hard is not a fault
TIP_ALONE = 2.0                # a fingertip that feels this many times more than its
                               # band carries the finger alone (and a band that feels
                               # OWN_RATIO_MAX times more than its fingertip, too).
                               # Then both are added up and judged as one force
SENSOR_BAD_MS = 60             # bad for this long: fault
STUCK_MS = 1000                # not one count of change for this long: stuck
STUCK_MIN_RAW = 60             # ignore readings near zero, which can be still
DISAGREE_N = 20.0              # the line's force on one band this far above the
                               # other three's average, only while closing.
                               # Must stay above FORCE_MAX_N: one line often gets
                               # tight well before the others
TIP_DISAGREE_N = 20.0          # the same for how much one fingertip has grown
DISAGREE_MS = 300
JUMP_N = 12.0                  # a sensor that shows this much more from one trip to the
                               # next (20 ms) is not believed when the program judges
                               # whether the hand has opened

# --------------------------------------------------------------------- power
# Levels for a 2S pack, from full (8.4 V) to empty. MEASURE the divider first:
# an error of 0.1 V there moves them all.
BATTERY_WARN_V = 7.0           # at rest: a chirp, and no new grips
BATTERY_LET_GO_V = 6.9         # at rest, in a hold: let go, after the warning...
BATTERY_GRACE_MS = 10000       # ...has sounded for at least this long
BATTERY_LOW_V = 6.6            # at any time: fault, and let go with the motors
BATTERY_CRITICAL_V = 6.0       # 3.0 V per cell: too empty to drive a motor at all
BATTERY_REST_MS = 500          # "at rest": motors off for this long...
BATTERY_AVERAGE_MS = 2000      # ...and averaged over about this time
BATTERY_HIGH_V = 8.7           # impossible for a 2S pack: bad reading
BATTERY_BAD_MS = 300           # rides over short dips when motors start
MOTOR_SUPPLY_MIN_V = 5.0       # below this the red lever has been flipped
MOTOR_SUPPLY_BAD_MS = 40

# -------------------------------------------------------- limits on every pull
MAX_DUTY = 0.80                # never more than this
MAX_MOTOR_VOLTS = 5.5          # and never more than this on average (6 V motor)
RUN_MAX_MS = 9000              # total running time per motor, per grip
STALL_MAX_MS = 3000            # pulling against something, without a break
HEAT_MAX_MS = 15000            # pulling time that calls for a rest
HEAT_RESUME_MS = 8000          # rest until it has "cooled" to this
HEAT_FREE = 0.4                # 1 s of turning freely counts as 0.4 s
COOL_RATE = 0.25               # 1 s of rest cancels 0.25 s of pulling

# ---------------------------------------------------------------------- grip
DEADBAND_N = 1.5               # press harder than this to start. MEASURE
PRESS_MS = 100
START_WAIT_MS = 500            # wait this long at most for the squeeze to settle
                               # before the motors start
RELAXED_N = 1.0                # all sensors must be under this to switch on
HELP_SHARE = 0.5               # the glove adds this share of your own squeeze. At 0.5 a
                               # 40 N squeeze becomes about 60 N, and a 100 N one 150 N.
                               # So a light squeeze stays light, and every grip takes
                               # about a third less of your own force. 1.0 at most
HELP_FROM_N = 4.0              # a squeeze lighter than this, on average over the four
                               # fingers (band and fingertip together), gets no help
EASE_BELOW = 0.7               # your squeeze has eased to less than this share of what
                               # the help was set for...
EASE_MS = 1000                 # ...for this long: ease the lines by the same share
EASE_LEAST = 0.48              # never ease to less than this share in one go (just under
                               # half, so that half the squeeze still eases): let go
                               # instead, feel the squeeze again, and help again if
                               # there is one. What is left of a much lighter squeeze
                               # can't be told from an open hand
FEEL_AGAIN = 0.35              # it seemed that the hand had opened, so the glove let go: help
                               # again only after the hand has opened, or when it squeezes
                               # clearly harder again, with at least this share of its
                               # hardest squeeze in that grip. What is felt without that
                               # may be an object that presses on an open hand
EASE_DUTY = 0.40               # how gently the motors pay out then. MEASURE: the lines
                               # must move, slowly
EASE_PHASE_MS = 60             # they pay out for this long, wait as long for the band to
                               # settle, and then only watch for as long: what the
                               # bands lose now is the hand's own doing
EASE_MAX_MS = 4000             # never longer than this in one go
EASE_FALL_N_PER_S = 45.0       # what a band loses faster than this is the hand's, too.
                               # MEASURE: well above what easing does
EASE_OPENS = 0.35              # the hand seems to have lost this share of its squeeze
                               # while the lines were eased. It may be opening, or a
                               # line that stuck in its housing came loose. The glove
                               # can't tell, so it lets go, feels again, and helps
                               # again if the hand still squeezes
FORCE_MAX_N = 12.0             # the most force it will aim to ADD at each finger, on
                               # top of your own squeeze. At 12 the lines pull with
                               # about 32 N.
                               # Start at 4. Raise it in small steps, to 18 at
                               # most, only after every step in README.md has
                               # passed. Above 15 the motors reach their own limit.
                               # More also presses harder on the backs of the fingers
TOTAL_MAX_N = 90.0             # your squeeze and the line together: a motor stops
                               # pulling when its finger feels this much. High, so
                               # that the glove still helps when you squeeze hard.
                               # What the line adds is limited by FORCE_MAX_N, by
                               # PULL_MARGIN and by the resistors on the board
FORCE_BAND_N = 0.5             # this close to the aim is close enough
TARGET_RAMP_N_PER_S = 12.0     # how fast the aim may grow
CONTACT_N = 2.0                # palm force that means "touching". Below about
                               # 1.5 N the band sensors read zero
APPROACH_DUTY = 0.70           # closing on nothing yet: at most this, and at most...
APPROACH_V = 3.0               # ...this many volts...
APPROACH_V_PER_N = 0.2         # ...and this much more for each newton of the aim
CONTACT_DUTY = 0.20            # ease off to this on contact, then build up
DUTY_PER_N = 0.30              # extra duty per newton still missing
BOOST_PER_S = 0.4              # still short of the aim: add duty this fast
PULL_TIME_MS = 2200            # a finger judged by its whole push (see TIP_ALONE): pull
                               # with the volts for the aim for this long
EVEN_OUT_MS = 1200             # at the end all of these pull together for this long
DUTY_RAMP_PER_S = 0.8          # how fast the duty may grow
NO_CONTACT_STOP_MS = 4400      # two fingers' lines are tight and this one's isn't: stop
                               # it. A closed finger can leave 35 mm of line to
                               # wind, which takes about 4 seconds
RETIGHTEN_N = 1.5              # tighten a held grip when your squeeze calls for this
                               # much more help
RETIGHTEN_MS = 200

# ------------------------------------------- your own squeeze, and the motors'
# A band feels your own squeeze AND the line. While the line is still slack the
# program looks at your own squeeze, and takes that off from then on. What is
# left is the force the glove has added.
LEARN_MS = 600                 # go on looking for at least this long after the motors
                               # start, and until your squeeze has settled...
SETTLED_MS = 200               # ...which means: it has not grown for this long...
SETTLED_N = 0.2                # ...by more than this, on average
LINE_SHOWS_N = 0.8             # a band that rises this much more than the fingertip explains
                               # has a tight line: stop learning that finger. MEASURE
LEARN_MAX_MS = 2000            # ...but no longer than this
APPROACH_MAX_MS = 3000         # after the first of these two times that applies, every
                               # band that feels something counts as touching, so
                               # that the stall limit always works
OWN_RATIO = 1.0                # band newtons per fingertip newton of your own
                               # squeeze, if it could not be learned
OWN_RATIO_MAX = 2.0            # a learned number above this is not believed
PALM_STARTS_N = 1.5            # a band sensor feels nothing below this. MEASURE
PALM_N_PER_VOLT = 4.4          # force a stalled motor adds at the band for each volt.
                               # MEASURE in bench step 4
PULL_MARGIN = 1.25             # a motor never gets more volts than this many times
                               # what the aim should need, whatever the bands say.
                               # (Tightening a held grip: no margin at all)
TIP_FROM_LINE = 0.7            # the line also presses your fingertip on the object:
                               # this much for each newton it adds at the band.
                               # MEASURE in bench step 4. Too low: a hand that opens
                               # is noticed late or not at all. Too high: relaxing
                               # on a held grip can count as opening the hand

# ------------------------------------------------------------------- release
RELEASE_N = 0.6                # fingertips lifted: under this...
RELEASE_MS = 400               # ...for this long
# An object can go on pressing a fingertip after the hand has opened. So these
# two also count as letting go. MEASURE both with your own hand and objects:
# grip, shift your grip and relax a little (must hold), then open (must let go).
LET_GO_SHARE = 0.40            # the average fingertip force falls below this
LET_GO_BELOW_N = 2.5           # share of what it was, AND below this, for
                               # RELEASE_MS. A shift of grip is about 30 % less,
                               # and a hand that relaxes on a locked grip still
                               # presses with a few newtons
LET_GO_FALL = 0.8              # or: it has just fallen by this share of what you
                               # pressed with, and the lines' own pull on the
                               # fingertips could explain all that is left
LET_GO_PULLING = 0.6           # or: while the motors pull, it is below this share of
                               # what it was before they pulled
DROP_MS = 200                  # the same, but for only this long, while the motors still
                               # pull: let go, feel again, and help again if the hand
                               # still squeezes. An object that settles on the fingers
                               # a moment later could hide that the hand has opened
LET_GO_THREE = 0.30            # in a grip: three fingers have fallen below this share of what
                               # they were, for RELEASE_MS, whatever the fourth one shows.
                               # Then let go and feel again, as for DROP_MS
FAINT_N = 3.4                  # in a grip: your squeeze has been under this (HELP_FROM_N less
FAINT_MS = 600                 # a little) for this long, so it would get no help now. Then,
                               # too, let go and feel again
PULL_EASED = 0.7               # while the motors pull, a finger fell below this share of what
                               # it pressed with: you eased off. What it feels more after
                               # that may be the line alone
LET_GO_TWO_MS = 800            # or: two fingertips that were pressing are now
                               # off (under RELEASE_N) for this long, however
                               # hard the others are pressed
LIFT_MS = 250                  # time for the servo to lift the pawls
NUDGE_MS = 100                 # the motors take the load off the pawls for this
                               # long BEFORE the servo pushes them, and go on
                               # until it has lifted them. They begin with the
                               # last pull of the grip. MEASURE
LOAD_TAKEN_N = 0.7             # the band force has grown by this much: the motor
                               # now carries the line. MEASURE: above the noise
NUDGE_RAMP_V_PER_S = 4.0       # not grown yet (the object is heavier than when
                               # it locked): pull this much harder each second,
                               # up to MAX_DUTY and MAX_MOTOR_VOLTS...
NUDGE_LIMIT_MS = 1500          # ...for no longer than this
FREE_CHECK_MS = 500            # look at the band force after paying out for this
FREE_DROP_N = 0.5              # long. It stopped falling (by less than this in
                               # the second half), with over two thirds left:
                               # the pawl did not lift. (A line can fall back
                               # by one tooth without being free.)
PAYOUT_DUTY = 0.70
BLIND_PAYOUT_MS = 300          # release asked while OFF: pay out this much more,
                               # because the program may not know what is wound
WIND_CREDIT = (0.92, 0.92, 0.92, 0.92)     # line wound compared with line paid out, for
                               # the same duty and time, for each motor. MEASURE each with
                               # the bench word cycle: an error of 0.05 moves a line by about
                               # 1 mm in every grip
WIND_CREDIT_TOUCHING = 0.30    # the same, while pulling on something. MEASURE
RELEASE_CHECK_MS = 1500        # by now the palm force must be gone...
RELEASE_OK_N = 3.0             # ...under this
RELEASE_RISE_N = 3.0           # force growing during a release: stop
FALL_MS = 80                   # while the motors pay out, look this often whether a
FALL_N = 0.3                   # finger's force (band and fingertip) has fallen by this much:
                               # then its line is still tight, so go on paying out
EXTRA_PAYOUT_MS = 1500         # a band is still tight after all the line that
                               # should be out is out (after a restart or a
                               # failed try): pay out this much more in all
DOUBT_MS = 4000                # a band still feels a push this long after a release: one
                               # long tone. Most likely the hand still holds on. If the
                               # hand had opened, a tone every time this time has passed
RELEASE_LIMIT_MS = 12000       # one try never takes longer than this
RETRY_REST_MS = 6000           # after FAULT_LIFT_TRIES failed tries: rest this
RETRY_FOR_MS = 120000          # long between tries, and stop trying after this.
                               # Then only opening the hand again tries again
PARK_MS = 400
REARM_MS = 300                 # open hand this long before the next grip
LINE_CHECK_GRIPS = 10          # then stop and ask you to check the line marks:
                               # nothing measures the line, so errors add up

# ---------------------------------------------------------------- hold limit
HOLD_WARN_MS = 180000          # 3 minutes, then warn
HOLD_GRACE_MS = 20000          # time to answer before it lets go
HOLD_CONFIRMS_MAX = 2          # after this many it lets go anyway

# -------------------------------------------------------- start, reset, signals
START_RELAXED_MS = 2000        # after power-on: every sensor relaxed this long
                               # without a break, then READY. Only once: after
                               # that only a deliberate start does it.
                               # Must be longer than STUCK_MS
START_BEEP_MS = 150            # "ready"
READY_TIMEOUT_MS = 300000      # unused for 5 minutes: go to sleep (OFF)
SQUEEZE_RISE_N = 2.0           # a "squeeze" is a rise of this much, then a fall
SQUEEZE_FALL_N = 1.5
SQUEEZE_WINDOW_MS = 5000       # all the squeezes must fit in this time
SQUEEZES_TO_START = 3
SQUEEZES_TO_CONFIRM = 2
SQUEEZES_TO_LET_GO = 3         # in a grip: this many strong squeezes, one right after the other, each
                               # one followed by opening the hand, let go whatever the
                               # sensors feel. For an open hand that goes unnoticed because
                               # an object still pulls on the fingers
STRONG_RISE_N = 4.0            # a strong squeeze is a rise of this much...
STRONG_SHARE = 0.70            # ...and of this share of what was felt before, so that the
                               # ups and downs of a carried load don't count...
STRONG_FALL = 0.5              # ...and then a fall by this share of the rise
STRONG_WINDOW_MS = 4000        # all of them must fit in this time

# -------------------------------------------------------------- ratchet or not
RATCHET = False                # False: no ratchet and no servo. The gears hold the
                               # lines, and the motors unwind to let go.
                               # True: the older glove with ratchets and a servo
SLIP_N = 3.0                   # a held band has lost this much force...
SLIP_MS = 300                  # ...for this long: its line slipped, so pull it
                               # tight again (only without a ratchet)
SLIP_TRIES = 20                # after this many in one grip, stop doing that and
                               # beep: the load is too heavy for the gears

# ------------------------------------------ servo (only used if RATCHET is True)
SERVO_PARK_US = 1100           # MEASURE: pawls down, horn clear of the plate
SERVO_LIFT_US = 1900           # MEASURE: pawls fully lifted, servo not straining

# ---------------------------------------------------------------- bench mode
BENCH_DUTY = 0.30              # the "low" pull
BENCH_PULL_MS = 2000           # each pull ends by itself
BENCH_TIMEOUT_MS = 300000

PWM_HZ = 20000
