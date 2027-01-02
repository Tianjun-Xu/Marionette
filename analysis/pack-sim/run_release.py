"""Four motors pull, the gears hold, then the red lever is flipped.

Usage: python run_release.py           (about a minute; writes media/pack_release.png)
       python pictures.py              draws the pack itself
"""
import os
import time

import numpy as np

from pack import FINGERS, ROOT, TRAVEL, Pack, smooth

import studio                                                               # noqa: E402  (pack.py adds its folder to the path)

MEDIA = os.path.join(ROOT, "media")
OFF, FLIP, TURN, FREE, END = 4500, 5000, 600, 5700, 6000        # ms


def run(pack=None, frame=None):
    """frame(pack, t) is called at every ms."""
    p = pack or Pack()
    rows, every = [], int(round(1 / p.m.opt.timestep))
    for k in range(END * every):
        t = k / every
        p.power = t < OFF
        lever = None if t < FLIP or t > FREE else np.radians(90) * smooth((t - FLIP) / TURN)
        T = p.step(lever)
        if k % every == 0:
            d = p.d
            push = d.actuator_force[p.finger] / 33 if lever is not None else 0
            rows.append([t, *T, *np.degrees(d.qpos[p.catch]), *d.qpos[p.slide], *d.qpos[p.ferrule],
                         np.degrees(d.qpos[p.flip]), d.qpos[p.out], np.degrees(d.qpos[p.plate]), push, p.tongue()])
            if frame:
                frame(p, t)
    return p, np.array(rows)


def report(r):
    at = lambda t: r[np.searchsorted(r[:, 0], t)]
    print("full pull, N:                     ", at(OFF - 1)[1:5].round(1))
    print("held by the gears 0.5 s later, N: ", at(FLIP - 1)[1:5].round(1))
    after = r[r[:, 0] >= FLIP]
    for k, f in enumerate(FINGERS):
        free = after[after[:, 1 + k] < 2]
        print("  %-7s %s" % (f, "never slack" if not len(free) else "slack at %.0f deg of the red lever, pin turned %.0f deg, sled %.1f mm forward" % (
            free[0, 17], free[0, 5 + k], free[0, 13 + k] - free[0, 9 + k])))
    print("finger force at the end of the red lever, at most %.1f N (%.2f kg); pull on the plate %.0f N" % (
        after[:, 20].max(), after[:, 20].max() / 9.81, after[:, 21].max()))
    up = at(FREE - 1)
    print("red lever up: screw out %.2f mm, plate turned %.1f deg, pins turned %.1f deg (CAD: 7.06, 5.2, 28.6)" % (up[18], up[19], up[5]))
    print("left to slide after slack, mm:     ", (TRAVEL - (after[-1, 13:17] - after[-1, 9:13])).round(1))
    print("red lever at the end, nobody holding it: %.0f deg" % after[-1, 17])


def plot(r):
    """Pull in the tendons, over time and over the lever's angle."""
    from matplotlib.ticker import MultipleLocator
    fig, (a, b) = studio.chart(1920, 760, 1, 2, width_ratios=(1.35, 1), sharey=True)
    for k, f in enumerate(FINGERS):
        a.plot(r[:, 0] / 1000, r[:, 1 + k], color=studio.HUES[k])
        late = (r[:, 0] >= FLIP) & (r[:, 0] < FREE)
        b.plot(r[late, 17], r[late, 1 + k], color=studio.HUES[k], label=f.capitalize())
    a.axvspan(OFF / 1000, FLIP / 1000, color="#272d38", zorder=0)
    for x, y, text, c in ((1.9, 27.5, "Index, middle and ring", studio.INK), (1.9, 12.4, "Little", studio.INK),
                          ((OFF + FLIP) / 2000, 42.5, "Motors off,\ngears hold", studio.SOFT), (5.62, 24, "Red lever\nflipped", studio.SOFT)):
        a.text(x, y, text, color=c, fontsize=10, ha="center" if x > 4 else "left", va="top" if y > 40 else "center")
    a.set(title="Pull in each tendon, N", xlabel="Time, s", xlim=(0, END / 1000), ylim=(0, 44))
    b.set(title="While the red lever turns, N", xlabel="Angle of the red lever, degrees", xlim=(0, 92))
    b.legend(loc="center right", fontsize=10)
    b.xaxis.set_major_locator(MultipleLocator(15))
    fig.tight_layout(w_pad=3)
    fig.savefig(os.path.join(MEDIA, "pack_release.png"))


if __name__ == "__main__":
    t0 = time.time()
    p, r = run()
    print("%.0f s" % (time.time() - t0))
    report(r)
    plot(r)
