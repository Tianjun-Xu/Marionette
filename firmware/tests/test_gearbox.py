"""The glove without a ratchet and servo (RATCHET = False, as config.py has it).

The gears hold the lines. The motors unwind them to let go, and pull a line
tight again if it slips. The red lever cuts the motor supply.
"""

import unittest

import config
from sim import Rig, FULL_WIRING


def glove(**changes):
    return Rig(**dict(FULL_WIRING, RATCHET=False, **changes))


class Base(unittest.TestCase):
    def assertFreed(self, rig, ms, why=""):
        self.assertTrue(rig.run(ms, lambda: max(rig.hw.tension(i) for i in range(4)) < 1.0),
                        (why, rig.state, [round(rig.hw.tension(i), 1) for i in range(4)],
                         rig.ctl.events[-4:]))


class AsDelivered(unittest.TestCase):
    def test_config_is_for_the_glove_without_a_ratchet(self):
        self.assertIs(config.RATCHET, False)


class SwappedLeads(Base):
    def test_an_open_hand_is_never_pulled(self):
        for swapped in ([False, True, False, False], [True] * 4):
            rig = glove()
            rig.hw.motor_reversed = list(swapped)
            rig.hw.object_mm = [12.0] * 4
            rig.make_ready()
            for _ in range(3):
                rig.squeeze(6.0)
                rig.run_to("HOLDING")
                rig.open_hand()
                rig.run(1000)
                for _ in range(80):
                    rig.run(100)
                    self.assertLess(max(rig.hw.tension(i) for i in range(4)
                                        if swapped[i]), 1.0)
                self.assertTrue(rig.all_off())


class RedLever(Base):
    """Lifting it switches the whole glove off (a magnet and a reed switch in the
    main switch's lead) and lets the housings slide. Folding it down switches the
    glove on again."""

    def test_nothing_pulls_after_it_is_folded_down(self):
        for newtons in (4.0, 12.0):
            rig = glove()
            rig.go_holding(newtons)
            rig.run(3000)
            rig.hw.tab_slack_mm = 14.0           # up: the lines go slack...
            self.assertFreed(rig, 100, newtons)
            rig.open_hand()
            rig.hw.tab_slack_mm = 0.0            # ...and down, with the housings back
            rig.power_cycle()
            self.assertEqual(rig.state, "OFF")
            rig.hw.last_pull_ms = None
            rig.run(12000)
            self.assertIsNone(rig.hw.last_pull_ms)
            self.assertIn(rig.state, ("OFF", "READY"))

    def test_a_squeezing_hand_does_not_start_it(self):
        rig = glove()
        rig.go_holding(6.0)
        rig.power_cycle()                        # still squeezing
        rig.hw.last_pull_ms = None
        rig.run(10000)
        self.assertEqual(rig.state, "OFF")
        self.assertIsNone(rig.hw.last_pull_ms)

    def test_a_squeeze_and_an_open_hand_let_a_wound_line_out(self):
        rig = glove()
        rig.go_holding(6.0)
        rig.open_hand()
        rig.power_cycle()                        # its lines are still tight
        rig.run(1000)
        rig.squeeze(8.0)
        rig.run(1500)
        rig.open_hand()
        self.assertFreed(rig, 6000)


class SensorJump(Base):
    def test_one_jumping_fingertip_is_not_an_open_hand(self):
        # One fingertip sensor reads far too much for half a second, then is right
        # again. The hand goes on pressing lightly all the time.
        for shown in (45.0, 12.0):
            with self.subTest(shown):
                self.jump(shown)

    def jump(self, shown):
        rig = glove()
        rig.hw.high_n = shown
        rig.go_holding(6.0)
        rig.hw.battery_ocv = 5.5                 # too low: the motors stay off
        rig.run_to("FAULT")
        rig.hw.battery_ocv = 7.8
        rig.hw.tab_slack_mm = 14.0               # the red lever has let the lines go
        rig.open_hand()
        rig.run(3000)
        rig.type("reset")
        rig.run_to("OFF")
        self.assertTrue(rig.ctl.held)            # it can't know that they are slack
        rig.hw.press = [1.5, 2.4, 0.7, 0.4]
        rig.run(300)
        rig.hw.sensor_fault[4] = "high"
        rig.run(600)
        rig.hw.sensor_fault.clear()
        rig.run(2000)
        self.assertEqual(rig.state, "OFF")
        self.assertFalse(rig.said("hand opened"))


