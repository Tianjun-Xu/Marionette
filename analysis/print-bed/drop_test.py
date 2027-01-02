"""Do the printed parts stand on the print bed the way they are printed? A drop test in MuJoCo.

Every print file of cad/print falls 3 mm onto the bed as a free body with the weight of its plastic,
and comes to rest. Then the bed is tilted slowly, in four directions, by up to 20 degrees. (MuJoCo
holds a part on a flat bed at three points, which is too coarse for larger angles.)

Usage: python drop_test.py        (about two minutes; writes media/printed_parts.png)
"""
import os
import sys
import time
import zipfile

import mujoco
import numpy as np
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))
import cad_parts                                                            # noqa: E402
import studio                                                               # noqa: E402

PRINT, PICTURE = os.path.join(ROOT, "cad", "print"), os.path.join(ROOT, "media", "printed_parts.png")
MM, DROP = 1e-3, 3.0            # metres in a millimetre; height of the fall, mm
# plastic: colour, density in kg/m3
PLASTIC = {"PETG": (studio.PART["shell"], 1270), "PETG ": (studio.PART["sled"], 1270), "Red PETG": (studio.PART["red"], 1270),
           "Polycarbonate": (studio.PART["hard"], 1200), "TPU": (studio.PART["soft"], 1210)}
FAR = 20.0                      # how far the bed is tilted, degrees
LABEL = 74.0                    # mm that a name needs at least

# print file, name, how many, plastic; one row of the picture each
ROWS = (
    (("pack_base", "Pack base", 1, "PETG"), ("pack_lid", "Pack lid", 1, "PETG"), ("pack_plate_print", "Release plate", 1, "PETG"),
     ("ctrl_box", "Box body", 1, "PETG"), ("ctrl_cover", "Battery cover", 1, "PETG"), ("ctrl_lid", "Front lid", 1, "PETG")),
    (("pack_sled", "Sleds", 4, "PETG "), ("pack_spool", "Spools", 4, "Polycarbonate"), ("pack_catch", "Release levers", 4, "Polycarbonate"),
     ("pack_red_lever", "Red lever", 1, "Red PETG"), ("hand_guide_print", "Guide", 1, "TPU"), ("ring", "Rings", 4, "TPU"), ("band", "Bands", 4, "TPU")),
)
SIZES = {"ring": ("index_19.5x19.7", "middle_19.2x20.2", "ring_17.3x17.8", "little_16.3x14.8"),
         "band": ("index_16.9x15.9", "middle_17.5x16.6", "ring_16.7x15.4", "little_14.4x13.7")}


def read_stl(raw):
    n = int(np.frombuffer(raw, "<u4", 1, 80)[0])
    t = np.frombuffer(raw, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), n, 84)
    v, back = np.unique(t["v"].reshape(-1, 3).round(4), axis=0, return_inverse=True)
    f = back.reshape(-1, 3)
    return v.astype(float), f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]


def print_file(name):
    if name.split("_")[0] in SIZES:
        with zipfile.ZipFile(os.path.join(PRINT, "rings_and_bands.zip")) as z:
            return read_stl(z.read(name + ".stl"))
    with open(os.path.join(PRINT, name + ".stl"), "rb") as f:
        return read_stl(f.read())


