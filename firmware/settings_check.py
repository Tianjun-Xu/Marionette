# settings_check.py - looks for impossible settings before anything can move.

# Hard ceilings. config.py can ask for less than these, never more.
CEILINGS = (
    ("MAX_DUTY", 0.90), ("MAX_MOTOR_VOLTS", 6.0), ("RUN_MAX_MS", 10000),
    ("STALL_MAX_MS", 3000), ("HEAT_MAX_MS", 30000), ("COOL_RATE", 1.0), ("HEAT_FREE", 1.0),
    ("FORCE_MAX_N", 18.0), ("HELP_SHARE", 1.0), ("EASE_DUTY", 0.5), ("EASE_MAX_MS", 5000), ("EASE_PHASE_MS", 120), ("EASE_OPENS", 0.5), ("EASE_FALL_N_PER_S", 60.0), ("BOOST_PER_S", 1.0), ("SENSOR_BAD_MS", 200), ("STUCK_MS", 3000),
    ("DISAGREE_MS", 1000), ("BATTERY_BAD_MS", 1000),
    ("MOTOR_SUPPLY_BAD_MS", 200), ("WATCHDOG_MS", 1000),
    ("HOLD_WARN_MS", 600000), ("HOLD_GRACE_MS", 60000), ("NUDGE_MS", 400),
    ("BENCH_PULL_MS", 5000), ("BLIND_PAYOUT_MS", 1000),
    ("NUDGE_LIMIT_MS", 2000), ("NUDGE_RAMP_V_PER_S", 10.0), ("LOAD_TAKEN_N", 2.0),
    ("FREE_CHECK_MS", 1000), ("EXTRA_PAYOUT_MS", 3000), ("RELEASE_LIMIT_MS", 15000),
    ("RETRY_FOR_MS", 600000), ("BATTERY_GRACE_MS", 30000), ("LET_GO_SHARE", 0.6),
    ("DROP_MS", 400), ("LET_GO_THREE", 0.5), ("FAINT_MS", 2000), ("FAINT_N", 15.0), ("FEEL_AGAIN", 0.8),
    ("LET_GO_TWO_MS", 3000), ("PULL_EASED", 0.9), ("FALL_MS", 200), ("FALL_N", 1.0), ("DOUBT_MS", 10000), ("LET_GO_FALL", 0.95), ("LET_GO_PULLING", 0.8),
    ("LEARN_MS", 1000), ("LEARN_MAX_MS", 3000),
    ("APPROACH_MAX_MS", 3500), ("OWN_RATIO", 2.0), ("OWN_RATIO_MAX", 3.0),
    ("PULL_MARGIN", 1.5), ("TIP_FROM_LINE", 1.0), ("START_BEEP_MS", 1000),
    ("SLIP_TRIES", 50), ("SLIP_MS", 2000), ("SLIP_N", 10.0),
    ("TOTAL_MAX_N", 100.0), ("PALM_MAX_N", 130.0),
)

