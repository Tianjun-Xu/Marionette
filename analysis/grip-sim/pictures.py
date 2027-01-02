"""The pictures of the glove on a hand, drawn from the simulated grip of worn.py.

The pose, the tendons and the housings are the ones of the simulation. Only the drawing is different.
The hand wears the knit glove with the coated palm: the smooth hand mesh in third-party/generic-hand
is bent by the simulated joints. The light comes from ../studio.py.

Usage: python pictures.py             (all pictures, about fifteen minutes; writes them in media/)
       python pictures.py glove grip  (only these)
"""
import json
import os
import re
import struct
import sys
import time
from io import BytesIO

import mujoco
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw

import worn
from model import FINGERS, MM, fmt, frame, mesh, read

import studio                                                               # noqa: E402  (worn.py adds its folder to the path)
from studio import BIG, GLOVE, INK, OWN, PART, SHADE, WIDE, font, label, panels, rgb

GLB = os.path.join(worn.ROOT, "third-party", "generic-hand", "right.glb")
THUMB = ("thumb-metacarpal", "thumb-phalanx-proximal", "thumb-phalanx-distal")
PARTS = ("proximal", "intermediate", "distal")
CUFF = 60.0                     # mm along the arm, where the knit glove ends
SIZE, EFFORT = 40, 0.4          # handle, mm, and the wearer's effort

# what, colour, gloss (strength, sharpness): first match wins
LOOKS = (
    ("Red release lever", PART["red"], 0.25, 0.35), ("screw", PART["steel"], 0.6, 0.6), ("M2 self", PART["steel"], 0.6, 0.6),
    ("foam", PART["rubber"], 0.02, 0.1), ("strap", PART["rubber"], 0.05, 0.1), ("knob", PART["cord"], 0.2, 0.4), ("Motor cable", PART["wire"], 0.15, 0.3),
    ("P1 ring", PART["soft"], 0.16, 0.25), ("P2 band", PART["soft"], 0.16, 0.25), ("Dorsal housing guide", PART["soft"], 0.16, 0.25),
    ("Line bead", PART["steel"], 0.5, 0.6), ("Finger line", PART["cord"], 0.05, 0.2), ("Line housing", PART["housing"], 0.45, 0.5),
    ("Force sensor", PART["rubber"], 0.2, 0.4), ("sensor tail", PART["wire"], 0.2, 0.4), ("Pack", PART["shell"], 0.3, 0.4), ("ox", PART["shell"], 0.3, 0.4),
)


def hand():
    """The hand mesh: corners in mm, triangles, the share of each bone in each corner, the bones' names and places."""
    raw = open(GLB, "rb").read()
    n = struct.unpack("<I", raw[12:16])[0]
    head, data = json.loads(raw[20:20 + n]), raw[28 + n:]

    def get(i):
        a = head["accessors"][i]
        v = head["bufferViews"][a["bufferView"]]
        t = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]])
        w = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        at, step = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride") or w * t.itemsize
        return np.stack([np.frombuffer(data, t, w, at + k * step) for k in range(a["count"])])
    part, skin = head["meshes"][0]["primitives"][0], head["skins"][0]
    corner, joint, share = (get(part["attributes"][k]) for k in ("POSITION", "JOINTS_0", "WEIGHTS_0"))
    names = [head["nodes"][k]["name"] for k in skin["joints"]]
    weight = np.zeros((len(corner), len(names)))
    for c in range(4):
        np.add.at(weight, (np.arange(len(corner)), joint[:, c].astype(int)), share[:, c])
    rest = np.linalg.inv(get(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float))
    return corner.astype(float) * 1000, get(part["indices"]).reshape(-1, 3).astype(int), weight, names, rest


def surface(corner, tri):
    return pv.PolyData(np.asarray(corner, float), np.column_stack([np.full(len(tri), 3), tri]).ravel())


def solid(stl):
    return surface(stl.reshape(-1, 3), np.arange(3 * len(stl)).reshape(-1, 3)).clean()


def move(a, b):
    """The turn and shift that bring points a closest to points b."""
    ca, cb = a.mean(0), b.mean(0)
    u, _, v = np.linalg.svd((b - cb).T @ (a - ca))
    turn = u @ np.diag([1, 1, np.linalg.det(u @ v)]) @ v
    return turn, cb - turn @ ca