def layout():
    """Parts as (file, points in mm with the underside at 0, triangles, place, plastic), and names as (text, plastic, place)."""
    parts, names, y = [], [], 0.0
    for row in ROWS:
        groups, deep, gap = [], 0.0, 24.0
        for name, title, n, plastic in row:
            files = ["%s_%s" % (name, s) for s in SIZES[name]] if name in SIZES else [name] * n
            meshes = [print_file(f) for f in files]
            cell = np.max([np.ptp(v[:, :2], axis=0) for v, _ in meshes], axis=0) + 7
            size = cell * 2 - 7 if n == 4 else cell - 7     # four of a kind: two rows of two
            groups.append((files, meshes, title + (" (4x)" if n == 4 else ""), plastic, cell, size, max(0.0, LABEL - size[0]) / 2))
            deep = max(deep, size[1])
        x = -(sum(g[5][0] + 2 * g[6] for g in groups) + gap * (len(groups) - 1)) / 2
        for files, meshes, title, plastic, cell, size, room in groups:
            x += room
            for k, (file, (v, t)) in enumerate(zip(files, meshes)):
                corner = np.array([x, y - deep / 2 - size[1] / 2]) + cell * (k % 2, k // 2)
                half = np.ptp(v[:, :2], axis=0) / 2
                parts.append((file, v - [*(v[:, :2].min(0) + half), v[:, 2].min()], t, corner + half, plastic))
            names.append((title, plastic, (x + size[0] / 2, y - deep / 2 - size[1] / 2)))
            x += size[0] + gap + room
        y -= deep + 62
    return parts, names


def scene(parts):
    """Each part is one free body. Its outer hull touches the bed, which is exact on a flat bed. Parts do not touch each other."""
    files, assets, bodies, kinds = {}, [], [], list(PLASTIC)
    for i, (_, v, t, at, plastic) in enumerate(parts):
        files["p%d.stl" % i] = cad_parts.stl(v * MM, t)
        assets.append('<mesh name="p%d" file="p%d.stl" inertia="exact"/>' % (i, i))
        bodies.append('<body name="p%d" pos="%.6f %.6f %.6f"><freejoint/><geom name="p%d" type="mesh" mesh="p%d" material="look%d" density="%d" contype="2" conaffinity="1"/></body>'
                      % (i, at[0] * MM, at[1] * MM, DROP * MM, i, i, kinds.index(plastic), PLASTIC[plastic][1]))
    looks = studio.materials([("", PLASTIC[k][0], 0.2, 0.3) for k in kinds])
    xml = """<mujoco><option timestep="0.0005" integrator="implicitfast" cone="elliptic"/><size memory="200M"/>
<default><geom friction="0.8 0.005 0.0001" solref="0.004 1" condim="4"/></default>
<visual><global offwidth="2400" offheight="1600"/><quality shadowsize="8192" offsamples="8"/>%s</visual>
<asset>%s%s</asset><worldbody>%s%s</worldbody></mujoco>""" % (studio.HEADLIGHT, looks, "".join(assets), studio.LIGHT % (60, 60, 0), "".join(bodies))
    return mujoco.MjModel.from_xml_string(xml.replace('material="floor" contype="0" conaffinity="0"', 'material="floor" contype="1" conaffinity="2"'), files)


def lean(m, d):
    """How far each part leans from the way it is printed, degrees."""
    return np.degrees(np.arccos(np.clip([d.body("p%d" % i).xmat[8] for i in range(m.nbody - 1)], -1, 1)))


def main():
    t0 = time.time()
    parts, names = layout()
    m = scene(parts)
    d = mujoco.MjData(m)
    mujoco.mj_step(m, d, int(2 / m.opt.timestep))
    rest, still = lean(m, d), np.abs(d.qvel.reshape(-1, 6) * [1000, 1000, 1000, 10, 10, 10]).max(1)     # 1 is 1 mm/s or 6 degrees/s
    print("fall of %.0f mm, after 2 s: %.0f s" % (DROP, time.time() - t0), flush=True)

    # Tilt the bed by turning gravity, 10 degrees a second, by up to FAR
    tips = np.full((4, len(parts)), FAR)
    m.geom_friction[:, 0] = 3.0                                              # held to the bed, so that it tips and does not slide
    for k, (x, y) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        e = mujoco.MjData(m)
        e.qpos[:] = d.qpos
        for deg in np.arange(0, FAR, 0.25):
            a = np.radians(deg)
            m.opt.gravity[:] = 9.81 * np.sin(a) * x, 9.81 * np.sin(a) * y, -9.81 * np.cos(a)
            mujoco.mj_step(m, e, int(0.025 / m.opt.timestep))
            over = (lean(m, e) > rest + 3) & (tips[k] == FAR)
            tips[k][over] = deg
    print("tilted: %.0f s" % (time.time() - t0), flush=True)
    print("%-32s %8s %12s %22s" % ("print file", "weight", "leans, deg", "tips over at, deg"))
    for i, (file, *_) in enumerate(parts):
        t = tips[:, i].min()
        print("%-32s %6.1f g %12.2f %22s%s" % (file, 1000 * m.body("p%d" % i).mass[0], rest[i], "%.0f" % t if t < FAR else "over %.0f" % FAR, "" if still[i] < 1 else "   still moving"))

    m.opt.gravity[:] = 0, 0, -9.81
    mujoco.mj_forward(m, d)
    every = np.vstack([v @ d.body("p%d" % i).xmat.reshape(3, 3).T * MM + d.body("p%d" % i).xpos for i, (_, v, *_) in enumerate(parts)])
    look = (every.max(0) + every.min(0)) / 2
    s = studio.Studio(m, (studio.WIDE, 840)).aim((look[0], look[1] + 0.014, 0), 1.05, 90, -56, reach=0.5)
    image = s.photo(d, lens=0.0008)
    draw = ImageDraw.Draw(image)
    for title, plastic, at in names:
        x, y = s.where((at[0] * MM, at[1] * MM, 0))
        draw.text((x, y + 30), title, font=studio.font(studio.MID, True), fill=studio.INK, anchor="mm")
        draw.text((x, y + 63), plastic.replace("Red ", "").strip(), font=studio.font(studio.SMALL), fill=studio.SOFT, anchor="mm")
    studio.save(image, PICTURE)
    print("%.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
