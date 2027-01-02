"""Pictures of the parts: everything that is printed, and the open electronics box.

The shapes are the print files in cad/print and the CAD model. MuJoCo draws them in the light of studio.py.

Usage: python parts.py                 (about three minutes; writes two pictures in media/)
       python parts.py printed_parts   (only this one)
"""
import os
import sys
import time
import zipfile

import mujoco
import numpy as np
from PIL import ImageDraw

import cad_parts
import studio
from studio import label

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA, PRINT = os.path.join(ROOT, "media"), os.path.join(ROOT, "cad", "print")
PETG, PC, TPU, RED = "#2459d8", "#d5dae3", "#3f7bf0", "#d8281c"

LABEL = 62.0                    # mm that a name needs at least

# print file, how many, colour; one row of the picture each
ROWS = (
    (("pack_base", 1, PETG), ("pack_lid", 1, PETG), ("pack_plate_print", 1, PETG), ("ctrl_box", 1, PETG), ("ctrl_cover", 1, PETG), ("ctrl_lid", 1, PETG)),
    (("pack_sled", 4, PETG), ("pack_spool", 4, PC), ("pack_catch", 4, PC), ("pack_red_lever", 1, RED), ("hand_guide_print", 1, TPU),
     ("ring", 4, TPU), ("band", 4, TPU)),
)
NAMES = {
    "pack_base": ("Pack base", "PETG"), "pack_lid": ("Pack lid", "PETG"), "pack_plate_print": ("Release plate", "PETG"), "ctrl_box": ("Box body", "PETG"),
    "ctrl_cover": ("Battery cover", "PETG"), "ctrl_lid": ("Front lid", "PETG"), "pack_sled": ("Sleds (4x)", "PETG"), "pack_spool": ("Spools (4x)", "Polycarbonate"),
    "pack_catch": ("Release levers (4x)", "Polycarbonate"), "pack_red_lever": ("Red lever", "PETG"), "hand_guide_print": ("Guide", "TPU"),
    "ring": ("Rings (4x)", "TPU"), "band": ("Bands (4x)", "TPU"),
}
SIZES = {"ring": ("index_19.5x19.7", "middle_19.2x20.2", "ring_17.3x17.8", "little_16.3x14.8"),
         "band": ("index_16.9x15.9", "middle_17.5x16.6", "ring_16.7x15.4", "little_14.4x13.7")}

BOX = (         # words in the part's name, colour, gloss (strength, sharpness): first match wins
    ("Control box body", PETG, 0.3, 0.4), ("foam", "#26272b", 0.02, 0.1), ("LiPo pack", "#a7adb8", 0.35, 0.4), ("ribbon", "#e07b1f", 0.1, 0.2),
    ("XT30", "#e8b52a", 0.2, 0.4), ("Main circuit board", "#14532d", 0.3, 0.5), ("Lid board", "#14532d", 0.3, 0.5), ("Chips", "#16181c", 0.3, 0.5),
    ("Small parts", "#b08d57", 0.3, 0.5), ("plug", "#eceae2", 0.15, 0.3), ("link", "#c9ccd2", 0.7, 0.6), ("header", "#16181c", 0.2, 0.3),
    ("Pico", "#1c7a45", 0.3, 0.5), ("tape", "#d9d9d2", 0.05, 0.1), ("protection board", "#1f3a8a", 0.3, 0.5), ("step-down", "#1f3a8a", 0.3, 0.5),
    ("buzzer", "#16181c", 0.3, 0.5), ("knob", "#e9eaec", 0.2, 0.4), ("slide switch", "#9a9ea8", 0.6, 0.6), ("Battery leads", "#a3241c", 0.15, 0.3),
    ("wires", "#a3241c", 0.15, 0.3), ("Lid lead", "#1d1e22", 0.15, 0.3), ("screw", "#b9bcc2", 0.6, 0.6),
)


def read_stl(raw):
    n = int(np.frombuffer(raw, "<u4", 1, 80)[0])
    t = np.frombuffer(raw, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), n, 84)
    v, back = np.unique(t["v"].reshape(-1, 3).round(4), axis=0, return_inverse=True)
    f = back.reshape(-1, 3)
    return v, f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]


def print_file(name):
    if "_" in name and name.split("_")[0] in SIZES:
        with zipfile.ZipFile(os.path.join(PRINT, "rings_and_bands.zip")) as z:
            return read_stl(z.read(name + ".stl"))
    with open(os.path.join(PRINT, name + ".stl"), "rb") as f:
        return read_stl(f.read())