def fit(points, target, start, pins=None):
    """Lay points on a surface, closest point by closest point. pins: pairs of points that must meet."""
    turn, shift = start
    for _ in range(120):
        x = points @ turn.T + shift
        near = target.find_closest_cell(x, return_closest_point=True)[1]
        d = np.linalg.norm(x - near, axis=1)
        ok = d <= np.quantile(d, 0.85)
        a, b = points[ok], near[ok]
        if pins:
            a, b = np.vstack([a] + [pins[0]] * 20), np.vstack([b] + [pins[1]] * 20)
        turn, shift = move(a, b)
    return turn, shift


def glove_skin(F, arm):
    """The knit glove as a MuJoCo skin on the simulated bones."""
    corner, tri, weight, names, rest = hand()
    at = lambda n: names.index(n)
    of = lambda f, k: at("%s-finger-phalanx-%s" % (f.name.replace("little", "pinky"), PARTS[k]))
    place, main = rest[:, :3, 3] * 1000, weight.argmax(1)
    pins = place[[of(f, 0) for f in F]], np.array([f.knuckle for f in F])
    palm = np.isin(main, [k for k, n in enumerate(names) if "finger-metacarpal" in n or n == "wrist"])
    whole = fit(corner[palm], solid(mesh("arm.stl.txt")), move(*pins), pins)
    on = {"world": ([k for k in range(len(names)) if "finger-metacarpal" in names[k] or names[k] == "wrist"], np.zeros(3), whole)}
    last = whole
    for k, n in enumerate(THUMB):
        own = (main == at(n)) & (weight.max(1) > 0.7)
        last = fit(corner[own], solid(mesh("skin_thumb_%d.stl.txt" % (k + 1))), last)
        o = frame(read("skin_thumb_%d.part.txt" % (k + 1)), worn.THUMB[k][0])[0]
        on["thumb_%d" % (k + 1)] = [at(n)] + ([at("thumb-tip")] if k == 2 else []), o, last
    for f in F:
        last = whole
        for k, joint in enumerate((f.knuckle, f.mid, f.end)):
            own = (main == of(f, k)) & (weight.max(1) > 0.7)
            last = fit(corner[own], solid(f.skin[k]), last, (place[[of(f, k)]], joint[None]))
            tip = [at("%s-finger-tip" % f.name.replace("little", "pinky"))] if k == 2 else []
            on["%s_%d" % (f.name, k + 1)] = [of(f, k)] + tip, joint, last

    s = surface(corner, tri)
    s["weight"], s["back"] = weight, weight @ rest[:, :3, 1]
    s = s.clean(tolerance=1e-6).subdivide(2, "loop")
    corner, tri, weight, back = s.points.astype(float), s.faces.reshape(-1, 4)[:, 1:], np.clip(s["weight"], 0, 1), s["back"]
    weight /= weight.sum(1, keepdims=True)
    normal = s.compute_normals(cell_normals=False, split_vertices=False, consistent_normals=False).point_data["Normals"]
    normal = normal * np.sign(((corner - corner.mean(0)) * normal).sum())
    # how much each spot faces the palm side, smoothed: the rubber coat ends along a line of it
    coat = -(normal * back).sum(1) / np.linalg.norm(back, axis=1)
    edges = np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    count = np.bincount(edges.ravel(), minlength=len(corner))
    for _ in range(12):
        total = np.zeros(len(corner))
        np.add.at(total, edges[:, 0], coat[edges[:, 1]])
        np.add.at(total, edges[:, 1], coat[edges[:, 0]])
        coat = 0.5 * coat + 0.5 * total / count
    still = corner @ whole[0].T + whole[1]                     # the open hand in the arm's axes
    coat = coat + 0.12 - worn.smooth((still[:, 1] - 22) / 18) * 1.5     # no rubber at the wrist
    for f in F:                                                # the fingertips are coated all round
        k, tip = of(f, 2), at("%s-finger-tip" % f.name.replace("little", "pinky"))
        way = place[tip] - place[k]
        far = (corner - place[k]) @ way / (way @ way)
        coat = coat + 2.5 * worn.smooth((far + 0.05) / 0.3) * (weight[:, [k, tip]].sum(1) > 0.5)
    uv = np.column_stack([np.clip(0.5 + 0.35 * coat, 0.01, 0.99), corner[:, 1] / 24])
    near = arm.find_closest_cell(still, return_closest_point=True)[1]                # the cuff lies close to the arm
    close = worn.smooth((still[:, 1] - CUFF + 30) / 16)[:, None]
    corner = corner + (close * (near - still)) @ whole[0]
    keep = (still[tri][:, :, 1] < CUFF - 4).all(1)
    text = ('<skin name="glove" material="glove" inflate="0.0006" vertex="%s" texcoord="%s" face="%s">'
            % (fmt((corner * MM).ravel()), fmt(uv.ravel()), " ".join(map(str, tri[keep].ravel()))))
    quat = np.zeros(4)
    for body, (bones, joint, (turn, shift)) in on.items():
        w = weight[:, bones].sum(1)
        ids = np.nonzero(w > 1e-4)[0]
        mujoco.mju_mat2Quat(quat, turn.T.ravel())
        text += '<bone body="%s" bindpos="%s" bindquat="%s" vertid="%s" vertweight="%s"/>' % (
            body, fmt(-turn.T @ (shift - joint) * MM), " ".join("%.9g" % q for q in quat), " ".join(map(str, ids)), fmt(w[ids]))
    return text + "</skin>"


