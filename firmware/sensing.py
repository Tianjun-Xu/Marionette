# sensing.py - turns raw readings into newtons and volts, and spots bad ones.

FINGERS = ("index", "middle", "ring", "little")
SENSOR_NAMES = tuple(["palm " + f for f in FINGERS] + ["tip " + f for f in FINGERS])


class Persist:
    """Times how long things have been wrong.

    lasted() adds up the time a condition is true. When it is false the total
    drains away, slowly for a small `drain`, so a wire that makes and breaks
    contact is still caught.
    """

    def __init__(self):
        self.total = {}

    def lasted(self, name, condition, dt, limit_ms, drain=None):
        total = self.total.get(name, 0)
        if condition:
            total += dt
        elif drain is None:
            total = 0
        else:
            total = max(0, total - dt * drain)
        self.total[name] = total
        return condition and total >= limit_ms

    def clear(self):
        self.total = {}


def raw_to_newtons(raw, gain, c):
    """The sensor conducts more when pressed, roughly in proportion to force."""
    if raw <= 0:
        return 0.0
    if raw >= 4094:
        raw = 4094
    ohms = c.SENSOR_FIXED_OHMS * (4095 - raw) / raw
    microsiemens = 1e6 / ohms
    if c.SENSOR_PARALLEL_OHMS is not None:
        microsiemens -= 1e6 / c.SENSOR_PARALLEL_OHMS
    return max(0.0, microsiemens * gain)


class HandWatch:
    """Notices that the wearer has let go. An object can go on pressing one or
    two fingertips after the hand has opened, and so can the line, so "nothing
    is felt any more" is only one of four signs."""

    def __init__(self, c):
        self.c = c
        self.restart(False)

    def restart(self, pressing):
        self.pressed = pressing        # opening means nothing before a press
        self.usual = [0.0] * 4         # what each fingertip has felt lately
        self.maybe = False             # one of the signs shows just now
        self.open_ms = self.fell_ms = self.two_ms = self.three_ms = 0

    def update(self, tip, trust, intent, dt, dropped):
        """Call once a trip. True while the hand counts as open. `tip` is without
        the line's part; for `dropped` see OwnSqueeze."""
        c = self.c
        good = [i for i in range(4) if trust[i]]
        if not self.pressed:
            # An open hand has nothing to let go of. Its time doesn't count later.
            self.open_ms = self.fell_ms = self.two_ms = self.three_ms = 0
        if intent > c.DEADBAND_N:
            self.pressed = True
        # 1. The second-hardest fingertip feels nothing.
        self.open_ms = self.open_ms + dt if intent < c.RELEASE_N else 0
        # 2. The average has clearly fallen.
        usual = sum([self.usual[i] for i in good])
        now = sum([tip[i] for i in good])
        # At least two fingertips must have fallen: a jump in one sensor is no hand.
        eased = [i for i in good if tip[i] < c.LET_GO_SHARE * self.usual[i]]
        fell = (len(eased) >= 2
                and now < min(c.LET_GO_SHARE * usual, c.LET_GO_BELOW_N * len(good)))
        # (Or it has fallen in a way that shows under the pull of the lines.)
        fell = fell or dropped
        self.fell_ms = self.fell_ms + dt if fell else 0
        # 3. Two fingertips that were pressing are off.
        off = [i for i in good if tip[i] < c.RELEASE_N and self.usual[i] >= c.DEADBAND_N]
        self.two_ms = self.two_ms + dt if len(off) >= 2 else max(0, self.two_ms - 2 * dt)
        # Three fingers have clearly eased, whatever the fourth one shows: one sensor can
        # be wrong. Not sure enough to be one of the signs, see do_closing.
        three = len([i for i in good if tip[i] < c.LET_GO_THREE * self.usual[i]]) >= 3
        self.three_ms = self.three_ms + dt if three else 0
        self.maybe = self.pressed and (fell or three or len(off) >= 2 or intent < c.RELEASE_N)
        if not fell and not three:
            for i in good:
                # Follow a harder press quickly and a relaxing hand slowly, but
                # keep what a finger felt before it was lifted.
                if tip[i] >= c.RELEASE_N:
                    slow_ms = 300 if tip[i] > self.usual[i] else 1500
                    self.usual[i] += (tip[i] - self.usual[i]) * min(1.0, dt / slow_ms)
        return self.pressed and (self.open_ms >= c.RELEASE_MS or self.fell_ms >= c.RELEASE_MS
                                 or self.two_ms >= c.LET_GO_TWO_MS)


