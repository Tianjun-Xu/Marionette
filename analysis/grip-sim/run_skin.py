"""How much does the glove's fabric matter? Steady pulls, as in run_grip.py, with three measured frictions.

Usage: python run_skin.py            (about three minutes, JOBS processes, 4 if not set)

Friction on an aluminum handle, from https://stacks.cdc.gov/view/cdc/114984 (Hur and others):
polyester glove 0.32, bare hand 0.50, latex glove 0.74.
"""
import os
from multiprocessing import Pool

import numpy as np

from run_grip import FRICTION, PLACES, PULL, one

SKINS = ((0.32, "polyester knit, no coating"), (0.50, "bare hand, used elsewhere here"), (0.74, "latex-coated"))
SIZES = (35, 40, 50)
EFFORT = 0.3


def case(c):
    skin, size, place = c
    r = one((size, place, EFFORT, FRICTION, "braces", PULL, 0.0, skin, 1.0))
    return skin, size, r["grip1"] - r["grip0"], r["grip0"]


if __name__ == "__main__":
    with Pool(int(os.environ.get("JOBS", 4))) as p:
        rows = p.map(case, [(k, s, pl) for k, _ in SKINS for s in SIZES for pl in PLACES], chunksize=1)
    print("grip added by a full pull at medium squeeze, knuckles held steady, N: median (middle half of the tries)")
    print("%-32s" % "glove" + "".join("%22s" % ("%d mm handle" % s) for s in SIZES))
    for k, name in SKINS:
        line = "%-32s" % name
        for s in SIZES:
            a = [r[2] for r in rows if r[0] == k and r[1] == s]
            line += "%22s" % ("%.0f (%.0f to %.0f)" % (np.median(a), *np.percentile(a, [25, 75])))
        print(line)
