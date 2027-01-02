"""A glove without buttons: it must find out by itself when to pull, how hard,
when to let go, and when NOT to start again.

In these tests the wearer's own squeeze really adds to what the bands feel
(own_ratio), and the lines really press the fingertips (tip_from_line).
"""

import os
import random
import unittest

from sim import Rig, FULL_WIRING as FULL, with_ratchet

QUICK = bool(os.environ.get("GLOVE_QUICK"))          # used by break_it.py


def added(rig):
    return [rig.hw.added(i) for i in range(4)]


def glove(ratio=1.0, coupling=0.03, **changes):
    rig = Rig(**dict(FULL, **changes))
    rig.hw.own_ratio = [ratio] * 4
    rig.hw.tip_from_line = coupling
    rig.make_ready()
    return rig


def squeeze_and_open(rig, newtons=6.0, ms=400):
    rig.squeeze(newtons)
    rig.run(ms)
    rig.open_hand()


class Base(unittest.TestCase):
    def assertFreed(self, rig, ms=5000, what=""):
        self.assertTrue(rig.run(ms, lambda: max(added(rig)) < 0.5),
                        (what, [round(n, 1) for n in added(rig)], rig.state, rig.ctl.events[-5:]))

    def assertStaysDown(self, rig, what=""):
        """The hand is open and everything is well again: still no start. Nor do
        single presses do anything."""
        rig.open_hand()
        rig.run(15000)
        for _ in range(2):
            rig.squeeze(8.0)
            rig.run(1500)
            rig.open_hand()
            rig.run(5000)
        self.assertIn(rig.state, ("OFF", "FAULT"), (what, rig.ctl.events[-4:]))


class NoStartByItselfAgain(Base):
    def test_after_a_typed_release(self):
        for state in ("READY", "HOLDING"):
            rig = glove()
            if state == "HOLDING":
                rig.squeeze(6.0)
                rig.run_to("HOLDING")
            rig.type("release")
            rig.run_to("OFF")
            self.assertStaysDown(rig, state)
            rig.squeezes(3)                          # but a person can
            self.assertEqual(rig.state, "READY")

    def test_after_a_release_asked_for_before_the_first_start(self):
        rig = Rig(**FULL)
        rig.run(300)
        rig.type("release")
        rig.run_to("OFF")
        self.assertStaysDown(rig)

    def test_after_a_hold_that_was_too_long(self):
        rig = glove(HOLD_WARN_MS=5000, HOLD_GRACE_MS=3000)
        rig.squeeze(6.0)
        rig.run_to("HOLDING")
        rig.run_to("RELEASING", 12000)
        rig.run_to("OFF")
        self.assertStaysDown(rig)

    def test_after_the_battery_got_low(self):
        rig = glove()
        rig.squeeze(6.0)
        rig.run_to("HOLDING")
        rig.hw.battery_ocv = 6.88
        rig.run_to("OFF", 30000)
        rig.hw.battery_ocv = 8.2
        self.assertStaysDown(rig)

    def test_after_a_watchdog_reset(self):
        rig = glove()
        rig.hw.delay_ms = 10 ** 6
        rig.trip()
        rig.hw.delay_ms = 0
        self.assertEqual(rig.ctl.fault_name, "WATCHDOG_RESET")
        self.assertStaysDown(rig)
        self.assertEqual(rig.state, "FAULT")
        rig.type("reset")                            # the reset alone starts nothing
        self.assertEqual(rig.state, "OFF")
        self.assertStaysDown(rig)

    def test_after_an_error_in_the_program(self):
        for before_start in (True, False):
            rig = Rig(**FULL)
            rig.run(300 if before_start else 4000)
            rig.hw.raise_in = "read_sensors"
            rig.run(100)
            rig.hw.raise_in = None
            self.assertEqual(rig.ctl.fault_name, "EXCEPTION")
            self.assertStaysDown(rig, before_start)
            rig.type("reset")
            self.assertStaysDown(rig, before_start)

    def test_after_bench_mode(self):
        rig = Rig(**FULL)
        rig.run(300)
        rig.type("bench 1")
        rig.type("off")
        self.assertStaysDown(rig)

    def test_switching_off_and_on_clears_a_fault(self):
        rig = glove()
        rig.hw.nfault_low = True
        rig.squeeze(6.0)
        rig.run_to("FAULT")
        rig.hw.nfault_low = False
        self.assertStaysDown(rig)
        rig.power_cycle()
        self.assertEqual(rig.state, "OFF")
        rig.run(3000)
        self.assertEqual(rig.state, "READY")


