"""Normal grips, releases, limits, the hold timer, bench mode and settings."""

import unittest

from sim import Rig, settings, with_ratchet
import settings_check          # after sim, which adds the program folder to the path

FULL = dict(SENSOR_PARALLEL_OHMS=220000, PIN_DRIVER_FAULT=19,
            PIN_BUZZER=18)
# The same glove with those parts left out.
BARE = dict.fromkeys(FULL)


class StartUp(unittest.TestCase):
    def test_starts_by_itself_when_everything_is_relaxed(self):
        rig = Rig(**FULL)
        heard = []
        rig.watch = lambda: heard.append((rig.state, rig.hw.alarm))
        rig.run(rig.c.START_RELAXED_MS - 100)
        self.assertEqual(rig.state, "OFF")
        rig.run(3000)
        self.assertEqual(rig.state, "READY")
        self.assertEqual(rig.hw.on_ms, [0] * 4)      # no motor yet
        # One short beep, just as it gets ready.
        beeps = [state for (state, on), (_, before) in zip(heard[1:], heard) if on and not before]
        self.assertEqual(beeps, ["READY"])
        self.assertLess(sum(on for _, on in heard) * 20, 300)

    def test_relaxed_without_a_break(self):
        rig = Rig()
        for _ in range(8):                           # never 2 s in one piece
            rig.squeeze(1.5)                         # (too light for a wake-up)
            rig.run(200)
            rig.open_hand()
            rig.run(1700)
        self.assertEqual(rig.state, "OFF")
        rig.run(1000)
        self.assertEqual(rig.state, "READY")

    def test_an_object_already_pressed_at_power_on(self):
        for band_only in (False, True):
            rig = Rig()
            if band_only:
                rig.hw.own_palm = [3.0, 2.5, 0.0, 0.0]
            else:
                rig.squeeze(8.0)
            rig.run(20000)
            self.assertEqual(rig.state, "OFF")
            self.assertEqual(rig.hw.on_ms, [0] * 4)
            rig.hw.own_palm = [0.0] * 4
            rig.open_hand()
            rig.run(2500)
            self.assertEqual(rig.state, "READY")     # only now
            self.assertEqual(rig.hw.on_ms, [0] * 4)

    def test_a_stuck_sensor_at_power_on_blocks_the_start(self):
        for k in range(8):
            for kind in ("stuck", "open", "short"):
                rig = Rig(**FULL)
                rig.hw.sensor_fault[k] = kind
                rig.run(6000)
                self.assertEqual(rig.state, "OFF", (k, kind))
                self.assertTrue(rig.said("won't start by itself"), (k, kind))
                rig.type("start")
                self.assertEqual(rig.state, "OFF", (k, kind))
                rig.hw.sensor_fault.clear()          # it recovers: still not by itself
                rig.run(10000)
                self.assertEqual(rig.state, "OFF", (k, kind))
                self.assertEqual(rig.hw.on_ms, [0] * 4)

    def test_a_low_battery_at_power_on_blocks_the_start(self):
        rig = Rig()
        rig.hw.battery_ocv = 6.8
        rig.run(5000)
        self.assertEqual(rig.state, "OFF")
        rig.hw.battery_ocv = 8.2                     # charged, but still switched on
        rig.run(30000)
        self.assertEqual(rig.state, "OFF")
        rig.squeezes(3)
        self.assertEqual(rig.state, "READY")

    def test_grip_disabled_in_the_config_as_delivered(self):
        import config
        self.assertIs(config.GRIP_ENABLED, False)
        rig = Rig(GRIP_ENABLED=False)
        rig.run(5000)                                # relaxed, but not allowed
        self.assertEqual(rig.state, "OFF")
        rig.squeezes(4, 8.0, ms=400)
        rig.type("start")
        self.assertEqual(rig.state, "OFF")
        self.assertTrue(rig.said("start refused"))
        rig.type("release")
        rig.run(2000)
        self.assertTrue(rig.said("release refused"))
        self.assertEqual(rig.hw.on_ms, [0] * 4)

    def asleep(self, **changes):
        """Unused for so long that it went to sleep."""
        rig = Rig(READY_TIMEOUT_MS=3000, **changes)
        rig.make_ready()
        rig.run_to("OFF")
        return rig

    def test_asleep_it_never_starts_by_itself(self):
        rig = self.asleep()
        rig.run(600000)
        self.assertEqual(rig.state, "OFF")
        for newtons in (8.0, 0.0, 8.0):              # something leans on the glove
            rig.squeeze(newtons)
            rig.run(10000)
        self.assertEqual(rig.state, "OFF")
        self.assertEqual(rig.hw.on_ms, [0] * 4)

    def test_three_squeezes_wake_it(self):
        rig = self.asleep(**BARE)
        rig.run(300)
        for _ in range(3):
            self.assertEqual(rig.state, "OFF")
            rig.squeeze(5.0)
            rig.run(400)
            rig.open_hand()
            rig.run(400)
        self.assertEqual(rig.state, "READY")
        self.assertEqual(rig.hw.on_ms, [0] * 4)

    def test_slow_squeezes_do_not_wake_it(self):
        rig = self.asleep()
        for _ in range(5):
            rig.squeeze(5.0)
            rig.run(2500)
            rig.open_hand()
            rig.run(2500)
        self.assertEqual(rig.state, "OFF")

    def test_start_refused_with_a_loaded_sensor(self):
        rig = Rig()
        rig.hw.own_palm[2] = 3.0
        rig.run(200)
        rig.type("start")
        self.assertEqual(rig.state, "OFF")

    def test_impossible_settings(self):
        self.assertEqual(settings_check.find_problems(settings()), [])
        self.assertEqual(settings_check.find_problems(settings(**FULL)), [])
        bad = dict(
            MAX_DUTY=1.5, MAX_MOTOR_VOLTS=9.0, RUN_MAX_MS=60000, STALL_MAX_MS=-1,
            WATCHDOG_MS=30, LOOP_OVERRUN_MS=10, FORCE_MAX_N=40.0, DEADBAND_N=0.1,
            BATTERY_LOW_V=3.0, HOLD_WARN_MS=10 ** 9, FAULT_LOCK="maybe",
            PIN_SERVO=2, PIN_BATTERY=5, PIN_BUZZER=23, SERVO_LIFT_US=1100,
            SENSOR_PARALLEL_OHMS=1000, RAW_SHORT=5000, APPROACH_DUTY=float("nan"),
            HELP_SHARE="big", PALM_CHANNELS=(0, 1, 2, 2), HEAT_RESUME_MS=20000,
            NO_CONTACT_STOP_MS=None, SENSOR_BAD_MS=5000, WIND_CREDIT=2.0,
            START_RELAXED_MS=1200, TOTAL_MAX_N=10.0, PALM_MAX_N=60.0, PULL_MARGIN=0.9,
            LEARN_MAX_MS=500, TIP_FROM_LINE=2.0, LET_GO_FALL=1.0, PALM_N_PER_VOLT=0,
            GRIP_ENABLED="yes", MOTOR_PINS=((2, 3), (4, 5), (6, 7)))
        for name, value in bad.items():
            with self.subTest(setting=name):
                rig = Rig(**{name: value})
                self.assertEqual(rig.ctl.fault_name, "SETTINGS")
                rig.type("start")
                rig.type("reset")
                rig.type("bench 1")
                rig.type("low")
                rig.squeeze(8.0)
                rig.run(2000)
                self.assertEqual(rig.state, "FAULT")
                self.assertEqual(rig.hw.on_ms, [0] * 4)
                self.assertIsNone(rig.hw.servo_us)

    def test_missing_setting(self):
        c = settings()
        del c.MAX_DUTY
        self.assertTrue(settings_check.find_problems(c))


