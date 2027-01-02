"""The pictures of the motor pack, drawn from the pull and the release of run_release.py.

Usage: python pictures.py                    (all pictures, about seven minutes; writes them in media/)
       python pictures.py motor_pack         (only this one)
"""
import os
import re
import sys
import time

import mujoco
import numpy as np

from pack import FINGERS, Pack, cad_parts
from run_release import END, FLIP, FREE, MEDIA, OFF, run

import studio                                                               # noqa: E402  (pack.py adds its folder to the path)
from studio import HEAT, PART, WIDE, head, label, panels, rgb

# words in the part's name, colour, gloss (strength, sharpness): first match wins
LOOKS = (
    ("Pack base", PART["shell"], 0.3, 0.4), ("Pack foam pad", PART["rubber"], 0.02, 0.1), ("Release plate", PART["shell"], 0.2, 0.3),
    ("Red lever's screw", PART["steel"], 0.6, 0.6), ("Red release lever", PART["red"], 0.25, 0.35), ("Red lever's magnet", PART["steel"], 0.6, 0.6),
    ("Pack sled", PART["sled"], 0.15, 0.3), ("gearbox", PART["brass"], 0.6, 0.6), ("motor can", PART["steel"], 0.7, 0.6), ("magnets", PART["rubber"], 0.3, 0.4),
    ("end cap", PART["hard"], 0.2, 0.4), ("Pack spool/", PART["hard"], 0.2, 0.3), ("output shaft", PART["steel"], 0.6, 0.6), ("steel pin", PART["steel"], 0.7, 0.7),
    ("ferrule", PART["brass"], 0.6, 0.6), ("armature", PART["brass"], 0.4, 0.4), ("N20 gear", PART["steel"], 0.6, 0.6), ("Release lever", PART["hard"], 0.2, 0.3),
    ("Trip pin", PART["steel"], 0.7, 0.7), ("Line housing", PART["housing"], 0.5, 0.5), ("Lever's elastic loop", PART["cord"], 0.05, 0.1),
    ("Motor wires", PART["wire"], 0.15, 0.3), ("Return cord", PART["cord"], 0.05, 0.1),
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
        p.m.geom(p.line[f]).rgba[:] = (*rgb(HEAT(min(T / 40, 1))), 1)


VIEW = dict(look=(6, 45, 44), distance=0.38, azimuth=72, elevation=-50, reach=0.2)
PULL = "Pull in the tendons, N", (0, 10, 20, 30, 40)


def motor_pack(p, film):
    """The open pack with all four motors pulling, with the names of its parts."""
    s = studio.Studio(p.m, unit=1000).aim(**VIEW)
    pose(p, film, OFF - 1)
    names = [path for path, _, _ in cad_parts.load()]
    part = lambda *words: s.where(p.d.geom("cad%d" % next(k for k, n in enumerate(names) if all(w in n for w in words))).xpos)
    save(studio.heat(label(s.photo(p.d), (
        ("Gearmotor", "N20, 380:1", part("/little/", "motor can"), (480, 200), "r"),
        ("Spool", "Winds in the tendon", part("/little/", "Pack spool/"), (480, 375), "r"),
        ("Release lever", "Holds the housing's end", part("/little/", "Release lever"), (480, 560), "r"),
        ("Tendon housing", "Leads to the finger", s.where(p.d.body("little_ferrule").xipos + [0, -42, 0]), (480, 760), "r"),
        ("Sled", "Slides when the wrist moves", part("/index/", "Pack sled"), (1370, 200), "l"),
        ("Brass ferrule", "Slides back on release", part("/index/", "ferrule"), (1370, 375), "l"),
        ("Red lever", "Turns all four release levers", part("Red release lever"), (1450, 560), "l"),
    )), *PULL), "motor_pack")


def red_lever(p, film):
    """Before and after the red lever is flipped."""
    shots = []
    for t in (FLIP - 1, END - 1):
        pose(p, film, t)
        shots.append(studio.Studio(p.m, (WIDE // 2, 760), 1000).aim(**dict(VIEW, look=(6, 45, 44), distance=0.37)).photo(p.d))
    save(studio.heat(panels(shots, (("Lever down", "The gears hold all four tendons"), ("Lever up", "All four tendons are slack"))), *PULL), "red_lever")


def release(p, film):
    """A short film: the motors pull, the gears hold, the red lever lets go."""
    s = studio.Studio(p.m, (WIDE // 2, 600), 1000).aim(**dict(VIEW, look=(4, 50, 44), distance=0.38))
    times = list(range(0, OFF, 300)) + list(range(OFF + 100, FLIP, 200)) + list(range(FLIP, FREE, 40)) + [END - 1]
    shots = []
    for t in times:
        pose(p, film, t)
        text = "Motors pulling" if t < OFF else "Gears holding" if t < FLIP else "Red lever flips" if t < FREE else "All tendons slack"
        shots.append(head(s.photo(p.d, 72), text, "Pull in the index tendon %.0f N" % film[t][1][0]))
    studio.film(shots, os.path.join(MEDIA, "release.webp"), [600] + [90 if t < OFF else 400 if t < FLIP else 60 for t in times[1:-1]] + [2200])


def save(image, name):
    studio.save(image, os.path.join(MEDIA, name + ".png"))


ALL = (motor_pack, red_lever, release)

if __name__ == "__main__":
    t0 = time.time()
    world = simulate()
    wanted = [a for a in sys.argv[1:] if not a.startswith("-")]
    for draw in ALL:
        if not wanted or draw.__name__ in wanted:
            draw(*world)
            print("%-10s %.0f s" % (draw.__name__, time.time() - t0), flush=True)