class LettingGoWithoutAButton(Base):
    def test_from_every_state(self):
        for coupling in (0.03, 0.4, 0.7):
            for ratio in (0.6, 1.4):
                for newtons in (4.0, 8.0, 12.0):
                    for moment in (0, 50, 300, 700, None):
                        rig = glove(ratio, coupling)
                        rig.squeeze(newtons)
                        if moment is None:
                            rig.run_to("HOLDING")
                            rig.run(3000)
                        else:                        # in the middle of a pull
                            rig.run(9000, lambda: any(rig.ctl.touching))
                            rig.run(moment)
                        rig.open_hand()
                        what = (coupling, ratio, newtons, moment)
                        if rig.c.RATCHET:            # a loaded pawl can need another try
                            self.assertFreed(rig, 20000, what)
                            continue
                        self.assertFreed(rig, 4000, what)
                        self.assertTrue(rig.run(9000, lambda: rig.state == "READY"), what)

    def test_relaxed_for_a_while_and_then_opened(self):
        for coupling in (0.03, 0.7):
            for newtons in (6.0, 12.0):
                rig = glove(1.0, coupling)
                rig.squeeze(newtons)
                rig.run_to("HOLDING")
                for k in range(60):                  # ease off slowly
                    rig.squeeze(newtons + (3.0 - newtons) * k / 60)
                    rig.run(40)
                rig.run(3500)            # (time to let go, feel again and help again)
                self.assertIn(rig.state, ("HOLDING", "CLOSING"), (coupling, newtons))
                rig.open_hand()
                self.assertFreed(rig, 4000, (coupling, newtons))

    @with_ratchet
    def test_a_failed_release(self):
        rig = glove()
        rig.squeeze(8.0)
        rig.run_to("HOLDING")
        rig.hw.load_n = [30.0] * 4
        rig.open_hand()
        rig.run_to("FAULT")
        rig.run(rig.c.RETRY_FOR_MS + 15000)
        self.assertTrue(rig.said("stopped trying"))
        rig.hw.load_n = [0.0] * 4                    # set down, long afterwards
        squeeze_and_open(rig)
        self.assertFreed(rig)

    def test_power_cut_in_a_hold(self):
        for coupling in (0.03, 0.4, 0.7):
            for still_squeezing in (False, True):
                rig = glove(1.0, coupling)
                rig.squeeze(8.0)
                rig.run_to("HOLDING")
                if not still_squeezing:
                    rig.open_hand()
                rig.power_cycle()
                rig.run(3000)
                self.assertGreater(min(added(rig)), 5.0)
                self.assertEqual(rig.state, "OFF")   # not relaxed: no start
                rig.open_hand()
                rig.run(500)
                squeeze_and_open(rig, 8.0)
                self.assertFreed(rig, 5000, (coupling, still_squeezing))

    def test_nothing_moves_when_an_open_hand_holds_nothing(self):
        # Just after power-on nobody knows whether a line is locked. If no band
        # feels anything, opening the hand asks for nothing.
        for eased_to in (0.0, 1.5, 3.0):             # ...or only eases off
            rig = Rig(**FULL)
            for _ in range(2):
                rig.squeeze(8.0)
                rig.run(800)
                rig.squeeze(eased_to)
                rig.run(1700)
            self.assertEqual(rig.hw.on_ms, [0] * 4, eased_to)

    def test_a_hand_that_goes_on_squeezing_is_not_a_jam(self):
        for newtons in (6.0, 12.0):
            rig = glove(1.2, 0.4)
            rig.squeeze(newtons)
            rig.run_to("HOLDING")
            rig.type("release")
            self.assertFreed(rig)
            rig.run_to("OFF")
            self.assertIsNone(rig.ctl.fault_name)

    def test_a_hard_squeeze_that_reads_high_is_not_a_jam_but_a_tight_line_is(self):
        # The hand turned a little, so its squeeze now reads 18 % higher at the
        # bands than the program learned. The lines are back: that is not a jam.
        rig = glove(1.0, 0.0)
        rig.squeeze(18.0)
        rig.run_to("HOLDING")
        rig.hw.own_ratio = [1.18] * 4
        rig.type("release")
        self.assertFreed(rig)
        rig.run_to("OFF")
        self.assertIsNone(rig.ctl.fault_name)
        # The same squeeze with a line that is still tight must not pass for free.
        rig.ctl.senses.tip = [18.0] * 4
        rig.ctl.own.ratio = [1.0] * 4
        for extra, free in ((3.0, True), (8.0, False)):
            rig.ctl.senses.palm = [18.0, 18.0, 18.0 + extra, 18.0]
            self.assertEqual(rig.ctl.hand_explains_it(), free, extra)

    def test_a_lock_that_the_squeezing_hand_hid(self):
        # The line has not come back, but the hand explains what the band feels.
        rig = glove()
        rig.squeeze(8.0)
        rig.run_to("HOLDING")
        rig.type("release")
        rig.run_to("OFF")
        rig.hw.wound_mm = [mm + 2.5 for mm in rig.hw.object_mm]
        rig.run(2000)
        self.assertGreater(min(added(rig)), 4.0)
        rig.open_hand()
        self.assertFreed(rig)

    def test_a_reflex_squeeze_does_not_let_go(self):
        for coupling in (0.03, 0.7):
            for newtons in (4.0, 8.0, 12.0):
                for ms in (100, 700):
                    rig = glove(1.0, coupling)
                    rig.squeeze(newtons)
                    rig.run_to("HOLDING")
                    rig.run(1500)
                    rig.squeeze(2 * newtons)
                    rig.run(ms)
                    rig.squeeze(newtons)
                    rig.run(5000)
                    self.assertEqual(rig.state, "HOLDING", (coupling, newtons, ms))