class NormalGrip(unittest.TestCase):
    def test_grip_hold_release_many_times(self):
        for backdrivable in (False, True):
            rig = Rig(backdrivable=backdrivable)
            rig.make_ready()
            for grip in range(10):
                rig.squeeze(5.0)
                rig.run_to("HOLDING")
                self.assertTrue(rig.all_off())
                self.assertGreater(min(rig.hw.added(i) for i in range(4)), 1.0)
                rig.run(5000)
                self.assertEqual(rig.state, "HOLDING")
                asked = rig.hw.time_ms
                rig.open_hand()
                self.assertTrue(rig.run(3000, lambda: max(
                    rig.hw.added(i) for i in range(4)) < 0.5))
                self.assertLess(rig.hw.time_ms - asked, 1700)
                self.assertTrue(rig.run(9000, lambda: rig.state in ("READY", "OFF")))
                # The line came back to about where it began.
                self.assertLess(max(rig.hw.wound_mm), 10.0)
                self.assertGreater(min(rig.hw.wound_mm), -10.0)
                rig.run(40000)                       # let the motors rest
            self.assertFalse(rig.said("FAULT:"))

    def test_line_position_drifts_but_not_far_between_checks(self):
        # Winding 5% faster or slower than WIND_CREDIT says. Between line checks
        # the error should stay below the 14 mm the red lever can give back.
        for drag in (0.88, 0.98):
            rig = Rig()
            rig.hw.drag = drag
            rig.make_ready()
            while rig.state != "OFF":
                rig.squeeze(5.0)
                rig.run_to("HOLDING")
                rig.open_hand()
                rig.run_to("RELEASING")
                self.assertTrue(rig.run(9000, lambda: rig.state in ("READY", "OFF")))
                rig.run(40000)
            self.assertEqual(rig.ctl.grips, rig.c.LINE_CHECK_GRIPS)
            drift = max(rig.hw.wound_mm, key=abs)
            self.assertLess(abs(drift), 14.0, "drift %.1f mm" % drift)

    def test_reaches_the_force_it_aims_for(self):
        for most in (12.0, 15.0, 18.0):
            for battery in (7.1, 7.4, 8.3):
                rig = Rig(FORCE_MAX_N=most)
                rig.hw.battery_ocv = battery
                rig.make_ready()
                rig.squeeze(20.0)
                rig.run_to("HOLDING")
                got = [rig.hw.added(i) for i in range(4)]
                # above about 14 the motors reach their own limit (32 N) first
                self.assertGreater(min(got), min(most - 1.6, 13.4), (most, battery, got))
                self.assertLess(max(got), most + 1.0)

    def test_a_settling_ratchet_is_not_chased(self):
        rig = Rig(backdrivable=True)
        rig.go_holding(5.0)
        clicks = len(rig.ctl.events)
        rig.run(10000)
        self.assertEqual(len(rig.ctl.events), clicks, rig.ctl.events[-3:])
        rig.squeeze(9.0)                       # pressing harder still tightens
        rig.run(2500)
        self.assertTrue(rig.said("tighten"))

    def test_weaker_motors_still_reach_the_aim(self):
        for battery in (7.1, 7.6, 8.4):
            rig = Rig(RATCHET=False)
            rig.hw.battery_ocv = battery
            full = rig.hw.motor_pull
            rig.hw.motor_pull = lambda i: 0.8 * full(i)
            rig.go_holding(16.0)
            self.assertFalse(rig.said("stall time limit"), battery)
            self.assertGreater(min(rig.hw.added(i) for i in range(4)), 11.0, battery)

    def test_does_not_strain_just_short_of_the_aim(self):
        for battery in (7.1, 8.3):
            rig = Rig()
            rig.hw.battery_ocv = battery
            rig.make_ready()
            rig.squeeze(14.0)
            rig.run_to("HOLDING")
            self.assertFalse(rig.said("stall time limit"), rig.ctl.events[-4:])
            for i in range(4):
                self.assertGreater(rig.hw.added(i), rig.c.FORCE_MAX_N - rig.c.FORCE_BAND_N - 0.4)
                self.assertLess(rig.hw.added(i), rig.c.FORCE_MAX_N + 1.0)

    def test_an_object_that_only_two_fingers_reach(self):
        rig = Rig(FORCE_MAX_N=15.0)
        rig.hw.object_mm = [22.0, 23.0, 200.0, 200.0]
        rig.make_ready()
        rig.squeeze(14.0)
        rig.run_to("HOLDING")
        rig.run(3000)
        self.assertEqual(rig.state, "HOLDING", rig.ctl.events[-3:])
        self.assertGreater(min(rig.hw.added(0), rig.hw.added(1)), 12.0)

    def test_quick_grips_never_stop_halfway(self):
        rig = Rig()
        rig.make_ready()
        whole = 0
        for _ in range(9):
            rig.squeeze(6.0)
            if not rig.run(9000, lambda: rig.state == "HOLDING"):
                self.assertEqual(rig.state, "READY")          # refused: resting
                rig.open_hand()
                rig.run(20000)
                continue
            self.assertGreater(min(rig.hw.added(i) for i in range(4)), 5.0)
            whole += 1
            rig.open_hand()
            rig.run_to("READY")
            rig.run(500)
        self.assertGreaterEqual(whole, 6)

    def test_pull_grows_with_how_hard_the_fingers_press(self):
        reached = []
        for newtons in (3.0, 5.0, 8.0):
            rig = Rig()
            rig.go_holding(newtons)
            reached.append(sum(rig.hw.added(i) for i in range(4)) / 4)
        self.assertGreater(reached[1], reached[0] + 1.5)
        self.assertGreater(reached[2], reached[1] + 1.5)

    def test_light_touch_and_one_finger_do_nothing(self):
        rig = Rig()
        rig.make_ready()
        rig.squeeze(1.0)
        rig.run(5000)
        rig.hw.press = [8.0, 0.0, 0.0, 0.0]
        rig.run(5000)
        self.assertEqual(rig.hw.on_ms, [0] * 4)

    def test_slow_ramp_and_easing_off_on_contact(self):
        rig = Rig()
        rig.make_ready()
        rig.squeeze(6.0)
        duty, eased = [0.0], []

        def watch():
            now = rig.hw.duties[1]
            self.assertLessEqual(now - duty[-1], 0.8 * 0.020 + 0.001 + 0.032)
            if rig.ctl.touching[1] and not eased:
                eased.append((duty[-1], now))
            duty.append(now)
        rig.watch = watch
        rig.run_to("HOLDING")
        self.assertGreater(eased[0][0], 0.5)
        self.assertLess(eased[0][1], 0.25)

    def test_pressing_harder_tightens_a_held_grip(self):
        rig = Rig()
        rig.go_holding(4.0)
        before = rig.hw.added(1)
        rig.squeeze(8.0)
        rig.run(4000)
        self.assertEqual(rig.state, "HOLDING")
        self.assertGreater(rig.hw.added(1), before + 2.0)

    def test_hand_must_open_before_the_next_grip(self):
        rig = Rig(**FULL)
        rig.make_ready()
        rig.squeeze(6.0)
        rig.run(1500)
        rig.type("release")
        rig.run_to("OFF")
        rig.hw.last_on_ms = None
        rig.run(10000)                               # still pressing
        self.assertEqual(rig.state, "OFF")
        self.assertIsNone(rig.hw.last_on_ms)

    def test_pressing_on_through_a_release_does_not_grip_again(self):
        rig = Rig()
        rig.go_holding(6.0)
        rig.open_hand()
        rig.run_to("RELEASING")
        rig.squeeze(6.0)                             # changed their mind
        rig.run_to("READY")
        rig.hw.last_on_ms = None
        rig.run(5000)
        self.assertEqual(rig.state, "READY")
        self.assertIsNone(rig.hw.last_on_ms)
        rig.open_hand()
        rig.run(500)
        rig.squeeze(6.0)
        rig.run_to("HOLDING")

    def test_reset_refused_while_the_fault_is_still_there(self):
        for name, bad in (("battery_shown", 6.0), ("supply_on", False), ("delay_ms", 80)):
            rig = Rig()
            rig.go_holding()
            setattr(rig.hw, name, bad)
            rig.run(5000)
            self.assertEqual(rig.state, "FAULT")
            rig.type("reset", 300)
            self.assertEqual(rig.state, "FAULT", name)
            self.assertTrue(rig.said("reset refused"), name)

    def test_dead_palm_sensor_as_drawn_stops_that_finger(self):
        # Without the parallel resistor a broken wire can't be told from an
        # unpressed sensor, so only this weaker protection is left.
        rig = Rig(**BARE)
        rig.hw.sensor_fault[1] = "open"
        rig.make_ready()
        rig.squeeze(6.0)
        rig.run_to("HOLDING")
        # It looks like a finger that presses only with its tip, so its line gets
        # pulled, but no harder than the aim allows and not for long.
        self.assertLess(rig.hw.added(1), 1.3 * rig.c.PULL_MARGIN * rig.ctl.wanted)
        self.assertLessEqual(rig.hw.worst_stall_ms, rig.c.STALL_MAX_MS + 1000)
        self.assertLess(rig.hw.on_ms[1], 7000)

    def test_glove_switches_off_when_unused(self):
        rig = Rig()
        rig.make_ready()
        rig.run(301000)
        self.assertEqual(rig.state, "OFF")

    def test_line_check_after_many_grips(self):
        rig = Rig(LINE_CHECK_GRIPS=2, COOL_RATE=1.0)
        rig.make_ready()
        for _ in range(2):
            rig.squeeze(4.0)
            rig.run_to("HOLDING")
            rig.open_hand()
            rig.run_to("RELEASING")
            self.assertTrue(rig.run(9000, lambda: rig.state in ("READY", "OFF")))
            rig.run(15000)
        self.assertEqual(rig.state, "OFF")
        rig.type("start")
        self.assertEqual(rig.state, "OFF")