def knit():
    """The glove's fabric: from left to right the knit back and the rubber coat, from top to bottom the rows."""
    rng, w, h = np.random.default_rng(1), 1024, 768
    x, y = np.meshgrid(np.arange(w) / w, np.arange(h) / h)
    rows = 0.5 + 0.5 * np.cos(2 * np.pi * (24 * y + 0.18 * np.abs(((x * 90) % 1) - 0.5)))
    yarn = rgb("#c4c8ce") * (0.72 + 0.28 * rows ** 0.6)[..., None]
    grain = rng.normal(size=(h // 8, w // 8))
    grain = np.asarray(Image.fromarray(grain.astype(np.float32)).resize((w, h), Image.BICUBIC))
    rubber = rgb("#4c5058") * (1 + 0.05 * grain)[..., None]
    edge = np.clip((x - 0.5 - 0.0012 * grain) / 0.004 + 0.5, 0, 1)[..., None]
    picture = Image.fromarray((np.clip(yarn * (1 - edge) + rubber * edge, 0, 1) * 255).astype(np.uint8))
    out = BytesIO()
    picture.save(out, "PNG")
    return out.getvalue()


def round_bar(r, half, edge=0.0022):
    """A bar with rounded ends: corners and triangles, along z."""
    a = np.linspace(0, np.pi / 2, 9)
    side = np.column_stack([r - edge + edge * np.cos(a), half - edge + edge * np.sin(a)])
    line = np.vstack([side[::-1] * [1, 1], side * [1, -1]])
    line = np.vstack([[[1e-6, half]], line, [[1e-6, -half]]])
    n, k = 160, len(line)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    v = np.stack([line[:, None, 0] * np.cos(t), line[:, None, 0] * np.sin(t), np.repeat(line[:, 1:], n, 1)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing="ij")
    a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n
    return v, np.vstack([np.stack([a, c, b], -1).reshape(-1, 3), np.stack([b, c, d], -1).reshape(-1, 3)])


def longer(arm, reach=420.0, step=10.0):
    """The arm model ends below the elbow. Its last section is drawn on, so that the arm leaves the picture."""
    end = arm.points[:, 1].max() - 22
    arm = arm.clip("y", origin=(0, end, 0)).triangulate()
    edge = arm.extract_feature_edges(boundary_edges=True, feature_edges=False, manifold_edges=False, non_manifold_edges=False).points
    ring = edge[np.abs(edge[:, 1] - end) < 0.01]
    ring = ring[np.argsort(np.arctan2(*(ring - ring.mean(0))[:, [2, 0]].T))]
    n, k = len(ring), int(reach / step)
    grow = lambda i: ring.mean(0) + (ring - ring.mean(0)) * (1 + 0.10 * np.sin(min(i * step / 160, 1) * np.pi / 2)) + [0, i * step, 0]
    v = np.vstack([grow(i) for i in range(k)])
    i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing="ij")
    a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n
    t = np.vstack([np.stack([a, c, b], -1).reshape(-1, 3), np.stack([b, c, d], -1).reshape(-1, 3)])
    return arm.merge(surface(v, t), merge_points=True).extract_surface(algorithm="dataset_surface").triangulate()


def scene(dress):
    """Adds the glove, smoother shapes, materials and a floor to the scene of worn.py."""
    def more(xml, F):
        xml, files = dress(xml, F)
        files["knit.png"] = knit()
        arm = solid(mesh("arm.stl.txt"))
        soft = arm.subdivide(1, "loop").smooth_taubin(n_iter=60, pass_band=0.02).subdivide(1, "loop").compute_normals(cell_normals=False, split_vertices=False)
        soft.points = soft.points + (0.8 + 0.8 * worn.smooth((soft.points[:, 1:2] - 75) / 15)) * soft.point_data["Normals"]   # smoothing takes a little off, and the straps must not float
        skin = glove_skin(F, soft)
        arm = longer(soft.clip("-y", origin=(0, CUFF - 8, 0)).triangulate())
        v, t = arm.points, arm.faces.reshape(-1, 4)[:, 1:]
        xml = re.sub(r'<mesh name="arm_look" [^>]*/>', lambda m: '<mesh name="arm_look" smoothnormal="true" inertia="shell" vertex="%s" face="%s"/>'
                     % (fmt((v * MM).ravel()), " ".join(map(str, t.ravel()))), xml)
        band = soft.clip("-y", origin=(0, CUFF - 12, 0)).clip("y", origin=(0, CUFF, 0)).triangulate()
        band.points = band.points + 0.7 * band.point_data["Normals"]
        cuff = '<mesh name="cuff" smoothnormal="true" inertia="shell" vertex="%s" face="%s"/>' % (
            fmt((band.points * MM).ravel()), " ".join(map(str, band.faces.reshape(-1, 4)[:, 1:].ravel())))
        hem = ['<geom type="mesh" mesh="cuff" material="hem" contype="0" conaffinity="0" mass="0"/>']
        edge = band.extract_feature_edges(boundary_edges=True, feature_edges=False, manifold_edges=False, non_manifold_edges=False).points
        for y in (CUFF - 12, CUFF):
            ring = edge[np.abs(edge[:, 1] - y) < 0.01]
            ring = ring[np.argsort(np.arctan2(*(ring - ring.mean(0))[:, [2, 0]].T))]
            hem += ['<geom type="capsule" size="0.0008" fromto="%s %s" material="hem" contype="0" conaffinity="0" mass="0"/>' % (fmt(a * MM), fmt(b * MM))
                    for a, b in zip(ring, np.roll(ring, -1, 0)) if np.linalg.norm(a - b) > 1e-3]
        r = float(re.search(r'name="handle" type="cylinder" size="([\d.e-]+)', xml).group(1))
        v, t = round_bar(r, 0.07)
        bar = '<mesh name="bar" inertia="shell" vertex="%s" face="%s"/>' % (fmt(v.ravel()), " ".join(map(str, t.ravel())))
        xml = xml.replace("</asset>", bar + cuff + studio.materials(LOOKS) + '<texture name="knit" type="2d" file="knit.png"/>'
                          '<material name="glove" texture="knit" specular="0.06" shininess="0.15"/><material name="hem" rgba="%s 1" specular="0.02"/>'
                          '<material name="skin" rgba="%s 1" specular="0.10" shininess="0.25"/><material name="bar" rgba="%s 1" specular="0.3" shininess="0.5"/></asset>'
                          % tuple(fmt(rgb(c)) for c in ("#4a4e57", "#e6b899", "#cfae84")), 1)
        xml = re.sub(r'<light [^>]*/>', studio.LIGHT % (60, 60, -0.115) + "".join(hem), xml)
        xml = re.sub(r'(<geom name="handle" [^>]*/>)', r'\1<geom name="bar" type="mesh" mesh="bar" material="bar" contype="0" conaffinity="0" mass="0"/>', xml)
        xml = xml.replace("<deformable>", "<deformable>" + skin, 1)
        xml = re.sub(r'<headlight [^>]*/>', studio.HEADLIGHT, xml)
        return xml, files
    return more


class Gloved(worn.Worn):
    def materials(self):
        """Each part gets its material. The plain finger shapes of worn.py are hidden under the glove."""
        m, hide = self.m, (1, 1, 1, 0)
        for i, (path, _, _) in enumerate(worn.cad_parts.load()):
            k = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "cad%d" % i)
            s = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SKIN, "cad%d" % i)
            look = next((n for n, row in enumerate(LOOKS) if row[0] in path), None)
            if k >= 0 and look is not None:
                studio.paint(m, k, "look%d" % look)
            if s >= 0:
                m.skin_rgba[s] = (*rgb(PART["wire"]), 1)
        for g in range(m.ngeom):
            if m.geom(g).name.startswith("look_"):
                m.geom_rgba[g] = hide
            if re.search(r"_h\d+$", m.body(m.geom_bodyid[g]).name):
                studio.paint(m, g, "look%d" % [r[0] for r in LOOKS].index("Line housing"))
        m.geom_rgba[self.handle] = hide
        studio.paint(m, m.geom("arm_look").id, "skin")
        m.tendon_rgba[:, 3] = 0
        self.cords = [[m.geom("cad%d" % i).id for i, (path, _, _) in enumerate(worn.cad_parts.load())
                       if "%s finger" % f in path and "Finger line" in path and mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "cad%d" % i) >= 0] for f in FINGERS]

    def pose(self, q, pull):
        """Put the hand in a stored pose. The tendons get the colour of their pull."""
        m, d = self.m, self.d
        d.qpos[:] = q
        for i in range(4):
            for ten, T in zip(self.line_ten[i], pull[i, 1:]):
                m.tendon_rgba[ten] = (*rgb(studio.HEAT(min(T / 40, 1))), 1)
            for g in self.cords[i]:
                m.geom_matid[g], m.geom_rgba[g] = -1, (*rgb(studio.HEAT(min(pull[i, 1:].mean() / 40, 1))), 1)
        for f in FINGERS:
            b = m.body(f + "_h0")                               # from the simulated housing back to where the CAD model's ends
            g, back = b.geomadr[0], max(0.0, d.qpos[m.jnt_qposadr[b.jntadr[0]]]) + 0.008
            m.geom_size[g, 1], m.geom_pos[g], m.geom_sameframe[g] = back / 2, (0, 0, -back / 2), 0
        mujoco.mj_forward(m, d)


