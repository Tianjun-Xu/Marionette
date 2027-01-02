"""The pictures of the motor pack, drawn from the pull and the release of run_release.py.

Usage: python pictures.py                    (all pictures, about six minutes; writes them in media/)
       python pictures.py motor_pack         (only this one)
"""
import os
import re
import sys
import time

import mujoco
import numpy as np
from matplotlib import colormaps
from PIL import Image, ImageDraw

from pack import FINGERS, Pack, cad_parts
from run_release import END, FLIP, FREE, MEDIA, OFF, run

import studio                                                               # noqa: E402  (pack.py adds its folder to the path)
from studio import BACK, INK, SOFT, font, label, rgb, side_by_side

PULL = colormaps["YlOrRd"]
# words in the part's name, colour, gloss (strength, sharpness): first match wins
LOOKS = (
    ("Pack base", "#2459d8", 0.3, 0.4), ("Pack foam pad", "#26272b", 0.02, 0.1), ("Release plate", "#aeb7c6", 0.2, 0.3),
    ("Red lever's screw", "#b9bcc2", 0.6, 0.6), ("Red release lever", "#d8281c", 0.25, 0.35), ("Red lever's magnet", "#b9bcc2", 0.6, 0.6),
    ("Pack sled", "#8f9bb0", 0.15, 0.3), ("gearbox", "#c9973a", 0.6, 0.6), ("motor can", "#9a9fab", 0.7, 0.6), ("magnets", "#3b3d44", 0.3, 0.4),
    ("end cap", "#c4c8d0", 0.2, 0.4), ("Pack spool/", "#2f6bea", 0.2, 0.3), ("output shaft", "#b9bcc2", 0.6, 0.6), ("steel pin", "#b9bcc2", 0.7, 0.7),
    ("ferrule", "#c9973a", 0.6, 0.6), ("armature", "#a5622f", 0.4, 0.4), ("N20 gear", "#9a9ea8", 0.6, 0.6), ("Release lever", "#c4cbd7", 0.2, 0.3),
    ("Trip pin", "#c9ccd2", 0.7, 0.7), ("Line housing", "#6c727e", 0.5, 0.5), ("Lever's elastic loop", "#e9eaec", 0.05, 0.1),
    ("Motor wires", "#a3241c", 0.15, 0.3), ("Return cord", "#e9eaec", 0.05, 0.1),
)


def light(xml):
    xml = xml.replace("</asset>", studio.materials(LOOKS) + "</asset>")
    xml = re.sub(r"<light [^>]*/>", studio.LIGHT % (60000, 60000, 0), xml)
    return re.sub(r"<headlight [^>]*/>", studio.HEADLIGHT, xml)


def simulate():
    """The pull, the hold and the release: the pose and the pull in the tendons, every 20 ms."""
    p, film = Pack(light), {}
    run(p, lambda p, t: film.update({t: (p.d.qpos.copy(), p.tension().copy())}) if t % 20 == 0 or t in (OFF - 1, FLIP - 1, END - 1) else None)
    m = p.m
    for i, (path, _, _) in enumerate(cad_parts.load()):
        look = next((k for k, row in enumerate(LOOKS) if row[0] in path), None)
        if path.startswith("pack/") and look is not None:
            try:
                studio.paint(m, m.geom("cad%d" % i).id, "look%d" % look)
            except KeyError:
                pass                                                        # a part the model leaves out
    for n in p.lid:
        m.geom(n).rgba[3] = 0
    low = min((m.mesh_vert[m.mesh_vertadr[k]:m.mesh_vertadr[k] + m.mesh_vertnum[k]] @ _turn(m, g).T + m.geom_pos[g])[:, 2].min()
              for g in range(m.ngeom) if m.geom_bodyid[g] == 0 and (k := m.geom_dataid[g]) >= 0 and m.geom_rgba[g, 3] > 0)
    floor = m.geom("floor").id
    m.geom_pos[floor, 2], m.geom_sameframe[floor] = low - 0.2, 0
    return p, film


def _turn(m, g):
    r = np.zeros(9)
    mujoco.mju_quat2Mat(r, m.geom_quat[g])
    return r.reshape(3, 3)


def pose(p, film, t, plate=0.0):
    """plate: how solid the release plate is drawn. The lid is left out."""
    q, pull = film[t]
    p.d.qpos[:] = q
    mujoco.mj_forward(p.m, p.d)
    p.m.geom(p.cover).rgba[3] = plate
    for f, T in zip(FINGERS, pull):
        c = np.array(PULL(min(T / 40, 1))[:3]) ** 2.2 if T > 0.5 else rgb("#f4f2ea")
        p.m.geom(p.line[f]).rgba[:] = (*c, 1)