class Release(unittest.TestCase):
    def test_a_typed_release_wins_over_grip(self):
        for coupling in (0.03, 0.5):
            for moment in (200, 1500, 2700, 6000):
                rig = Rig(**FULL)
                rig.hw.tip_from_line = coupling
                rig.make_ready()
                rig.squeeze(8.0)                     # and keeps pressing
                rig.run_to("CLOSING")
                rig.run(moment)
                asked = rig.hw.time_ms
                rig.hw.last_pull_ms = None
                rig.hw.commands.append("release")
                # Not a pull from the grip after this. A line with a load on it
                # gets the short nudge, which must not squeeze much harder.
                loaded = any(rig.ctl.touching)
                force = max(rig.hw.added(i) for i in range(4))
                most = [0.0]
                rig.watch = lambda: most.append(max(rig.hw.added(i) for i in range(4)))
                rig.run(200)
                self.assertEqual(rig.state, "RELEASING")
                rig.run(500)
                rig.watch = None
                self.assertLess(max(most), force + rig.c.RELEASE_RISE_N + 1.5)
                if rig.hw.last_pull_ms is not None:
                    # (A line that presses the fingertips too is felt later.)
                    longest = 280 if coupling < 0.1 else 450
                    self.assertLessEqual(rig.hw.last_pull_ms - asked,
                                         rig.c.NUDGE_MS + rig.c.LIFT_MS + longest if loaded else 25)
                rig.run_to("OFF")
                self.assertLess(max(rig.hw.added(i) for i in range(4)), 0.5)
                rig.run(5000)
                self.assertEqual(rig.state, "OFF")

    def test_the_servo_never_pushes_on_a_loaded_pawl(self):
        for backdrivable in (False, True):
            for newtons in (4.0, 8.0, 12.0):
                rig = Rig(backdrivable=backdrivable)
                rig.go_holding(newtons)
                rig.run(1000)
                rig.open_hand()
                rig.run_to("READY")
                self.assertLessEqual(rig.hw.servo_on_load_ms, 20)
                self.assertLess(max(rig.hw.added(i) for i in range(4)), 0.5)

    def test_a_heavy_uneven_load_is_held_and_can_be_let_go(self):
        rig = Rig()
        rig.go_holding(12.0)
        rig.hw.own_palm = [24.0, 1.0, 0.0, 0.0]      # hangs mostly on one finger
        rig.run(200)
        palm = rig.ctl.senses.palm                   # far enough apart to matter
        self.assertGreater(palm[0] - sum(palm[1:]) / 3, rig.c.DISAGREE_N + 0.5)
        rig.run(5000)
        self.assertEqual(rig.state, "HOLDING", rig.ctl.events[-3:])
        rig.hw.own_palm = [0.0] * 4                  # set down first
        rig.open_hand()
        rig.run_to("READY")

    def test_pressing_very_hard_does_not_let_go(self):
        rig = Rig()
        rig.go_holding(8.0)
        rig.hw.press = [30.0, 24.0, 22.0, 20.0]
        rig.run(5000)
        self.assertIn(rig.state, ("HOLDING", "CLOSING"), rig.ctl.events[-3:])

    @with_ratchet
    def test_nudge_hardly_pulls_harder_than_the_grip_did(self):
        rig = Rig(backdrivable=True)
        rig.go_holding(8.0)
        rig.run(1000)
        peak = rig.hw.peak_line_n
        first = []
        rig.watch = lambda: first.append(rig.hw.duties[0]) if rig.hw.duties[0] > 0 else None
        rig.open_hand()
        rig.run_to("READY")
        # It begins with the last pull of the grip, not with full strength...
        self.assertLessEqual(first[0] * 7.8, rig.ctl.motors.last_pull[0] + 0.2)
        # ...and stops when the band feels it: LOAD_TAKEN_N, about 1.6 N of line.
        self.assertLessEqual(rig.hw.peak_line_n, peak + 3.0)

    @with_ratchet
    def test_without_the_nudge_a_loaded_pawl_holds_and_is_noticed(self):
        self.assertEqual(Rig(NUDGE_MS=0).ctl.fault_name, "SETTINGS")
        rig = Rig(backdrivable=True)
        rig.go_holding(8.0)
        rig.run(1000)
        rig.ctl.nudge_now = lambda: [0.0] * 4        # a motor that doesn't pull
        rig.ctl.load_taken = True
        rig.open_hand()
        rig.run_to("FAULT")
        self.assertEqual(rig.ctl.fault_name, "TOO_HEAVY")
        self.assertTrue(rig.all_off())
        # The red lever is then the way out: it frees the line by hand.
        rig.hw.tab_slack_mm = 14.0
        self.assertLess(max(rig.hw.added(i) for i in range(4)), 0.5)

    @with_ratchet
    def test_swapped_motor_leads_are_noticed(self):
        rig = Rig()
        rig.hw.motor_reversed = [False, True, False, False]
        rig.make_ready()
        rig.squeeze(6.0)
        rig.run_to("HOLDING")
        rig.open_hand()
        rig.run(9000)
        self.assertIn(rig.ctl.fault_name, ("FORCE_WENT_UP", "FINGERS_DISAGREE"))
        self.assertTrue(rig.all_off())
        self.assertLess(rig.hw.added(1), 12.0)
        rig.hw.last_on_ms = None                     # no more tries: each one
        rig.run(20000)                               # would squeeze harder
        self.assertIsNone(rig.hw.last_on_ms)

    @with_ratchet
    def test_all_motor_leads_swapped(self):
        # All four fingers agree here, so only the rising force gives it away.
        rig = Rig()
        rig.hw.motor_reversed = [True] * 4
        rig.hw.object_mm = [12.0] * 4
        rig.make_ready()
        rig.squeeze(6.0)
        rig.run_to("HOLDING")
        rig.open_hand()
        rig.run(30000)
        self.assertTrue(rig.said("force went up"))
        self.assertLess(rig.hw.added(1), 12.0)
        self.assertEqual(rig.ctl.no_motors, "FORCE_WENT_UP")

    def test_jammed_release_is_noticed(self):
        rig = Rig()
        rig.go_holding(6.0)
        rig.hw.own_palm = [5.0] * 4                  # force that won't go away
        rig.open_hand()
        rig.run_to("FAULT")
        self.assertEqual(rig.ctl.fault_name, "RELEASE_FAILED")
        self.assertTrue(rig.said("Flip the red lever"))

    def test_release_while_off_pays_out_a_little(self):
        rig = Rig()
        rig.hw.wound_mm = [10.0] * 4                 # left over from before
        rig.run(300)
        rig.type("release")
        rig.run_to("OFF")
        self.assertLess(max(rig.hw.wound_mm), 8.0)
        self.assertGreater(min(rig.hw.wound_mm), 4.0)