def simulate():
    """One grip: the poses over time, the grip force at each, and the three stages."""
    film, stage = [], {}

    def watch(g, name):
        stage[name] = dict(q=g.d.qpos.copy(), line=g.pull.copy(), force=float(np.linalg.norm(g.forces()[1])), pushes=g.pushes())
        if name == "open":
            g.on_step = keep

    def keep(g, every=[0]):
        every[0] += 1
        if every[0] % round(0.02 / g.dt) == 0:
            film.append((g.d.qpos.copy(), g.forces()[1], g.pull.copy()))
    g = worn.grip(SIZE, EFFORT, watch=watch)
    g.on_step = None
    g.materials()
    return g, film, stage


def arrows(pushes):
    """Draws the push of each finger segment on the handle. It starts behind the finger, so that it can be seen."""
    def add(scene):
        for p, f in pushes:
            studio.arrow(scene, p - f / np.linalg.norm(f) * 0.024, f, np.linalg.norm(f) * 0.0009, 0.0028)
    return add


def save(image, name):
    studio.save(image, os.path.join(worn.MEDIA, name + ".png"))


def glove(g, film, stage):
    """The cover."""
    g.pose(stage["pull"]["q"], stage["pull"]["line"])
    save(studio.Studio(g.m).aim((0.002, 0.016, -0.018), 0.54, 66, -28).photo(g.d), "glove")


