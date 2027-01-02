# motors.py - the only place that switches motors on, and the limits they obey.
#
# DRV8833 facts used here (TI datasheet SLVSAR1E):
#   IN1 = IN2 = low         : outputs off, the motor coasts
#   one high, PWM on other  : drive one way, brake between pulses. The motor
#                             gets duty x battery ("slow decay"). Used here.
#   PWM on one, other low   : it gets much less ("fast decay"). Not used.
#   nSLEEP low              : outputs off whatever the inputs say
#   after nSLEEP goes high  : wait up to 1 ms before it works
#   after an overcurrent or overheating the chip starts again BY ITSELF, so
#   only the program can keep it off, and only if nFAULT is wired.
# "Off" here means both inputs low AND nSLEEP low.


class Motors:
    def __init__(self, hw, c, log):
        self.hw = hw
        self.c = c
        self.log = log
        self.driven = [0.0] * 4        # duty really given: + winds, - pays out
        self.run_ms = [0] * 4          # running time in this grip or release
        self.stall_ms = [0] * 4        # time pulling against something
        self.heat_ms = [0.0] * 4       # stands in for motor temperature
        self.resting = [False] * 4
        self.stopped = [None] * 4      # why a motor may not run any more
        # Line wound, in duty x milliseconds. This is dead reckoning: nothing
        # measures the line, so it drifts a little with every grip.
        self.wound = [0.0] * 4
        self.wound_free = [0.0] * 4    # the part wound before touching anything
        # Counts as touching only because it took so long: the line may be slack.
        self.perhaps_slack = [False] * 4
        # Volts (duty x battery) of the grip's last pull, used by the release.
        self.last_pull = [0.0] * 4
        self.locked_pull = [0.0] * 4   # the same, when the grip was last locked
        self.battery_v = None
        self.releasing = False
        self.easing = False            # paying out a little in a grip, still tight
        self.stop_all()

    def stop_all(self):
        self.driven = [0.0] * 4
        self.hw.motors_off()

    def new_run(self, releasing=False):
        """Call at the start of a new grip, release or bench pull."""
        self.releasing = releasing     # a tired motor may still let go
        self.easing = False
        self.run_ms = [0] * 4
        self.stall_ms = [0] * 4
        self.stopped = [None] * 4

    def forget_pulls(self):
        """Call at the start of a new grip: nothing is held yet."""
        self.last_pull = [0.0] * 4
        self.locked_pull = [0.0] * 4
        self.perhaps_slack = [False] * 4

    def remember_lock(self):
        """The ratchets hold now. Tightening starts gently, but what they hold
        won't get less, so a later release needs at least this pull."""
        self.locked_pull = list(self.last_pull)

    def credit(self, i):
        """How much line motor i winds in compared with paying out."""
        credit = self.c.WIND_CREDIT
        return credit[i] if isinstance(credit, (tuple, list)) else credit

    def volts(self):
        """The battery, or a full one if nothing measures it."""
        return self.battery_v if self.battery_v else self.c.BATTERY_HIGH_V

    def max_duty(self):
        """Less duty on a full battery, so the motor sees about the same volts."""
        return min(self.c.MAX_DUTY, self.c.MAX_MOTOR_VOLTS / max(self.volts(), 1.0))

    def drive(self, want, dt, touching, battery_v):
        """Give each motor the duty it wants, as far as the limits allow."""
        self.battery_v = battery_v
        self._count_time(dt, touching)
        cap = self.max_duty()
        give = [0.0] * 4
        for i in range(4):
            if want[i] == 0:
                continue
            self._check_limits(i, want[i])
            if self.stopped[i] is None:
                give[i] = max(-cap, min(cap, want[i]))
        if not any(give):
            self.stop_all()
            return
        if not self.hw.drivers_awake():
            # Wake the drivers now and start on the next trip: they need 1 ms.
            self.driven = [0.0] * 4
            self.hw.wake_drivers()
            return
        self.driven = give
        self.hw.set_motors(give)
        for i in range(4):
            if give[i] > 0 and not self.releasing:
                self.last_pull[i] = max(give[i] * self.volts(), self.locked_pull[i])

    def too_warm_to_retry(self):
        """True if one more try to let go should wait for the motors to cool."""
        c = self.c
        one_try = c.NUDGE_LIMIT_MS + c.LIFT_MS + c.FREE_CHECK_MS
        return any(self.resting) or max(self.heat_ms) + one_try > c.HEAT_MAX_MS

    def too_warm_to_start(self):
        """True if a grip might have to stop halfway for a rest."""
        c = self.c
        most = c.STALL_MAX_MS + (c.RUN_MAX_MS - c.STALL_MAX_MS) * c.HEAT_FREE
        return any(self.resting) or max(self.heat_ms) + most > c.HEAT_MAX_MS

    def _count_time(self, dt, touching):
        """Add up what each motor did since the last trip."""
        c = self.c
        for i in range(4):
            duty = self.driven[i]
            if duty == 0:
                self.stall_ms[i] = 0
                self.heat_ms[i] = max(0.0, self.heat_ms[i] - dt * c.COOL_RATE)
            else:
                self.run_ms[i] += dt
                # Turning freely takes little current, so it warms far less.
                pulling = duty > 0 and touching[i]
                self.heat_ms[i] += dt if pulling else dt * c.HEAT_FREE
                self.stall_ms[i] = self.stall_ms[i] + dt if duty > 0 and touching[i] else 0
                if duty < 0:
                    self.wound[i] += duty * dt
                    if self.easing and touching[i]:
                        # Still tight, so at least the free part is still wound.
                        self.wound[i] = max(self.wound[i], self.wound_free[i])
                elif touching[i] and not self.perhaps_slack[i]:
                    self.wound[i] += duty * dt * c.WIND_CREDIT_TOUCHING
                else:
                    self.wound[i] += duty * dt * self.credit(i)
                    self.wound_free[i] = self.wound[i]
            if self.heat_ms[i] >= c.HEAT_MAX_MS:
                self.resting[i] = True
            elif self.heat_ms[i] <= c.HEAT_RESUME_MS:
                self.resting[i] = False

    def _check_limits(self, i, want):
        reason = None
        if self.run_ms[i] >= self.c.RUN_MAX_MS:
            reason = "run time limit"
        elif want > 0 and self.stall_ms[i] >= self.c.STALL_MAX_MS:
            reason = "stall time limit"
        elif want > 0 and self.resting[i] and not self.releasing:
            reason = "motor needs a rest"
        if reason and self.stopped[i] is None:
            self.stopped[i] = reason
            self.log("motor %d stopped: %s" % (i + 1, reason))