class LockPolicy(unittest.TestCase):
    def lifts(self, rig, ms):
        count, was = 0, False
        end = rig.hw.time_ms + ms
        while rig.hw.time_ms < end:
            rig.trip()
            up = rig.hw.servo_us == rig.c.SERVO_LIFT_US
            count += up and not was
            was = up
        return count

    @with_ratchet
    def test_release_policy_tries_three_times_then_rests(self):
        rig = Rig(**FULL)
        rig.go_holding()
        rig.hw.delay_ms = 80                         # the motors must stay off
        rig.run(300)
        rig.hw.delay_ms = 0
        self.assertEqual(self.lifts(rig, 12000), 3)
        self.assertIsNone(rig.hw.servo_us)
        self.assertTrue(rig.all_off())
        rig.open_hand()                              # opening the hand asks for more
        self.assertEqual(self.lifts(rig, 12000), 3)
        self.assertTrue(rig.all_off())

    def test_hold_policy_leaves_the_lock_alone(self):
        rig = Rig(FAULT_LOCK="hold")
        rig.go_holding()
        rig.hw.battery_shown = 6.2
        self.assertEqual(self.lifts(rig, 12000), 0)
        self.assertEqual(rig.state, "FAULT")

    @with_ratchet
    def test_servo_gets_out_of_the_way_of_the_red_tab(self):
        rig = Rig()
        rig.go_holding()
        rig.hw.supply_on = False
        self.assertEqual(self.lifts(rig, 8000), 0)
        # Also when the servo is already pushing because of another fault.
        rig = Rig()
        rig.go_holding()
        rig.hw.battery_ocv = 5.8
        rig.run(800)
        self.assertEqual(rig.hw.servo_us, rig.c.SERVO_LIFT_US)
        rig.hw.supply_on = False
        rig.run(60)
        self.assertNotEqual(rig.hw.servo_us, rig.c.SERVO_LIFT_US)
        self.assertEqual(self.lifts(rig, 8000), 0)


