"""Runs the real hardware_pico.py and main.py against a pretend `machine` module.

This checks pins, levels and the order of start-up. It can't check timing or
electricity: only the real board can.
"""

import ast
import os
import select
import sys
import time
import types
import unittest

import sim                                    # noqa: F401  (sets up the path)
import config

FOLDER = os.path.dirname(os.path.abspath(config.__file__))
ON_THE_PICO = ("main.py", "config.py", "settings_check.py", "sensing.py",
               "motors.py", "calibrate.py", "controller.py", "hardware_pico.py")


class Board:
    """What the fake chip remembers."""
    log = []
    level = {}
    pwm = {}
    adc = {}
    ms = 0
    cause = 1
    stop_after = None


class Pin:
    IN, OUT, PULL_UP, PULL_DOWN = 0, 1, 2, 3

    def __init__(self, number, mode=None, pull=None, value=None):
        self.number = number
        Board.log.append(("pin", number, mode, value))
        if mode == Pin.OUT:
            Board.pwm.pop(number, None)
            Board.level[number] = value or 0
        elif pull == Pin.PULL_UP:
            Board.level.setdefault(number, 1)

    def value(self, new=None):
        if new is None:
            return Board.level.get(self.number, 0)
        Board.level[self.number] = new
        Board.log.append(("level", self.number, new))


class PWM:
    def __init__(self, pin, freq=None, duty_u16=None, duty_ns=None):
        self.number = pin.number
        Board.pwm[self.number] = duty_u16 if duty_u16 is not None else duty_ns
        Board.log.append(("pwm", self.number, freq))

    def duty_u16(self, value):
        Board.pwm[self.number] = value

    duty_ns = duty_u16


class ADC:
    def __init__(self, pin):
        self.number = pin.number

    def read_u16(self):
        if self.number == config.PIN_MUX_SIGNAL:
            channel = sum(Board.level[p] << bit for bit, p in enumerate(config.MUX_SELECT_PINS))
            return (100 + channel) << 4
        return Board.adc.get(self.number, 0) << 4


class WDT:
    def __init__(self, timeout):
        Board.log.append(("watchdog", timeout))

    def feed(self):
        Board.log.append(("feed",))


class EndOfTest(BaseException):
    pass


def sleep_ms(ms):
    Board.ms += ms
    if Board.stop_after is not None and Board.ms > Board.stop_after:
        raise EndOfTest()


class FakePoll:
    def __init__(self, ready=True):
        self.ready = ready

    def register(self, stream, flags):
        self.ready = flags == 4              # room to write, nothing typed

    def poll(self, timeout):
        return [1] if self.ready else []


