"""The simulated grip with the glove's real parts on the hand, for the pictures in the documentation.

The physics is the same as in run_grip.py. Added here are the shapes from the CAD model, which
only ride along, the four housings between the guide and the rings as bending springs that slide
in the guide, touch the hand and follow the knuckles, and a thumb that closes on the handle. The
thumb's push is not counted in the grip.

Usage: python worn.py           (about two minutes; writes three pictures in media/)
"""
import os
import re
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mujoco
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize

from glove import KINDS, LITTLE_N, Glove
from model import FINGERS, MM, fmt, frame, mesh, read, vectors
from run_grip import FRICTION, PULL

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MEDIA = os.path.join(ROOT, "media")
sys.path.insert(0, os.path.dirname(HERE))
import cad_parts                                                            # noqa: E402

INK, SOFT = "#1f2328", "#59636e"
TENSION, COLORS = Normalize(0, 40), matplotlib.colormaps["YlOrRd"]
SKIN = ".87 .69 .57 1"
ARROW = (0.05, 0.50, 0.36, 1)

# Housing: a close-wound spring, 3 mm outside, 0.5 mm wire. Its bending stiffness from the wire, N mm2:
# pitch * E * G * d^4 / (16 * D * (2 * G + E))
WIRE, COIL, E_STEEL, G_STEEL = 0.5, 2.5, 200e3, 79e3
BEND = WIRE * E_STEEL * G_STEEL * WIRE ** 4 / (16 * COIL * (2 * G_STEEL + E_STEEL))
LINK = 3.0                      # mm, length of one link of the housing
EXIT = -27.0                    # where the housings leave the guide, mm along the arm

THUMB = (("base_joint", 0.25), ("knuckle", 0.15), ("end_joint", 0.08))       # joints, and the most each muscle gives, N m
THUMB_OPEN, THUMB_SHUT = (55, -5, 0, 0), (30, 25, 35, 30)                   # degrees: spread, base, knuckle, end

