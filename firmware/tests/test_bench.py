"""The bench words that measure: "measure" finds two settings on a dummy finger, "cycle" and
"moved" a third one, "trim" moves a line's start, and "stream" prints the forces as a table.
"""

import random
import unittest

from sim import Rig, NEWTONS_PER_AMP, PALM_SHARE      # (this also finds the program)
import calibrate


def bench(motor=1, **settings):
    """A dummy finger with a steady weight on it, and its motor chosen."""
    rig = Rig(GRIP_ENABLED=False, **settings)
    rig.hw.press = [5.0] * 4
    rig.run(500)
    rig.hw.commands.append("bench %d" % motor)
    rig.run(60)
    return rig


def said(rig):
    return "".join(rig.hw.text)


def measure(rig, seconds=20):
    rig.hw.commands.append("measure")
    rig.run(60)
    rig.run(seconds * 1000, lambda: rig.state == "BENCH" and rig.ctl.measure is None)


class MeasureTest(unittest.TestCase):
    def test_finds_what_the_dummy_has(self):
        for motor in (1, 2, 3, 4):
            for share, slack, stiffness in ((0.1, 10, 3.0), (0.45, 22, 6.0), (0.7, 30, 12.0)):
                with self.subTest(motor=motor, share=share):
                    rig = bench(motor)
                    hw = rig.hw
                    hw.tip_from_line, hw.object_mm, hw.stiffness = share, [slack] * 4, stiffness
                    measure(rig)
                    per_volt, tip = rig.ctl.measured[motor - 1]
                    true = NEWTONS_PER_AMP / 18.5 * PALM_SHARE
                    self.assertLess(abs(per_volt - true), 0.12 * true)
                    self.assertLess(abs(tip - share), 0.06)
                    rig.run(4000)
                    self.assertLess(max(hw.tension(i) for i in range(4)), 0.5)
                    self.assertLess(abs(hw.wound_mm[motor - 1]), 6.0)      # and back where it was
                    self.assertEqual(rig.state, "BENCH")

    def test_says_what_to_write_into_the_settings(self):
        rig = bench(1)
        rig.hw.tip_from_line = 0.3
        measure(rig)
        rig.hw.commands.append("bench 2")
        rig.run(4000, lambda: rig.ctl.bench_motor == 1)
        rig.hw.tip_from_line = 0.5
        measure(rig)
        self.assertIn("from motor 1 2", said(rig))
        last = said(rig).split("TIP_FROM_LINE = ")[-1]
        self.assertLess(abs(float(last.split()[0]) - 0.6), 0.06)     # the highest, plus 0.1

    def test_pulls_gently_and_only_the_chosen_motor(self):
        for force in (4.0, 12.0):
            rig = bench(2, FORCE_MAX_N=force)
            most = []
            rig.watch = lambda: most.append([d * rig.hw.battery_ocv for d in rig.hw.duties])
            measure(rig)
            top = max(calibrate.LEAST_TOP_V, force / rig.c.PALM_N_PER_VOLT)
            self.assertLess(max(m[1] for m in most), max(top, calibrate.SLACK_V) + 0.1)
            self.assertEqual(max(abs(m[i]) for m in most for i in (0, 2, 3)), 0.0)

    def test_gives_up_when_something_is_wrong(self):
        def no_weight(hw):
            hw.press = [0.0] * 4

        def line_loose(hw):
            hw.object_mm = [500.0] * 4

        def weight_moves(hw):
            hw.planned.append((hw.time_ms + 300, lambda: setattr(hw, "press", [8.0] * 4)))

        def sensor_breaks(hw):
            hw.planned.append((hw.time_ms + 1500, lambda: hw.sensor_fault.update({1: "short"})))
        for wrong in (no_weight, line_loose, weight_moves, sensor_breaks):
            with self.subTest(wrong.__name__):
                rig = bench(2)
                wrong(rig.hw)
                measure(rig, 20)
                self.assertNotIn(1, rig.ctl.measured)
                self.assertIn("not measured", said(rig))
                rig.run(4000)
                self.assertEqual(max(abs(d) for d in rig.hw.duties), 0.0)

    def test_refuses_a_broken_sensor(self):
        rig = bench(2)
        rig.hw.sensor_fault[5] = "short"
        rig.run(500)
        measure(rig, 3)
        self.assertIn("measure refused", said(rig))
        self.assertEqual(rig.hw.on_ms, [0] * 4)

    def test_any_other_word_stops_it(self):
        rig = bench(1)
        rig.hw.commands.append("measure")
        rig.run(2000)
        self.assertGreater(max(rig.hw.duties), 0)
        rig.hw.commands.append("status")          # an ordinary word changes nothing
        rig.run(100)
        self.assertGreater(max(rig.hw.duties), 0)
        rig.hw.commands.append("off")
        rig.run(100)
        self.assertEqual(rig.state, "OFF")
        self.assertEqual(max(abs(d) for d in rig.hw.duties), 0.0)