class PicoTest(unittest.TestCase):
    def setUp(self):
        Board.log, Board.level, Board.pwm, Board.adc = [], {}, {}, {}
        Board.ms, Board.cause, Board.stop_after = 0, 1, None
        fake = types.ModuleType("machine")
        fake.Pin, fake.PWM, fake.ADC, fake.WDT = Pin, PWM, ADC, WDT
        fake.PWRON_RESET, fake.WDT_RESET = 1, 3
        fake.reset_cause = lambda: Board.cause
        self.saved = {name: sys.modules.get(name) for name in ("machine", "hardware_pico")}
        sys.modules["machine"] = fake
        sys.modules.pop("hardware_pico", None)
        self.added = dict(ticks_ms=lambda: Board.ms % (1 << 30),
                          ticks_diff=lambda a, b: ((a - b + (1 << 29)) % (1 << 30)) - (1 << 29),
                          ticks_add=lambda a, b: (a + b) % (1 << 30),
                          sleep_ms=sleep_ms, sleep_us=lambda us: None)
        for name, value in self.added.items():
            setattr(time, name, value)
        self.poll = getattr(select, "poll", None)
        self.flags = {n: getattr(select, n, None) for n in ("POLLIN", "POLLOUT")}
        select.poll, select.POLLIN, select.POLLOUT = FakePoll, 1, 4
        self.out, sys.stdout = sys.stdout, open(os.devnull, "w")

    def tearDown(self):
        sys.stdout.close()
        sys.stdout = self.out
        for name, module in self.saved.items():
            sys.modules.pop(name, None)
            if module is not None:
                sys.modules[name] = module
        for name in self.added:
            delattr(time, name)
        for name, value in dict(self.flags, poll=self.poll).items():
            if value is None:
                delattr(select, name)
            else:
                setattr(select, name, value)

    def make(self, **changes):
        from hardware_pico import Hardware
        return Hardware(sim.settings(**changes))

    def run_main(self, ms, module=None):
        """Run main.py as the Pico would, for a while."""
        Board.stop_after = Board.ms + ms
        with open(os.path.join(FOLDER, "main.py")) as f:
            code = compile(f.read(), "main.py", "exec")
        before = sys.modules.get("config")
        if module is not None:
            sys.modules["config"] = module
        try:
            exec(code, {"__name__": "__main__"})
        except EndOfTest:
            pass
        finally:
            sys.modules["config"] = before

    def motors_dead(self):
        pins = [p for pair in config.MOTOR_PINS for p in pair]
        return (Board.level.get(config.PIN_DRIVER_SLEEP) == 0
                and all(not Board.pwm.get(p) and not Board.level.get(p) for p in pins))

    def test_first_thing_main_does_is_pull_every_pin_low(self):
        self.run_main(3000)
        first = Board.log[:23]
        self.assertEqual(first, [("pin", n, Pin.OUT, 0) for n in range(23)])
        self.assertTrue(self.motors_dead())
        self.assertNotIn(("level", config.PIN_DRIVER_SLEEP, 1), Board.log)
        self.assertFalse([e for e in Board.log if e[0] == "watchdog"])

    def test_after_a_watchdog_reset_main_stays_off(self):
        Board.cause = 3
        self.run_main(5000)
        self.assertNotIn(("level", config.PIN_DRIVER_SLEEP, 1), Board.log)
        self.assertTrue(self.motors_dead())

    def test_broken_config_leaves_everything_off(self):
        broken = types.ModuleType("config")
        with self.assertRaises(EndOfTest):
            # time.sleep(5) between messages ends the test
            real, time.sleep = time.sleep, lambda s: sleep_ms(int(s * 1000))
            try:
                Board.stop_after = 6000
                sys.modules["config"] = broken
                with open(os.path.join(FOLDER, "main.py")) as f:
                    exec(compile(f.read(), "main.py", "exec"), {"__name__": "__main__"})
            finally:
                time.sleep = real
                sys.modules["config"] = config
        self.assertTrue(self.motors_dead())
        self.assertFalse(Board.pwm)

    def test_motor_pins_and_directions(self):
        hw = self.make()
        self.assertTrue(self.motors_dead())
        with self.assertRaises(RuntimeError):
            hw.wake_drivers()                          # watchdog not running yet
        hw.start_watchdog()
        self.assertIn(("watchdog", config.WATCHDOG_MS), Board.log)
        hw.wake_drivers()
        self.assertEqual(Board.level[config.PIN_DRIVER_SLEEP], 1)
        hw.set_motors([0.5, -0.5, 0.0, 1.0])
        got = [[Board.pwm[p] for p in pair] for pair in config.MOTOR_PINS]
        self.assertEqual(got, [[65535, 32768], [32768, 65535], [0, 0], [65535, 0]])
        hw.motors_off()
        self.assertTrue(self.motors_dead())

    def test_motor_gets_duty_times_battery(self):
        """What the DRV8833 makes of the two inputs, from TI's truth table.

        One high, one low: drives. Both high: brakes, 0 V. Both low: the
        winding's current runs back into the battery, so the motor sees minus
        the battery voltage. Both inputs of a pair rise at the same moment.
        """
        def share_of_battery(in1, in2):
            total = 0.0
            edges = sorted({0, in1, in2, 65535})
            for a, b in zip(edges, edges[1:]):
                one, two = in1 > a, in2 > a
                sign = 1 if in1 >= in2 else -1        # the way the current flows
                volts = (one - two) if one or two else -sign
                total += volts * (b - a) / 65535
            return total

        self.assertAlmostEqual(share_of_battery(32768, 0), 0.0, places=3)   # why it matters
        hw = self.make()
        for duty in (0.2, 0.3, 0.55, 0.65, 0.8, 1.0, -0.3, -0.7):
            hw.set_motors([duty] * 4)
            for a, b in config.MOTOR_PINS:
                self.assertAlmostEqual(share_of_battery(Board.pwm[a], Board.pwm[b]),
                                       duty, places=3)
        hw.set_motors([0.0] * 4)
        self.assertTrue(all(Board.pwm[p] == 0 for pair in config.MOTOR_PINS for p in pair))

    def test_frequencies(self):
        hw = self.make()
        hw.set_servo(1500)
        freq = {e[1]: e[2] for e in Board.log if e[0] == "pwm"}
        self.assertEqual(freq[config.PIN_SERVO], 50)
        self.assertEqual({freq[p] for pair in config.MOTOR_PINS for p in pair}, {config.PWM_HZ})
        self.assertEqual(Board.pwm[config.PIN_SERVO], 1500000)
        hw.set_servo(None)
        self.assertEqual(Board.pwm[config.PIN_SERVO], 0)

    def test_multiplexer_channels_and_voltages(self):
        hw = self.make()
        self.assertEqual(hw.read_sensors(),
                         [100 + n for n in config.PALM_CHANNELS + config.TIP_CHANNELS])
        Board.adc[config.PIN_BATTERY] = 2278           # 1.836 V at the pin
        self.assertAlmostEqual(hw.read_battery(), 7.4, places=1)
        self.assertAlmostEqual(hw.read_motor_supply(), 0.0)
        hw = self.make(PIN_BATTERY=None, PIN_MOTOR_SUPPLY=None)
        self.assertIsNone(hw.read_battery())
        self.assertIsNone(hw.read_motor_supply())

    def test_nfault_levels(self):
        hw = self.make(PIN_DRIVER_FAULT=19)
        Board.level[19] = 0
        self.assertFalse(hw.driver_fault())            # asleep: means nothing
        hw.start_watchdog()
        hw.wake_drivers()
        self.assertTrue(hw.driver_fault())
        Board.level[19] = 1
        self.assertFalse(hw.driver_fault())
        self.assertFalse(self.make(PIN_DRIVER_FAULT=None).driver_fault())

    def test_the_old_button_pins_are_not_used(self):
        hw = self.make()
        hw.start_watchdog()
        self.assertFalse([e for e in Board.log if e[0] == "pin" and e[1] in (16, 17)])

    def test_clock_does_not_jump_when_ticks_wrap(self):
        Board.ms = (1 << 30) - 50
        hw = self.make()
        self.assertEqual(hw.now_ms(), 0)
        Board.ms += 120
        self.assertEqual(hw.now_ms(), 120)

    def test_usb_never_holds_up_the_loop(self):
        hw = self.make()
        hw.write("x" * 10000)
        self.assertLessEqual(len(hw.outbox), 8000)
        hw.can_write.ready = False                     # nobody is reading
        hw.send_text()
        self.assertEqual(len(hw.outbox), 8000)
        hw.can_write.ready = True
        hw.send_text()
        self.assertEqual(len(hw.outbox), 8000 - 32)
        self.assertIsNone(hw.read_command())