def overview(g, film, stage):
    """The whole glove with the names of its parts."""
    g.pose(stage["pull"]["q"], stage["pull"]["line"])
    s = studio.Studio(g.m).aim((0.0, 0.112, 0.002), 1.02, 152, -34)
    at = lambda x, y, z: s.where(np.array([x, y, z]) * MM)
    parts = worn.cad_parts.load()
    part = lambda words: s.where(g.d.geom("cad%d" % next(k for k, p in enumerate(parts) if words in p[0])).xpos)
    tube = next(v for n, v, _ in parts if "Line housing, little finger" in n)
    save(label(s.photo(g.d), (
        ("Electronics box", "Battery, controller and motor drivers", at(-4, 272, 52), (1250, 110), "r"),
        ("Motor pack", "Four gearmotors, one per finger", at(-6, 150, 50), (905, 205), "r"),
        ("Tendon housings", "Spring sheaths with a PTFE liner", at(*tube[np.abs(tube[:, 1] - 66) < 3].mean(0)), (690, 310), "r"),
        ("Guide", "Keeps the housings in place", part("Dorsal housing guide"), (480, 425), "r"),
        ("Ring", "Anchors the tendon", part("P1 ring"), (370, 590), "r"),
        ("Band", "Bends the middle joint", part("P2 band"), (370, 770), "r"),
        ("Red lever", "Frees all four tendons and cuts the power", part("Red release lever"), (1130, 750), "l"),
        ("Coated knit glove", "Rubber palm for a better hold", at(20, 8, -14), (890, 920), "l"),
    )), "overview")


