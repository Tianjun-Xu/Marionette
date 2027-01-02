"""Does the glove's help follow the wearer? Light to firm squeezes, and easing off in a hold.

Usage: python run_adaptive.py           (about four minutes, five processes; writes media/adaptive_help.png)

Every grip is run with and without the glove. In the third part the wearer starts with a firm
squeeze, then eases off and goes on holding.
"""
import os
from multiprocessing import Pool

import numpy as np

from run_program import HandRig

FRICTION = 0.09                 # greased tendon, as in run_grip.py
PLACES = ((-20, 16), (-8, 14))
EFFORTS = (0.05, 0.10, 0.15, 0.25, 0.40, 0.60)
EASE = ((0.40, 0.20), (0.40, 0.10), (0.25, 0.12))


def grip(rig):
    return rig.hw.g.averaged(0.1)[1]


def one(case):
    size, place, effort, later, brace, glove = case
    r = HandRig(size, place, FRICTION, GRIP_ENABLED=glove)
    g = r.hw.g
    if glove:
        r.run(6000, lambda: r.state == "READY")
        r.run(300)
    else:
        r.run(1500)
    r.want(effort)
    started = glove and r.run(3000, lambda: r.state == "CLOSING")
    if started:
        if brace:
            g.hold_knuckle = g.d.qpos[g.q["knuckle"]].copy()
        r.run(9000, lambda: r.state == "HOLDING")
        r.run(700)
    elif not glove:
        r.run(2500)
    first, pull = grip(r), g.pull[:, 0].copy()
    out = dict(size=size, place=place, effort=effort, later=later, brace=brace, glove=glove, started=bool(started),
               grip=first, pull=pull.tolist(), state=r.state)
    if later is not None:
        r.want(later)
        r.run(7000)
        if glove:                           # it may let go for a moment to feel the squeeze again
            r.run(12000, lambda: r.state == "HOLDING")
            r.run(700)
            out["again"] = any("feel your squeeze again" in e for e in r.ctl.events)
        out.update(grip_later=grip(r), pull_later=g.pull[:, 0].tolist(), state_later=r.state)
    out["log"] = [x[2] for x in r.log]
    return out


def picture(curves):
    """curves: {handle: [(own squeeze, squeeze with the glove), ...]}"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, soft, grid = "#1f2328", "#59636e", "#e4e8ec"
    fig, ax = plt.subplots(figsize=(8.6, 5.4), dpi=150, facecolor="white")
    top = 235
    ax.plot([0, top], [0, top], color=soft, lw=1.2, ls=(0, (4, 3)))
    ax.text(209, 191, "no glove", color=soft, fontsize=10, rotation=41, ha="center", va="center")
    for (size, line), hue in zip(curves.items(), ("#2a78d6", "#d98200", "#1a9a6c")):
        x, y = np.array(line).T
        ax.plot(x, y, color=hue, lw=2, marker="o", ms=6, label="%d mm handle" % size)
    ax.set_title("Squeeze with the glove, N", loc="left", fontsize=11, color=ink)
    ax.set_xlabel("your own squeeze, N", color=soft)
    ax.legend(frameon=False, fontsize=10, labelcolor=ink, loc="upper left")
    ax.set_xlim(0, top)
    ax.set_ylim(0, top)
    ax.grid(color=grid, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=soft, length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout()
    here = os.path.dirname(os.path.abspath(__file__))
    fig.savefig(os.path.join(os.path.dirname(os.path.dirname(here)), "media", "adaptive_help.png"), facecolor="white")


if __name__ == "__main__":
    grips = [(s, p, e, None, True) for s in (40, 50, 70) for p in PLACES for e in EFFORTS]
    eased = [(s, p, a, b, True) for s in (40, 50) for p in PLACES for a, b in EASE]
    with Pool(int(os.environ.get("JOBS", 5))) as pool:
        rows = pool.map(one, [c + (g,) for c in grips + eased for g in (False, True)], chunksize=1)
    pair = lambda want: [(a, b) for a, b in zip(rows[::2], rows[1::2]) if want(a)]
    print("handle  effort |  own squeeze  with the glove  added   times | tendon pull, N")
    curves = {}
    for s in (40, 50, 70):
        for e in EFFORTS:
            m = pair(lambda a: a["size"] == s and a["effort"] == e and a["later"] is None)
            own, got = np.mean([a["grip"] for a, _ in m]), np.mean([b["grip"] for _, b in m])
            curves.setdefault(s, []).append((own, got))
            print("%3d mm   %3.0f%%   |   %4.0f N        %4.0f N       %+4.0f N   %.2f | %s%s" % (
                s, 100 * e, own, got, got - own, got / own, np.mean([b["pull"] for _, b in m], 0).round(0),
                "" if all(b["started"] for _, b in m) else "   no help in %d of %d" % (sum(not b["started"] for _, b in m), len(m))))
    print("\neasing off in a hold: handle, effort | own squeeze before, after | with the glove before, after | times before, after | held, felt again")
    for s in (40, 50):
        for a0, b0 in EASE:
            m = pair(lambda a: a["size"] == s and a["effort"] == a0 and a["later"] == b0)
            q = lambda k, i: np.mean([x[i][k] for x in m])
            print("  %d mm, %.0f%% to %.0f%% | %3.0f %3.0f N | %3.0f %3.0f N | %.2f %.2f | %d of %d, %d" % (
                s, 100 * a0, 100 * b0, q("grip", 0), q("grip_later", 0), q("grip", 1), q("grip_later", 1),
                q("grip", 1) / q("grip", 0), q("grip_later", 1) / q("grip_later", 0),
                sum(x[1]["state_later"] in ("HOLDING", "CLOSING") for x in m), len(m),
                sum(x[1]["again"] for x in m)))
    picture(curves)