class CodeForThePico(unittest.TestCase):
    """MicroPython isn't installed here, so at least check for things it lacks."""

    def test_only_modules_the_pico_has(self):
        allowed = {"machine", "time", "sys", "select", "config", "settings_check",
                   "sensing", "motors", "calibrate", "controller", "hardware_pico"}
        for name in ON_THE_PICO:
            with open(os.path.join(FOLDER, name)) as f:
                tree = ast.parse(f.read())
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    self.assertTrue({a.name for a in node.names} <= allowed, name)
                elif isinstance(node, ast.ImportFrom):
                    self.assertIn(node.module, allowed, name)
                self.assertNotIsInstance(node, (ast.AsyncFunctionDef, ast.AnnAssign,
                                                ast.NamedExpr, ast.Match), name)
                if isinstance(node, ast.FunctionDef):
                    self.assertFalse(node.args.posonlyargs or node.returns, name)

    def test_only_two_files_touch_pins_and_nothing_uses_the_radio(self):
        for name in ON_THE_PICO:
            with open(os.path.join(FOLDER, name)) as f:
                text = f.read()
            if name not in ("main.py", "hardware_pico.py"):
                self.assertNotIn("import machine", text)
                self.assertNotIn("from machine", text)
            for word in ("network", "bluetooth", "socket", "cyw43"):
                self.assertNotIn(word, text)


if __name__ == "__main__":
    unittest.main()