COLOURS = (                     # first match wins: words in the part's name, colour
    ("Pack base", ".20 .33 .78 1"), ("Pack foam", ".15 .15 .17 1"), ("Pack lid", ".11 .27 .84 1"), ("Red release lever", ".93 .22 .13 1"),
    ("Red lever's screw", ".8 .82 .85 1"), ("M2 self", ".75 .77 .8 1"), ("Control box body", ".11 .27 .84 1"), ("front lid", ".11 .27 .84 1"),
    ("battery cover", ".11 .27 .84 1"), ("Control box foam", ".15 .15 .17 1"), ("Box strap", ".13 .14 .16 1"), ("knob", ".9 .9 .92 1"),
    ("Pack strap", ".13 .14 .16 1"), ("Motor cable", ".13 .14 .16 1"), ("Dorsal housing guide", ".13 .30 .88 1"),
    ("P1 ring", ".15 .34 .95 1"), ("P2 band", ".15 .34 .95 1"), ("Line bead", ".82 .84 .86 1"), ("Finger line", ".96 .96 .9 1"),
    ("Force sensor", ".25 .26 .3 1"), ("sensor tail", ".22 .23 .27 1"), ("Line housing", ".36 .38 .43 1"),
)
NOT_SEEN = ("Reed switch", "magnet", "Release plate", "/index/", "/middle/", "/ring/", "/little/", "inside the pack", "in the pack",
            "Return cord", "bend that rolls", "top strand", "ribbon under", "self-tapping")


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def dress(xml, F):
    """Put the CAD parts on the bodies of the simulated hand."""
    at = {"world": np.zeros(3)}
    for f in F:
        at[f.name + "_1"], at[f.name + "_2"], at[f.name + "_3"] = f.knuckle, f.mid, f.end
    files, assets, geoms, skins, seen = {}, [], {k: [] for k in at}, [], {}

    def add(body, v, t, colour, name):
        files[name + ".stl"] = cad_parts.stl((v - at[body]) * MM, t)
        assets.append('<mesh name="%s" file="%s.stl" inertia="shell"/>' % (name, name))
        geoms[body].append('<geom name="%s" type="mesh" mesh="%s" rgba="%s" contype="0" conaffinity="0" mass="0"/>' % (name, name, colour))

    paths = {}
    for i, (path, v, t) in enumerate(cad_parts.load()):
        name, v = "cad%d" % i, v.astype(float)
        finger = next((f for f in F if re.search(r"\b%s finger" % f.name, path)), None)
        if "Sensor wires on the hand" in path:
            skins.append(wires(v, t, [f for f in F if f.name in path.split(",")[1]], name))
            continue
        if path.startswith("box/") and not any(w in path for w in ("Control box body", "front lid", "battery cover", "foam pad", "Box strap", "knob")):
            continue
        if any(w in path for w in NOT_SEEN):
            continue
        colour = next((c for w, c in COLOURS if w in path), None)
        if colour is None:
            continue
        body = "world"
        for word, joint in (("P1 ring", "_1"), ("Line bead", "_1"), ("P2 band", "_2")):
            if word in path:
                seen[word] = seen.get(word, -1) + 1
                body = FINGERS[seen[word]] + joint
        if "Force sensor" in path:
            k = seen["s"] = seen.get("s", -1) + 1
            body = FINGERS[k // 2] + ("_2", "_3")[k % 2]
        if finger and "Finger line" in path:
            body = finger.name + ("_2" if "over the" in path else "_1")
            paths.setdefault(finger.name, []).append(name)
        if finger and "sensor tail" in path:
            body = finger.name + ("_2" if path.startswith("Band") else "_3")
        if "Line housing" in path:
            t = t[v[t][:, :, 1].min(1) > EXIT]                      # the rest is simulated
        add(body, v, t, colour, name)
    for f in F:
        for k in range(3):
            tri = f.skin[k].reshape(-1, 3)
            add("%s_%d" % (f.name, k + 1), tri, np.arange(len(tri)).reshape(-1, 3), SKIN, "look_%s_%d" % (f.name, k + 1))
    thumb = []
    for k, (what, _) in enumerate(THUMB):
        o, axis = frame(read("skin_thumb_%d.part.txt" % (k + 1)), what)
        at["thumb_%d" % (k + 1)], geoms["thumb_%d" % (k + 1)] = o, []
        tri = mesh("skin_thumb_%d.stl.txt" % (k + 1)).reshape(-1, 3)
        add("thumb_%d" % (k + 1), tri, np.arange(len(tri)).reshape(-1, 3), SKIN, "look_thumb_%d" % (k + 1))
        files["thumb_%d.stl" % k] = cad_parts.stl((tri - o) * MM, np.arange(len(tri)).reshape(-1, 3))
        assets.append('<mesh name="thumb_%d" file="thumb_%d.stl" inertia="convex"/>' % (k, k))
        text = '<body name="thumb_%d" pos="%s">' % (k + 1, fmt((o - (at["thumb_%d" % k] if k else 0)) * MM))
        if k == 0:
            text += '<joint name="thumb_spread" type="hinge" axis="0.93 0.37 0" range="-20 75" damping="0.01" armature="0.0002"/>'
        text += '<joint name="thumb_%s" type="hinge" axis="%s" range="-20 60" damping="0.01" armature="0.0001"/>' % (what, fmt(axis[:, 2]))
        solid = 'contype="1" conaffinity="2"' if k else 'contype="0" conaffinity="0"'      # the ball of the thumb is part of the palm here
        text += '<geom name="thumb_%d" type="mesh" mesh="thumb_%d" %s rgba="0 0 0 0" solref="0.012 1"/>' % (k, k, solid) + "".join(geoms["thumb_%d" % (k + 1)])
        thumb.append(text)
    chains_thumb = "".join(thumb) + "</body>" * 3

    chains, ties, skip = [], [], []
    for f in F:
        a, b, c = housing(f)
        chains.append(a)
        ties.append(b)
        skip.append(c)
    # the convex stand-ins stay for contact, but are no longer drawn
    xml = re.sub(r'(<default class="(?:skin|fingertip|tpu)"><geom [^>]*rgba="[\d. ]+ )1"', r'\g<1>0"', xml)
    xml = xml.replace('<site size="0.0008" rgba="1 .8 .1 1"/>', '<site size="0.0001" rgba="0 0 0 0"/>')
    xml = xml.replace('rgba=".86 .67 .55 1"/>\n <geom name="palm', 'rgba="%s"/>\n <geom name="palm' % SKIN)
    for body, g in geoms.items():
        if body != "world" and not body.startswith("thumb"):
            xml = re.sub(r'(<body name="%s" pos="[^"]*">)' % body, lambda m: m.group(1) + "\n".join(g), xml)
    xml = xml.replace("</asset>", "\n".join(assets) + "</asset>")
    xml = xml.replace("</worldbody>", "\n".join(geoms["world"] + chains + [chains_thumb]) + "</worldbody><deformable>%s</deformable><equality>%s</equality><contact>%s</contact>"
                      % ("\n".join(skins), "\n".join(ties), "\n".join(skip)))
    xml = xml.replace('offwidth="1600" offheight="1100"', 'offwidth="2400" offheight="1600"').replace('<quality shadowsize="4096"/>', '<quality shadowsize="8192" offsamples="8"/>')
    xml = xml.replace('<headlight ambient=".45 .45 .45" diffuse=".5 .5 .5"/>', '<headlight ambient=".38 .38 .38" diffuse=".38 .38 .38" specular=".05 .05 .05"/>')
    xml = xml.replace('<size memory="60M"/>', '<size memory="200M"/>')
    xml = xml.replace("</actuator>", "".join('<position name="thumb_%s" joint="thumb_%s" kp="%g" kv="0.05" forcerange="-%g %g"/>' % (n, n, 2.0, f, f)
                                             for n, f in (("spread", 0.25),) + THUMB) + "</actuator>")
    xml = re.sub(r'(<geom name="handle" type="cylinder" size="[\d.e-]+ )0.06"', r'\g<1>0.07"', xml)
    dress.lines = paths
    return xml, files


def wires(v, t, fingers, name):
    """The sensor wires over the knuckles: a skin that bends with the hand, the first and the second segment."""
    mid = np.array([np.linalg.norm(np.cross(v - f.knuckle, (f.mid - f.knuckle) / np.linalg.norm(f.mid - f.knuckle)), axis=1) for f in fingers])
    whose = mid.argmin(0)
    bones = {"world": np.ones(len(v))}
    for k, f in enumerate(fingers):
        along = lambda a, b: (v - a) @ ((b - a) / np.linalg.norm(b - a))
        one = np.where(whose == k, smooth((along(f.knuckle, f.mid) + 8) / 16), 0)
        two = one * smooth((along(f.mid, f.end) + 6) / 12)
        bones["world"] = bones["world"] - one
        bones[f.name + "_1"], bones[f.name + "_2"] = one - two, two
        bones[f.name + "_1"][one - two < 1e-4] = 0
    pos = {"world": np.zeros(3)}
    for f in fingers:
        pos[f.name + "_1"], pos[f.name + "_2"] = f.knuckle, f.mid
    text = '<skin name="%s" vertex="%s" face="%s" rgba=".22 .23 .27 1" group="0">' % (name, fmt(v * MM), " ".join(map(str, t.ravel())))
    for b, w in bones.items():
        on = np.nonzero(w > 1e-4)[0]
        if len(on):
            text += '<bone body="%s" bindpos="%s" bindquat="1 0 0 0" vertid="%s" vertweight="%s"/>' % (b, fmt(pos[b] * MM), " ".join(map(str, on)), fmt(w[on]))
    return text + "</skin>"


def housing(f):
    """One housing from the guide to its ring: links joined by ball joints with the spring's own stiffness."""
    path = np.array(vectors(re.search(r"housing = tube.*", read("hand_housing_%s.part.txt" % f.name)).group(0)))
    fine = np.concatenate([np.linspace(a, b, 40, endpoint=False) for a, b in zip(path[:-1], path[1:])] + [path[-1:]])
    fine = fine[np.argmax(fine[:, 1] < EXIT):]
    length = np.linalg.norm(np.diff(fine, axis=0), axis=1).sum()
    way = fine[60] - fine[0]
    way /= np.linalg.norm(way)
    n = int(np.ceil(length / LINK))
    step = length / n
    stiff = BEND / step * 1e-3                                              # N m per rad
    x = np.cross(way, [0, 0, 1.0])
    x /= np.linalg.norm(x)
    import mujoco as mj
    q = np.zeros(4)
    mj.mju_mat2Quat(q, np.column_stack([x, np.cross(way, x), way]).ravel())
    r = 1.5 * MM
    link = '<geom type="capsule" fromto="0 0 0 0 0 %g" size="%g" rgba=".36 .38 .43 1" contype="2" conaffinity="1" density="3500" friction="0.15 0.001 0.0001"/>' % (step * MM, r)
    text = ('<body name="%s_h0" pos="%s" quat="%s"><joint type="slide" axis="0 0 1" range="-0.012 0.03" limited="true" stiffness="100" damping="0.5"/>'
            '<inertial pos="0 0 0" mass="0.01" diaginertia="1e-6 1e-6 1e-6"/>'
            '<geom type="capsule" size="%g 0.001" rgba=".36 .38 .43 1" contype="0" conaffinity="0" mass="0"/>' % (f.name, fmt(fine[0] * MM), fmt(q), r))
    for k in range(n):
        joint = '<joint type="ball" stiffness="%g" damping="0.0006" armature="4e-6"/>' % stiff
        text += '<body name="%s_h%d" pos="0 0 %g">%s%s' % (f.name, k + 1, 0 if k == 0 else step * MM, joint, link)
    text += "</body>" * (n + 1)
    end, back = path[-1], path[-1] - (path[-1] - path[-2]) / np.linalg.norm(path[-1] - path[-2]) * step
    last = "%s_h%d" % (f.name, n)
    ties = "".join('<connect name="%s_%s" body1="%s_1" body2="%s" anchor="%s" solref="0.03 1"/>' % (f.name, w, f.name, last, fmt((p - f.knuckle) * MM))
                   for w, p in (("end", end), ("back", back)))
    skip = "".join('<exclude body1="%s_1" body2="%s_h%d"/>' % (f.name, f.name, k) for k in range(max(1, n - 4), n + 1))
    return text, ties, skip


def fix_ties(m, F):
    """MuJoCo takes the second anchor from the straight housing. Put it at the housing's own end instead."""
    for f in F:
        last = max(int(m.body(i).name.split("_h")[1]) for i in range(m.nbody) if m.body(i).name.startswith(f.name + "_h"))
        step = m.body("%s_h%d" % (f.name, last)).pos[2]
        for what, z in (("end", step), ("back", 0.0)):
            m.eq_data[m.equality("%s_%s" % (f.name, what)).id, 3:6] = (0, 0, z)


class Worn(Glove):
    def __init__(self, *a, **k):
        super().__init__(*a, dress=dress, **k)
        fix_ties(self.m, self.F)
        self.thumb = [self.m.actuator("thumb_%s" % n).id for n in ("spread",) + tuple(w for w, _ in THUMB)]
        for n, deg in zip(("spread",) + tuple(w for w, _ in THUMB), THUMB_OPEN):
            self.d.qpos[self.m.joint("thumb_" + n).qposadr[0]] = np.radians(deg)
        self.d.ctrl[self.thumb] = np.radians(THUMB_OPEN)
        mujoco.mj_forward(self.m, self.d)
        self.eye = {}

    def paint(self):
        for i, f in enumerate(FINGERS):
            near, far = self.pull[i, 1], self.pull[i, 2]
            c = lambda T: COLORS(TENSION(T)) if T > 0.5 else (0.95, 0.95, 0.9, 1)
            self.m.tendon_rgba[self.line_ten[i, 0]], self.m.tendon_rgba[self.line_ten[i, 1]] = c(near), c(far)
            for g in dress.lines[f]:
                self.m.geom(g).rgba[:] = c((near + far) / 2)

    def pushes(self):
        """Where each finger segment presses on the handle, and how hard: points and forces (N)."""
        where, force, f6 = {}, {}, np.zeros(6)
        for c in range(self.d.ncon):
            con = self.d.contact[c]
            if self.handle not in (con.geom1, con.geom2):
                continue
            first = con.geom1 == self.handle
            who = self.owner.get(con.geom2 if first else con.geom1)
            if who is None or who[0] == 4:
                continue
            mujoco.mj_contactForce(self.m, self.d, c, f6)
            f = con.frame.reshape(3, 3).T @ f6[:3] * (-1 if first else 1)
            where[who] = where.get(who, 0) + con.pos * f6[0]
            force[who] = force.get(who, 0) + f
            where[who, "n"] = where.get((who, "n"), 0) + f6[0]
        return [(where[w] / where[w, "n"], force[w]) for w in force if where[w, "n"] > 2]

    def shot(self, size, look, distance, azimuth, elevation, forces=False, handle=1.0):
        if size not in self.eye:
            self.eye[size] = mujoco.Renderer(self.m, size[1], size[0], max_geom=4000)
        self.paint()
        m = self.m
        m.geom_rgba[self.handle, 3] = handle
        for f in FINGERS:                                   # the stretch of housing that has slid out of the guide
            b = m.body(f + "_h0")
            g, out = b.geomadr[0], max(0.0, self.d.qpos[m.jnt_qposadr[b.jntadr[0]]])
            m.geom_size[g, 1], m.geom_pos[g] = out / 2 + 1e-5, (0, 0, -out / 2)
        mujoco.mj_kinematics(m, self.d)
        cam, opt = mujoco.MjvCamera(), mujoco.MjvOption()
        cam.lookat[:], cam.distance, cam.azimuth, cam.elevation = look, distance, azimuth, elevation
        opt.flags[mujoco.mjtVisFlag.mjVIS_ACTUATOR] = False
        r = self.eye[size]
        r.update_scene(self.d, cam, opt)
        for p, f in self.pushes() if forces else ():
            s = r.scene
            g = s.geoms[s.ngeom]
            mujoco.mjv_initGeom(g, mujoco.mjtGeom.mjGEOM_ARROW, np.zeros(3), np.zeros(3), np.eye(3).ravel(), np.array(ARROW, np.float32))
            tip = p - f / np.linalg.norm(f) * 0.021             # behind the finger, so that it can be seen
            start = tip - f * 0.0007
            mujoco.mjv_connector(g, mujoco.mjtGeom.mjGEOM_ARROW, 0.0024, start, 2 * tip - start)    # drawn at half its length
            s.ngeom += 1
        return r.render()


def grip(size, effort=0.4, place=(-10, 14), watch=None):
    """Open hand, own squeeze, then the glove pulls. watch(glove, stage) is called after each stage."""
    g = Worn(size, line_friction=FRICTION, handle_at=place[0], tilt=place[1])
    for k, deg in (("knuckle", -4), ("middle", -12), ("end", -8)):
        g.d.qpos[g.q[k]] = np.radians(deg)
    g.run(0.25)
    g.slack_line(4.0)
    watch and watch(g, "open")
    g.close_on_handle(share=0.12)

    def rise(t):
        g.d.ctrl[g.thumb] = np.radians(np.array(THUMB_OPEN) + (np.array(THUMB_SHUT) - THUMB_OPEN) * min(1, t / 0.4))
        for k in KINDS:
            g.effort[k] = 0.12 + (effort - 0.12) * min(1, t / 0.3)
    g.run(0.8, rise)
    own = g.averaged(0.1)[1]
    g.slack_line(2.0)
    watch and watch(g, "own")
    g.hold_knuckle = g.d.qpos[g.q["knuckle"]].copy()
    pulls = np.array([PULL, PULL, PULL, LITTLE_N])

    def wind(t):
        g.wound += np.clip((pulls * min(1, t / 0.3) - g.pull[:, 0]) * 0.02, -0.1, 0.1)
    g.run(1.3, wind)
    push, total = g.averaged(0.2)
    watch and watch(g, "pull")
    print("%d mm handle, %.0f%% effort: own grip %.0f N, with the glove %.0f N, added %.0f N" % (size, 100 * effort, own, total, total - own))
    print("  pull at the pack %s N, near strand %s N, far strand %s N" % tuple(g.pull[:, k].round(1) for k in range(3)))
    return g


def scale(fig, box):
    b = fig.colorbar(ScalarMappable(TENSION, COLORS), cax=fig.add_axes(box), orientation="horizontal")
    b.set_label("pull in the tendon, N", fontsize=11, color=SOFT)
    b.ax.tick_params(colors=SOFT)
    b.outline.set_visible(False)


def pair(name, shots, titles, note=None):
    fig = plt.figure(figsize=(14, 6.1), dpi=130, facecolor="white")
    for k in (0, 1):
        ax = fig.add_axes([0.005 + 0.4975 * k, 0.13, 0.4925, 0.81])
        ax.imshow(shots[k])
        ax.axis("off")
        ax.set_title(titles[k], fontsize=12.5, color=INK, loc="left")
    scale(fig, [0.35, 0.088, 0.3, 0.024])
    if note:
        fig.text(0.985, 0.06, note, ha="right", fontsize=11, color="#0d7f5c")
    fig.savefig(os.path.join(MEDIA, name), facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    t0 = time.time()
    s, half = {}, (900, 640)

    def watch(g, stage):
        if stage == "open":
            s["open"] = g.shot(half, (0.004, -0.06, -0.024), 0.215, 160, -8)
        if stage == "own":
            s["own"], s["own N"] = g.shot(half, (0.0, -0.05, -0.02), 0.235, 172, 20, True, 0.35), g.forces()[1]
        if stage == "pull":
            s["shut"] = g.shot(half, (0.004, -0.06, -0.024), 0.215, 160, -8)
            s["with"], s["with N"] = g.shot(half, (0.0, -0.05, -0.02), 0.235, 172, 20, True, 0.35), g.forces()[1]
            s["hero"] = g.shot((1600, 1000), (-0.004, 0.055, -0.012), 0.37, 141, -30)
    grip(40, watch=watch)
    from PIL import Image
    Image.fromarray(s["hero"]).save(os.path.join(MEDIA, "glove.png"))
    pair("fingers.png", (s["open"], s["shut"]), ("Open hand, tendons slack", "Gripping a 40 mm handle, motors at full pull"))
    size = lambda v: np.linalg.norm(v)
    pair("sim_hand.png", (s["own"], s["with"]), ("The wearer's own squeeze: %.0f N" % size(s["own N"]), "With the glove pulling: %.0f N" % size(s["with N"])),
         "green arrows: push of each\nfinger segment on the handle")
    print("%.0f s" % (time.time() - t0))
