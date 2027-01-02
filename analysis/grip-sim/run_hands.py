"""Does the glove help smaller and larger hands as well? Steady pulls, as in run_grip.py.

Usage: python run_hands.py            (about three minutes, JOBS processes, 4 if not set)

The whole hand is made 10 % smaller or 12 % larger than the one in the CAD, with the rings,
bands and housings on it. That covers most adults. The pull of the motors stays the same.
"""
import os
from multiprocessing import Pool

import numpy as np

import model
from run_grip import FRICTION, PLACES, PULL, one

HANDS = ((0.90, "10% smaller"), (1.0, "as in the CAD"), (1.12, "12% larger"))
SIZES = (30, 35, 40, 50)
EFFORT = 0.3


def case(c):
    hand, size, place = c
    model.hand_size(hand)
    try:
        r = one((size, place, EFFORT, FRICTION, "braces", PULL, 0.0, 0.5, 1.0))
    except Exception:                              # the handle does not fit this hand and place
        return hand, size, None, None
    return hand, size, r["grip1"] - r["grip0"], r["grip0"]


if __name__ == "__main__":
    with Pool(int(os.environ.get("JOBS", 4))) as p:
        rows = p.map(case, [(h, s, pl) for h, _ in HANDS for s in SIZES for pl in PLACES], chunksize=1)
    print("grip added by a full pull at medium squeeze, knuckles held steady, N: median (middle half of the tries)")
    print("%-16s" % "hand" + "".join("%22s" % ("%d mm handle" % s) for s in SIZES))
    for h, name in HANDS:
        line = "%-16s" % name
        for s in SIZES:
            a = [r[2] for r in rows if r[0] == h and r[1] == s and r[2] is not None]
            line += "%22s" % ("%.0f (%.0f to %.0f) of %d" % (np.median(a), *np.percentile(a, [25, 75]), len(a)) if len(a) > 3 else "-")
        print(line)