class Limits(unittest.TestCase):
    def test_closing_on_nothing_ends_at_the_run_time_limit(self):
        rig = Rig()
        rig.hw.object_mm = [500.0] * 4
        rig.hw.own_ratio = [0.6] * 4                 # each finger pushes, but no line shows
        rig.make_ready()
        rig.squeeze(3.0)
        rig.run(20000)
        self.assertEqual(rig.state, "HOLDING")
        self.assertLessEqual(max(rig.hw.on_ms), rig.c.RUN_MAX_MS + 20)
        self.assertGreater(min(rig.hw.on_ms), rig.c.RUN_MAX_MS - 100)

    def test_stall_time_limit(self):
        # A weak battery's worth of duty can't reach the force it aims for.
        rig = Rig(MAX_DUTY=0.2, APPROACH_DUTY=0.2, PAYOUT_DUTY=0.2, BENCH_DUTY=0.2,
                  RUN_MAX_MS=8000)
        rig.hw.object_mm = [8.0] * 4
        rig.make_ready()
        rig.squeeze(12.0)
        rig.run_to("HOLDING")
        self.assertTrue(rig.said("stall time limit"))
        self.assertLessEqual(rig.hw.worst_stall_ms, rig.c.STALL_MAX_MS + 20)

    def test_total_run_time_with_repeated_tightening(self):
        rig = Rig()
        rig.go_holding(3.0)
        for k in range(20):
            rig.squeeze(3.0 + 0.4 * k)
            rig.run(2000)
        self.assertLessEqual(max(rig.hw.on_ms), rig.c.RUN_MAX_MS + 20)

    def test_motors_get_a_rest(self):
        rig = Rig(LINE_CHECK_GRIPS=1000)
        rig.make_ready()
        start = rig.hw.time_ms
        while rig.hw.time_ms < start + 300000:       # five minutes without a pause
            rig.squeeze(5.0)
            if not rig.run(4000, lambda: rig.state == "CLOSING"):
                rig.open_hand()
                rig.run(1000)
                continue
            rig.run_to("HOLDING")
            rig.open_hand()
            rig.run_to("READY")
            rig.run(400)
        self.assertTrue(rig.said("needs a rest"))
        share = max(rig.hw.on_ms) / (rig.hw.time_ms - start)
        self.assertLess(share, 0.42)           # turning freely counts for less
        loaded = max(rig.hw.loaded_ms) / (rig.hw.time_ms - start)
        self.assertLess(loaded, 0.20)          # what really warms the motor

    def test_duty_is_capped_and_lower_on_a_full_battery(self):
        rig = Rig()
        rig.hw.battery_ocv = 8.4
        rig.go_holding(18.0)
        self.assertLessEqual(rig.hw.highest_duty * 8.4, rig.c.MAX_MOTOR_VOLTS * 1.06)
        rig = Rig(PIN_BATTERY=None)                  # not wired: assume it is full
        rig.go_holding(18.0)
        self.assertLessEqual(rig.hw.highest_duty, 5.5 / 8.7 + 0.001)

    def test_no_new_grip_on_a_nearly_tired_motor(self):
        rig = Rig()
        rig.make_ready()
        rig.ctl.motors.heat_ms = [0.0, 0.0, 12500.0, 0.0]
        rig.squeeze(6.0)
        rig.run(1500)
        self.assertEqual(rig.state, "READY")
        self.assertTrue(rig.said("needs a rest"))
        self.assertEqual(max(rig.hw.on_ms), 0)

    def test_a_motor_that_needs_a_rest_can_still_release(self):
        for backdrivable in (False, True):
            rig = Rig(backdrivable=backdrivable)
            rig.make_ready()
            rig.squeeze(6.0)
            self.assertTrue(rig.run(8000, lambda: all(rig.ctl.touching)))
            rig.ctl.motors.heat_ms = [14900.0] * 4   # too hot while pulling
            rig.run_to("HOLDING")
            self.assertTrue(rig.said("needs a rest"))
            rig.run(500)
            rig.open_hand()
            rig.run_to("READY")
            self.assertLess(max(rig.hw.wound_mm), 4.0)

    def test_a_mistake_in_another_state_can_not_turn_a_motor(self):
        rig = Rig()
        rig.go_holding()
        rig.ctl.do_holding = lambda: setattr(rig.ctl, "want", [1.0] * 4)
        rig.hw.last_on_ms = None
        rig.run(2000)
        self.assertIsNone(rig.hw.last_on_ms)

    def test_force_aim_is_capped(self):
        rig = Rig()
        rig.go_holding(16.0)
        self.assertLessEqual(max(rig.hw.added(i) for i in range(4)),
                             rig.c.FORCE_MAX_N + 1.0)