class OwnSqueeze:
    """Tells the wearer's own force from the force of the lines.

    A band feels both, and so does a fingertip, because the line presses it on
    the object. When a grip starts the line is still slack: what the band feels
    then is the wearer. All that comes on top of it later counts as the line.
    That can be wrong, if the wearer squeezes harder in the meantime: the glove
    then adds too little, and tightens afterwards (see do_holding). It can't be
    wrong the other way without limit: see PULL_MARGIN and FORCE_MAX_N.
    """

    def __init__(self, c):
        self.c = c
        self.new_grip()

    def new_grip(self):
        self.sum_palm = [0.0] * 4
        self.sum_tip = [0.0] * 4
        self.hardest = [0.0] * 4
        self.ratio = [self.c.OWN_RATIO] * 4    # band newtons per fingertip newton
        self.first_ratio = list(self.ratio)    # the same, before any motor ran
        self.slack_palm = [0.0] * 4    # the last look with a slack line
        self.slack_tip = [0.0] * 4
        self.own_palm = [0.0] * 4      # the wearer's share of the band force...
        self.own_tip = [0.0] * 4       # ...when the fingertip felt this
        self.pulled = [0.0] * 4        # most force the motor can have added
        self.rise = [0.0] * 4          # how much the fingertip rose during pulls
        self.rise_before = [0.0] * 4   # the same, up to the last pull
        self.tip_before = [0.0] * 4
        self.low = [0.0] * 4           # the least it felt since that pull began, and how
        self.regained = [0.0] * 4      # much it has risen from there: see least_effort
        self.regained_before = [0.0] * 4
        self.press_then = [0.0] * 4    # the wearer's press when a pull began
        self.level = [0.0] * 4         # fingertip force before a pull: see dropped
        self.peak = 0.0                # most force on all four, not long ago
        self.base = None               # band and fingertip before any motor ran
        self.tight = [False] * 4       # its line shows: stop learning this finger
        self.share = [None] * 4        # the line's largest part of a rise, if it isn't
                                       # TIP_FROM_LINE: all of it for a whole push
        self.learning = True
        self.most_tip = 0.0
        self.settled_ms = 0

    def learn(self, palm, tip, motors_off):
        """Call from the first press until the squeeze has settled."""
        c = self.c
        if sum(tip) + sum(palm) > self.most_tip + 4 * c.SETTLED_N:
            self.most_tip = sum(tip) + sum(palm)
            self.settled_ms = 0
        self.settled_ms += c.LOOP_MS
        if motors_off or self.base is None:
            self.base = (list(palm), list(tip))
        for i in range(4):
            # A harder squeeze raises band and fingertip together. A band that
            # rises clearly more than that has a line pulling on it. Going on
            # would take that pull for the wearer's.
            more_palm = palm[i] - self.base[0][i]
            more_tip = max(0.0, tip[i] - self.base[1][i])
            if more_palm - 1.2 * self.first_ratio[i] * more_tip > c.LINE_SHOWS_N:
                self.tight[i] = True
            if self.tight[i]:
                continue
            self.slack_palm[i] = self.own_palm[i] = palm[i]
            self.slack_tip[i] = self.own_tip[i] = tip[i]
            self.tip_before[i] = self.low[i] = self.press_then[i] = self.level[i] = tip[i]
            if tip[i] <= c.DEADBAND_N:
                continue
            self.hardest[i] = max(self.hardest[i], tip[i])
            if palm[i] >= c.PALM_STARTS_N / 2:
                self.sum_palm[i] += palm[i]
                self.sum_tip[i] += tip[i]
            if self.sum_tip[i] > 0:
                self.ratio[i] = min(c.OWN_RATIO_MAX, self.sum_palm[i] / self.sum_tip[i])
            else:                      # below what the band sensor can feel
                self.ratio[i] = min(c.OWN_RATIO, c.PALM_STARTS_N / self.hardest[i])
        if motors_off:
            self.first_ratio = list(self.ratio)

    def judged_whole(self, whole):
        """Call when the motors are about to start. In a finger judged by its whole
        push nothing tells the line from the wearer later on, so what it felt with
        the motors off is the wearer's, and it learns nothing more."""
        for i in range(4):
            if whole[i]:
                self.tight[i] = True
                self.share[i] = 1.0

    def still_slack(self, i, palm, tip):
        """Call while the motor takes up a line that doesn't show yet. The squeeze
        may ease meanwhile: follow it, as long as it explains what the band feels.
        What eased before the line got tight must not count later. (A harder squeeze
        is left alone: it can't be told from the line.)"""
        if tip <= self.own_tip[i] and palm <= 1.05 * self.ratio[i] * tip + self.c.LINE_SHOWS_N / 2:
            self.tip_before[i] = self.press_then[i] = self.level[i] = tip
            self.low[i] = min(self.low[i], tip)

    def line_force(self, i, palm, tip):
        """The part of the band force that the line makes. The wearer's share is
        what it was, or less if the fingertip relaxes, but never more: more pull
        must not look like more squeeze."""
        if self.learning and not self.tight[i]:
            # The squeeze may still be growing. Trust only what was seen before
            # the motors ran: the line may have got tight at once.
            return max(0.0, palm - 1.2 * self.first_ratio[i] * tip)
        own = self.own_palm[i]
        if tip < self.own_tip[i]:
            own *= tip / self.own_tip[i]
        return max(0.0, palm - own)

    def least_line_force(self, i, palm, tip):
        """The same if every change at the fingertip were the wearer's doing."""
        own = self.slack_palm[i] + self.ratio[i] * (tip - self.slack_tip[i])
        return max(0.0, palm - max(0.0, own))

    def second_look(self, i, palm, tip):
        """After the lock: the same, but allowing for the line's own share of the
        fingertip force. Shows a line that is still slack because the wearer's
        harder squeeze was taken for its force."""
        seen = max(0.3, 1 - self.ratio[i] * self.c.TIP_FROM_LINE)
        return self.least_line_force(i, palm, tip) / seen

    def tighten(self, i, palm, tip, line):
        """The wearer has squeezed harder on a locked grip, in which the line
        makes `line` of the band force. Everything else is the wearer's share."""
        self.own_palm[i] = max(0.0, palm - line)
        self.own_tip[i] = tip
        self.rise_before[i] = self.rise[i]
        self.tip_before[i] = self.low[i] = tip
        self.regained_before[i] = self.regained[i]
        self.level[i] = min(self.level[i], tip)
        self.press_then[i] = tip - min(self.pulled[i], self.rise[i])

    def watch_pull(self, i, tip, strength):
        """Call while a motor pulls. `strength`: what it can add at the band."""
        self.pulled[i] = max(self.pulled[i], strength)
        self.rise[i] = max(self.rise[i], self.rise_before[i] + tip - self.tip_before[i])
        self.low[i] = min(self.low[i], tip)
        if self.low[i] < self.c.PULL_EASED * self.own_tip[i]:
            self.regained[i] = max(self.regained[i], self.regained_before[i] + tip - self.low[i])

    def dropped(self, tip, trust, pulling, dt):
        """Has the hand opened, although the lines still press the fingertips?"""
        c = self.c
        good = [i for i in range(4) if trust[i]]
        now = sum([tip[i] for i in good])
        # During a pull the line can only add to a fingertip's force. If they
        # feel clearly less than before the pull, the hand is opening.
        if pulling and now < c.LET_GO_PULLING * sum([self.level[i] for i in good]):
            return True
        # Or they have just lost most of what the wearer pressed with, and the
        # lines alone could make what is left.
        pressed = max(sum([self.press_then[i] for i in good]), c.DEADBAND_N * len(good))
        if (self.peak - now > c.LET_GO_FALL * pressed
                and now < sum([self.pulled[i] for i in good])):
            return True
        self.peak = max(now, self.peak + (now - self.peak) * min(1.0, dt / 1500))
        return False

    def forget_press(self):
        """The hand has opened. How hard it pressed before says nothing about the
        next press."""
        self.peak = 0.0
        self.press_then = [0.0] * 4

    def follow_press(self, tip, dt):
        """Call while the grip is locked: the motors are off, so any rise is the
        wearer's. Keep what was pressed, and forget it slowly."""
        press = self.press(tip, 1.0)
        for i in range(4):
            change = press[i] - self.press_then[i]
            self.press_then[i] += change if change > 0 else change * min(1.0, dt / 3000)

    def push(self, tip, share):
        """What the wearer presses with in each whole finger, band and fingertip
        together. (Where a finger is judged by its whole push, they already are.)"""
        press = self.press(tip, share)
        return [press[i] if self.share[i] else press[i] * (1 + self.ratio[i]) for i in range(4)]

    def effort(self, tip, share):
        """How hard the wearer squeezes: the average over the four fingers. None of them
        counts for more than twice the second-hardest, so that one false reading
        can't ask for much."""
        push = self.push(tip, share)
        most = 2 * sorted(push)[2]
        return sum([min(p, most) for p in push]) / 4

    def least_effort(self, tip, good):
        """The average over the fingers `good`, if the lines make as much of it as they can. In a
        finger judged by its whole push that is what a line adds at band and fingertip. (Too much to
        go by in general: such a finger's force also grows when the others' lines pull.)
        One finger that squeezes hard alone counts in full here: it is no open hand.

        If the wearer eased off during the pull, the line may have made good for it unseen.
        So all that came back after the lowest moment may be the line's."""
        most = [1.0 + self.c.TIP_FROM_LINE if whole else self.c.TIP_FROM_LINE for whole in self.share]
        press = [max(0.0, tip[i] - min(most[i] * self.pulled[i], max(self.rise[i], self.regained[i])))
                 for i in range(4)]
        return sum([press[i] if self.share[i] else press[i] * (1 + self.ratio[i])
                    for i in good]) / max(1, len(good))

    def remember_ease(self):
        """Call before the lines are eased."""
        self.full = (list(self.pulled), list(self.rise), list(self.regained))

    def eased(self, i, left):
        """Line i now pulls with only this share of what it did: the part of the
        fingertip's force that it makes is smaller too."""
        self.pulled[i] = self.full[0][i] * left
        self.rise[i] = self.full[1][i] * left
        self.regained[i] = self.full[2][i] * left

    def after_ease(self, i, palm, tip, line):
        """The line makes `line` of the band force from now on."""
        self.own_palm[i] = max(0.0, palm - line)
        self.own_tip[i] = self.tip_before[i] = self.low[i] = tip
        self.rise_before[i] = self.rise[i]
        self.regained_before[i] = self.regained[i]
        self.level[i] = tip
        self.press_then[i] = tip - min(self.pulled[i], self.rise[i])
        self.peak = 0.0

    def press(self, tip, share):
        """What the wearer presses with. The line's part is at most `share` of
        what the motor added, and not more than the fingertip really rose."""
        return [max(0.0, tip[i] - min((self.share[i] or share) * self.pulled[i], self.rise[i]))
                for i in range(4)]


