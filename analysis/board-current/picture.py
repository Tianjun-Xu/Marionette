"""Draws the result of board_current.py: the board on the floor of ../studio.py, with the current in its copper.

Usage: python picture.py            (about two minutes; writes the two board pictures in media/)
"""
import os
import sys
from io import BytesIO

import matplotlib.pyplot as plt
import mujoco
import numpy as np
import pyvista as pv
from PIL import Image
from scipy.ndimage import binary_fill_holes, gaussian_filter

import board_current as bc

sys.path.insert(0, os.path.join(bc.ROOT, "analysis"))
import studio                                                               # noqa: E402

MEDIA = os.path.join(bc.ROOT, "media")
LOW, HIGH = 0.3, 30.0                       # colour scale, A/mm2
BARE, COPPER, HOLE = "#1f262f", "#566274", "#12161b"
THICK = 1.6                                 # mm
TITLES = (("Front", "Motor current in the top layer"), ("Inner layer 1", "Ground"), ("Inner layer 2", "Supplies"), ("Back, seen from behind", "Motor current in the bottom layer"))

# name, name printed on the board, place on the board (mm), place of the text (mm from the board's middle), side the text starts from
NAMES = {
    0: (("Battery", "BATT", (-2.2, 74.9), (-22, 33), "r"), ("Pico 2", None, (11.0, 62.0), (-22, 25.5), "r"), ("Motor drivers", None, (15.0, 57.9), (-22, 19), "r"),
        ("Main switch", None, (-19.7, 46.2), (-22, 11), "r"), ("Balance plug", "BAL", (-3.15, 37.1), (-12, -12), "r"), ("Multiplexer", None, (5.2, 22.6), (-12, -19), "r"),
        ("Sensor plugs", None, (-23.3, 13.5), (-20, -40), "r"), ("Motor plugs", "M1 to M4", (-3.0, 13.5), (3, -40), "l"), ("Converter", None, (9.1, 73.0), (30, 30), "l"),
        ("Buzzer", None, (16.3, 21.2), (30, -16), "l"), ("Lid plug", "LID", (19.9, 12.75), (30, -25), "l"), ("Cut-off", None, (8.75, 13.5), (22, -40), "l")),
    3: (("Spike protection", None, (16.6, 72.2), (20.5, 39), "l"), ("Main fuse", None, (-3.65, 69.75), (20.5, 31), "l"), ("Main transistor", None, (-1.25, 67.6), (20.5, 24), "l")),
}


def outline():
    """The board's edge as one closed line, mm."""
    solid = binary_fill_holes(bc.render("Edge_Cuts.gm1"))[::5, ::5].astype(float)
    solid = np.pad(gaussian_filter(solid, 0.7), 1)
    fig = plt.figure()
    lines = plt.contour(solid, [0.5]).allsegs[0]
    plt.close(fig)
    p = max(lines, key=len)[:-1]
    return np.column_stack([bc.X0 + (p[:, 0] - 1 + 0.5) * 5 / bc.S, bc.Y0 + (p[:, 1] - 1 + 0.5) * 5 / bc.S])


def texture(dens, layer):
    """The copper of one layer in the colours of the current, as a picture for MuJoCo."""
    share = np.log(np.clip(dens[layer], LOW, HIGH) / LOW) / np.log(HIGH / LOW)
    colour = np.array([studio.rgb(studio.HEAT(k / 255)) for k in range(256)])
    im = np.empty(dens[layer].shape + (3,))
    im[:] = studio.rgb(BARE)
    im[~np.isnan(dens[layer])] = studio.rgb(COPPER)
    live = np.nan_to_num(dens[layer]) > LOW
    im[live] = colour[(share[live] * 255).astype(int)]
    yy, xx = np.ogrid[:im.shape[0], :im.shape[1]]
    for x, y, d in bc.drills():
        u, v = bc.px(x, y)
        r = d * bc.S / 2
        box = (slice(max(0, int(v - r)), int(v + r) + 2), slice(max(0, int(u - r)), int(u + r) + 2))
        im[box][(yy[box[0]] - v) ** 2 + (xx[:, box[1]] - u) ** 2 <= r * r] = studio.rgb(HOLE)
    out = BytesIO()
    Image.fromarray((np.clip(im * studio.level(), 0, 1) * 255 + 0.5).astype(np.uint8)).save(out, "PNG")
    return out.getvalue()