class ForceOnTop(Base):
    """The motors add to the wearer's own squeeze."""

    def hold(self, newtons, ratio=1.0, coupling=0.03, rise_ms=0, **changes):
        rig = glove(ratio, coupling, **changes)
        began = rig.hw.time_ms
        rng = random.Random(1)

        def hand():
            share = min(1.0, (rig.hw.time_ms - began) / rise_ms) if rise_ms else 1.0
            rig.hw.press = [newtons * share * rng.uniform(0.97, 1.03) for _ in range(4)]
        rig.watch = hand
        rig.run_to("HOLDING")
        rig.run(4500)                          # (one more pull may follow, up to STALL_MAX_MS)
        self.assertEqual(rig.state, "HOLDING")
        return rig

    def test_added_force_does_not_fall_as_the_squeeze_gets_harder(self):
        rig_max = glove(1.0).c.FORCE_MAX_N
        for ratio in (0.6, 1.0, 1.4):
            for coupling in (0.03, 0.5, 1.0):
                before = 0.0
                for newtons in (3.0, 6.0, 9.0, 12.0):
                    got = added(self.hold(newtons, ratio, coupling))
                    self.assertGreater(min(got), before - 0.6, (ratio, coupling, newtons))
                    before = min(got)
                    wanted = min(rig_max, 0.5 * newtons * (1 + ratio))
                    if newtons > 3.0:                # (a band feels nothing under 1.5 N)
                        self.assertGreater(min(got), wanted - 1.8, (ratio, coupling, newtons))
                    self.assertLess(max(got), wanted + 1.0, (ratio, coupling, newtons))

    def test_never_adds_more_than_FORCE_MAX_N(self):
        for most in (4.0, 12.0):
            for ratio in (0.6, 1.0, 1.4):
                for coupling in (0.03, 0.5, 1.0):
                    rig = self.hold(12.0, ratio, coupling, FORCE_MAX_N=most)
                    rig.run(5000)
                    self.assertLess(max(added(rig)), most + 0.3, (most, ratio, coupling))

    def test_a_slow_squeeze_gets_help_too(self):
        for rise_ms in (300, 1000, 2000):
            for newtons in (6.0, 12.0):
                got = added(self.hold(newtons, 1.0, 0.3, rise_ms))
                self.assertGreater(min(got), 0.7 * min(12.0, 0.5 * 2 * newtons),
                                   (rise_ms, newtons, got))

    def test_a_wrong_ratio_does_not_matter_much(self):
        # The hand changes its shape while the motors wind: its bands feel more
        # or less for the same fingertip force than they did at first.
        for newtons in (4.0, 8.0, 12.0):
            for factor in (0.7, 1.3):
                rig = glove()
                rig.squeeze(newtons)
                self.assertTrue(rig.run(9000, lambda: any(rig.ctl.touching)))
                rig.hw.own_ratio = [factor] * 4
                rig.run_to("HOLDING")
                wanted = min(rig.c.FORCE_MAX_N, 0.5 * 2 * newtons)
                self.assertLess(max(added(rig)), 1.25 * wanted + 1.5, (newtons, factor))
                if newtons > 4.0:
                    self.assertGreater(min(added(rig)), 0.5 * wanted, (newtons, factor))

    def test_no_runaway(self):
        # The lines press the fingertips as hard as the bands. A steady hand may
        # get one more pull after the first, within the motors' own limit for
        # that squeeze, and then nothing more, whatever TIP_FROM_LINE says.
        for setting in (0.05, 0.7, 1.0):
            for coupling in (0.7, 1.0):
                rig = self.hold(4.0, 1.0, coupling, TIP_FROM_LINE=setting)
                rig.run(5000)
                first = added(rig)
                self.assertLess(max(first), 6.0, (setting, coupling))
                rig.run(20000)
                self.assertLessEqual(sum("tighten" in e for e in rig.ctl.events), 1)
                self.assertEqual(added(rig), first)

    def test_squeezing_and_relaxing_does_not_wind_it_up(self):
        rig = self.hold(4.0, 1.0, 0.5)
        rig.watch = None
        first = max(added(rig))
        for _ in range(15):
            rig.squeeze(2.8)
            rig.run(700)
            rig.squeeze(4.0)
            rig.run(700)
        self.assertLess(max(added(rig)), first + 0.5)

    def test_easing_during_the_pull_stops_the_motors_at_once(self):
        rig = glove(1.0, 0.1)
        rig.squeeze(10.0)
        self.assertTrue(rig.run(9000, lambda: all(rig.ctl.touching)))
        self.assertEqual(rig.state, "CLOSING")
        rig.squeeze(4.5)                             # under 60 %, but still a grip
        self.assertTrue(rig.run(100, lambda: rig.ctl.dropped and rig.all_off()))

    def test_harder_during_the_pull_is_made_up_for(self):
        for coupling in (0.03, 0.5):
            for newtons, least in ((4.0, 2.6), (6.0, 3.9), (8.0, 3.3)):
                rig = glove(1.0, coupling)
                rig.squeeze(newtons)
                self.assertTrue(rig.run(9000, lambda: any(rig.ctl.touching)))
                rig.squeeze(12.0)
                rig.run(9000)
                self.assertGreater(sum(added(rig)) / 4, least, (coupling, newtons))

    def test_a_settling_ratchet_is_not_made_up_for(self):
        for newtons in (4.0, 6.0, 8.0):
            rig = Rig(backdrivable=True, **FULL)     # the line slips back a tooth
            rig.go_holding(newtons)
            rig.run(5000)
            self.assertFalse(rig.said("tighten"), (newtons, rig.ctl.events[-3:]))

    def test_total_force_on_a_band_is_capped(self):
        rig = glove(1.6, TOTAL_MAX_N=30.0)
        rig.squeeze(14.0)                            # 22 N of the wearer's own
        rig.run_to("HOLDING")
        self.assertLess(max(rig.hw.palm_force(i) for i in range(4)), rig.c.TOTAL_MAX_N + 1.0)
        rig = glove(1.0, TOTAL_MAX_N=30.0)
        rig.squeeze(32.0)                            # already over the cap: no pull
        rig.run(8000)
        self.assertLess(max(added(rig)), 0.5)

    def test_a_hard_squeeze_still_gets_help(self):
        for newtons in (25.0, 40.0, 60.0):
            rig = glove(1.0)
            rig.squeeze(newtons)
            rig.run_to("HOLDING")
            self.assertIsNone(rig.ctl.fault_name)
            self.assertGreater(min(added(rig)), rig.c.FORCE_MAX_N - 2.0, newtons)

    def test_a_hidden_line_still_meets_the_stall_limit(self):
        # Line, band and fingertip rise together, so it looks like a squeeze that
        # goes on growing. The motors must not push for long because of that.
        rig = glove(1.0, 1.0, SETTLED_N=0.001)
        rig.hw.object_mm = [3.0] * 4
        rig.squeeze(8.0)
        rig.run(12000)
        self.assertLessEqual(max(rig.hw.on_ms), rig.c.LEARN_MAX_MS + rig.c.STALL_MAX_MS + 200)


if __name__ == "__main__":
    unittest.main()
