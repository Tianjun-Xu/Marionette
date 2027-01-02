"""Draws the result of board_current.py over the board's own outline and printed names."""
import os
import sys

import numpy as np
from matplotlib.colors import LogNorm

import board_current as bc

sys.path.insert(0, os.path.join(bc.ROOT, "analysis"))
import studio                                                               # noqa: E402

MEDIA = os.path.join(bc.ROOT, "media")
NAMES = ("Front", "Inner layer 1: ground", "Inner layer 2: supplies", "Back, seen from behind")


def panel(ax, dens, layer, norm):
    flip = layer == 3
    turn = (lambda a: a[:, ::-1]) if flip else (lambda a: a)
    ext = [bc.X0, bc.X0 + bc.W / bc.S, bc.Y0, bc.Y0 + bc.H / bc.S]
    show = lambda a, **k: ax.imshow(turn(a), origin="lower", extent=ext, interpolation="nearest", **k)
    copper = ~np.isnan(dens[layer])
    grey = np.where(copper[..., None], [0.25, 0.28, 0.33, 1.0], [0.0, 0.0, 0.0, 0.0])
    show(grey)
    live = np.where(dens[layer] > norm.vmin, dens[layer], np.nan)
    im = show(live, norm=norm, cmap="inferno")
    edge = bc.render("Edge_Cuts.gm1")
    show(np.where(edge[..., None], [0.95, 0.85, 0.35, 1.0], 0.0))
    if layer in (0, 3):
        ink = bc.render("F_Silk.gto" if layer == 0 else "B_Silk.gbo")
        names = np.ones(ink.shape + (4,))
        names[..., 3] = ink
        ax.imshow(turn(names), origin="lower", extent=ext, interpolation="antialiased", interpolation_stage="rgba")
    ax.set_title(NAMES[layer], loc="left", x=0.02, fontsize=15)
    ax.axis("off")
    return im


def sheet(dens, layers, name, size, dpi):
    norm = LogNorm(0.3, 30)
    fig, axes = studio.chart(size[0] * 160, size[1] * 160, 1, 2)
    for ax, l in zip(axes, layers):
        im = panel(ax, dens, l, norm)
    fig.subplots_adjust(0.005, 0.09, 0.995, 0.95, wspace=0.01)
    bar = fig.colorbar(im, cax=fig.add_axes([0.3, 0.055, 0.4, 0.016]), orientation="horizontal", ticks=[0.3, 1, 3, 10, 30])
    bar.ax.set_xticklabels(["0.3", "1", "3", "10", "30"])
    bar.set_label("Current density, A/mm²", color=studio.INK, fontsize=12)
    bar.outline.set_visible(False)
    fig.savefig(os.path.join(MEDIA, name), dpi=dpi)


def draw(dens):
    sheet(dens, (0, 3), "circuit_board.png", (15, 10.4), 150)
    sheet(dens, (1, 2), "circuit_board_inner.png", (15, 10.4), 120)


if __name__ == "__main__":
    draw(np.load(os.path.join(bc.CACHE, "board_current.npz"))["dens"])