class Senses:
    def __init__(self, hw, c):
        self.hw = hw
        self.c = c
        self.persist = Persist()
        self.gains = list(c.PALM_GAIN) + list(c.TIP_GAIN)
        self.raw = [0] * 8
        self.palm = [0.0] * 4          # newtons at each band
        self.tip = [0.0] * 4           # newtons at each fingertip
        self.band = [0.0] * 4          # what the sensors really read: bands...
        self.pad = [0.0] * 4           # ...and fingertips
        self.before = [0.0] * 4        # both together, before the motors started...
        self.pad_before = [0.0] * 4    # ...and the fingertip alone
        self.whole = [False] * 4       # judged by its whole push: see judge
        self.intent = 0.0              # how hard the wearer is pressing
        self.battery_v = None
        self.supply_v = None
        self.supply_lost = False
        self.driver_fault = False
        self.volts = None              # best guess of the battery, for the motors
        self.rest_v = None             # battery with the motors off, averaged
        self.quiet_ms = 0
        self.battery_getting_low = False
        self.bad = [False] * 8         # had a fault: not believed until a reset
        self.looks = [None] * 8        # what seems wrong with it just now
        self.trust = [True] * 8        # good now, and no fault before
        self.still_value = [None] * 8
        self.still_ms = [0] * 8
        self.last_force = [0.0] * 8
        self.before_jump = [0.0] * 8   # what it showed just before a sudden jump
        self.jumped = [False] * 8      # not back from it yet

    def read(self, dt):
        c = self.c
        self.raw = self.hw.read_sensors()
        force = [raw_to_newtons(self.raw[i], self.gains[i], self.c) for i in range(8)]
        for i in range(8):
            # No hand and no motor is this quick. Until it is back, such a reading has no say
            # in whether the hand has opened.
            others = max([force[j] - self.last_force[j] for j in range(8) if j % 4 != i % 4])
            if force[i] - self.last_force[i] > c.JUMP_N + 2 * max(0.0, others):
                self.jumped[i], self.before_jump[i] = True, self.last_force[i]
            elif force[i] < self.before_jump[i] + c.JUMP_N / 2:
                self.jumped[i] = False
        self.last_force = force
        self.palm = force[0:4]
        self.band = force[0:4]
        self.pad = force[4:8]
        self.tip = list(self.pad)
        for i in range(4):
            if self.whole[i]:
                self.palm[i] = self.tip[i] = force[i] + force[i + 4]
        # The second-hardest fingertip. One false reading can neither start a
        # grip nor prevent a release.
        self.intent = sorted(self.tip)[2]
        self.battery_v = self.hw.read_battery()
        self.supply_v = self.hw.read_motor_supply()
        self.supply_lost = (self.supply_v is not None
                            and self.supply_v < self.c.MOTOR_SUPPLY_MIN_V)
        self.driver_fault = self.hw.driver_fault()
        self.average_battery(dt)
        for i in range(8):
            raw = self.raw[i]
            if raw >= c.RAW_SHORT:
                self.looks[i] = "SENSOR_SHORT"
            elif raw <= c.RAW_OPEN and c.SENSOR_PARALLEL_OHMS is not None:
                self.looks[i] = "SENSOR_OPEN"
            elif force[i] > (c.PALM_MAX_N if i < 4 else c.TIP_MAX_N):
                self.looks[i] = "SENSOR_RANGE"
            else:
                self.looks[i] = None
            self.trust[i] = self.looks[i] is None and not self.bad[i]
            if raw != self.still_value[i]:
                self.still_value[i] = raw
                self.still_ms[i] = 0
            else:
                self.still_ms[i] += dt

    def believed(self):
        """For each finger: can its fingertip be believed just now?"""
        return [self.trust[i + 4] and not self.jumped[i + 4]
                and not (self.whole[i] and self.jumped[i]) for i in range(4)]

    def judge(self, lines_slack):
        """An object can bear on a finger's band, on its fingertip or on both. If
        one of them carries nearly everything, the other tells nothing, and the
        force moves between them while a line pulls. Such a finger is judged by
        its whole push: band and fingertip added together, used for both.
        Decided while the lines are slack, then kept until the grip has ended."""
        c = self.c
        for i in range(4):
            band, pad = self.band[i], self.pad[i]
            push = band + pad
            self.before[i] = push if lines_slack else 0.0
            self.pad_before[i] = pad if lines_slack else 0.0
            self.whole[i] = (
                lines_slack and self.trust[i] and self.trust[i + 4] and push >= c.DEADBAND_N
                and (band > c.OWN_RATIO_MAX * pad
                     or pad > c.TIP_ALONE * max(band, c.PALM_STARTS_N)))
            self.palm[i] = push if self.whole[i] else band
            self.tip[i] = push if self.whole[i] else pad
        self.intent = sorted(self.tip)[2]

    def battery_misread(self):
        """The battery reads empty while the motor supply, which comes from the
        same battery, reads normal: then it's the reading that is wrong."""
        c = self.c
        return (self.battery_v is not None and self.battery_v < c.BATTERY_CRITICAL_V
                and self.supply_v is not None
                and c.BATTERY_LOW_V < self.supply_v < c.BATTERY_HIGH_V)

    def average_battery(self, dt):
        """The level at rest. A pull makes the battery dip, so wait after one."""
        c = self.c
        v = self.battery_v
        if v is not None and (v > c.BATTERY_HIGH_V or self.battery_misread()):
            v = self.supply_v
        self.volts = v
        self.quiet_ms = 0 if self.hw.drivers_awake() else self.quiet_ms + dt
        if v is None:
            return
        if self.rest_v is None:
            self.rest_v = v
        elif self.quiet_ms >= c.BATTERY_REST_MS:
            self.rest_v += (v - self.rest_v) * min(1.0, dt / c.BATTERY_AVERAGE_MS)
        if self.rest_v < c.BATTERY_WARN_V:
            self.battery_getting_low = True
        elif self.rest_v > c.BATTERY_WARN_V + 0.15:      # charged, not just rested
            self.battery_getting_low = False

    def all_relaxed(self):
        return max(self.palm + self.tip) < self.c.RELAXED_N

    def power_problem(self, dt):
        """Return (fault name, detail), or None."""
        c = self.c
        lasted = self.persist.lasted
        # Every line below runs on every trip, so that every timer is kept.
        supply = lasted("supply", self.supply_lost, dt, c.MOTOR_SUPPLY_BAD_MS)
        driver = lasted("driver", self.driver_fault, dt, 2 * c.LOOP_MS)
        v = self.battery_v
        misread = lasted("misread", self.battery_misread(), dt, c.BATTERY_BAD_MS, 0.5)
        empty = lasted("empty", v is not None and v < c.BATTERY_CRITICAL_V, dt,
                       c.BATTERY_BAD_MS, 0.5)
        low = lasted("low", v is not None and v < c.BATTERY_LOW_V, dt, c.BATTERY_BAD_MS, 0.5)
        high = lasted("high", v is not None and v > c.BATTERY_HIGH_V, dt, c.BATTERY_BAD_MS, 0.5)
        if supply:
            return ("MOTOR_SUPPLY_LOST", "%.1f V, red lever flipped?" % self.supply_v)
        if driver:
            return ("DRIVER_FAULT", "nFAULT is low")
        if misread:
            return ("BATTERY_READING", "%.2f V, but the motors get %.2f V" % (v, self.supply_v))
        if empty and not self.battery_misread():
            return ("BATTERY_EMPTY", "%.2f V" % v)
        if low:
            return ("BATTERY_LOW", "%.2f V" % v)
        if high:
            return ("BATTERY_READING", "%.2f V is impossible" % v)
        return None

    def sensor_problem(self, dt, gripping, closing, line):
        """Return (fault name, detail), or None. `line` is the part of each
        band's force that the line makes: two fingers may squeeze hard by
        themselves while the others do nothing.

        Bands are compared with each other only while closing. Once locked, an
        uneven heavy object can press far harder on one finger, and stopping
        for that would drop it, or stop it from being let go.
        """
        c = self.c
        lasted = self.persist.lasted
        found = None
        # Fingertips are compared by how much they have grown since the motors started:
        # a strong finger presses far harder than a weak one. Force that only rolled
        # over from the band to the fingertip doesn't count.
        grown = [max(0.0, min(self.pad[i] - self.pad_before[i],
                              self.band[i] + self.pad[i] - self.before[i])) for i in range(4)]
        for i in range(8):
            raw = self.raw[i]
            if lasted(i, self.looks[i] is not None, dt, c.SENSOR_BAD_MS, 0.25):
                self.distrust(i)
                found = found or (self.looks[i], "%s, raw %d" % (SENSOR_NAMES[i], raw))
            if raw > c.STUCK_MIN_RAW and self.still_ms[i] >= c.STUCK_MS:
                self.distrust(i)
                found = found or ("SENSOR_STUCK", "%s, raw %d" % (SENSOR_NAMES[i], raw))
        for name, group, first, compare, limit, slope in (
                ("palm", line, 0, closing, c.DISAGREE_N, 1),
                ("tip", grown, 4, gripping, c.TIP_DISAGREE_N, 2)):
            top = max(group)
            others = (sum(group) - top) / 3
            apart = compare and top - slope * others > limit
            if lasted(("DISAGREE", name), apart, dt, c.DISAGREE_MS, 0.5):
                self.distrust(first + group.index(top))
                found = found or ("FINGERS_DISAGREE", "%s %s: %.1f N, others %.1f N" % (
                    name, FINGERS[group.index(top)], top, others))
        return found

    def distrust(self, i):
        """From now on, not only from the next trip: the release that follows
        is planned at once."""
        self.bad[i] = True
        self.trust[i] = False

    def forget(self):
        """Start all the timers again, after a deliberate reset."""
        self.persist.clear()
        self.still_ms = [0] * 8
        self.jumped = [False] * 8
        self.bad = [False] * 8
