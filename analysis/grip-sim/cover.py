"""The cover picture of the README: the simulated grip of worn.py, drawn like a studio photo.

The pose, the tendons and the housings are the ones of the simulation. Only the drawing is different.
The hand wears the knit glove with the coated palm: the smooth hand mesh in third-party/generic-hand
is bent by the simulated joints. MuJoCo draws the scene many times, each time with one light from
another direction, and the mean of these pictures has soft light and soft shadows.

Usage: python cover.py          (about two minutes; writes media/glove.png)
"""
import json
import os
import re
import struct
import time
from io import BytesIO

import mujoco
import numpy as np
import pyvista as pv
from PIL import Image

import worn
from model import FINGERS, MM, fmt, frame, mesh, read

GLB = os.path.join(worn.ROOT, "third-party", "generic-hand", "right.glb")
THUMB = ("thumb-metacarpal", "thumb-phalanx-proximal", "thumb-phalanx-distal")
PARTS = ("proximal", "intermediate", "distal")
CUFF = 60.0                     # mm along the arm, where the knit glove ends
COUNT = 400                     # lights, one picture each


def rgb(code):
    """A colour as written for the web, as amounts of light."""
    return (np.array([int(code[k:k + 2], 16) for k in (1, 3, 5)]) / 255) ** 2.2


