"""The hand opens, or something looks like it. Scenes in which an older version of the program
went wrong: each one was found in random runs, then cut down to what matters.
"""

import collections
import math
import os
import random
import unittest

from sim import Rig, FULL_WIRING
from controller import StrongSqueezes as StrongSqueezeCounter
from test_adaptive import added, glove, helps
from test_random import Session

GRIPPING = ("CLOSING", "HOLDING")

# The wearer squeezes, often eases while the motors still pull, and then opens the hand. The
# lines go on pressing the fingertips, which hid it.
# (the wearer's band force per fingertip newton, the line's push on the fingertips, line to wind
# in mm, stiffness, battery, lines turn the motors?, [(press of each finger, for so many ms)])
SCENES = (
    ((0.99, 1.0, 1.13, 0.42), 0.69, (16, 9, 18, 20), 7.8, 7.4, True,
     (((11.1, 10.9, 9.0, 9.7), 1732), ((7.0, 6.9, 5.7, 6.1), 1985))),
    ((1.38, 0.69, 0.48, 0.51), 0.61, (25, 18, 14, 20), 11.1, 7.6, False,
     (((9.6, 8.3, 11.0, 9.3), 1187), ((3.4, 4.3, 3.0, 1.3), 1993))),
    ((1.12, 1.33, 0.65, 0.92), 0.69, (16, 15, 22, 24), 12.0, 8.2, True,
     (((7.1, 7.0, 5.7, 6.3), 1949), ((1.1, 2.6, 4.6, 4.3), 726))),
    ((0.82, 0.41, 0.58, 0.46), 0.66, (19, 14, 25, 17), 9.6, 8.3, False,
     (((8.1, 9.9, 9.6, 8.6), 1752), ((2.4, 3.2, 3.2, 3.3), 1993))),
    # the lines get tight just as the hand opens
    ((1.24, 1.19, 0.81, 1.26), 0.66, (8, 12, 12, 6), 9.8, 7.3, True,
     (((10.3, 9.6, 10.6, 9.0), 1160), ((1.8, 4.0, 2.0, 3.4), 842))),
    ((1.39, 0.49, 0.85, 0.86), 0.7, (13, 16, 23, 15), 7.1, 7.6, False,
     (((6.9, 8.1, 6.5, 5.4), 1594), ((4.3, 2.3, 2.0, 2.6), 911))),
    # the pull hides how far the squeeze has eased
    ((0.53, 1.35, 0.96, 1.35), 0.7, (22, 15, 19, 19), 6.1, 7.7, False,
     (((10.2, 10.4, 7.9, 9.0), 1873), ((4.8, 4.9, 3.7, 4.2), 1752))),
    ((0.42, 1.36, 1.27, 1.06), 0.47, (7, 17, 25, 24), 11.6, 7.3, True,
     (((9.6, 11.2, 11.0, 11.7), 3244), ((6.1, 7.2, 7.0, 7.5), 1302))),
    ((0.92, 1.31, 0.48, 0.85), 0.69, (14, 11, 8, 14), 9.2, 7.8, False,
     (((8.9, 9.6, 7.2, 7.8), 1168), ((1.9, 2.5, 4.0, 3.1), 1602))),
    ((0.43, 0.63, 1.22, 0.56), 0.68, (8, 17, 25, 26), 6.3, 7.9, False,
     (((10.3, 11.6, 12.1, 11.5), 3499), ((3.7, 4.2, 4.4, 4.1), 1893))),
    ((1.32, 0.47, 1.3, 0.85), 0.67, (15, 16, 27, 15), 10.6, 7.8, False,
     (((8.4, 9.3, 10.8, 9.8), 2119), ((4.3, 4.8, 5.6, 5.0), 2015))),
    ((1.26, 1.05, 0.55, 1.31), 0.66, (18, 14, 24, 13), 6.6, 7.6, False,
     (((4.7, 5.4, 5.1, 7.2), 2309), ((1.6, 1.9, 1.8, 2.5), 1888))),
)


def stop_motor(rig, fingers):
    """These motors turn no more, as after a broken wire: the lines stay as they are."""
    move = rig.hw._move_line
    rig.hw._move_line = lambda i, step: None if i in fingers else move(i, step)


