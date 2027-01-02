"""Runs power_cut.cir in ngspice and plots the result.

Usage: python picture.py [path to ngspice_con]      (a few seconds; writes media/power_cut.png)
"""
import os
import subprocess
import sys
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = os.path.join(os.path.dirname(os.path.dirname(HERE)), "media")
INK, SOFT, GRID = "#1f2328", "#59636e", "#e4e8ec"
BLUE = "#2a78d6"


def run(program):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([program, "-b", os.path.join(HERE, "power_cut.cir")], cwd=d, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        x = np.loadtxt(os.path.join(d, "power_cut.txt"))
    return x[:, 0] * 1000, {"vm": x[:, 1], "gate": x[:, 5], "amps": x[:, 7]}


def main(program="ngspice_con"):
    t, y = run(program)
    fig, axes = plt.subplots(3, 1, figsize=(9, 6.6), sharex=True, dpi=150)
    rows = (("amps", "Motor current, A", 1.25), ("vm", "Motor supply, V", 10), ("gate", "Gate of Q1, V", 10))
    for ax, (key, title, top) in zip(axes, rows):
        ax.axvspan(50, 300, color="#f3f5f7", zorder=0)
        ax.plot(t, y[key], color=BLUE, lw=2)
        ax.set_ylim(-0.04 * top, top)
        ax.set_title(title, loc="left", fontsize=11, color=INK)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(colors=SOFT, length=0, labelsize=10)
    off = t[(t > 50) & (y["amps"] < 0.05)][0]
    axes[0].annotate("gone after %.0f ms" % (off - 50), (off, 0.05), (off + 14, 0.5), color=INK, fontsize=10,
                     arrowprops=dict(arrowstyle="-", color=SOFT, lw=0.8))
    axes[0].text(175, 1.06, "red lever up", ha="center", color=SOFT, fontsize=10)
    axes[0].text(350, 0.14, "power is back,\nmotors stay off", ha="center", color=SOFT, fontsize=10)
    axes[-1].set_xlabel("time, ms", color=SOFT, fontsize=10)
    axes[-1].set_xlim(0, 400)
    fig.tight_layout(h_pad=1.2)
    fig.savefig(os.path.join(MEDIA, "power_cut.png"), facecolor="white")


if __name__ == "__main__":
    main(*sys.argv[1:2])
