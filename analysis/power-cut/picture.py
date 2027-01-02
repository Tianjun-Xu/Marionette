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
    fig, axes = studio.chart(1100, 3, 1, sharex=True)
    for ax, (key, title, top) in zip(axes, (("amps", "Motor current, A", 1.25), ("vm", "Motor supply, V", 10), ("gate", "Gate of Q1, V", 10))):
        ax.axvspan(50, 300, color=studio.SHADE, lw=0, zorder=0)
        ax.plot(t, y[key], color=studio.GLOVE)
        ax.set_ylim(-0.04 * top, top)
        ax.set_title(title, pad=40 if key == "amps" else 14)
    off = t[(t > 50) & (y["amps"] < 0.05)][0]
    axes[0].annotate("Current gone after %.0f ms" % (off - 50), (off, 0.05), (off + 14, 0.5), color=studio.INK,
                     arrowprops=dict(arrowstyle="-", color=studio.SOFT, lw=1))
    for x, text in ((25, "Lever down"), (175, "Red lever up"), (350, "Lever down, motors stay off")):
        axes[0].text(x, 1.03, text, transform=axes[0].get_xaxis_transform(), ha="center", color=studio.SOFT)
    axes[-1].set(xlabel="Time, ms", xlim=(0, 400))
    fig.tight_layout(h_pad=1.2, pad=1.4)
    fig.savefig(os.path.join(MEDIA, "power_cut.png"))


if __name__ == "__main__":
    main(*sys.argv[1:2])
