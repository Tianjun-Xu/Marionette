# calibrate.py - measures, on a dummy finger, two numbers that config.py needs:
#
#   PALM_N_PER_VOLT  how much force a motor adds at the band for each volt
#   TIP_FROM_LINE    how much of that arrives at the fingertip as well
#
# The glove tells an open hand from a holding one with them. Used by the bench word
# "measure". It only decides which voltage comes next: controller.py drives the motor.
#
# And, without a finger, a third one: WIND_CREDIT, how much line a motor winds in compared
# with what it pays out in the same time. Nothing measures the line, so an error here adds
# up with every grip. The bench word "cycle" winds and pays out ten times. What the line has
# moved after that, typed in as "moved 6", gives the number.

REST_MS = 800                  # look at the steady press for this long first
SLACK_MS = 6000                # then take up the slack, no longer than this...
SLACK_V = 3.0                  # ...with this much, until the band feels something
LOOK_MS = 300                  # then pull until the band rises by less than this...
SETTLED_N = 0.1                # ...from one such time to the next
PULL_MS = 2800                 # never longer: under STALL_MAX_MS
LEAST_TOP_V = 1.8              # with less a geared motor may not turn
STEADY_N = 0.8                 # the press may change by this much meanwhile
LEAST_PRESS_N = 1.0            # the fingertip must press on something
LEAST_RISE_N = 1.0             # the band must feel the line at least this much


class Measure:
    def __init__(self, c):
        self.top_v = min(c.MAX_MOTOR_VOLTS, max(LEAST_TOP_V, c.FORCE_MAX_N / c.PALM_N_PER_VOLT))
        self.contact = c.CONTACT_N
        self.phase = "rest"
        self.ms = 0
        self.looks = []
        self.steps = []                # averages over LOOK_MS during the pull
        self.rise = None               # (volts, rise of the band, share at the fingertip)
        self.problem = None            # why it gave up, in words
        self.done = False

    def give_up(self, why):
        self.problem, self.done = why, True
        return 0.0

    def average(self):
        n = len(self.looks)
        return sum([a for a, b in self.looks]) / n, sum([b for a, b in self.looks]) / n

    def next_phase(self, name):
        self.phase, self.ms, self.looks = name, 0, []

    def update(self, band, tip, dt):
        """Call once a trip. Returns the volts for the motor."""
        self.ms += dt
        if self.phase == "rest":
            self.looks.append((band, tip))
            if self.ms < REST_MS:
                return 0.0
            for k in (0, 1):
                seen = [look[k] for look in self.looks]
                if max(seen) - min(seen) > STEADY_N:
                    return self.give_up("the press is not steady: use a resting weight")
            self.band, self.tip = self.average()
            if self.tip < LEAST_PRESS_N:
                return self.give_up("the fingertip feels %.1f N: rest a weight on it first" % self.tip)
            self.next_phase("slack")
            return 0.0
        if self.phase == "slack":
            if band > self.band + self.contact / 2:
                self.next_phase("pull")
            elif self.ms > SLACK_MS:
                return self.give_up("the band never felt the line")
            else:
                return SLACK_V
        self.looks.append((band, tip))
        if self.ms < LOOK_MS * (len(self.steps) + 1):
            return self.top_v
        self.steps.append(self.average())
        self.looks = []
        b, t = [s[0] for s in self.steps], self.steps[-1][1]
        last = b[-1] - b[-2] if len(b) > 1 else 9.0
        if self.ms < PULL_MS - LOOK_MS and last > SETTLED_N:
            return self.top_v
        rise = b[-1] - self.band
        part = max(0.0, t - self.tip) / max(rise, 0.1)
        if last > SETTLED_N and len(b) > 2:
            # A soft line gets tight ever more slowly. Add what would still come.
            slower = min(0.8, last / max(b[-2] - b[-3], 0.01))
            rise += last * slower / (1 - slower)
        self.rise = (self.top_v, rise, part)
        if self.rise[1] < LEAST_RISE_N:
            return self.give_up("the band rose by only %.1f N: seat the object on the band"
                                % self.rise[1])
        self.done = True
        return 0.0

    def result(self):
        """(PALM_N_PER_VOLT, TIP_FROM_LINE) of this finger."""
        volts, band, part = self.rise
        return band / volts, part


CYCLES = 10
CYCLE_V = 4.2                  # as in a grip at a medium squeeze
CYCLE_MS = 1600                # winds about 13 mm each time
PAUSE_MS = 250
MM_PER_S_PER_V = 1.92          # 36 turns a minute at 6 V, on the spool


class Cycle:
    """Winds and pays out the same line again and again, as far as the program can tell."""

    def __init__(self):
        self.left = CYCLES
        self.phase = "pause"
        self.ms = 0
        self.done = False

    def update(self, wound, spare, dt):
        """Call once a trip with what the program thinks is wound. It stops paying out within
        `spare` of the start: half a trip's worth, so that it ends up too far as often as not
        far enough. Returns "wind", "out" or None."""
        self.ms += dt
        if self.phase == "pause":
            if self.ms >= PAUSE_MS:
                self.phase, self.ms = "wind", 0
            return None
        if self.phase == "wind":
            if self.ms < CYCLE_MS:
                return "wind"
            self.phase, self.ms = "out", 0
            return None
        if wound > spare:
            return "out"
        self.left -= 1
        self.done = self.left == 0
        self.phase, self.ms = "pause", 0
        return None


def better_credit(credit, moved_mm):
    """From how far the line has come out in the ten cycles (minus: gone in). A little less is
    the safe side: then a line gets shorter with time, which the wearer feels, instead of
    coming off the spool."""
    wound_mm = CYCLES * CYCLE_V * MM_PER_S_PER_V * CYCLE_MS / 1000
    return round(credit - moved_mm / wound_mm - 0.01, 3)
