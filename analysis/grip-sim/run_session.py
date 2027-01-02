"""One whole session with the glove's own program on the simulated hand: grip, hold, ease off, let go.

Usage: python run_session.py        (about a minute; writes media/session.png)
"""
import os
import sys

import numpy as np

from run_program import HERE, HandRig

sys.path.insert(0, os.path.dirname(HERE))
import studio                                                               # noqa: E402

SIZE, PLACE, FRICTION = 40, (-14, 8), 0.09      # handle, mm; how it lies in the hand; greased tendon
FIRM, LIGHT = 0.40, 0.20                        # the wearer's effort, before and after easing off
HOLD, EASED = 3000, 6000                        # ms


def session(glove, until=None):
    """until: the times (ms) at which the wearer squeezes, eases off and opens the hand. None: as the program goes along."""
    r = HandRig(SIZE, PLACE, FRICTION, GRIP_ENABLED=glove)
    g, now = r.hw.g, lambda: r.hw.time_ms
    if until:
        for t, effort in zip(until[1:], (0.0, FIRM, LIGHT, 0.0)):
            r.want(effort)
            r.run(max(1, int(t - now())))
        return r, until
    marks = [0]
    r.run(6000, lambda: r.state == "READY")
    r.run(700)
    marks.append(now())
    r.want(FIRM)
    r.run(3000, lambda: r.state == "CLOSING")
    g.hold_knuckle = g.d.qpos[g.q["knuckle"]].copy()        # the wearer keeps the knuckles steady
    r.run(9000, lambda: r.state == "HOLDING")
    r.run(HOLD)
    marks.append(now())
    r.want(LIGHT)
    r.run(EASED)
    marks.append(now())
    g.hold_knuckle = None
    r.want(0.0)
    r.run(8000, lambda: r.state in ("RELEASING", "READY"))
    r.run(8000, lambda: r.state == "READY")
    r.run(800)
    marks.append(now())
    return r, marks


def picture(r, marks, bare):
    t, b, end = np.array(r.hw.trace), np.array(bare.hw.trace), marks[-1] / 1000
    fig, (a, c) = studio.chart(1100, 2, 1, sharex=True, height_ratios=(1.35, 1))
    steps = [(0.0, "OFF")] + [(x[0], x[2]) for x in r.log] + [(end, None)]
    for (t0, state), (t1, _) in zip(steps, steps[1:]):
        for ax in (a, c):
            if state in ("CLOSING", "RELEASING"):           # the motors are running
                ax.axvspan(t0, t1, color=studio.SHADE, lw=0, zorder=0)
        if t1 - t0 > 0.7:
            a.text((t0 + t1) / 2, 1.02, state.capitalize(), transform=a.get_xaxis_transform(), ha="center", color=studio.SOFT)
    a.plot(b[:, 0], b[:, 2], color=studio.OWN, lw=1.6, ls=(0, (4, 3)), label="Without the glove")
    a.plot(t[:, 0], t[:, 2], color=studio.GLOVE, label="With the glove")
    a.legend(loc="upper left", bbox_to_anchor=(0.57, 0.99))
    top = a.get_ylim()[1] * 1.12
    for x, what in zip(marks[1:4], ("squeezes", "eases off", "opens the hand")):
        for ax in (a, c):
            ax.axvline(x / 1000, color=studio.INK, lw=1, ls=(0, (2, 3)))
        a.text(x / 1000 + 0.12, top * 0.04, "Wearer\n" + what, color=studio.INK, va="bottom")
    for k, f in enumerate(("Index", "Middle", "Ring", "Little")):
        c.plot(t[:, 0], t[:, 3 + k], color=studio.HUES[k], label=f)
    c.legend(loc="upper left", handlelength=1.3)
    a.set(ylim=(0, top), xlim=(0, end))
    a.set_title("Grip force, N", pad=40)
    c.set(title="Pull in each tendon, N", xlabel="Time, s", ylim=(0, 42))
    fig.tight_layout(h_pad=1.6, pad=1.4)
    fig.savefig(os.path.join(os.path.dirname(os.path.dirname(HERE)), "media", "session.png"))


if __name__ == "__main__":
    r, marks = session(True)
    bare, _ = session(False, marks)
    print("state changes:", ", ".join("%.1f s %s" % (x[0], x[2]) for x in r.log))
    for e in r.ctl.events:
        print("  ", e)
    t, b = np.array(r.hw.trace), np.array(bare.hw.trace)
    for what, x in (("firm squeeze", marks[2]), ("eased off", marks[3])):
        near = lambda q: q[(q[:, 0] > x / 1000 - 0.5) & (q[:, 0] <= x / 1000), 2].mean()
        print("%s: %.0f N without the glove, %.0f N with it" % (what, near(b), near(t)))
    picture(r, marks, bare)