def both(g, stage, keys, look, azimuth, elevation, more=None):
    """Two moments of the grip, from the same place."""
    shots = []
    for k in keys:
        g.pose(stage[k]["q"], stage[k]["line"])
        shots.append(studio.Studio(g.m, (WIDE // 2, 700)).aim(look, 0.56, azimuth, elevation).photo(g.d, extra=more and more(stage[k])))
    return shots


PULL = "Pull in the tendons, N", (0, 10, 20, 30, 40)


def fingers(g, film, stage):
    """Open, and closed on the handle."""
    shots = both(g, stage, ("open", "pull"), (0.0, -0.045, -0.022), 158, -13)
    save(studio.heat(panels(shots, (("Open", "Tendons slack"), ("Closed", "Motors pulling"))), *PULL), "fingers")


def sim_hand(g, film, stage):
    """The push of each finger segment, without and with the glove's pull."""
    shots = both(g, stage, ("own", "pull"), (0.0, -0.056, -0.028), 170, -13, lambda s: arrows(s["pushes"]))
    save(studio.heat(panels(shots, (("Without the glove", "Grip force %.0f N" % stage["own"]["force"]), ("With the glove", "Grip force %.0f N" % stage["pull"]["force"]))), *PULL), "sim_hand")


def gauge(image, own, force, top=220):
    """The grip force as a bar under a picture of the film."""
    w, h = image.size
    x0, x1, y, k = 18, w - 18, h - 30, 4                    # the bar is drawn larger, then made smaller, for round ends
    bar = Image.new("RGB", ((x1 - x0) * k, 12 * k), image.getpixel((x0, y)))
    long = lambda f: [0, 0, max(bar.size[0] * min(f / top, 1), 12 * k) - 1, 12 * k - 1]
    for f, colour in ((top, SHADE), (force if force > own + 2 else 0, GLOVE), (min(force, own), OWN)):
        if f > 4:
            ImageDraw.Draw(bar).rounded_rectangle(long(f), 6 * k, fill=colour)
    image.paste(bar.resize((x1 - x0, 12), Image.LANCZOS), (x0, y - 6))
    draw = ImageDraw.Draw(image)
    draw.text((x0, y - 26), "Own squeeze %.0f N" % min(force, own), font=font(BIG / 2, True), fill=INK, anchor="lm")
    if force > own + 2:
        draw.text((x1, y - 26), "Added by the glove %.0f N" % (force - own), font=font(BIG / 2, True), fill=GLOVE, anchor="rm")
    return image


def grip(g, film, stage):
    """A short film of the grip, with the force in every picture."""
    s = studio.Studio(g.m, (WIDE // 2, 540)).aim((0.006, -0.026, -0.026), 0.60, 146, -16)
    k = np.ones(9) / 9
    size = np.linalg.norm(np.column_stack([np.convolve(np.pad(c, 4, "edge"), k, "valid") for c in np.array([f for _, f, _ in film]).T]), axis=1)
    shots = []
    for (q, _, line), f in list(zip(film, size))[::3]:
        g.pose(q, line)
        shots.append(gauge(s.photo(g.d, 72), stage["own"]["force"], f))
    studio.film(shots, os.path.join(worn.MEDIA, "grip.webp"), [900] + [60] * (len(shots) - 2) + [2200])


ALL = (glove, overview, fingers, sim_hand, grip)

if __name__ == "__main__":
    t0 = time.time()
    worn.Worn, worn.dress = Gloved, scene(worn.dress)
    world = simulate()
    wanted = [a for a in sys.argv[1:] if not a.startswith("-")]
    for draw in ALL:
        if not wanted or draw.__name__ in wanted:
            draw(*world)
            print("%-10s %.0f s" % (draw.__name__, time.time() - t0), flush=True)
