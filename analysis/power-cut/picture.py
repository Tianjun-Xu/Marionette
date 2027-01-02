"""Runs power_cut.cir in ngspice and plots the result.

Usage: python picture.py [path to ngspice_con]      (a few seconds; writes media/power_cut.png)
"""
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = os.path.join(os.path.dirname(os.path.dirname(HERE)), "media")
sys.path.insert(0, os.path.dirname(HERE))
import studio                                                               # noqa: E402


def run(program):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([program, "-b", os.path.join(HERE, "power_cut.cir")], cwd=d, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        x = np.loadtxt(os.path.join(d, "power_cut.txt"))
    return x[:, 0] * 1000, {"vm": x[:, 1], "gate": x[:, 5], "amps": x[:, 7]}


def main(program="ngspice_con"):
    t, y = run(program)
    fig, axes = studio.chart(1920, 1180, 3, 1, sharex=True)
    rows = (("amps", "Motor current, A", 1.25, studio.BLUE), ("vm", "Motor supply, V", 10, studio.GREEN), ("gate", "Gate of Q1, V", 10, studio.VIOLET))
    for ax, (key, title, top, hue) in zip(axes, rows):
        ax.axvspan(50, 300, color="#272d38", zorder=0)
        ax.plot(t, y[key], color=hue)
        ax.set(title=title, ylim=(-0.04 * top, top))
        ax.grid(axis="x", visible=False)
    off = t[(t > 50) & (y["amps"] < 0.05)][0]
    axes[0].annotate("Current gone after %.0f ms" % (off - 50), (off, 0.05), (off + 14, 0.5), color=studio.INK, fontsize=11,
                     arrowprops=dict(arrowstyle="-", color=studio.SOFT, lw=0.8))
    axes[0].text(175, 1.06, "Red lever up", ha="center", color=studio.SOFT, fontsize=11)
    axes[0].text(350, 0.16, "Power is back,\nmotors stay off", ha="center", color=studio.SOFT, fontsize=11)
    axes[-1].set(xlabel="Time, ms", xlim=(0, 400))
    fig.tight_layout(h_pad=1.4)
    fig.savefig(os.path.join(MEDIA, "power_cut.png"))


if __name__ == "__main__":
    main(*sys.argv[1:2])