class HoldTime(unittest.TestCase):
    def test_warns_then_lets_go(self):
        rig = Rig(**FULL)
        rig.go_holding()
        self.assertFalse(rig.run(170000, lambda: rig.state != "HOLDING"))
        self.assertFalse(rig.said("held for a long time"))
        self.assertTrue(rig.run(12000, lambda: rig.ctl.warning))
        rig.run(200)
        self.assertTrue(rig.run(1000, lambda: rig.hw.alarm))
        self.assertTrue(rig.run(21000, lambda: rig.state == "RELEASING"))
        rig.run_to("OFF")
        self.assertLess(max(rig.hw.added(i) for i in range(4)), 0.5)

    def test_two_squeezes_confirm(self):
        for wiring in (BARE, FULL):
            rig = Rig(**wiring)
            rig.go_holding(4.0)
            for time in range(3):
                self.assertTrue(rig.run(182000, lambda: rig.ctl.warning))
                rig.run(1000)
                rig.squeezes(2, 8.0, rest=4.0)
                rig.run(100)
                # Only so many times in a row.
                self.assertEqual(rig.ctl.warning, time == 2, (wiring, time))
            self.assertTrue(rig.run(21000, lambda: rig.state == "RELEASING"))

    def test_fault_during_the_warning(self):
        rig = Rig()
        rig.go_holding()
        self.assertTrue(rig.run(182000, lambda: rig.ctl.warning))
        rig.hw.battery_shown = 6.0
        rig.run(1000)
        rig.hw.battery_shown = None
        rig.open_hand()
        rig.run(8000)
        rig.type("reset")
        self.assertEqual(rig.state, "OFF")
        self.assertFalse(rig.run(2000, lambda: rig.hw.alarm))

    def test_tightening_does_not_restart_the_hold_time(self):
        rig = Rig()
        rig.go_holding(3.0)
        rig.run(100000)
        rig.squeeze(8.0)
        rig.run(5000)
        self.assertTrue(rig.run(80000, lambda: rig.ctl.warning))


