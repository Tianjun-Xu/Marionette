"""Fingers that press with only the band or only the fingertip.

Found with a simulated hand (analysis/grip-sim): a handle deep in the hand presses the
bands and not the fingertips, a thick one the other way round, and while a line pulls
the force can move from one to the other.
"""

import unittest

from sim import Rig, FULL_WIRING


def glove(where, **changes):
    """`where`, for each finger: b = band only, t = fingertip only, x = both."""
    rig = Rig(**dict(FULL_WIRING, RATCHET=False, **changes))
    for i, w in enumerate(where):
        rig.hw.own_ratio[i] = 0.0 if w == "t" else 1.0
        rig.hw.tip_share[i] = 0.0 if w == "b" else 1.0
        rig.hw.line_on_tip[i] = 1.0 if w == "t" else 0.0
    return rig


def added(rig):
    return [rig.hw.added(i) for i in range(4)]


HANDS = ("bbbb", "tttt", "bbtt", "ttbb", "bxxt", "btbt", "xbbb", "tttx")


class WholePush(unittest.TestCase):
    def test_every_way_to_hold_starts_and_gets_help(self):
        for where in HANDS:
            for newtons in (5.0, 10.0, 30.0):
                rig = glove(where)
                rig.make_ready()
                rig.squeeze(newtons)
                rig.run_to("HOLDING")
                own = [newtons * (2 if w == "x" else 1) for w in where]
                wanted = min(rig.c.FORCE_MAX_N, rig.c.HELP_SHARE * sum(own) / 4)
                self.assertGreater(min(added(rig)), 0.6 * wanted, (where, newtons, added(rig)))
                self.assertLess(max(added(rig)), wanted + 3.0, (where, newtons, added(rig)))

    def test_no_motor_runs_backwards_while_closing(self):
        for where in HANDS + ("xxxx",):
            for newtons in (4.0, 12.0, 25.0):
                rig = glove(where)
                rig.hw.own_ratio = [3.0 * r for r in rig.hw.own_ratio]
                lowest = [0.0]

                def look():
                    if rig.state == "CLOSING":
                        lowest[0] = min(lowest[0], min(rig.hw.duties))
                rig.watch = look
                rig.make_ready()
                rig.squeeze(newtons)
                rig.run(6000)
                self.assertEqual(lowest[0], 0.0, (where, newtons))

    def test_opening_the_hand_lets_go(self):
        for where in HANDS:
            for newtons in (4.0, 10.0, 30.0):
                rig = glove(where)
                rig.go_holding(newtons)
                rig.run(1500)
                self.assertIn(rig.state, ("HOLDING", "CLOSING"), (where, newtons))
                rig.open_hand()
                self.assertTrue(rig.run(4000, lambda: max(
                    rig.hw.tension(i) for i in range(4)) < 1.0), (where, newtons, rig.ctl.events[-3:]))

    def test_opening_the_hand_while_it_still_pulls(self):
        for where in HANDS:
            rig = glove(where)
            rig.go_closing(10.0, ms=2400)
            rig.open_hand()
            self.assertTrue(rig.run(4000, lambda: rig.state == "READY"), (where, rig.ctl.events[-3:]))
            self.assertLess(max(rig.hw.tension(i) for i in range(4)), 1.0)

    def test_relaxing_a_little_keeps_the_grip(self):
        for where in HANDS:
            rig = glove(where)
            rig.go_holding(10.0)
            rig.squeeze(7.0)
            rig.run(8000)
            self.assertIn(rig.state, ("HOLDING", "CLOSING"), (where, rig.ctl.events[-3:]))

    def test_the_object_rolls_from_the_bands_to_the_fingertips(self):
        rig = glove("bbbb")
        rig.make_ready()
        rig.squeeze(20.0)
        rig.run(1500)

        def roll():
            for i in range(4):
                rig.hw.own_ratio[i] = 0.0
                rig.hw.tip_share[i] = rig.hw.line_on_tip[i] = 1.0
        rig.hw.planned.append((rig.hw.time_ms + 5, roll))
        rig.run_to("HOLDING")
        self.assertIsNone(rig.ctl.fault_name)
        self.assertGreater(min(added(rig)), 9.0)
        rig.open_hand()
        self.assertTrue(rig.run(4000, lambda: rig.state == "READY"), rig.ctl.events[-3:])

    def test_a_line_that_goes_slack_while_the_others_close_is_pulled_again(self):
        rig = glove("bbbb")
        rig.make_ready()
        rig.squeeze(20.0)
        self.assertTrue(rig.run(9000, lambda: rig.ctl.done[0]))
        rig.hw.object_mm[0] += 4.0             # that finger bends further
        rig.run_to("HOLDING")
        self.assertGreater(min(added(rig)), 7.5)

    def test_a_gentle_squeeze_gets_a_slow_motor_until_the_line_shows(self):
        rig = glove("xxxx")
        rig.make_ready()
        rig.squeeze(3.0)
        rig.run_to("CLOSING")
        c, fastest = rig.c, []

        def look():
            if rig.state == "CLOSING" and not any(rig.ctl.touching):
                most = (c.APPROACH_V + c.APPROACH_V_PER_N * rig.ctl.aim) / rig.ctl.motors.volts()
                fastest.append(max(rig.hw.duties) - most)
        rig.watch = look
        rig.run_to("HOLDING")
        self.assertGreater(len(fastest), 50)
        self.assertLess(max(fastest), 0.02)

    def test_never_pays_line_out_while_closing(self):
        for after in (100, 300, 500, 700):             # a band that jumps while the aim still grows
            rig = glove("xxxx")
            rig.make_ready()
            rig.squeeze(8.0)
            rig.run_to("CLOSING")
            rig.watch = lambda: rig.state != "CLOSING" or self.assertGreaterEqual(min(rig.hw.duties), 0)
            rig.hw.planned.append((rig.hw.time_ms + after, lambda: rig.hw.own_palm.__setitem__(0, 14.0)))
            rig.run_to("HOLDING")

    def test_a_line_with_nothing_to_pull_on_is_stopped(self):
        rig = glove("xxxx")
        rig.make_ready()
        rig.hw.object_mm[3] = 200.0
        rig.hw.press = [8.0, 8.0, 8.0, 0.0]
        rig.run_to("HOLDING")
        self.assertTrue(rig.said("little stopped: no contact felt"))
        self.assertLess(rig.hw.on_ms[3], rig.c.RUN_MAX_MS - 1500)

    def locked_after_a_fault(self, newtons=8.0, **state):
        """A grip that ended in a driver fault: lines tight, motors off, hand closed."""
        rig = glove("xxxx")
        for name, value in state.items():
            setattr(rig.hw, name, value)
        rig.go_holding(newtons)
        rig.run(1000)
        rig.hw.nfault_low = True               # shows once the drivers wake
        rig.squeeze(2 * newtons)
        self.assertTrue(rig.run(4000, lambda: rig.state == "FAULT"))
        rig.hw.nfault_low = False
        return rig

    def test_a_reset_does_not_act_on_a_hand_that_opened_before_it(self):
        for wait in range(300, 520, 20):       # typed just when the hand counts as open
            rig = self.locked_after_a_fault()
            rig.open_hand()
            rig.run(wait)
            rig.type("reset")
            rig.run(300)
            self.assertFalse(rig.said("RELEASING"), (wait, rig.ctl.events[-4:]))

    def test_a_light_press_after_a_fault_is_no_open_hand(self):
        # How hard the hand pressed before the fault doesn't count any more.
        rig = self.locked_after_a_fault(tip_from_line=0.5)
        rig.open_hand()
        rig.run(1500)
        rig.type("reset")
        rig.run(1000)
        self.assertEqual(rig.state, "OFF")
        rig.squeeze(3.0)
        rig.run(1200)
        self.assertEqual(rig.state, "OFF", rig.ctl.events[-3:])
        rig.open_hand()
        self.assertTrue(rig.run(1500, lambda: rig.state == "RELEASING"))

    def test_a_squeeze_that_never_settles_still_meets_the_stall_limit(self):
        rig = glove("xxxx")
        rig.hw.own_ratio = [1.8] * 4
        rig.hw.tip_from_line = 0.6             # a pull looks just like a harder squeeze
        rig.make_ready()
        began = rig.hw.time_ms

        def grow():
            rig.hw.press = [3.0 + (rig.hw.time_ms - began) / 500.0] * 4
        rig.watch = grow
        rig.run_to("CLOSING")
        rig.run(12000, lambda: rig.state == "HOLDING")
        self.assertEqual(rig.state, "HOLDING")
        self.assertLessEqual(rig.hw.worst_stall_ms, rig.c.STALL_MAX_MS + 100)

    def test_an_open_hand_is_noticed_if_TIP_FROM_LINE_is_far_too_low(self):
        # The lines press the fingertips as hard as the bands, and nobody measured it.
        for newtons in (5.0, 8.0):
            rig = glove("xxxx", TIP_FROM_LINE=0.05)
            rig.hw.tip_from_line = 1.0
            rig.go_holding(newtons)
            rig.run(4000)
            rig.open_hand()
            self.assertTrue(rig.run(1500, lambda: rig.state == "RELEASING"), newtons)

    def test_one_strong_finger_is_no_fault(self):
        rig = glove("tttt")
        rig.make_ready()
        rig.hw.press = [8.0, 38.0, 9.0, 6.0]
        rig.run_to("HOLDING")
        rig.run(3000)
        self.assertIsNone(rig.ctl.fault_name)

    def test_a_sensor_that_reads_too_much_never_keeps_the_hand_closed(self):
        # 28 N at one sensor could be a strong finger, so it is not a fault. It must
        # not hide that the hand has opened either.
        for where in ("xxxx", "bbtt"):
            for k in range(8):
                for state in ("CLOSING", "HOLDING"):
                    rig = glove(where)
                    rig.make_ready()
                    rig.squeeze(8.0)
                    rig.run_to(state)
                    rig.run(300)
                    rig.hw.high_n = 28.0
                    rig.hw.sensor_fault[k] = "high"
                    rig.run(1500)
                    rig.open_hand()
                    self.assertTrue(
                        rig.run(5000, lambda: max(rig.hw.tension(i) for i in range(4)) < 1.0),
                        (where, k, state, rig.ctl.events[-4:]))

    def test_squeeze_and_open_ends_a_grip_that_an_object_started(self):
        # Something heavy lies on two bands of an open hand: that looks like a grip.
        for load in (4.0, 12.0):
            for newtons in (6.0, 12.0):
                rig = glove("xxxx")
                rig.make_ready()
                rig.hw.own_palm = [load, load, 0.0, 0.0]
                rig.run(15000, lambda: rig.state in ("HOLDING", "RELEASING"))
                if rig.state == "RELEASING":   # so light that it gets no help after all
                    self.assertEqual(load, 4.0)
                    rig.run(15000)             # ...and not once more, as nothing has changed
                    self.assertEqual((rig.state, rig.ctl.grips), ("READY", 1))
                    self.assertLess(max(rig.hw.tension(i) for i in range(4)), 1.0)
                    continue
                rig.run(1000)
                rig.squeeze(newtons)
                rig.run(700)
                rig.open_hand()
                self.assertTrue(rig.run(4000, lambda: rig.state == "RELEASING"),
                                (load, newtons, rig.ctl.events[-4:]))
                self.assertTrue(rig.run(4000, lambda: max(
                    rig.hw.tension(i) for i in range(4)) < 1.0), (load, newtons))
                rig.run(5000)                  # the object still lies there (it may
                                               # count as a line that didn't come free)
                self.assertNotIn(rig.state, ("CLOSING", "HOLDING"), rig.ctl.events[-3:])

    def test_two_lines_left_tight_never_start_a_grip(self):
        rig = glove("xxxx")
        rig.make_ready()
        rig.hw.own_palm = [4.0, 4.0, 0.0, 0.0]       # bands pressed, hand open
        rig.run(8000)
        rig.hw.own_palm = [0.0] * 4
        started = "CLOSING" in " ".join(rig.ctl.events)
        self.assertTrue(rig.run(6000, lambda: rig.state in ("READY", "OFF")), rig.ctl.events[-4:])
        self.assertLess(max(rig.hw.tension(i) for i in range(4)), 1.0, started)


if __name__ == "__main__":
    unittest.main()