# These must be plain numbers above zero.
POSITIVE = (
    "BATTERY_DIVIDER", "MOTOR_SUPPLY_DIVIDER", "LOOP_MS", "SENSOR_FIXED_OHMS",
    "TIP_MAX_N", "DISAGREE_N", "TIP_DISAGREE_N", "MOTOR_SUPPLY_MIN_V", "HEAT_RESUME_MS",
    "DEADBAND_N", "HELP_SHARE", "HELP_FROM_N", "EASE_BELOW", "EASE_LEAST", "EASE_MS", "EASE_DUTY", "EASE_MAX_MS", "EASE_PHASE_MS", "EASE_OPENS", "EASE_FALL_N_PER_S", "FORCE_BAND_N", "TARGET_RAMP_N_PER_S", "CONTACT_N",
    "APPROACH_DUTY", "APPROACH_V", "APPROACH_V_PER_N", "CONTACT_DUTY", "DUTY_PER_N", "BOOST_PER_S", "DUTY_RAMP_PER_S",
    "NO_CONTACT_STOP_MS", "RETIGHTEN_N", "RELEASE_N", "RELEASE_MS", "LIFT_MS",
    "PAYOUT_DUTY", "WIND_CREDIT_TOUCHING",
    "RELEASE_CHECK_MS", "RELEASE_OK_N", "RELEASE_RISE_N", "PARK_MS",
    "LINE_CHECK_GRIPS", "START_RELAXED_MS", "READY_TIMEOUT_MS",
    "SQUEEZE_RISE_N", "SQUEEZE_FALL_N", "SQUEEZE_WINDOW_MS",
    "SQUEEZES_TO_START", "SQUEEZES_TO_CONFIRM", "BENCH_DUTY",
    "SQUEEZES_TO_LET_GO", "STRONG_RISE_N", "STRONG_SHARE", "STRONG_FALL", "STRONG_WINDOW_MS",
    "BENCH_TIMEOUT_MS", "PWM_HZ", "FAULT_LIFT_MS", "FAULT_PARK_MS",
    "FAULT_LIFT_TRIES", "RAW_OPEN", "RAW_SHORT", "RELAXED_N", "PRESS_MS",
    "REARM_MS", "RETIGHTEN_MS", "STUCK_MIN_RAW", "FREE_DROP_N", "RETRY_REST_MS",
    "BATTERY_REST_MS", "BATTERY_AVERAGE_MS", "LET_GO_BELOW_N", "JUMP_N", "FALL_MS", "FALL_N", "DOUBT_MS",
    "START_WAIT_MS", "PULL_TIME_MS", "EVEN_OUT_MS", "TIP_ALONE", "PALM_STARTS_N", "PALM_N_PER_VOLT", "SETTLED_MS", "SETTLED_N", "LINE_SHOWS_N",
)


def is_number(value):
    # The last test is false for "not a number" values.
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and value == value)


def used_pins(c):
    """Every (name, pin) that is set, leaving out the ones that are None."""
    pins = [("PIN_DRIVER_SLEEP", c.PIN_DRIVER_SLEEP), ("PIN_SERVO", c.PIN_SERVO),
            ("PIN_MUX_SIGNAL", c.PIN_MUX_SIGNAL)]
    for pair in c.MOTOR_PINS:
        for pin in pair:
            pins.append(("MOTOR_PINS", pin))
    for pin in c.MUX_SELECT_PINS:
        pins.append(("MUX_SELECT_PINS", pin))
    for name in ("PIN_BATTERY", "PIN_MOTOR_SUPPLY", "PIN_BUZZER",
                 "PIN_DRIVER_FAULT", "PIN_LED"):
        if getattr(c, name) is not None:
            pins.append((name, getattr(c, name)))
    return pins


def find_problems(c):
    """Return a list of sentences. An empty list means the settings are usable."""
    try:
        return _find_problems(c)
    except Exception as error:          # a missing or misspelled setting
        return ["config.py could not be checked: " + repr(error)]