class Openings(unittest.TestCase):
    def test_scenes_that_once_went_wrong(self):
        for n, (ratio, coupling, slack, stiffness, volts, turns, steps) in enumerate(SCENES):
            with self.subTest(n):
                rig = Rig(backdrivable=turns, **dict(FULL_WIRING, RATCHET=False))
                hw = rig.hw
                hw.own_ratio, hw.tip_from_line, hw.object_mm = list(ratio), coupling, list(slack)
                hw.stiffness, hw.battery_ocv = stiffness, volts
                rig.make_ready()
                for press, ms in steps:
                    hw.press = list(press)
                    rig.run(ms)
                self.assertIn(rig.state, GRIPPING)
                rig.open_hand()
                self.assertTrue(rig.run(900, lambda: rig.state not in GRIPPING))
                rig.run(5500)
                self.assertLess(max(hw.tension(i) for i in range(4)), 0.5)

    def test_sessions_that_once_failed(self):
        """Seeds in which the program once ignored an open hand, up to just after that."""
        for seed, seconds, ratchet in ((500079, 86, "0"), (600199, 112, "0"), (700156, 10, "0"),
                                       (1100291, 98, "0"), (1100292, 8, "0"), (800049, 180, "1")):
            before = os.environ.get("GLOVE_RATCHET")
            os.environ["GLOVE_RATCHET"] = ratchet
            try:
                with self.subTest(seed):
                    Session(seed, collections.Counter()).play(seconds)
            finally:
                del os.environ["GLOVE_RATCHET"]
                if before is not None:
                    os.environ["GLOVE_RATCHET"] = before

    def test_one_sensor_jumps_just_when_the_hand_opens(self):
        for sensor in range(8):
            with self.subTest(sensor):
                rig = glove()
                rig.hw.tip_from_line = 0.6
                helps(rig, 8.0)
                rig.squeeze(4.0)
                rig.run(700)
                self.assertIn(rig.state, GRIPPING)
                rig.open_hand()
                rig.run(40)
                rig.hw.sensor_fault[sensor] = "high"
                self.assertTrue(rig.run(900, lambda: rig.state not in GRIPPING))
        rig = Rig(**dict(FULL_WIRING, RATCHET=False))
        hw = rig.hw
        hw.own_ratio, hw.tip_from_line, hw.object_mm = [1.25, 0.47, 1.29, 0.44], 0.65, [28, 21, 20, 7]
        hw.stiffness = 8.3
        rig.make_ready()
        for press, ms in (((7.3, 7.7, 8.3, 7.3), 4753), ((3.8, 4.0, 4.3, 3.8), 670)):
            hw.press = list(press)
            rig.run(ms)
        self.assertIn(rig.state, GRIPPING)
        rig.open_hand()
        rig.run(40)
        hw.sensor_fault[3] = "high"
        self.assertTrue(rig.run(900, lambda: rig.state not in GRIPPING))

    def test_a_jump_counts_only_until_it_is_over(self):
        rig = helps(glove(), 8.0)
        senses = rig.ctl.senses
        rig.hw.sensor_fault[5] = "high"
        rig.run(60)
        self.assertEqual(senses.believed(), [True, False, True, True])
        rig.hw.sensor_fault.clear()
        rig.run(60)
        self.assertEqual(senses.believed(), [True] * 4)
        rig.squeeze(30.0)                       # a sudden squeeze with all fingers is no jump
        rig.run(60)
        self.assertEqual(senses.believed(), [True] * 4)
        rig.hw.press = [0.0, 0.0, 29.0, 0.0]    # one finger opens later than the others
        rig.run(40)
        self.assertEqual(senses.believed(), [True] * 4)