def photo(dens, layer, edge, size):
    """One side of the board from above, lying on the floor."""
    flip = -1 if layer == 3 else 1
    mid = (edge.max(0) + edge.min(0)) / 2
    flat = pv.PolyData(np.column_stack([edge, np.zeros(len(edge))]), np.hstack([[len(edge)], np.arange(len(edge))])).triangulate()
    face = flat.faces.reshape(-1, 4)[:, 1:][:, ::flip]
    uv = np.column_stack([(edge[:, 0] - bc.X0) * bc.S / bc.W, (edge[:, 1] - bc.Y0) * bc.S / bc.H])
    xy = (edge - mid) * [flip, 1]
    n, k = len(edge), np.arange(len(edge))
    ring = np.vstack([np.column_stack([xy, np.full(n, THICK)]), np.column_stack([xy, np.zeros(n)])])
    side = np.vstack([np.column_stack([k, k + n, (k + 1) % n]), np.column_stack([(k + 1) % n, k + n, (k + 1) % n + n])])
    line = lambda a: " ".join("%.6g" % v for v in np.ravel(a))
    area = 0.5 * np.sum(xy[:, 0] * np.roll(xy[:, 1], -1) - np.roll(xy[:, 0], -1) * xy[:, 1])
    a, b = xy[face[0, 1]] - xy[face[0, 0]], xy[face[0, 2]] - xy[face[0, 0]]
    face = face if a[0] * b[1] - a[1] * b[0] > 0 else face[:, ::-1]
    xml = """<mujoco><size memory="200M"/><visual><global offwidth="2400" offheight="1600"/><quality offsamples="8"/>%s</visual>
<asset>%s<texture name="board" type="2d" file="board.png"/><material name="board" texture="board" specular="0.05" shininess="0.3"/>
<mesh name="top" inertia="shell" vertex="%s" texcoord="%s" face="%s"/><mesh name="side" inertia="shell" vertex="%s" face="%s"/></asset>
<worldbody>%s<geom type="mesh" mesh="top" material="board" contype="0" conaffinity="0"/><geom type="mesh" mesh="side" material="look0" contype="0" conaffinity="0"/></worldbody></mujoco>""" % (
        studio.HEADLIGHT, studio.materials((("", "#39434f", 0.1, 0.3),)), line(np.column_stack([xy, np.full(n, THICK)])), line(uv), line(face),
        line(ring), line(side if area > 0 else side[:, ::-1]), studio.LIGHT % (60000, 60000, 0))
    m = mujoco.MjModel.from_xml_string(xml, {"board.png": texture(dens, layer)})
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    s = studio.Studio(m, size, 1000).aim((-2 * flip, -2, 0), 0.090 / 2 / np.tan(np.radians(10)), 90, -82, reach=0.12)
    image = s.photo(d, lens=0.0001)
    at = lambda p: s.where([*((np.array(p) - mid) * [flip, 1]), THICK])
    rows = [(name, printed, at(part), s.where([*text, 0]), start) for name, printed, part, text, start in NAMES.get(layer, ())]
    s.close()
    return studio.label(image, rows) if rows else image


def draw(dens):
    edge = outline()
    decades = lambda v: np.log(v / LOW) / np.log(HIGH / LOW)
    for layers, name in (((0, 3), "circuit_board"), ((1, 2), "circuit_board_inner")):
        shots = [photo(dens, k, edge, (studio.WIDE // 2, 960)) for k in layers]
        sheet = studio.heat(studio.panels(shots, [TITLES[k] for k in layers]), "Current density, A/mm²", (0.3, 1, 3, 10, 30), decades)
        studio.save(sheet, os.path.join(MEDIA, name + ".png"))


if __name__ == "__main__":
    draw(np.load(os.path.join(bc.CACHE, "board_current.npz"))["dens"])