def _find_problems(c):
    bad = []

    # Numbers first, because the later checks compare them.
    for name, ceiling in CEILINGS:
        value = getattr(c, name)
        if not is_number(value) or not 0 < value <= ceiling:
            bad.append("%s must be above 0 and no more than %s" % (name, ceiling))
    for name in POSITIVE:
        value = getattr(c, name)
        if not is_number(value) or value <= 0:
            bad.append(name + " must be a number above 0")
    if bad:
        return bad

    # Pins
    pins = used_pins(c)
    seen = []
    for name, pin in pins:
        if not isinstance(pin, int) or not (0 <= pin <= 22 or 25 <= pin <= 28):
            bad.append("%s: GP%s can't be used on a Pico 2" % (name, pin))
        elif pin in seen:
            bad.append("%s: GP%s is used twice" % (name, pin))
        seen.append(pin)
    for name in ("PIN_MUX_SIGNAL", "PIN_BATTERY", "PIN_MOTOR_SUPPLY"):
        pin = getattr(c, name)
        if pin is not None and pin not in (26, 27, 28):
            bad.append(name + " must be GP26, GP27 or GP28 (the analog pins)")
    if len(c.MOTOR_PINS) != 4 or len(c.MUX_SELECT_PINS) != 4:
        bad.append("there must be 4 motors and 4 multiplexer select pins")
    channels = list(c.PALM_CHANNELS) + list(c.TIP_CHANNELS)
    if len(channels) != 8 or len(set(channels)) != 8:
        bad.append("the 8 sensors need 8 different multiplexer channels")
    if min(channels) < 0 or max(channels) > 15:
        bad.append("multiplexer channels go from 0 to 15")
    # Pins that share a PWM block also share its frequency. The servo needs
    # 50 Hz and the motors PWM_HZ, so they can't share one.
    blocks = [pin // 2 % 8 for pair in c.MOTOR_PINS for pin in pair]
    if c.PIN_SERVO // 2 % 8 in blocks:
        bad.append("PIN_SERVO shares a PWM block with a motor; move it")

    # Order of things
    if not c.LOOP_MS < c.LOOP_OVERRUN_MS < c.WATCHDOG_MS:
        bad.append("need LOOP_MS < LOOP_OVERRUN_MS < WATCHDOG_MS")
    if not c.RELEASE_N < c.DEADBAND_N:
        bad.append("RELEASE_N must be below DEADBAND_N")
    if not c.RELAXED_N < c.DEADBAND_N:
        bad.append("RELAXED_N must be below DEADBAND_N")
    if not c.LET_GO_SHARE < c.EASE_BELOW < 0.9:
        bad.append("EASE_BELOW must be between LET_GO_SHARE and 0.9")
    if c.HELP_SHARE * c.HELP_FROM_N < c.CONTACT_N:
        bad.append("HELP_SHARE x HELP_FROM_N must be at least CONTACT_N: less help can't be felt")
    if not c.CONTACT_N < c.FORCE_MAX_N < c.TOTAL_MAX_N < c.PALM_MAX_N:
        bad.append("need CONTACT_N < FORCE_MAX_N < TOTAL_MAX_N < PALM_MAX_N")
    if c.START_RELAXED_MS < c.STUCK_MS + 500:
        bad.append("START_RELAXED_MS must be at least 500 above STUCK_MS, or the glove "
                   "could start with a stuck sensor")
    if not c.LEARN_MS < c.LEARN_MAX_MS:
        bad.append("LEARN_MS must be below LEARN_MAX_MS")
    if not c.EVEN_OUT_MS <= c.PULL_TIME_MS < c.STALL_MAX_MS:
        bad.append("need EVEN_OUT_MS <= PULL_TIME_MS < STALL_MAX_MS")
    if c.PULL_MARGIN < 1:
        bad.append("PULL_MARGIN must be at least 1")
    # Two fingers pulling fully, two not touching: the highest is then two
    # thirds of FORCE_MAX_N above the average of the others.
    if c.DISAGREE_N < c.FORCE_MAX_N + 2:
        bad.append("DISAGREE_N is so low that the first tight line would be a fault")
    if c.DISAGREE_N >= c.PALM_MAX_N or c.TIP_DISAGREE_N >= c.TIP_MAX_N:
        bad.append("DISAGREE_N must be below PALM_MAX_N, and TIP_DISAGREE_N below TIP_MAX_N")
    if not c.CONTACT_DUTY <= c.APPROACH_DUTY <= c.MAX_DUTY:
        bad.append("need CONTACT_DUTY <= APPROACH_DUTY <= MAX_DUTY")
    if c.PAYOUT_DUTY > c.MAX_DUTY or c.BENCH_DUTY > c.MAX_DUTY:
        bad.append("PAYOUT_DUTY and BENCH_DUTY can't be above MAX_DUTY")
    if c.PAYOUT_DUTY < c.APPROACH_DUTY:
        bad.append("PAYOUT_DUTY must be at least APPROACH_DUTY, or a release "
                   "could reach the run time limit with line still wound")
    credit = c.WIND_CREDIT if isinstance(c.WIND_CREDIT, (tuple, list)) else (c.WIND_CREDIT,) * 4
    if len(credit) != 4 or not all([is_number(x) and 0.6 <= x <= 1.2 for x in credit]):
        bad.append("WIND_CREDIT must be four numbers from 0.6 to 1.2")
    if c.WIND_CREDIT_TOUCHING > 1:
        bad.append("WIND_CREDIT_TOUCHING can't be above 1")
    one_grip = c.STALL_MAX_MS + (c.RUN_MAX_MS - c.STALL_MAX_MS) * c.HEAT_FREE
    if not c.HEAT_RESUME_MS < c.HEAT_MAX_MS or not one_grip < c.HEAT_MAX_MS:
        bad.append("HEAT_MAX_MS must be above HEAT_RESUME_MS and above one full grip")
    if not (6.0 <= c.BATTERY_CRITICAL_V < c.BATTERY_LOW_V < c.BATTERY_LET_GO_V
            < c.BATTERY_WARN_V < c.BATTERY_HIGH_V <= 9.0):
        bad.append("battery voltages are out of order for a 2S pack")
    if c.MOTOR_SUPPLY_MIN_V >= c.BATTERY_CRITICAL_V:
        bad.append("MOTOR_SUPPLY_MIN_V must be below BATTERY_CRITICAL_V")
    if not c.NUDGE_MS <= c.NUDGE_LIMIT_MS or c.NUDGE_LIMIT_MS + c.LIFT_MS >= c.STALL_MAX_MS:
        bad.append("need NUDGE_MS <= NUDGE_LIMIT_MS, and NUDGE_LIMIT_MS + LIFT_MS "
                   "below STALL_MAX_MS")
    if not c.LOAD_TAKEN_N < c.RELEASE_RISE_N:
        bad.append("LOAD_TAKEN_N must be below RELEASE_RISE_N")
    if not c.RAW_OPEN < c.RAW_SHORT < 4095:
        bad.append("need RAW_OPEN < RAW_SHORT < 4095")
    if not 2 <= c.SQUEEZES_TO_LET_GO <= 5 or not 2000 <= c.STRONG_WINDOW_MS <= 15000:
        bad.append("SQUEEZES_TO_LET_GO must be 2 to 5, and STRONG_WINDOW_MS 2000 to 15000")
    if not (c.SQUEEZE_RISE_N <= c.STRONG_RISE_N <= 8 and c.STRONG_SHARE <= 1 and 0.2 <= c.STRONG_FALL <= 0.8):
        bad.append("need SQUEEZE_RISE_N <= STRONG_RISE_N <= 8, STRONG_SHARE <= 1 and STRONG_FALL 0.2 to 0.8")
    if c.HOLD_CONFIRMS_MAX < 0 or c.HOLD_CONFIRMS_MAX > 5:
        bad.append("HOLD_CONFIRMS_MAX must be 0 to 5")
    if c.SENSOR_PARALLEL_OHMS is not None:
        if not is_number(c.SENSOR_PARALLEL_OHMS) or c.SENSOR_PARALLEL_OHMS < 50000:
            bad.append("SENSOR_PARALLEL_OHMS must be None or at least 50000")
        else:
            rest = 4095 * c.SENSOR_FIXED_OHMS / (c.SENSOR_FIXED_OHMS + c.SENSOR_PARALLEL_OHMS)
            if c.RAW_OPEN > 0.8 * rest:
                bad.append("RAW_OPEN is too close to the unpressed reading (%d)" % rest)
    for name in ("PALM_GAIN", "TIP_GAIN"):
        gains = getattr(c, name)
        if len(gains) != 4 or not all(is_number(g) and g > 0 for g in gains):
            bad.append(name + " needs 4 numbers above 0")
    for name in ("SERVO_PARK_US", "SERVO_LIFT_US"):
        value = getattr(c, name)
        if not is_number(value) or not 500 <= value <= 2500:
            bad.append(name + " must be 500 to 2500")
    if c.SERVO_PARK_US == c.SERVO_LIFT_US:
        bad.append("the servo's two positions are the same")
    if c.FAULT_LOCK not in ("release", "hold"):
        bad.append('FAULT_LOCK must be "release" or "hold"')
    if c.RATCHET not in (True, False):
        bad.append("RATCHET must be True or False")
    if c.GRIP_ENABLED not in (True, False):
        bad.append("GRIP_ENABLED must be True or False")
    return bad


def find_missing(c):
    """Protections that are not wired. The program runs without them, but says so."""
    missing = []
    if c.PIN_BATTERY is None:
        missing.append("no battery sensing: low battery is not detected")
    if c.PIN_MOTOR_SUPPLY is None:
        missing.append("no motor supply sensing: the red lever is not detected")
    if c.PIN_DRIVER_FAULT is None:
        missing.append("no nFAULT wire: driver overcurrent/overheating not detected")
    if c.PIN_BUZZER is None:
        missing.append("no buzzer: neither the ready beep nor a warning can be heard")
    if c.SENSOR_PARALLEL_OHMS is None:
        missing.append("no parallel resistors: a broken sensor wire is not detected")
    return missing
