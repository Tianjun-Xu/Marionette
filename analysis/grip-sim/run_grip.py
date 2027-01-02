"""How much grip does the glove add? Steady pulls on a round handle, over many cases.

Usage: python run_grip.py            (about three minutes, six processes)

"Grip" is the force with which the four fingers press the handle into the hand.
Every case is run with the handle in eight places, because nobody holds it the same way twice.
  same     the wearer's muscles do exactly the same before and while the glove pulls
  braces   the wearer also holds the knuckles in place with the small muscles of the palm
"""
import sys
from multiprocessing import Pool

import numpy as np

from glove import KINDS, LITTLE_N, Glove

PULL = 37.0                     # N on each line where it leaves the pack, as tuned (3.8 kg)
FRICTION = 0.09                 # greased line that passes the bend test in docs/assembly.md
PLACES = [(p, t) for p in (-20, -15, -10, -5) for t in (10, 18)]     # mm past the knuckles, tilt in degrees


MORE = {}                       # other settings of the model, for trying design changes


def squeeze(case, small=None):
    size, (place, tilt), effort, friction, wearer, pull, wrist, skin, muscles = case
    g = Glove(size, line_friction=friction, handle_at=place, tilt=tilt, wrist_bend=wrist,
              skin_friction=skin, small_muscles=muscles, **MORE)
    g.close_on_handle(share=0.12)
    def rise(t):
        for k in KINDS:
            to = effort if k != "small" or small is None else small
            g.effort[k] = 0.12 + (to - 0.12) * min(1, t / 0.3)
    g.run(0.8, rise)
    return g


def one(case):
    size, place, effort, friction, wearer, pull, wrist, skin, muscles = case
    g = squeeze(case)
    before, grip0 = g.averaged(0.1)
    g.slack_line(2.0)
    if wearer == "braces":
        g.hold_knuckle = g.d.qpos[g.q["knuckle"]].copy()
    pulls = np.array([pull, pull, pull, min(pull, LITTLE_N)])
    def wind(t):
        g.wound += np.clip((pulls * min(1, t / 0.3) - g.pull[:, 0]) * 0.02, -0.1, 0.1)
    g.run(1.0, wind)
    middle = g.averaged(0.1)[1]
    g.run(0.3, wind)
    after, grip1 = g.averaged(0.2)
    alone = grip0                                   # the same muscles without the glove
    if wearer == "braces":
        alone = squeeze(case, small=np.array(g.used["small"])).averaged(0.1)[1]
    return dict(size=size, place=place, effort=effort, friction=friction, wearer=wearer, pull=pull, wrist=wrist,
                skin=skin, muscles=muscles, grip0=grip0, grip1=grip1, middle=middle, alone=alone,
                before=before.tolist(), after=after.tolist(), tension=g.pull.tolist(), bends=g.bends().tolist())


def many(cases):
    with Pool(6) as p:
        return p.map(one, cases, chunksize=1)


def group(rows, *key):
    out = {}
    for r in rows:
        out.setdefault(tuple(r[k] for k in key), []).append(r)
    return out


def show(rs, what="grip0"):
    x = np.array([r["grip1"] - r[what] for r in rs])
    return "%4.0f (%.0f to %.0f)" % (np.median(x), *np.percentile(x, [25, 75]))


if __name__ == "__main__":
    P, F = PLACES, FRICTION
    base = [(d, p, e, F, w, PULL, 0, .5, 1.0) for d in (35, 40, 50, 70) for p in P for e in (0.1, 0.4, 1.0)
            for w in ("same", "braces") if not (e == 1.0 and w == "braces")]
    rest = [(d, p, 0.4, f, "braces", t, w, s, 1.0) for d in (40, 50) for p in P for f, t, w, s in (
            (.06, PULL, 0, .5), (.12, PULL, 0, .5), (.16, PULL, 0, .5), (.21, PULL, 0, .5),
            (F, 32, 0, .5), (F, PULL, 40, .5), (F, PULL, 0, .3), (F, PULL, 0, .8))]
    if "--quick" in sys.argv:
        base, rest = [c for c in base if c[0] == 50], rest[:8]
    rows = many(base + rest)
    n = len(base)
    print("Added grip, N: median (middle half) over eight ways to hold the handle. %.0f N on each line, %.1f N on the little finger's.\n" % (PULL, LITTLE_N))
    print("handle  effort  own grip | same muscles       | knuckles braced: total   the glove's own part")
    t = group(rows[:n], "size", "effort", "wearer")
    for size in sorted({c[0] for c in base}):
        for e in (0.1, 0.4, 1.0):
            a, b = t[size, e, "same"], t.get((size, e, "braces"))
            print("%3d mm   %3.0f%%    %4.0f    | %-18s | %-18s       %s" % (size, e * 100, np.mean([r["grip0"] for r in a]),
                  show(a), show(b) if b else "no strength left", show(b, "alone") if b else ""))
    print("\nother changes (40% effort, knuckles braced): total")
    for q, v in group(rows[n:], "size", "friction", "pull", "wrist", "skin").items():
        print("  %d mm, line friction %.2f, pull %.0f N, wrist bent %2.0f deg, skin friction %.1f: %s" % (*q, show(v)))
    r = [x for x in rows[:n] if x["size"] == 50 and x["effort"] == 0.4 and x["wearer"] == "braces"]
    d = np.median([np.array(x["after"]).sum(1) - np.array(x["before"]).sum(1) for x in r], 0)
    print("\nadded per finger, index to little, N:", d.round(1))
    print("line pull at the pack, near and far strand, N:\n", np.mean([x["tension"] for x in r], 0).round(1))
    late = np.array([abs(x["grip1"] - x["middle"]) for x in rows])
    print("\nstill changing over the last 0.3 s: typical %.1f N, nine in ten below %.1f N, worst %.1f N"
          % (np.median(late), np.percentile(late, 90), late.max()))
