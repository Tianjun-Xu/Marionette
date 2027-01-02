"""The glove's help follows the wearer: a share of the squeeze, never a fixed force.

A light squeeze must stay light. Easing off must ease the lines too, and a touch too light to
need help gets none.
"""

import unittest

from sim import Rig, FULL_WIRING, settings
import settings_check


def glove(where="xxxx", **changes):
    """`where`, for each finger: b = band only, t = fingertip only, x = both."""
    rig = Rig(**dict(FULL_WIRING, RATCHET=False, **changes))
    for i, w in enumerate(where):
        rig.hw.own_ratio[i] = 0.0 if w == "t" else 1.0
        rig.hw.tip_share[i] = 0.0 if w == "b" else 1.0
        rig.hw.line_on_tip[i] = 1.0 if w == "t" else 0.0
    return rig


def added(rig):
    return sum(rig.hw.added(i) for i in range(4))


def own(rig, where="xxxx"):
    return sum(p * (2 if w == "x" else 1) for p, w in zip(rig.hw.press, where))


def helps(rig, newtons):
    rig.make_ready()
    rig.squeeze(newtons)
    rig.run_to("HOLDING")
    rig.run(3000)
    return rig


class Share(unittest.TestCase):
    def test_a_light_squeeze_stays_light(self):
        for where in ("xxxx", "bbbb", "tttt", "bxxt"):
            for newtons in (4.5, 6.0, 9.0, 14.0, 20.0, 30.0):
                rig = helps(glove(where), newtons)
                times = 1 + added(rig) / own(rig, where)
                self.assertLess(times, 1.75, (where, newtons))
                wanted = min(rig.c.FORCE_MAX_N, rig.c.HELP_SHARE * own(rig, where) / 4)
                self.assertGreater(added(rig), 0.7 * 4 * wanted, (where, newtons))

    def test_a_firmer_squeeze_gets_more_help_up_to_the_most(self):
        before = 0.0
        for newtons in (3.0, 5.0, 8.0, 12.0):
            got = added(helps(glove(), newtons))
            self.assertGreater(got, before + 3.0, newtons)
            before = got
        self.assertLess(added(helps(glove(), 40.0)), 4 * 12.0 + 3.0)

    def test_the_share_can_be_set(self):
        half, whole = (added(helps(glove(HELP_SHARE=s, HELP_FROM_N=8.0), 6.0)) for s in (0.5, 1.0))
        self.assertGreater(whole, 1.6 * half)

    def test_a_touch_gets_no_help(self):
        rig = glove()
        rig.make_ready()
        rig.squeeze(1.8)                       # a grip, but under HELP_FROM_N
        rig.hw.first_on_ms = None
        rig.run(8000)
        self.assertEqual(rig.state, "READY")
        self.assertIsNone(rig.hw.first_on_ms)
        rig.squeeze(6.0)
        rig.run_to("HOLDING")

    def test_one_false_reading_cannot_ask_for_much(self):
        rig = glove()
        rig.make_ready()
        rig.squeeze(3.0)
        rig.hw.press[1] = 40.0
        rig.run_to("HOLDING")
        self.assertLess(max(rig.hw.added(i) for i in range(4)), 0.5 * (3 * 6 + 12) / 4 + 2.0)