def key(image, x, y, wide=420):
    """The colour scale of the pull in the tendons, drawn into the picture."""
    draw = ImageDraw.Draw(image)
    for k in range(wide):
        draw.line([(x + k, y), (x + k, y + 12)], fill=tuple(int(255 * c) for c in PULL(k / wide)[:3]))
    draw.text((x, y - 20), "Pull in the tendon, N", font=font(22, True), fill=INK, anchor="lm")
    for v in (0, 10, 20, 30, 40):
        draw.text((x + wide * v / 40, y + 30), str(v), font=font(20), fill=SOFT, anchor="mm")
    return image


VIEW = dict(look=(6, 45, 44), distance=0.33, azimuth=72, elevation=-50, reach=0.2)


def motor_pack(p, film):
    """The open pack with all four motors pulling, with the names of its parts."""
    s = studio.Studio(p.m, (1920, 1200), 1000).aim(**dict(VIEW, distance=0.37))
    pose(p, film, OFF - 1)
    names = [path for path, _, _ in cad_parts.load()]
    part = lambda *words: s.where(p.d.geom("cad%d" % next(k for k, n in enumerate(names) if all(w in n for w in words))).xpos)
    save(key(label(s.photo(p.d), (
        ("Gearmotor", "N20, 380:1", part("/little/", "motor can"), (390, 250), "r"),
        ("Spool", "Winds in the tendon", part("/little/", "Pack spool/"), (390, 440), "r"),
        ("Release lever", "Holds the housing's end", part("/little/", "Release lever"), (390, 640), "r"),
        ("Tendon housing", "Leads to the finger", s.where(p.d.body("little_ferrule").xipos + [0, -42, 0]), (390, 850), "r"),
        ("Sled", "Slides when the wrist moves", part("/index/", "Pack sled"), (1390, 250), "l"),
        ("Brass ferrule", "Slides back on release", part("/index/", "ferrule"), (1390, 440), "l"),
        ("Red lever", "Turns all four release levers at once", part("Red release lever"), (1470, 640), "l"),
    )), 90, 1110), "motor_pack")


def red_lever(p, film):
    """Before and after the red lever is flipped."""
    shots = []
    for t in (FLIP - 1, END - 1):
        pose(p, film, t)
        shots.append(studio.Studio(p.m, (1000, 800), 1000).aim(**dict(VIEW, look=(4, 54, 44), distance=0.39)).photo(p.d))
    both = side_by_side(shots, ("Lever down: the gears hold the tendons", "Lever up: all four tendons are slack"))
    sheet = Image.new("RGB", (both.size[0], both.size[1] + 110), BACK)
    sheet.paste(both, (0, 0))
    save(key(sheet, both.size[0] // 2 - 210, both.size[1] + 52), "red_lever")


def release(p, film):
    """A short film: the motors pull, the gears hold, the red lever lets go."""
    s = studio.Studio(p.m, (960, 600), 1000).aim(**dict(VIEW, look=(4, 50, 44), distance=0.38))
    times = list(range(0, OFF, 300)) + list(range(OFF + 100, FLIP, 200)) + list(range(FLIP, FREE, 40)) + [END - 1]
    shots = []
    for t in times:
        pose(p, film, t)
        im = s.photo(p.d, count=72)
        text = "Motors pulling" if t < OFF else "Motors off, gears hold" if t < FLIP else "Red lever flips" if t < FREE else "All tendons slack"
        draw = ImageDraw.Draw(im)
        draw.text((36, 42), text, font=font(28, True), fill=INK, anchor="lm")
        draw.text((36, 78), "Index tendon: %.0f N" % film[t][1][0], font=font(21), fill=SOFT, anchor="lm")
        shots.append(im)
    shots[0].save(os.path.join(MEDIA, "release.webp"), save_all=True, append_images=shots[1:], loop=0, quality=72, method=6,
                  duration=[600] + [90 if t < OFF else 400 if t < FLIP else 60 for t in times[1:-1]] + [2200])


def save(image, name):
    image.save(os.path.join(MEDIA, name + ".png"), optimize=True)


ALL = (motor_pack, red_lever, release)

if __name__ == "__main__":
    t0 = time.time()
    world = simulate()
    wanted = [a for a in sys.argv[1:] if not a.startswith("-")]
    for draw in ALL:
        if not wanted or draw.__name__ in wanted:
            draw(*world)
            print("%-10s %.0f s" % (draw.__name__, time.time() - t0), flush=True)