def scene(parts, looks):
    """parts: (points in mm, triangles, number of the look). The floor is at z = 0."""
    files, assets, geoms = {}, [], []
    for i, (v, t, look) in enumerate(parts):
        files["p%d.stl" % i] = cad_parts.stl(v.astype(float), t)
        assets.append('<mesh name="p%d" file="p%d.stl" inertia="shell"/>' % (i, i))
        geoms.append('<geom name="p%d" type="mesh" mesh="p%d" material="look%d" contype="0" conaffinity="0"/>' % (i, i, look))
    xml = """<mujoco><statistic extent="200" meansize="1"/><size memory="40M"/><visual><global offwidth="2400" offheight="1600"/><quality shadowsize="8192" offsamples="8"/>%s</visual>
<asset>%s%s</asset><worldbody>%s%s</worldbody></mujoco>""" % (studio.HEADLIGHT, studio.materials(looks), "".join(assets), studio.LIGHT % (60000, 60000, 0), "".join(geoms))
    m = mujoco.MjModel.from_xml_string(xml, files)
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    return m, d


def printed_parts():
    """Every printed part, lying the way it is printed."""
    colours = (PETG, PC, TPU, RED)
    parts, middle, y = [], [], 0.0
    for row in ROWS:
        groups, deep = [], 0.0
        for name, n, colour in row:
            files = ["%s_%s" % (name, s) for s in SIZES[name]] if name in SIZES else [name] * n
            meshes = [print_file(f) for f in files]
            wide = [np.ptp(v[:, 0]) for v, _ in meshes]
            tall = [np.ptp(v[:, 1]) for v, _ in meshes]
            two = n == 4                                    # four of a kind: two rows of two
            cell = np.array([max(wide) + 7, max(tall) + 7])
            size = cell * (2, 2) - 7 if two else cell - 7
            groups.append((name, meshes, colours.index(colour), cell, size, two, max(0.0, LABEL - size[0]) / 2))
            deep = max(deep, size[1])
        gap = 24.0
        x = -(sum(g[4][0] + 2 * g[6] for g in groups) + gap * (len(groups) - 1)) / 2
        for name, meshes, look, cell, size, two, room in groups:
            x += room
            for k, (v, t) in enumerate(meshes):
                lo = v.min(0)
                at = np.array([x, y - deep / 2 - size[1] / 2, 0.0])
                if two:
                    at[:2] += cell * (k % 2, k // 2)
                parts.append((v - lo + at, t, look))
            middle.append((name, (x + size[0] / 2, y - deep / 2 - size[1] / 2, 0.0)))
            x += size[0] + gap + room
        y -= deep + 62
    m, d = scene(parts, [("", c, 0.2, 0.3) for c in colours])
    every = np.vstack([p[0] for p in parts])
    look = (every.max(0) + every.min(0)) / 2
    s = studio.Studio(m, (2000, 840), 1000).aim((look[0], look[1] + 26, 0), 0.90, 90, -56, reach=0.5)
    image = s.photo(d, lens=0.0008)
    draw = ImageDraw.Draw(image)
    for name, at in middle:
        px, py = s.where(at)
        draw.text((px, py + 30), NAMES[name][0], font=studio.font(25, True), fill=studio.INK, anchor="mm")
        draw.text((px, py + 58), NAMES[name][1], font=studio.font(20), fill=studio.SOFT, anchor="mm")
    image.save(os.path.join(MEDIA, "printed_parts.png"), optimize=True)


def electronics_box():
    """The box without its front lid and battery cover."""
    parts, names = [], []
    low = 1e9
    for path, v, t in cad_parts.load():
        if not path.startswith("box/") or any(w in path for w in ("front lid", "battery cover", "Box strap", "self-tapping")):
            continue
        look = next((k for k, row in enumerate(BOX) if row[0] in path), None)
        if look is None:
            continue
        parts.append((v.astype(float), t, look))
        names.append(path)
        low = min(low, v[:, 2].min())
    parts = [(v - [0, 264, low - 0.2], t, look) for v, t, look in parts]
    m, d = scene(parts, BOX)
    s = studio.Studio(m, (1920, 1200), 1000).aim((0, 2, 16), 0.33, 70, -52, reach=0.15)
    at = lambda words: s.where(d.geom("p%d" % next(k for k, n in enumerate(names) if words in n)).xpos)
    image = s.photo(d)
    label(image, (
        ("Raspberry Pi Pico 2", "Runs the firmware", at("Pico"), (1500, 300), "l"),
        ("Motor drivers", "Two chips under the Pico", at("solid 2 1/solid 2"), (1500, 500), "l"),
        ("Buzzer", "Ready, low battery and alarm tones", at("buzzer"), (1500, 700), "l"),
        ("Main switch", "On its own snap-off board", at("knob"), (1500, 960), "l"),
        ("Battery plug", "XT30", at("XT30"), (690, 120), "r"),
        ("Battery", "2S LiPo, 450 mAh", at("foam strip"), (400, 420), "r"),
        ("Motor and sensor sockets", "JST ZH, 1.5 mm", at("Small side plug"), (400, 900), "r"),
    )).save(os.path.join(MEDIA, "electronics_box.png"), optimize=True)


ALL = (printed_parts, electronics_box)

if __name__ == "__main__":
    t0 = time.time()
    for draw in ALL:
        if not sys.argv[1:] or draw.__name__ in sys.argv[1:]:
            draw()
            print("%-16s %.0f s" % (draw.__name__, time.time() - t0), flush=True)