class Ease(unittest.TestCase):
    def test_easing_off_eases_the_lines(self):
        for where in ("xxxx", "bbbb", "tttt", "bxxt"):
            for start, end in ((12.0, 7.0), (20.0, 8.0 if where == "xxxx" else 10.5), (9.0, 5.5)):
                rig = helps(glove(where), start)
                before = added(rig)
                rig.squeeze(end)
                rig.run(5000)
                self.assertEqual(rig.state, "HOLDING", (where, start, end, rig.ctl.events[-3:]))
                self.assertTrue(rig.said("you eased off"), (where, start, end))
                self.assertLess(added(rig), 0.85 * before, (where, start, end))
                self.assertLess(1 + added(rig) / own(rig, where), 1.85, (where, start, end))
                self.assertGreater(min(rig.hw.tension(i) for i in range(4)), 1.0, (where, start, end))

    def test_easing_to_much_less_lets_go_and_feels_again(self):
        # What is left of a firm squeeze can't be told from an open hand.
        for where in ("xxxx", "bbbb", "tttt", "bxxt"):
            light = 1.0 if where == "xxxx" else 2.0
            for end, helped in ((light, False), (5.0, True)):
                rig = helps(glove(where), 14.0)
                rig.squeeze(end)
                self.assertTrue(rig.run(6000, lambda: added(rig) < 0.5), (where, end, rig.ctl.events[-3:]))
                rig.run(12000)
                self.assertEqual(rig.state, "HOLDING" if helped else "READY", (where, end, rig.ctl.events[-3:]))
                self.assertLess(1 + added(rig) / own(rig, where), 1.85, (where, end))
                rig.open_hand()
                self.assertTrue(rig.run(4000, lambda: added(rig) < 0.5), (where, end))

    def test_a_hand_that_eases_to_almost_nothing_and_opens_is_free(self):
        for coupling in (0.3, 0.45, 0.6, 0.7):          # how much the line presses the fingertips
            for end in (0.3, 0.7, 1.0, 1.5, 2.0, 3.0, 4.0):
                for wait in (400, 1500, 3000, 6000):
                    rig = glove()
                    rig.hw.tip_from_line = coupling
                    helps(rig, 8.0)
                    rig.squeeze(end)
                    rig.run(wait)
                    rig.open_hand()
                    self.assertTrue(rig.run(5000, lambda: added(rig) < 0.5),
                                    (coupling, end, wait, rig.ctl.events[-3:]))

    def test_a_little_or_a_moment_is_no_reason(self):
        rig = helps(glove(), 10.0)
        before = added(rig)
        rig.squeeze(8.0)
        rig.run(8000)
        rig.squeeze(6.0)
        rig.run(700)
        rig.squeeze(10.0)
        rig.run(4000)
        self.assertFalse(rig.said("you eased off"))
        self.assertGreater(added(rig), before - 0.5)

    def test_squeezing_again_brings_the_help_back(self):
        rig = helps(glove(), 11.0)
        full = added(rig)
        for _ in range(4):
            rig.squeeze(6.0)
            rig.run(5000)
            self.assertLess(added(rig), 0.75 * full)
            rig.squeeze(11.0)
            rig.run(6000)
            self.assertEqual(rig.state, "HOLDING")
            self.assertGreater(added(rig), 0.8 * full)
            self.assertLess(added(rig), 1.15 * full)

    def test_the_motors_only_pay_out_gently_and_briefly(self):
        for where in ("xxxx", "bbbb"):
            rig = helps(glove(where), 20.0)
            seen = []
            rig.watch = lambda: rig.ctl.easing and seen.append((min(rig.hw.duties), max(rig.hw.duties)))
            rig.squeeze(8.0 if where == "xxxx" else 10.5)
            rig.run(5000)
            self.assertTrue(seen)
            self.assertGreaterEqual(min(s[0] for s in seen), -rig.c.EASE_DUTY - 0.001)
            self.assertEqual(max(s[1] for s in seen), 0.0)
            self.assertLessEqual(len(seen) * rig.c.LOOP_MS, 2 * rig.c.EASE_MAX_MS)

    def test_a_line_that_does_not_give_ends_at_the_time_limit(self):
        rig = helps(glove(), 12.0)
        rig.hw.stiffness = 0.0                 # the band feels no difference
        rig.hw.load_n = [30.0] * 4
        rig.squeeze(6.0)
        self.assertTrue(rig.run(4000, lambda: rig.ctl.easing))
        self.assertTrue(rig.run(rig.c.EASE_MAX_MS + 300, lambda: not rig.ctl.easing))
        self.assertTrue(rig.all_off())

    def test_opening_the_hand_while_it_eases_lets_go(self):
        for where in ("xxxx", "bbbb", "tttt"):
            rig = helps(glove(where), 14.0)
            rig.squeeze(8.0)
            self.assertTrue(rig.run(4000, lambda: rig.ctl.easing), where)
            rig.open_hand()
            self.assertTrue(rig.run(4000, lambda: max(rig.hw.tension(i) for i in range(4)) < 1.0), where)
            self.assertTrue(rig.run(3000, lambda: rig.state == "READY"), where)

    def test_a_hand_that_opens_slowly_while_it_eases(self):
        for where in ("xxxx", "bbbb", "tttt", "bxxt"):
            for open_ms in (0, 100, 150, 200, 300, 400, 600, 900, 1500):
                for wait in (0, 60, 130, 300):
                    rig = helps(glove(where), 14.0)
                    rig.squeeze(8.0)
                    self.assertTrue(rig.run(4000, lambda: rig.ctl.easing), where)
                    rig.run(wait)
                    began = rig.hw.time_ms

                    def opening():
                        rig.hw.press = [8.0 * max(0.0, 1 - (rig.hw.time_ms - began) / max(open_ms, 1))] * 4
                    rig.watch = opening
                    self.assertTrue(rig.run(6000, lambda: max(rig.hw.tension(i) for i in range(4)) < 1.0),
                                    (where, open_ms, wait, rig.ctl.events[-3:], [rig.hw.tension(i) for i in range(4)]))

    def test_a_line_that_comes_loose_late_makes_it_feel_again(self):
        # Friction in the housing can hold a line back at first. Then the band loses force
        # while the motors stand still, as if the hand opened.
        for where in ("xxxx", "bbbb"):
            rig = helps(glove(where), 14.0)
            rig.squeeze(7.0)
            self.assertTrue(rig.run(4000, lambda: rig.ctl.easing), where)
            began, was = rig.hw.time_ms, list(rig.hw.wound_mm)

            def loose():
                if rig.ctl.easing:
                    for i in range(4):
                        rig.hw.wound_mm[i] = was[i] - 2.0 * (rig.hw.time_ms - began) / 300
            rig.watch = loose
            self.assertTrue(rig.run(3000, lambda: rig.said("feel your squeeze again")), (where, rig.ctl.events[-3:]))
            rig.watch = None
            self.assertTrue(rig.run(20000, lambda: rig.state == "HOLDING"), (where, rig.ctl.events[-3:]))
            rig.run(3000)
            self.assertEqual(rig.state, "HOLDING")
            self.assertTrue(1.25 < 1 + added(rig) / own(rig, where) < 1.75, (where, added(rig)))
            rig.open_hand()
            self.assertTrue(rig.run(4000, lambda: max(rig.hw.tension(i) for i in range(4)) < 1.0), where)
            self.assertTrue(rig.run(3000, lambda: rig.state == "READY"), where)

    def test_a_squeeze_that_moves_to_the_bands_is_no_failed_release(self):
        rig = helps(glove(), 14.0)
        rig.squeeze(8.0)
        self.assertTrue(rig.run(4000, lambda: rig.ctl.easing))
        rig.ctl.ease_lost = [99.0] * 4
        self.assertTrue(rig.run(500, lambda: rig.state == "RELEASING"))
        began = rig.hw.time_ms

        def move():                            # until the bands feel 10 N and the fingertips 2 N
            part = min(1.0, (rig.hw.time_ms - began) / 1500)
            rig.squeeze(6.0 - 4.0 * part)
            rig.hw.own_ratio = [(6.0 + 4.0 * part) / (6.0 - 4.0 * part)] * 4
        rig.watch = move
        self.assertTrue(rig.run(9000, lambda: rig.state == "READY"), rig.ctl.events[-3:])
        self.assertIsNone(rig.ctl.fault_name)
        rig.run(5000)
        self.assertEqual(rig.state, "READY")
        self.assertLess(added(rig), 0.5)
        rig.watch = None
        rig.open_hand()
        rig.hw.own_ratio = [1.0] * 4
        rig.run(6000)
        rig.squeeze(8.0)
        rig.run_to("HOLDING")

    def test_squeezing_harder_while_it_feels_again_is_no_fault(self):
        # The bands feel more and more, and the fingertips don't explain it.
        for bands, takes in ((14.0, 400), (18.0, 800), (24.0, 800), (24.0, 200)):
            rig = helps(glove(), 14.0)
            rig.squeeze(8.0)
            self.assertTrue(rig.run(4000, lambda: rig.ctl.easing))
            rig.ctl.ease_lost = [99.0] * 4
            self.assertTrue(rig.run(500, lambda: rig.state == "RELEASING"))
            began = rig.hw.time_ms

            def move():
                part = min(1.0, (rig.hw.time_ms - began) / takes)
                rig.squeeze(6.0 - 4.0 * part)
                rig.hw.own_ratio = [(6.0 + (bands - 6.0) * part) / (6.0 - 4.0 * part)] * 4
            rig.watch = move
            self.assertTrue(rig.run(9000, lambda: rig.state == "READY"), (bands, takes, rig.ctl.events[-3:]))
            self.assertIsNone(rig.ctl.fault_name)
            self.assertLess(added(rig), 0.5)
            rig.watch = None
            rig.open_hand()
            rig.hw.own_ratio = [1.0] * 4
            rig.run(6000)
            rig.squeeze(8.0)
            rig.run_to("HOLDING")

    def test_feeling_again_never_grips_an_open_hand(self):
        for when in (0, 200, 600, 1200, 2500, 4000):
            rig = helps(glove("bbbb"), 14.0)
            rig.squeeze(8.0)
            self.assertTrue(rig.run(4000, lambda: rig.ctl.easing))
            rig.ctl.ease_lost = [99.0] * 4
            self.assertTrue(rig.run(500, lambda: rig.state == "RELEASING"))
            rig.run(when)
            rig.open_hand()
            rig.run(5000)
            self.assertEqual(rig.state, "READY", (when, rig.ctl.events[-4:]))
            self.assertLess(max(rig.hw.tension(i) for i in range(4)), 0.5, when)
            clicks = len(rig.ctl.events)
            rig.run(10000)
            self.assertEqual(len(rig.ctl.events), clicks, when)

    def test_opening_the_hand_after_it_has_eased_lets_go(self):
        for end in (6.5, 8.0):
            rig = helps(glove(), 14.0)
            rig.squeeze(end)
            rig.run(5000)
            self.assertTrue(rig.said("you eased off"))
            rig.open_hand()
            self.assertTrue(rig.run(4000, lambda: max(rig.hw.tension(i) for i in range(4)) < 1.0), end)

    def test_many_eases_lose_no_line(self):
        rig = helps(glove(), 12.0)
        for _ in range(8):
            rig.squeeze(5.5)
            rig.run(3500)
            rig.squeeze(12.0)
            rig.run(4500)
        rig.open_hand()
        rig.run(6000)
        self.assertEqual(rig.state, "READY", rig.ctl.events[-4:])
        self.assertLess(max(rig.hw.tension(i) for i in range(4)), 0.5)
        self.assertGreater(min(rig.hw.wound_mm), -14.0)

    def test_a_fault_while_it_eases(self):
        for kind in ("short", "supply"):
            rig = helps(glove(), 14.0)
            rig.squeeze(6.0)
            self.assertTrue(rig.run(4000, lambda: rig.ctl.easing))
            if kind == "short":
                rig.hw.sensor_fault[1] = "short"
                self.assertTrue(rig.run(6000, lambda: rig.state == "FAULT"), rig.ctl.events[-3:])
                self.assertLess(max(rig.hw.tension(i) for i in range(4)), 1.0)
            else:
                rig.hw.supply_on, rig.hw.tab_slack_mm = False, 14.0        # the red lever
                rig.run(200)
                self.assertEqual(rig.state, "FAULT")
                self.assertTrue(rig.all_off())
            self.assertFalse(rig.ctl.easing)

    def test_a_slip_after_easing_is_pulled_back_only_to_the_eased_force(self):
        rig = helps(glove(), 16.0)
        full = added(rig)
        rig.squeeze(7.0)
        rig.run(5000)
        eased = added(rig)
        for i in range(4):
            rig.hw.wound_mm[i] -= 2.0
        rig.run(5000)
        self.assertTrue(rig.said("slipped"))
        self.assertGreater(added(rig), eased - 4.0)
        self.assertLess(added(rig), (eased + full) / 2)

    def test_a_ratchet_cannot_be_eased(self):
        rig = Rig(**dict(FULL_WIRING, RATCHET=True))
        rig.go_holding(12.0)
        rig.squeeze(6.0)
        rig.run(5000)
        self.assertFalse(rig.said("you eased off"))