class StuckLine(unittest.TestCase):
    """A motor or its wire breaks in a hold, so its line stays tight. That must not go unsaid."""

    def after(self, fingers, coupling, feel):
        rig = glove()
        rig.hw.tip_from_line = coupling
        helps(rig, 10.0)
        stop_motor(rig, fingers)
        rig.run(500)
        if feel:
            rig.ctl.let_go_to_feel(0.35)
        return rig

    def said(self, rig):
        """What the wearer has heard about it: an alarm, or a beep and a question."""
        return rig.said("FAULT"), rig.said("If your hand is open, flip the red lever")

    def test_an_open_hand(self):
        for coupling in (0.03, 0.4, 0.7):
            for fingers in ((0,), (1, 2), (0, 1, 2, 3)):
                with self.subTest((coupling, fingers)):
                    rig = self.after(fingers, coupling, False)
                    rig.open_hand()
                    rig.run(9000)
                    self.assertTrue(self.said(rig)[0], rig.ctl.events[-4:])

    def test_while_it_lets_go_to_feel_the_squeeze(self):
        for coupling in (0.03, 0.4, 0.7):
            for fingers in ((0,), (1, 2), (0, 1, 2, 3)):
                for opens_ms in (0, 2000, 6000):
                    with self.subTest((coupling, fingers, opens_ms)):
                        rig = self.after(fingers, coupling, True)
                        rig.run(opens_ms)
                        rig.open_hand()
                        rig.run(12000)
                        self.assertTrue(any(self.said(rig)), rig.ctl.events[-4:])
                        if opens_ms == 6000 and fingers == (0,) and coupling < 0.5:
                            self.assertTrue(self.said(rig)[0], "the others show that the hand is open")

    def test_lines_that_come_out_give_no_alarm(self):
        for coupling in (0.03, 0.4, 0.7):
            for opens_ms in (None, 0, 2000, 6000):
                with self.subTest((coupling, opens_ms)):
                    rig = self.after((), coupling, opens_ms is not None)
                    rig.run(opens_ms or 0)
                    rig.open_hand()
                    rig.run(12000)
                    self.assertEqual(self.said(rig), (False, False), rig.ctl.events[-4:])
                    self.assertEqual(rig.state, "READY")

    def test_a_hand_that_holds_on_with_the_bands_alone_gives_no_alarm(self):
        for newtons in (8.0, 12.0):
            for eased in (4.0, 6.0):
                with self.subTest((newtons, eased)):
                    rig = helps(glove("bbbx"), newtons)
                    rig.squeeze(eased)
                    rig.hw.tip_share[3] = 0.05      # the object rolls off this fingertip
                    rig.ctl.let_go_to_feel(0.35)
                    rig.run(15000)
                    self.assertEqual((rig.state, rig.ctl.fault_name), ("READY", None), rig.ctl.events[-4:])
                    self.assertLess(added(rig), 0.5)
                    self.assertEqual(sum("still feels" in str(e) for e in rig.ctl.events), 1)
                    rig.open_hand()
                    rig.run(3000)
                    self.assertEqual(rig.state, "READY")


def held_object(seed, on_fingers, **settings):
    """A grip of some kind, then an object that pulls on some fingers, and the hand opens."""
    rng = random.Random(seed)
    rig = Rig(seed=seed, LINE_CHECK_GRIPS=1000, RATCHET=False, **settings)
    hw = rig.hw
    hw.stiffness = rng.uniform(2, 12)
    hw.object_mm = [rng.uniform(6, 30) for _ in range(4)]
    hw.own_ratio = [rng.uniform(0.4, 1.4) for _ in range(4)]
    hw.tip_from_line = rng.uniform(0, 0.7)
    rig.run(2500)
    force = rng.uniform(4, 12)
    hw.press = [max(0.0, force + rng.uniform(-1.5, 1.5)) for _ in range(4)]
    assert rig.run(20000, lambda: rig.state == "HOLDING")
    rig.run(1000)
    for i in rng.sample(range(4), on_fingers):
        hw.load_n[i] = rng.uniform(5, 14)
    rig.run(300)
    hw.press = [0.0] * 4
    return rig


