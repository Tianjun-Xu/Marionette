"""Many grips with the glove's own program on the simulated hand. See run_program.py.

Usage: python run_sessions.py            (about four minutes, five processes)
       SKIN=0.74 python run_sessions.py  (with another glove surface, see run_skin.py)
"""
import os
from multiprocessing import Pool

import numpy as np

from run_program import HandRig, session

FRICTION = 0.09                 # greased line, as in run_grip.py
SKIN = float(os.environ.get("SKIN", 0.5))
# In half of the grips the wearer relaxes to half the effort while holding on.
CASES = [(size, (place, tilt), effort, effort / 2 if k % 2 else None)
         for k, (size, place, tilt, effort) in enumerate(
             (s, p, t, e) for s in (40, 50, 70)
             for p, t in ((-26, 8), (-20, 16), (-14, 8), (-8, 14))
             for e in (0.15, 0.25, 0.40))]


def without_glove(size, place, effort, small=None):
    """The same squeeze with the motors never running. small: what the small muscles of the palm
    did while the glove pulled, if the wearer used them to keep the knuckles in place."""
    r = HandRig(size, place, FRICTION, skin_friction=SKIN, GRIP_ENABLED=False)
    r.run(1500)
    r.want(effort)
    r.run(1000)
    r.hw.small = small
    r.run(1500)
    return r.hw.g.averaged(0.1)[1]


def one(case):
    size, place, effort, relax, brace = case
    try:
        r = session(size, place, friction=FRICTION, effort=effort, relax=relax, brace=brace,
                    skin_friction=SKIN)
    except Exception as e:                      # a crash of the program is a result too
        return dict(size=size, place=place, effort=effort, brace=brace, crash=repr(e))
    t = np.array(r.pop("trace"))
    r["brace"] = brace
    r["bare"] = without_glove(size, place, effort)
    r["braced"] = without_glove(size, place, effort, np.array(r["small"])) if brace else r["bare"]
    r["lowest_wound"] = float(t[:, -4:].min())
    r["peak_line"] = float(t[:, 3:7].max())
    return r


if __name__ == "__main__":
    with Pool(int(os.environ.get("JOBS", 5))) as p:
        rows = p.map(one, [c + (b,) for b in (False, True) for c in CASES], chunksize=1)
    print("handle place      effort  started held  line pull at the pack, N     grip N  let go after  line left  state log")
    for r in rows:
        if "crash" in r:
            print(r)
            continue
        print("%3d mm %-10s %3.0f%%    %-5s %-5s %-28s %4.0f   %-5s %.2f s  %-20s %s" % (
            r["size"], r["place"], r["effort"] * 100, "yes" if r["started"] else "NO", "yes" if r["held"] else "NO",
            r["line"], r["grip"], "yes" if r["let_go"] else "NO", r["seconds_to_notice"], r["line_after"],
            "/".join(x[2][:4] for x in r["log"])))
    ok = [r for r in rows if r.get("started")]
    pulls = np.array([r["line"] for r in ok])
    print("\nstarted %d of %d; lines with more than 5 N of pull: %d of %d; noticed the open hand: %d of %d, slowest %.2f s"
          % (len(ok), len(rows), (pulls > 5).sum(), pulls.size, sum(r["let_go"] for r in ok), len(ok),
             max(r["seconds_to_notice"] for r in ok)))
    eased = [r for r in ok if r["relax"] is not None]
    print("kept hold while the wearer relaxed: %d of %d; seconds from start to hold: median %.1f, slowest %.1f"
          % (sum(r["kept_while_relaxed"] for r in eased), len(eased),
             np.median([r["seconds_to_hold"] for r in ok]), max(r["seconds_to_hold"] for r in ok)))
    print("let go and felt again: %d of %d" % (sum(r["felt_again"] for r in eased), len(eased)))
    for b, how in ((False, "same muscles, the knuckles give way"), (True, "wearer keeps the knuckles in place")):
        print("\ngrip added by the program, N: median of four places (%s)" % how)
        for size in (40, 50, 70):
            print("  %d mm: " % size + ", ".join("%.0f at %.0f%% effort" % (
                np.median([r["grip"] - r["bare"] for r in ok
                           if r["size"] == size and r["effort"] == e and r["brace"] == b]), 100 * e)
                for e in (0.15, 0.25, 0.40)))
            if b:
                print("          of this by the glove alone: " + ", ".join("%.0f" % np.median(
                    [r["grip"] - r["braced"] for r in ok if r["size"] == size and r["effort"] == e and r["brace"]])
                    for e in (0.15, 0.25, 0.40)))
