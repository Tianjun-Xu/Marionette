"""Four motors pull, the gears hold, then the red lever is flipped.

Usage: python run_release.py           (about a minute; writes four pictures in media/)
"""
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mujoco
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize

from pack import FINGERS, ROOT, TRAVEL, Pack, smooth

MEDIA = os.path.join(ROOT, "media")
OFF, FLIP, TURN, FREE, END = 4500, 5000, 600, 5700, 6000        # ms
INK, SOFT, GRID = "#1f2328", "#59636e", "#e4e8ec"
TENSION = Normalize(0, 40)
COLORS = matplotlib.colormaps["YlOrRd"]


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


class Camera:
    def __init__(self, pack, size):
        self.r = mujoco.Renderer(pack.m, size[1], size[0])
        self.keep = pack.m.geom_rgba.copy()

    def shot(self, pack, look, distance, azimuth, elevation, plate):
        """plate: how solid the release plate is drawn. The lid is left out."""
        m = pack.m
        m.geom_rgba[:] = self.keep
        for n in pack.lid:
            m.geom(n).rgba[3] = 0
        m.geom(pack.cover).rgba[3] = plate
        for f, T in zip(FINGERS, pack.tension()):
            m.geom(pack.line[f]).rgba[:] = COLORS(TENSION(T)) if T > 0.5 else (0.95, 0.95, 0.9, 1)
        c = mujoco.MjvCamera()
        c.lookat[:], c.distance, c.azimuth, c.elevation = look, distance, azimuth, elevation
        self.r.update_scene(pack.d, c)
        return self.r.render()


def scale(fig, box):
    b = fig.colorbar(ScalarMappable(TENSION, COLORS), cax=fig.add_axes(box), orientation="horizontal")
    b.set_label("pull in the tendon, N", fontsize=11, color=SOFT)
    b.ax.tick_params(colors=SOFT)
    b.outline.set_visible(False)


def pictures(shots):
    fig = plt.figure(figsize=(11, 8.1), dpi=130, facecolor="white")
    ax = fig.add_axes([0, 0.1, 1, 0.9])
    ax.imshow(shots["pull"])
    ax.axis("off")
    scale(fig, [0.3, 0.068, 0.4, 0.02])
    fig.savefig(os.path.join(MEDIA, "motor_pack.png"), facecolor="white")
    ax.imshow(shots["free"])
    fig.savefig(os.path.join(MEDIA, "red_lever.png"), facecolor="white")
    fig = plt.figure(figsize=(14, 6.1), dpi=130, facecolor="white")
    for k, (key, title) in enumerate((("down", "Red lever down: the gears hold all four tendons"),
                                      ("up", "Red lever up: the sleds have run forward, all four tendons are slack"))):
        ax = fig.add_axes([0.005 + 0.4975 * k, 0.13, 0.4925, 0.81])
        ax.imshow(shots[key])
        ax.axis("off")
        ax.set_title(title, fontsize=12.5, color=INK, loc="left")
    scale(fig, [0.35, 0.088, 0.3, 0.024])
    fig.savefig(os.path.join(MEDIA, "red_lever_steps.png"), facecolor="white")
    plt.close("all")


def plot(r):
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.6), dpi=140, facecolor="white", width_ratios=(1.25, 1))
    hue = ("#2a78d6", "#1a9a6c", "#d98200", "#a04fc4")
    for k, f in enumerate(FINGERS):
        a.plot(r[:, 0] / 1000, r[:, 1 + k], color=hue[k], lw=2)
        late = (r[:, 0] >= FLIP) & (r[:, 0] < FREE)
        b.plot(r[late, 17], r[late, 1 + k], color=hue[k], lw=2, label=f)
    a.text(2.0, 27, "index, middle and ring", color=INK, fontsize=10, ha="left")
    a.text(2.0, 12.2, "little", color=INK, fontsize=10)
    a.axvspan(OFF / 1000, FLIP / 1000, color="#f3f5f7", zorder=0)
    a.text((OFF + FLIP) / 2000, 42, "motors off,\ngears hold", ha="center", va="top", color=SOFT, fontsize=9)
    a.text(5.55, 24, "red\nlever up", color=SOFT, fontsize=9)
    a.set_xlabel("time, s", color=SOFT)
    b.set_xlabel("angle of the red lever, degrees", color=SOFT)
    b.legend(frameon=False, fontsize=10, labelcolor=INK)
    for ax in (a, b):
        ax.set_title("Pull in each tendon, N", loc="left", fontsize=11, color=INK)
        ax.set_ylim(0, 43)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=SOFT, length=0)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
    a.set_xlim(0, END / 1000)
    b.set_xlim(0, 92)
    fig.tight_layout(w_pad=2.5)
    fig.savefig(os.path.join(MEDIA, "pack_release.png"), facecolor="white")


if __name__ == "__main__":
    t0 = time.time()
    p = Pack()
    wide, half = Camera(p, (1430, 948)), Camera(p, (900, 640))
    shots = {}

    def frame(p, t):
        if t in (OFF - 1, END - 1):
            shots["pull" if t < FLIP else "free"] = wide.shot(p, (7, 43, 44), 128, 72, -52, 0.0)
        if t in (FLIP - 1, END - 1):
            shots["down" if t < FLIP else "up"] = half.shot(p, (4, 38, 44), 138, 52, -42, 0.16)
    p, r = run(p, frame)
    print("%.0f s" % (time.time() - t0))
    report(r)
    pictures(shots)
    plot(r)
