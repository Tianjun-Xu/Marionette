"""How much line must come free before the hand is let go, and can the hand still open?

Usage: python run_release.py
"""
from multiprocessing import Pool

import numpy as np

from glove import FINGERS, Glove


def one(case):
    size, place, tilt = case
    g = Glove(size, handle_at=place, tilt=tilt)
    for k, deg in (("knuckle", -12), ("middle", -18), ("end", -8)):          # open hand, line just slack
        g.d.qpos[g.q[k]] = np.radians(deg)
    import mujoco
    mujoco.mj_forward(g.m, g.d)
    open_length = g.d.ten_length[g.line_ten].sum(1) * 1000
    g.close_on_handle(share=0.12)
    g.run(0.4, lambda t: g.set_effort(0.12 + 0.2 * min(1, t / 0.2)))
    closed = g.d.ten_length[g.line_ten].sum(1) * 1000
    g.slack_line(2.0)
    g.run(0.9, lambda t: g.wound.__iadd__(np.clip((37 * min(1, t / 0.3) - g.pull[:, 0]) * 0.02, -0.1, 0.1)))
    held = g.pull.copy()
    f0 = g.averaged(0.05)[1]
    pulled = g.wound.copy()
    gone = np.full(4, np.nan)                                   # slide of the housing at which the line is slack
    for mm in np.arange(0.5, 20.1, 0.5):
        g.give[:] = mm
        g.run(0.02)
        slack = g.pull[:, 1:].max(1) < 0.5
        gone = np.where(np.isnan(gone) & slack, mm, gone)
        if slack.all():
            break
    g.run(0.1)
    after = g.averaged(0.05)[1]
    # Line that has to come back out before the fingers can open fully again.
    back = open_length - closed + pulled - 2.0
    return dict(case=case, held=held[:, 0], grip=f0, slack_at=gone, after=after, wound=pulled, back=back)


if __name__ == "__main__":
    np.set_printoptions(precision=1, suppress=True, linewidth=160)
    cases = [(d, p, t) for d in (40, 50, 70) for p, t in ((-26, 8), (-18, 14), (-10, 14))]
    with Pool(5) as p:
        rows = p.map(one, cases, chunksize=1)
    print("handle, place | housing slide until the line is slack, mm | line needed for a fully open hand, mm | grip before -> after, N")
    for r in rows:
        print(r["case"], r["slack_at"], r["back"], "%.0f -> %.0f" % (r["grip"], r["after"]))
    print("\nmost, over all: slack after %.1f mm of slide; fully open needs %.1f mm (%s)" % (
        np.nanmax([r["slack_at"] for r in rows]), max(r["back"].max() for r in rows),
        FINGERS[int(np.argmax([r["back"] for r in rows]) % 4)]))