# what, colour, gloss (strength, sharpness): first match wins
LOOKS = (
    ("Red release lever", "#d8281c", 0.25, 0.35), ("screw", "#b9bcc2", 0.6, 0.6), ("M2 self", "#b9bcc2", 0.6, 0.6),
    ("foam", "#26272b", 0.02, 0.1), ("strap", "#202226", 0.05, 0.1), ("knob", "#e9eaec", 0.2, 0.4), ("Motor cable", "#1d1e22", 0.15, 0.3),
    ("P1 ring", "#2f6bea", 0.16, 0.25), ("P2 band", "#2f6bea", 0.16, 0.25), ("Dorsal housing guide", "#2f6bea", 0.16, 0.25),
    ("Line bead", "#c9ccd2", 0.5, 0.6), ("Finger line", "#f4f2ea", 0.05, 0.2), ("Line housing", "#8b9099", 0.45, 0.5),
    ("Force sensor", "#3b3d44", 0.2, 0.4), ("sensor tail", "#2b2d33", 0.2, 0.4), ("Pack", "#2459d8", 0.35, 0.4), ("ox", "#2459d8", 0.35, 0.4),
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


def studio(dress):
    """Adds the glove, smoother shapes, materials and a floor to the scene of worn.py."""
    def more(xml, F):
        xml, files = dress(xml, F)
        files["knit.png"] = knit()
        arm = solid(mesh("arm.stl.txt"))
        soft = arm.subdivide(1, "loop").smooth_taubin(n_iter=60, pass_band=0.02).subdivide(1, "loop").compute_normals(cell_normals=False, split_vertices=False)
        soft.points = soft.points + (0.8 + 0.8 * worn.smooth((soft.points[:, 1:2] - 75) / 15)) * soft.point_data["Normals"]   # smoothing takes a little off, and the straps must not float
        skin = glove_skin(F, soft)
        arm = soft.clip("-y", origin=(0, CUFF - 8, 0)).triangulate()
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
        looks = "".join('<material name="look%d" rgba="%s 1" specular="%g" shininess="%g"/>' % (k, fmt(rgb(c)), a, b) for k, (_, c, a, b) in enumerate(LOOKS))
        xml = xml.replace("</asset>", bar + cuff + looks + '<texture name="knit" type="2d" file="knit.png"/>'
                          '<material name="glove" texture="knit" specular="0.06" shininess="0.15"/><material name="hem" rgba="%s 1" specular="0.02"/>'
                          '<material name="skin" rgba="%s 1" specular="0.10" shininess="0.25"/><material name="bar" rgba="%s 1" specular="0.3" shininess="0.5"/>'
                          '<material name="floor" rgba="%s 1" specular="0"/></asset>'
                          % tuple(fmt(rgb(c)) for c in ("#4a4e57", "#e6b899", "#cfae84", "#424a58")), 1)
        xml = re.sub(r'<light [^>]*/>', '<light directional="true" pos="0 0 1" dir="0 0 -1" diffuse=".9 .9 .9" specular=".9 .9 .9" ambient="0 0 0" castshadow="true"/>'
                     '<geom name="floor" type="plane" size="3 3 .1" pos="0 0 -0.085" material="floor" contype="0" conaffinity="0"/>' + "".join(hem), xml)
        xml = re.sub(r'(<geom name="handle" [^>]*/>)', r'\1<geom name="bar" type="mesh" mesh="bar" material="bar" contype="0" conaffinity="0" mass="0"/>', xml)
        xml = xml.replace("<deformable>", "<deformable>" + skin, 1)
        xml = re.sub(r'<headlight [^>]*/>', '<headlight ambient=".05 .05 .05" diffuse="0 0 0" specular="0 0 0"/>', xml)
        return xml, files
    return more


class Studio(worn.Worn):
    def materials(self):
        """Each part gets its material. The plain finger shapes of worn.py are hidden under the glove."""
        m, hide = self.m, (1, 1, 1, 0)
        for i, (path, _, _) in enumerate(worn.cad_parts.load()):
            k = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "cad%d" % i)
            s = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SKIN, "cad%d" % i)
            look = next((n for n, row in enumerate(LOOKS) if row[0] in path), None)
            if k >= 0 and look is not None:
                m.geom_matid[k], m.geom_rgba[k] = m.material("look%d" % look).id, m.mat_rgba[m.material("look%d" % look).id]
            if s >= 0:
                m.skin_rgba[s] = (*rgb("#26282d"), 1)
        for g in range(m.ngeom):
            name, body = m.geom(g).name, m.body(m.geom_bodyid[g]).name
            if name.startswith("look_"):
                m.geom_rgba[g] = hide
            if re.search(r"_h\d+$", body):
                k = m.material("look%d" % [r[0] for r in LOOKS].index("Line housing")).id
                m.geom_matid[g], m.geom_rgba[g] = k, m.mat_rgba[k]
        m.geom_rgba[self.handle] = hide
        a = m.geom("arm_look").id
        m.geom_matid[a], m.geom_rgba[a] = m.material("skin").id, m.mat_rgba[m.material("skin").id]
        m.tendon_rgba[:] = (*rgb("#f4f2ea"), 1)
        m.tendon_rgba[:, 3] = 0
        m.tendon_rgba[self.line_ten.ravel(), 3] = 1

    def paint(self):
        pass

    def photo(self, size, look, distance, azimuth, elevation, fovy=20, count=COUNT, lens=0.0015, bright=1.9, seed=0):
        """The mean of many pictures. The point looked at is sharp, and what is nearer or farther a little less."""
        m, d, rng = self.m, self.d, np.random.default_rng(seed)
        self.materials()
        m.vis.global_.fovy = fovy
        m.stat.extent, m.stat.center[:] = 0.30, look
        m.vis.map.shadowclip, m.vis.map.znear, m.vis.map.zfar = 1.0, 0.1, 20
        for f in FINGERS:
            b = m.body(f + "_h0")                               # from the simulated housing back to where the CAD model's ends
            g, back = b.geomadr[0], max(0.0, d.qpos[m.jnt_qposadr[b.jntadr[0]]]) + 0.008
            m.geom_size[g, 1], m.geom_pos[g], m.geom_sameframe[g] = back / 2, (0, 0, -back / 2), 0
        mujoco.mj_forward(m, d)
        cam, opt = mujoco.MjvCamera(), mujoco.MjvOption()
        cam.lookat[:], cam.distance, cam.azimuth, cam.elevation = look, distance, azimuth, elevation
        opt.flags[mujoco.mjtVisFlag.mjVIS_ACTUATOR] = False
        opt.sitegroup[:] = 0
        az, el = np.radians([azimuth, elevation])
        ahead = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
        right = np.cross(ahead, [0, 0, 1.0])
        right /= np.linalg.norm(right)
        level = np.cross([0, 0, 1.0], right)
        unit = lambda a: a / np.linalg.norm(a)
        key, rim = unit(-0.75 * right - 0.25 * level + 1.0 * np.array([0, 0, 1.0])), unit(0.7 * right + 1.0 * level + 0.6 * np.array([0, 0, 1.0]))
        total = np.zeros((size[1], size[0], 3))
        sky = (np.arange(count) * 0.6180339887) % 1, (np.arange(count) + 0.5) / count
        with mujoco.Renderer(m, size[1], size[0], max_geom=6000) as r:
            for n in rng.permutation(count):
                kind, b = n % 20, rng.random()
                if kind < 9:                                     # a large window, a strip from behind, and the sky
                    to = unit(key + 0.42 * unit(rng.normal(size=3)) * b ** 0.5)
                elif kind < 12:
                    to = unit(rim + 0.35 * unit(rng.normal(size=3)) * b ** 0.5)
                else:
                    t, z = 2 * np.pi * sky[0][n], np.sqrt(sky[1][n]) * 0.97 + 0.03
                    to = np.array([np.cos(t) * np.sqrt(1 - z * z), np.sin(t) * np.sqrt(1 - z * z), z])
                d.light_xdir[0], d.light_xpos[0] = -to, look + to
                r.update_scene(d, cam, opt)
                t, q = 2 * np.pi * rng.random(), lens * rng.random() ** 0.5
                off, px = np.array([np.cos(t), np.sin(t)]) * q, (rng.random(2) - 0.5)
                for c in r.scene.camera:
                    up = np.array(c.up)
                    side = np.cross(c.forward, up)
                    high = (c.frustum_top - c.frustum_bottom) / size[1]
                    c.pos[:] = np.array(c.pos) + side * off[0] + up * off[1]
                    back = c.frustum_near / distance
                    c.frustum_center += px[0] * high - off[0] * back
                    c.frustum_top += px[1] * high - off[1] * back
                    c.frustum_bottom += px[1] * high - off[1] * back
                total += r.render()
        light = total / count / 255 * bright
        y, x = np.mgrid[-1:1:size[1] * 1j, -1:1:size[0] * 1j]
        light *= (1 - 0.13 * (x * x + y * y))[..., None]                                     # a little darker at the corners
        light = np.where(light > 0.8, 0.8 + 0.2 * np.tanh((light - 0.8) / 0.2), light)       # soft in the brightest spots
        return Image.fromarray((np.clip(light, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8))


VIEW = dict(size=(1920, 1080), look=(0.002, 0.016, -0.018), distance=0.54, azimuth=66, elevation=-28, bright=2.1)

if __name__ == "__main__":
    t0 = time.time()
    worn.Worn, worn.dress = Studio, studio(worn.dress)
    g = worn.grip(40)
    g.photo(**VIEW).save(os.path.join(worn.MEDIA, "glove.png"), optimize=True)
    print("%.0f s" % (time.time() - t0))