class Watchdog(unittest.TestCase):
    def test_words_typed_during_an_error_are_not_acted_on_later(self):
        rig = Rig()                                  # found by the random run
        rig.go_holding()
        rig.hw.raise_in = "read_sensors"
        rig.run(1000)
        rig.type("reset")
        rig.run(200)
        rig.hw.raise_in = None
        rig.open_hand()
        rig.run(3000)
        self.assertEqual(rig.state, "FAULT")

    def test_not_fed_when_a_check_is_skipped(self):
        for name in ("check_timing", "check_sensors", "check_power",
                     "handle_requests", "set_outputs"):
            rig = Rig()
            rig.go_closing()
            setattr(rig.ctl, name, lambda: None)
            started = rig.hw.time_ms
            self.assertTrue(rig.run(1000, lambda: rig.hw.resets == 1), name)
            self.assertLessEqual(rig.hw.time_ms - started, rig.c.WATCHDOG_MS + 20)
            self.assertTrue(rig.all_off())
            self.assertEqual(rig.ctl.fault_name, "WATCHDOG_RESET")

    def test_no_motor_can_run_without_the_watchdog(self):
        rig = Rig()
        with self.assertRaises(RuntimeError):
            rig.hw.wake_drivers()


class Bench(unittest.TestCase):
    def bench(self, **changes):
        rig = Rig(GRIP_ENABLED=False, **changes)
        rig.run(300)
        rig.type("bench 3")
        return rig

    def test_one_motor_low_pull_ends_by_itself(self):
        rig = self.bench()
        rig.run(5000)
        self.assertEqual(rig.hw.on_ms, [0] * 4)      # choosing moves nothing
        rig.type("low")
        rig.run(6000)
        self.assertTrue(rig.all_off())
        self.assertEqual([ms > 0 for ms in rig.hw.on_ms], [False, False, True, False])
        self.assertLessEqual(rig.hw.on_ms[2], rig.c.BENCH_PULL_MS + 20)
        self.assertLessEqual(rig.hw.highest_duty, rig.c.BENCH_DUTY)

    def test_out_returns_the_line(self):
        rig = self.bench()
        rig.hw.battery_ocv = 8.4
        rig.run(3000)                          # until the change is measured
        rig.type("full")
        rig.run(3000)
        self.assertGreater(rig.hw.wound_mm[2], 15.0)
        # The strongest pull there is. On a full battery the cap decides it.
        self.assertGreater(rig.hw.highest_duty * 8.4, rig.c.MAX_MOTOR_VOLTS * 0.9)
        self.assertLessEqual(rig.hw.highest_duty * 8.4, rig.c.MAX_MOTOR_VOLTS * 1.06)
        rig.type("out")
        rig.run(8000)
        self.assertEqual(rig.state, "BENCH")
        self.assertLess(abs(rig.hw.wound_mm[2]), 4.0)
        self.assertEqual(rig.hw.on_ms[0], 0)

    def test_works_before_the_sensors_are_fitted(self):
        rig = self.bench(SENSOR_PARALLEL_OHMS=220000)
        for k in range(8):
            rig.hw.sensor_fault[k] = "open"
        rig.run(500)
        self.assertEqual(rig.state, "BENCH")

    def test_power_faults_release_and_any_word_stop_it(self):
        for stop in ("tab", "battery", "release", "park", "slow", "frozen", "freeze"):
            rig = self.bench()
            rig.type("full")
            rig.run(300)
            self.assertTrue(any(rig.hw.duties))
            started = rig.hw.time_ms
            if stop == "tab":
                rig.hw.supply_on = False
            elif stop == "battery":
                rig.hw.battery_shown = 6.0
            elif stop == "slow":
                rig.hw.delay_ms = 90
            elif stop == "frozen":
                rig.hw.delay_ms = 10 ** 6
                rig.trip()
                rig.hw.delay_ms = 0
            else:
                rig.hw.commands.append(stop)
            rig.run(1000)
            self.assertTrue(rig.all_off(), stop)
            self.assertLessEqual(rig.hw.last_on_ms - started, 360, stop)
            if stop in ("frozen", "freeze"):
                self.assertEqual(rig.ctl.fault_name, "WATCHDOG_RESET")

    def test_only_from_off(self):
        rig = Rig()
        rig.make_ready()
        rig.type("bench 1")
        self.assertEqual(rig.state, "READY")
        rig.type("low")
        self.assertEqual(rig.hw.on_ms, [0] * 4)
        rig = Rig()
        rig.run(200)
        for words in ("bench", "bench 9", "bench x", "low", "full", "out"):
            rig.type(words)
        self.assertEqual(rig.state, "OFF")
        self.assertEqual(rig.hw.on_ms, [0] * 4)

    def test_leaves_by_itself(self):
        rig = self.bench()
        rig.run(301000)
        self.assertEqual(rig.state, "OFF")


class Reports(unittest.TestCase):
    def test_missing_wiring_is_announced(self):
        rig = Rig(**BARE, PIN_BATTERY=None, PIN_MOTOR_SUPPLY=None)
        for words in ("battery sensing", "red lever", "nFAULT", "buzzer", "parallel resistors"):
            self.assertTrue(rig.said(words), words)

    def test_typed_commands_do_not_disturb_a_grip(self):
        rig = Rig()
        rig.go_holding()
        for line in ("status", "sensors", "log", "help", "nonsense", "low", " ", "start"):
            rig.type(line)
        self.assertEqual(rig.state, "HOLDING")
        self.assertLessEqual(len(rig.ctl.events), 100)


if __name__ == "__main__":
    unittest.main()