class EasedSqueeze(Base):
    def test_open_hand_is_noticed_after_an_eased_squeeze(self):
        # The wearer squeezes hard, then eases while the lines are still slack. The
        # lines press on the fingertips, so an open hand is hard to see.
        rig = glove()
        rig.hw.own_ratio = [1.0, 1.2, 1.1, 0.6]
        rig.hw.tip_from_line = 0.35
        rig.hw.stiffness = 2.2
        rig.hw.object_mm = [24.0] * 4
        rig.make_ready()
        rig.squeeze(11.6)
        rig.run(1200)
        self.assertEqual(rig.state, "CLOSING")
        rig.squeeze(7.2)
        rig.run_to("HOLDING")
        rig.run(800)
        rig.open_hand()
        self.assertTrue(rig.run(1000, lambda: rig.state == "RELEASING"))
        self.assertFreed(rig, 4000)


class LettingGo(Base):
    def test_opening_the_hand_unwinds_at_once(self):
        for newtons in (3.0, 6.0, 12.0):
            rig = glove()
            rig.go_holding(newtons)
            rig.run(2000)
            rig.hw.pull_after_ms = [0] * 4
            rig.open_hand()
            self.assertFreed(rig, 1500, newtons)
            self.assertEqual(rig.hw.pull_after_ms, [0] * 4)      # never pulls first
            rig.run_to("READY")
            self.assertTrue(rig.all_off())

    def test_during_the_pull(self):
        rig = glove()
        rig.go_closing(8.0)
        rig.open_hand()
        self.assertFreed(rig, 2500)

    def test_the_servo_pin_is_never_used(self):
        rig = glove()
        seen = []
        rig.watch = lambda: seen.append(rig.hw.servo_us)
        rig.go_holding(6.0)
        rig.open_hand()
        rig.run_to("READY")
        rig.type("bench 1")
        self.assertEqual(set(seen), {None})

    def test_a_heavy_load_does_not_keep_the_hand_shut(self):
        for load in (10.0, 20.0, 40.0):
            rig = glove()
            rig.go_holding(8.0)
            rig.hw.load_n = [load] * 4
            rig.run(500)
            rig.open_hand()
            self.assertFreed(rig, 6000, load)

    def test_ten_grips_in_a_row(self):
        rig = glove(LINE_CHECK_GRIPS=100)
        rig.make_ready()
        for k in range(10):
            rig.squeeze(6.0)
            rig.run_to("HOLDING")
            rig.run(1500)
            rig.open_hand()
            self.assertFreed(rig, 2000, k)
            rig.run_to("READY")
            rig.run(9000)

    def test_easing_the_squeeze_keeps_the_grip(self):
        for coupling in (0.03, 0.3, 0.7):
            for newtons in (6.0, 12.0):
                rig = glove()
                rig.hw.tip_from_line = coupling
                rig.go_holding(newtons)
                for k in range(60):
                    rig.squeeze(newtons + (3.0 - newtons) * k / 60)
                    rig.run(40)
                rig.run(3000)
                if rig.said("feel your squeeze again"):     # after easing a lot: it grips again
                    self.assertTrue(rig.run(12000, lambda: rig.state == "HOLDING"), (coupling, newtons))
                self.assertEqual(rig.state, "HOLDING", (coupling, newtons, rig.ctl.events[-3:]))
                self.assertEqual(rig.ctl.slips, 0, (coupling, newtons))
                rig.open_hand()
                self.assertFreed(rig, 4000, (coupling, newtons))


class Slipping(Base):
    def slipping(self, holds, newtons=12.0, **changes):
        rig = glove(**changes)
        rig.hw.gears_hold_n = holds
        rig.go_holding(newtons)
        return rig

    def test_nothing_happens_while_the_gears_hold(self):
        rig = self.slipping(60.0)
        rig.run(30000)
        self.assertEqual((rig.state, rig.ctl.slips), ("HOLDING", 0))

    def test_a_slipping_line_is_pulled_tight_again(self):
        rig = self.slipping(12.0)
        before = min(rig.hw.tension(i) for i in range(4))
        low = []
        rig.watch = lambda: low.append(min(rig.hw.tension(i) for i in range(4)))
        rig.run(20000)
        self.assertGreater(rig.ctl.slips, 0)
        self.assertIn(rig.state, ("HOLDING", "CLOSING"))
        self.assertIsNone(rig.ctl.fault_name)
        self.assertGreater(min(low), 0.4 * before)
        rig.open_hand()
        self.assertFreed(rig, 2500)

    def test_it_never_pulls_harder_than_the_grip_did(self):
        rig = self.slipping(12.0)
        most = max(rig.hw.tension_peak)
        rig.hw.tension_peak = [0.0] * 4
        rig.run(30000)
        self.assertLess(max(rig.hw.tension_peak), most + 3.0)

    def test_it_gives_up_and_says_so(self):
        rig = self.slipping(8.0, SLIP_TRIES=5)
        rig.run(60000)
        self.assertEqual(rig.ctl.slips, 5)
        self.assertTrue(rig.said("keep slipping"))
        rig.hw.pull_after_ms = [0] * 4
        rig.run(20000)
        self.assertEqual(rig.hw.pull_after_ms, [0] * 4)
        rig.open_hand()
        self.assertFreed(rig, 2500)

    def test_the_motors_stay_cool_enough(self):
        rig = self.slipping(8.0)
        hot = []
        rig.watch = lambda: hot.append(max(rig.ctl.motors.heat_ms))
        rig.run(120000)
        self.assertLessEqual(max(hot), rig.c.HEAT_MAX_MS + 50)

    def test_opening_the_hand_while_it_pulls_tight(self):
        rig = self.slipping(10.0)
        self.assertTrue(rig.run(20000, lambda: rig.ctl.topping_up))
        rig.open_hand()
        self.assertFreed(rig, 2500)