def type_in(rig, words, ms=100):
    rig.hw.commands.append(words)
    rig.run(ms)


def calibrated(drag):
    """A glove whose motors wind more slowly or faster than config.py says, after "cycle"."""
    rig = Rig(GRIP_ENABLED=False, RATCHET=False)
    rig.hw.drag, rig.hw.object_mm = drag, [500.0] * 4      # nothing on the line
    credit = []
    for motor in range(1, 5):
        type_in(rig, "bench %d" % motor)
        before = rig.hw.wound_mm[motor - 1]
        type_in(rig, "cycle")
        rig.run(60000, lambda: rig.ctl.cycle is None)
        rig.run(200)
        type_in(rig, "moved %.1f" % (before - rig.hw.wound_mm[motor - 1]))
        credit.append(rig.ctl.credits[motor - 1])
    return rig, tuple(credit)


class Winding(unittest.TestCase):
    def test_finds_how_much_a_motor_really_winds(self):
        for drag in (0.80, 0.90, 0.97, 1.05):
            with self.subTest(drag=drag):
                rig, credit = calibrated(drag)
                for c in credit:
                    self.assertLess(abs(c - (drag - 0.01)), 0.015)
                self.assertIn("WIND_CREDIT = (", said(rig))
                self.assertEqual(rig.state, "BENCH")

    def test_every_motor_has_its_own_number(self):
        for credit, each in (((0.7, 0.8, 0.9, 1.0),) * 2, (0.85, (0.85,) * 4)):
            rig = Rig(GRIP_ENABLED=False, RATCHET=False, WIND_CREDIT=credit)
            rig.hw.object_mm = [500.0] * 4
            for i in range(4):
                type_in(rig, "bench %d" % (i + 1))
                type_in(rig, "low", 1000)
                type_in(rig, "off")
            wound = [w / on for w, on in zip(rig.ctl.motors.wound, rig.hw.on_ms)]
            for i in range(4):
                self.assertAlmostEqual(wound[i] / wound[0], each[i] / each[0], delta=0.03)

    def test_after_that_the_lines_stay_where_they_start(self):
        for drag in (0.80, 1.05):
            for right in (False, True):
                credit = calibrated(drag)[1] if right else (0.92,) * 4
                rig = Rig(seed=3, LINE_CHECK_GRIPS=1000, WIND_CREDIT=credit, RATCHET=False)
                hw, rng, worst = rig.hw, random.Random(5), 0.0
                hw.drag = drag
                rig.run(2500)
                for _ in range(10):
                    hw.object_mm = [rng.uniform(10, 30) for _ in range(4)]
                    hw.press = [rng.uniform(5, 12)] * 4
                    rig.run(7000)
                    hw.press = [0.0] * 4
                    self.assertTrue(rig.run(9000, lambda: rig.state == "READY"))
                    rig.run(500)
                    worst = max(worst, max(abs(w) for w in hw.wound_mm))
                if right:
                    self.assertLess(worst, 4.0)
                else:
                    self.assertGreater(worst, 8.0)

    def test_moves_a_start_by_some_millimetres(self):
        for mm in (3, -3, 12.5):
            rig = Rig(GRIP_ENABLED=False, RATCHET=False)
            type_in(rig, "bench 2")
            type_in(rig, "trim %s" % mm, 4000)
            self.assertLess(abs(rig.hw.wound_mm[1] + mm), 0.25 * abs(mm) + 0.3)
            self.assertLess(abs(rig.ctl.motors.wound[1]), 30)        # duty x ms: 0.3 mm
            self.assertEqual([rig.hw.wound_mm[i] for i in (0, 2, 3)], [0.0] * 3)

    def test_a_trim_that_was_cut_short_moves_only_its_own_start(self):
        for words in ("low", "bench 3", "off"):
            with self.subTest(words=words):
                rig = Rig(GRIP_ENABLED=False, RATCHET=False)
                type_in(rig, "bench 2")
                type_in(rig, "trim -30", 800)
                moved = rig.hw.wound_mm[1]
                self.assertGreater(moved, 2)
                type_in(rig, words, 4000)
                type_in(rig, "bench 2")
                type_in(rig, "out")
                rig.run(9000, lambda: rig.state == "BENCH")
                self.assertLess(abs(rig.hw.wound_mm[1] - moved), 2.5)
                self.assertEqual([rig.hw.wound_mm[i] for i in (0, 2, 3)], [0.0] * 3)

    def test_choosing_another_motor_stops_the_first(self):
        for words in ("cycle", "trim 30", "low"):
            rig = Rig(GRIP_ENABLED=False, RATCHET=False)
            type_in(rig, "bench 1")
            type_in(rig, words, 800)
            type_in(rig, "bench 4", 1500)
            self.assertEqual(rig.hw.on_ms[3], 0, words)
            self.assertEqual(max(abs(d) for d in rig.hw.duties), 0.0, words)

    def test_a_fault_ends_the_bench_work_for_good(self):
        for words in ("trim -30", "cycle", "low"):
            rig = Rig(GRIP_ENABLED=False, RATCHET=False)
            type_in(rig, "bench 1")
            type_in(rig, words, 800)
            rig.ctl.fault("TEST", "")
            rig.run(500)
            self.assertEqual(max(abs(d) for d in rig.hw.duties), 0.0, words)
            type_in(rig, "reset", 3000)
            type_in(rig, "bench 2", 1500)
            self.assertEqual((rig.state, rig.hw.on_ms[1]), ("BENCH", 0), words)

    def test_a_glove_with_ratchets_refuses(self):
        for words in ("cycle", "trim 5", "trim -5"):
            rig = Rig(GRIP_ENABLED=False, RATCHET=True)
            type_in(rig, "bench 1")
            type_in(rig, words, 1500)
            self.assertEqual(rig.hw.on_ms, [0] * 4, words)
            self.assertIn("ratchet", said(rig))

    def test_nonsense_moves_nothing(self):
        rig = Rig(GRIP_ENABLED=False, RATCHET=False)
        type_in(rig, "bench 1")
        for words in ("trim", "trim far", "trim 400", "moved", "moved nan", "trim inf"):
            type_in(rig, words, 1000)
        self.assertEqual(rig.hw.on_ms, [0] * 4)
        self.assertEqual(rig.ctl.credits, {})

    def test_any_other_word_stops_the_cycles(self):
        rig = Rig(GRIP_ENABLED=False, RATCHET=False)
        type_in(rig, "bench 1")
        type_in(rig, "cycle", 1000)
        self.assertGreater(max(rig.hw.duties), 0)
        type_in(rig, "off")
        self.assertEqual((rig.state, max(abs(d) for d in rig.hw.duties)), ("OFF", 0.0))


class Stream(unittest.TestCase):
    def test_prints_a_table_and_changes_nothing(self):
        states = []
        for on in (False, True):
            rig = Rig(seed=4)
            if on:
                rig.hw.commands.append("stream")
            rig.run(2500)
            rig.hw.press = [8.0] * 4
            rig.run(9000)
            rig.hw.press = [0.0] * 4
            rig.run(5000)
            states.append(([e.split(" ", 1)[1] for e in rig.ctl.events], rig.hw.on_ms, rig.hw.wound_mm))
        self.assertEqual(states[0], states[1])
        lines = said(rig).splitlines()
        rows = [line.split(",") for line in lines if line.count(",") == 12 and line[0].isdigit()]
        self.assertGreater(len(rows), 60)
        self.assertEqual(len(rows[0]), 13)
        self.assertIn("HOLDING", [row[1] for row in rows])
        rig.hw.commands.append("stream")
        rig.run(200)
        del rig.hw.text[:]
        rig.run(1000)
        self.assertEqual(said(rig), "")


if __name__ == "__main__":
    unittest.main()