class StrongSqueezes(unittest.TestCase):
    """Three strong squeezes in a row let go, whatever an object still presses on."""

    def squeezes(self, rig, force, count=3):
        for _ in range(count):
            rig.hw.press = [force] * 4
            rig.run(500)
            rig.hw.press = [0.0] * 4
            if rig.run(500, lambda: rig.state == "RELEASING"):
                return True
        return False

    def test_they_always_let_go(self):
        # In these three the object's pull looks just like a hand that holds on.
        for seed, fingers in ((9, 4), (15, 3), (28, 4)):
            for force in (8.0, 12.0):
                with self.subTest(seed=seed, force=force):
                    rig = held_object(seed, fingers)
                    rig.run(3000)
                    self.assertEqual(rig.state, "HOLDING")
                    self.assertTrue(self.squeezes(rig, force))
                    rig.run(8000)
                    # The object still pulls on the fingers. That must start no new grip.
                    self.assertNotIn(rig.state, GRIPPING)
                    self.assertLess(max(rig.hw.wound_mm[i] - rig.hw.object_mm[i] for i in range(4)), 0.0)

    def test_an_object_that_stays_on_the_fingers_starts_no_new_grip(self):
        for push in (6.0, 9.0):
            with self.subTest(push=push):
                rig = Rig(seed=5, LINE_CHECK_GRIPS=1000, RATCHET=False)
                rig.run(2500)
                rig.hw.press = [9.0] * 4
                self.assertTrue(rig.run(20000, lambda: rig.state == "HOLDING"))
                for rule in ("watch_hand", "hardly_squeezes", "wants_less"):
                    setattr(rig.ctl, rule, lambda: False)
                rig.hw.tip_push = [push] * 3 + [0.0]       # it rests on the open hand
                rig.hw.press = [0.0] * 4
                rig.run(1000)
                self.assertTrue(self.squeezes(rig, 14.0))
                for rule in ("watch_hand", "hardly_squeezes", "wants_less"):
                    delattr(rig.ctl, rule)
                self.assertFalse(rig.run(15000, lambda: rig.state in GRIPPING))
                # The hand opens without the object. After that it grips again as usual.
                rig.hw.tip_push = [0.0] * 4
                rig.run(3000)
                rig.hw.press = [9.0] * 4
                self.assertTrue(rig.run(3000, lambda: rig.state in GRIPPING))

    def test_a_tendon_that_stays_tight_is_never_silent(self):
        """One motor turns no more while an object pulls on three fingers. Either the alarm
        sounds, or a long tone again and again."""
        for seed, finger in ((15, 0), (15, 2), (26, 2), (39, 2), (44, 0), (48, 2), (49, 0), (55, 0)):
            with self.subTest(seed=seed, finger=finger):
                rig = held_object(seed, 3)
                for rule in ("watch_hand", "hardly_squeezes", "wants_less"):
                    setattr(rig.ctl, rule, lambda: False)
                stop_motor(rig, (finger,))
                rig.run(500)
                self.assertTrue(self.squeezes(rig, 14.0))
                for rule in ("watch_hand", "hardly_squeezes", "wants_less"):
                    delattr(rig.ctl, rule)
                rig.run(12000)
                sounding, trips = 0, []
                rig.watch = lambda: trips.append(rig.hw.alarm)
                rig.run(20000)
                sounding = sum(trips) * rig.c.LOOP_MS
                self.assertGreater(rig.hw.tension(finger), 3.0)
                self.assertGreater(sounding, 3500)

    def test_three_and_not_fewer(self):
        # The sensing that usually notices an open hand is switched off here.
        for count, lets_go in ((2, False), (3, True)):
            rig = held_object(9, 4)
            for rule in ("watch_hand", "hardly_squeezes", "wants_less"):
                setattr(rig.ctl, rule, lambda: False)
            rig.run(1000)
            self.assertEqual(rig.state, "HOLDING")
            self.assertEqual(self.squeezes(rig, 12.0, count), lets_go)
            self.assertEqual("strong squeezes" in " ".join(rig.ctl.events), lets_go)

    def test_slow_squeezes_do_not_count(self):
        counter = StrongSqueezeCounter(Rig().c)
        most = 0
        for trip in range(1000):           # 20 s, one squeeze every 2.5 s
            most = max(most, counter.update(25.0 if trip % 125 < 50 else 8.0, trip * 20))
        self.assertLess(most, 3)

    def test_a_carried_load_going_up_and_down_is_no_squeeze(self):
        for share, per_second in ((0.25, 1.8), (0.30, 0.5)):
            for force in (7.0, 13.0, 20.0):
                with self.subTest(share=share, force=force):
                    rig = Rig(seed=3, LINE_CHECK_GRIPS=1000, RATCHET=False)
                    rig.run(2500)
                    rig.hw.press = [force] * 4
                    self.assertTrue(rig.run(20000, lambda: rig.state == "HOLDING"))
                    began = rig.hw.time_ms

                    def swing():
                        turn = 2 * math.pi * per_second * (rig.hw.time_ms - began) / 1000
                        rig.hw.press = [force * (1 + share * math.sin(turn + 0.3 * i)) for i in range(4)]
                    rig.watch = swing
                    self.assertFalse(rig.run(30000, lambda: rig.state not in GRIPPING))


if __name__ == "__main__":
    unittest.main()