class WhenThingsFail(Base):
    def test_every_sensor_failing_in_a_hold_lets_go(self):
        for k in range(8):
            for how in ("open", "short", "stuck", "loose", "high"):
                rig = glove()
                rig.go_holding(6.0)
                rig.run(500)
                rig.hw.sensor_fault[k] = how
                if how in ("stuck", "high"):
                    rig.run(1500)
                    rig.open_hand()          # a stuck one may not be noticed before
                self.assertFreed(rig, 7000, (k, how))
                rig.run(3000)
                self.assertNotIn(rig.state, ("CLOSING", "HOLDING"), (k, how))
                self.assertTrue(rig.all_off(), (k, how))

    def test_the_red_lever_keeps_the_motors_off(self):
        for state in ("go_closing", "go_holding", "go_releasing"):
            rig = glove()
            getattr(rig, state)(6.0)
            rig.hw.supply_on = False
            rig.run(400)
            self.assertEqual((rig.state, rig.ctl.fault_name), ("FAULT", "MOTOR_SUPPLY_LOST"), state)
            rig.hw.supply_on = True          # the lever is folded down again
            rig.hw.last_on_ms = None
            rig.run(20000)
            self.assertIsNone(rig.hw.last_on_ms, state)

    def test_a_low_battery_lets_go(self):
        for volts in (6.8, 6.4):
            rig = glove()
            rig.go_holding(6.0)
            rig.hw.battery_ocv = volts
            self.assertFreed(rig, 25000, volts)

    def test_long_tones_if_the_motors_may_not_be_used(self):
        rig = glove()
        rig.go_holding(6.0)
        rig.hw.battery_ocv = 5.7
        rig.run(3000)
        self.assertEqual(rig.state, "FAULT")
        self.assertTrue(rig.all_off())
        on = []
        rig.watch = lambda: on.append(rig.hw.alarm)
        rig.run(8000)
        self.assertGreater(sum(on) / len(on), 0.8)

    def test_power_cut_in_a_hold(self):
        rig = glove()
        rig.go_holding(6.0)
        rig.power_cycle()
        rig.open_hand()
        rig.run(8000)
        self.assertEqual(rig.state, "OFF")       # not ready while a line is tight
        self.assertGreater(min(rig.hw.tension(i) for i in range(4)), 5.0)
        rig.squeeze(6.0)
        rig.run(800)
        rig.open_hand()
        self.assertFreed(rig, 6000)

    def test_a_frozen_program_stops_the_motors(self):
        rig = glove()
        rig.go_closing(6.0)
        start = rig.hw.time_ms
        try:
            rig.hw.freeze()
        except BaseException as stopped:     # ChipReset
            self.assertEqual(type(stopped).__name__, "ChipReset")
        self.assertLess(rig.hw.time_ms - start, 1000)
        self.assertTrue(rig.all_off())

    def test_swapped_motor_leads_never_squeeze(self):
        for swapped in ([False, True, False, False], [True] * 4):
            rig = glove()
            rig.hw.motor_reversed = swapped
            rig.make_ready()
            rig.squeeze(6.0)
            rig.run(9000)
            rig.open_hand()
            rig.run(15000)
            for i in range(4):
                if swapped[i]:
                    self.assertLess(rig.hw.tension(i), 3.0, (swapped, i, rig.ctl.events[-4:]))

    def test_hold_limit_lets_go(self):
        rig = glove()
        rig.go_holding(6.0)
        self.assertFreed(rig, rig.c.HOLD_WARN_MS + rig.c.HOLD_GRACE_MS + 5000)

    def test_bench_words_for_the_servo(self):
        rig = glove()
        rig.run(200)
        rig.ctl.auto_start = False
        rig.make_ready()
        rig.type("release")
        rig.run(4000)
        rig.type("bench 2")
        rig.type("lift")
        self.assertTrue(rig.said("no servo"))


if __name__ == "__main__":
    unittest.main()