class Settings(unittest.TestCase):
    def test_impossible_settings_are_refused(self):
        for changes in (dict(HELP_SHARE=1.2), dict(HELP_SHARE=0.3), dict(HELP_FROM_N=2.0),
                        dict(EASE_BELOW=0.95), dict(EASE_BELOW=0.3), dict(EASE_DUTY=0.7), dict(EASE_MAX_MS=9000), dict(EASE_PHASE_MS=500),
                        dict(EASE_FALL_N_PER_S=90.0), dict(EASE_OPENS=0.8)):
            self.assertTrue(settings_check.find_problems(settings(**changes)), changes)


class Doubt(unittest.TestCase):
    """What the glove does when it can't tell whether the hand has opened: it lets go, and
    helps again only if the wearer shows that they still want it."""

    def pulling(self, newtons=10.0, coupling=0.66, more=900, **changes):
        """In the middle of a pull, with every line tight."""
        rig = glove(**changes)
        rig.hw.tip_from_line = coupling
        rig.make_ready()
        rig.squeeze(newtons)
        rig.run_to("CLOSING")
        self.assertTrue(rig.run(6000, lambda: all(rig.ctl.touching)))
        rig.run(more)
        self.assertEqual(rig.state, "CLOSING")
        return rig

    def test_an_object_that_settles_just_after_the_hand_opened(self):
        for loads in ((3.1, 11.7, 0.0, 8.9), (12.0, 12.0, 0.0, 0.0), (6.0, 6.0, 6.0, 6.0), (16.0,) * 4):
            rig = self.pulling()
            rig.open_hand()
            rig.run(300)
            rig.hw.own_palm = [0.45 * n for n in loads]
            rig.hw.tip_push = [0.3 * n for n in loads]
            self.assertTrue(rig.run(3500, lambda: added(rig) < 0.5), (loads, rig.ctl.events[-3:]))
            rig.run(10000)                      # the object alone must not start another grip
            self.assertEqual((rig.state, rig.ctl.grips), ("READY", 1), (loads, rig.ctl.events[-3:]))

    def test_a_short_dip_in_a_pull_is_no_reason(self):
        rig = self.pulling()
        rig.open_hand()
        rig.run(120)
        rig.squeeze(10.0)
        rig.run(8000)
        self.assertEqual((rig.state, rig.ctl.grips), ("HOLDING", 1), rig.ctl.events[-3:])

    def test_squeezing_again_brings_help_after_a_dip_in_the_pull(self):
        rig = self.pulling(more=100)
        rig.squeeze(2.0)
        self.assertTrue(rig.run(5000, lambda: rig.state == "READY"), rig.ctl.events[-3:])
        self.assertTrue(rig.said("feel your squeeze again"), rig.ctl.events[-3:])
        rig.run(4000)                           # still 2 N: that may be an object
        self.assertEqual((rig.state, rig.ctl.grips), ("READY", 1))
        rig.squeeze(10.0)
        rig.run_to("HOLDING")
        self.assertEqual(rig.ctl.grips, 2)

    def test_a_steady_rest_of_the_squeeze_is_no_new_one(self):
        # Over a third of the squeeze is left, but it doesn't grow: also an object could do that.
        rig = self.pulling(more=100)
        rig.hw.own_palm = [14.0, 14.0, 0.0, 0.0]
        rig.hw.tip_push = [5.0, 5.0, 0.0, 0.0]
        rig.open_hand()
        self.assertTrue(rig.run(4000, lambda: added(rig) < 0.5), rig.ctl.events[-3:])
        rig.run(10000)
        self.assertEqual((rig.state, rig.ctl.grips), ("READY", 1), rig.ctl.events[-3:])

    def test_one_finger_that_shows_far_too_much_hides_no_open_hand(self):
        for k in range(4):
            for state in ("CLOSING", "HOLDING"):
                rig = self.pulling(12.0)
                if state == "HOLDING":
                    rig.run_to("HOLDING")
                    rig.run(2000)
                rig.open_hand()
                rig.hw.tip_push = [1.5] * 4     # the object still touches the other three
                rig.hw.tip_push[k] = 16.0
                self.assertTrue(rig.run(4000, lambda: added(rig) < 0.5), (k, state, rig.ctl.events[-3:]))

    def test_a_squeeze_that_has_become_too_light_for_help_gets_none(self):
        # It fades while the lines get tight, so part of their push is taken for the hand's.
        for coupling in (0.3, 0.45, 0.66):
            for start, end, fade in ((3.0, 1.0, 1500), (3.0, 0.5, 3000), (4.0, 0.5, 3000), (4.0, 1.5, 3000)):
                for band in (0.5, 1.0):
                    rig = glove()
                    rig.hw.tip_from_line = coupling
                    rig.hw.own_ratio = [band] * 4
                    rig.make_ready()
                    rig.squeeze(start)
                    rig.run_to("CLOSING")
                    rig.run(900)
                    for k in range(fade // 50):
                        rig.squeeze(start + (end - start) * k * 50 / fade)
                        rig.run(50)
                    rig.run(1500)
                    rig.open_hand()
                    self.assertTrue(rig.run(4000, lambda: added(rig) < 0.5),
                                    (coupling, start, end, fade, band, rig.ctl.events[-3:]))

    def test_quick_squeezes_during_the_pull_hide_no_open_hand(self):
        # A finger judged by its whole push feels the line twice: at the band and at the fingertip.
        for where in ("bxxb", "bbxb"):
            for newtons, pull in ((9.5, 3600), (12.0, 4700)):
                for quick in ((7.6, 2.0, 3.8, 0.0, 8.0), (7.0, 3.0, 7.0, 3.0, 7.0)):
                    rig = glove()
                    rig.hw.own_ratio = [0.46 if w == "b" else 1.1 for w in where]
                    rig.hw.tip_from_line = 0.66
                    rig.hw.object_mm = [12.0, 24.0, 21.0, 12.0]
                    rig.make_ready()
                    rig.squeeze(newtons)
                    rig.run_to("CLOSING")
                    rig.run(pull)
                    for press in quick:
                        rig.squeeze(press)
                        rig.run(300)
                    rig.open_hand()
                    self.assertTrue(rig.run(3000, lambda: added(rig) < 0.5),
                                    (where, newtons, pull, quick, rig.ctl.events[-3:]))

    def test_no_motor_starts_while_the_loop_is_late(self):
        rig = glove()
        rig.run(200)
        rig.hw.delay_ms = 100
        rig.run(400)
        rig.hw.first_on_ms = None
        rig.type("release", 600)
        self.assertIsNone(rig.hw.first_on_ms)
        self.assertTrue(rig.said("the loop is slow"))
        rig.hw.delay_ms = 0
        rig.run(200)
        rig.type("release", 600)
        self.assertIsNotNone(rig.hw.first_on_ms)


if __name__ == "__main__":
    unittest.main()
