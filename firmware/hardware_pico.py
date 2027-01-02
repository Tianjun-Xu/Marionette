# hardware_pico.py - the thin layer that touches the Pico 2's pins.
#
# It makes no decisions. tests/sim.py offers the same functions with pretend
# hardware, so controller.py runs unchanged in both places.

import sys
import time
import select
import machine
from machine import Pin, PWM, ADC, WDT


class Hardware:
    def __init__(self, c):
        self.c = c
        # Sleep pin first, low: both drivers asleep.
        self.sleep_pin = Pin(c.PIN_DRIVER_SLEEP, Pin.OUT, value=0)
        self.motor_pwm = []
        for a, b in c.MOTOR_PINS:
            pair = []
            for pin in (a, b):
                pwm = PWM(Pin(pin, Pin.OUT, value=0), freq=c.PWM_HZ, duty_u16=0)
                pair.append(pwm)
            self.motor_pwm.append(pair)

        self.servo_pwm = None                    # no signal until it is needed
        self.select_pins = [Pin(p, Pin.OUT, value=0) for p in c.MUX_SELECT_PINS]
        self.signal = ADC(Pin(c.PIN_MUX_SIGNAL))
        self.battery = self._adc(c.PIN_BATTERY)
        self.supply = self._adc(c.PIN_MOTOR_SUPPLY)
        self.fault_pin = self._input(c.PIN_DRIVER_FAULT)
        self.buzzer = self._output(c.PIN_BUZZER)
        self.led = self._output(c.PIN_LED)

        self.watchdog = None
        self.outbox = ""
        self.inbox = ""
        self.can_read = select.poll()
        self.can_read.register(sys.stdin, select.POLLIN)
        self.can_write = select.poll()
        self.can_write.register(sys.stdout, select.POLLOUT)

        self.last_ticks = time.ticks_ms()
        self.total_ms = 0
        self.next_loop = time.ticks_add(self.last_ticks, c.LOOP_MS)

    def _adc(self, pin):
        return None if pin is None else ADC(Pin(pin))

    def _input(self, pin):
        return None if pin is None else Pin(pin, Pin.IN, Pin.PULL_UP)

    def _output(self, pin):
        return None if pin is None else Pin(pin, Pin.OUT, value=0)

    # ---------------------------------------------------------- time, watchdog
    def now_ms(self):
        """Milliseconds since start. (ticks_ms by itself wraps round to zero.)"""
        ticks = time.ticks_ms()
        self.total_ms += time.ticks_diff(ticks, self.last_ticks)
        self.last_ticks = ticks
        return self.total_ms

    def wait_next_loop(self):
        late = time.ticks_diff(time.ticks_ms(), self.next_loop)
        if late < 0:
            time.sleep_ms(-late)
            self.next_loop = time.ticks_add(self.next_loop, self.c.LOOP_MS)
        else:
            self.next_loop = time.ticks_add(time.ticks_ms(), self.c.LOOP_MS)

    def start_watchdog(self):
        if self.watchdog is None:                # it can never be stopped again
            self.watchdog = WDT(timeout=self.c.WATCHDOG_MS)

    def feed_watchdog(self):
        if self.watchdog is not None:
            self.watchdog.feed()

    def freeze(self):
        while True:                              # until the watchdog bites
            pass

    def reset_by_watchdog(self):
        return machine.reset_cause() == machine.WDT_RESET

    # ------------------------------------------------------------------ motors
    def motors_off(self):
        self.sleep_pin.value(0)
        for pair in self.motor_pwm:
            for pwm in pair:
                pwm.duty_u16(0)

    def wake_drivers(self):
        if self.watchdog is None:
            raise RuntimeError("the watchdog must run before a motor can")
        self.sleep_pin.value(1)

    def drivers_awake(self):
        return self.sleep_pin.value() == 1

    def set_motors(self, duties):
        """Four numbers from -1 (pay out) to 1 (wind). Zero coasts.

        The driving input is held high and the OTHER one is pulsed (TI calls
        this slow decay). The motor then gets duty x battery volts. Pulsing the
        driving input with the other one low would give it only about
        (2 x duty - 1) x battery: far too little to pull.
        """
        for i in range(4):
            wind, pay_out = self.motor_pwm[i]
            if duties[i] == 0:
                wind.duty_u16(0)
                pay_out.duty_u16(0)
                continue
            level = int(min(1.0, abs(duties[i])) * 65535)
            drive, other = (wind, pay_out) if duties[i] > 0 else (pay_out, wind)
            other.duty_u16(65535 - level)
            drive.duty_u16(65535)

    def driver_fault(self):
        # nFAULT means nothing while the drivers are asleep.
        return (self.fault_pin is not None and self.drivers_awake()
                and self.fault_pin.value() == 0)

    # ------------------------------------------------------------------- servo
    def set_servo(self, pulse_us):
        """Pulse length in microseconds, or None for no signal."""
        if pulse_us is None:
            if self.servo_pwm is not None:
                self.servo_pwm.duty_ns(0)
            return
        if self.servo_pwm is None:
            self.servo_pwm = PWM(Pin(self.c.PIN_SERVO), freq=50, duty_ns=0)
        self.servo_pwm.duty_ns(int(pulse_us * 1000))

    # ----------------------------------------------------------------- sensors
    def _read(self, adc):
        """Average of four readings, 0 to 4095."""
        total = 0
        for _ in range(4):
            total += adc.read_u16() >> 4
        return total / 4

    def read_sensors(self):
        """Eight raw readings: four palm sensors, then four fingertips."""
        raw = []
        for channels in (self.c.PALM_CHANNELS, self.c.TIP_CHANNELS):
            for channel in channels:
                for bit in range(4):
                    self.select_pins[bit].value((channel >> bit) & 1)
                time.sleep_us(50)                # let the voltage settle
                raw.append(self._read(self.signal))
        return raw

    def read_battery(self):
        """Volts, or None if it isn't wired."""
        if self.battery is None:
            return None
        return self._read(self.battery) * 3.3 / 4095 * self.c.BATTERY_DIVIDER

    def read_motor_supply(self):
        if self.supply is None:
            return None
        return self._read(self.supply) * 3.3 / 4095 * self.c.MOTOR_SUPPLY_DIVIDER

    # ------------------------------------------------------------------ sounds
    def set_alarm(self, on):
        for pin in (self.buzzer, self.led):
            if pin is not None:
                pin.value(1 if on else 0)

    # --------------------------------------------------------------------- USB
    def write(self, text):
        """Queue text. The oldest is dropped if nobody is reading."""
        self.outbox = (self.outbox + text)[-8000:]

    def send_text(self):
        """Send a little, and only if there is room: USB must never hold up
        the loop."""
        for i in range(32):
            if i >= len(self.outbox) or not self.can_write.poll(0):
                self.outbox = self.outbox[i:]
                return
            sys.stdout.write(self.outbox[i])
        self.outbox = self.outbox[32:]

    def read_command(self):
        """A complete typed line, or None."""
        for _ in range(32):
            if not self.can_read.poll(0):
                return None
            letter = sys.stdin.read(1)
            if letter in ("\r", "\n"):
                line, self.inbox = self.inbox.strip().lower(), ""
                return line or None
            self.inbox = (self.inbox + letter)[-40:]
        return None
