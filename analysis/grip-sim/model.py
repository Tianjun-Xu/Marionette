"""Builds a MuJoCo model of the hand wearing the glove from the CAD source files.

Lengths in the CAD files are millimetres. MuJoCo gets metres, kilograms, seconds.
Fingers are always in this order: index, middle, ring, little.
"""
import base64
import os
import re

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(os.path.dirname(os.path.dirname(HERE)), "cad", "source")
FINGERS = ("index", "middle", "ring", "little")
MM = 1e-3
HAND = 1.0                      # size of the hand, compared with the one in the CAD: see hand_size

# Muscles: (largest force N, lever arms at the knuckle, middle and end joint in mm).
# Assumed. SCALE sets the strength so that a full squeeze of a 50 mm handle is about 300 N. "deep" and "surface" are the two
# finger flexors in the forearm. "small" stands for the small muscles in the palm, which
# bend the knuckle and straighten the other two joints a little.
MUSCLES = {
    "index": {"deep": (68, 11, 9, 4.5), "surface": (61, 12, 7, 0), "small": (75, 6, -2, -1)},
    "middle": {"deep": (82, 11.5, 9.5, 4.8), "surface": (91, 12.5, 7.5, 0), "small": (75, 6, -2, -1)},
    "ring": {"deep": (64, 11, 9, 4.5), "surface": (73, 12, 7, 0), "small": (65, 6, -2, -1)},
    "little": {"deep": (80, 9, 7, 3.5), "surface": (19, 9.5, 5.5, 0), "small": (60, 5, -1.7, -0.8)},
}
KINDS = ("deep", "surface", "small")
SCALE = 1.75


def hand_size(times):
    """Makes the hand this many times as large, with everything worn on it. A muscle's strength
    goes with the square of that, the handle stays as it is. Call before building a model."""
    global MM, HAND
    HAND, MM = times, 1e-3 * times


def read(name):
    with open(os.path.join(CAD, name), encoding="utf8") as f:
        return f.read()


def vectors(text):
    return [np.array([float(x) for x in v.split(",")])
            for v in re.findall(r"\[(-?[\d.]+, -?[\d.]+, -?[\d.]+)\]", text)]


def frame(text, name):
    """Origin and axes (columns) of a named frame."""
    line = re.search(r"frame %s = place\((.*)\)" % name, text).group(1)
    o, z, x = vectors(line)
    z = z / np.linalg.norm(z)
    x = x - z * (x @ z)
    x /= np.linalg.norm(x)
    return o, np.column_stack([x, np.cross(z, x), z])


def mesh(name):
    """Corner points of a binary STL that is stored as base64 text."""
    raw = base64.b64decode(read(name))
    n = int.from_bytes(raw[80:84], "little")
    t = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(raw, t, n, 84)["v"].astype(float)      # triangles, mm


def turning(points):
    """Total turning angle of a path, in radians."""
    t = np.diff(points, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    return float(np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1)).sum())


class Finger:
    """Everything about one finger, in millimetres in the arm's axes, relaxed hand."""

    def __init__(self, name):
        self.name = name
        main = read("main.asm.txt")
        seg = [read("skin_%s_%d.part.txt" % (name, k)) for k in (1, 2, 3)]
        self.skin = [mesh("skin_%s_%d.stl.txt" % (name, k)) for k in (1, 2, 3)]
        self.knuckle, m = frame(seg[0], "knuckle")
        self.knuckle_axis = m[:, 2]
        self.ring_o, self.ring_m = frame(seg[0], "ring_seat")
        self.band_o, self.band_m = frame(seg[0], "band_seat")
        self.end, m = frame(seg[1], "end_joint")
        self.end_axis = m[:, 2]
        self.tip_o, self.tip_m = frame(seg[2], "sensor_seat")
        j = re.search(r"joint %s_bend = revolute\(.*?offset_a: place\(origin: \[([^\]]*)\].*?"
                      r"limit: ([-\d.]+)\.\.([-\d.]+) deg" % name, main)
        self.mid = self.band_o + self.band_m @ np.array([float(x) for x in j.group(1).split(",")])
        self.mid_axis = self.band_m[:, 0]
        self.drawn = -float(j.group(2))                 # bend of the middle joint as drawn
        self.mid_limit = float(j.group(3))
        size = lambda what, file: {
            k.strip(): float(v.replace("deg", "")) for k, v in (
                a.split(":") for a in re.search(r"use %s_%s = part\(\"%s\.part\", ([^)]*)\)"
                                                % (name, what, file), main).group(1).split(","))}
        self.ring = size("ring", "hand_p1_ring")
        self.band = size("band", "hand_p2_band")
        # The line. The loop's drawing starts at the ring's mouth and ends at the other one.
        loop = np.array(vectors(re.search(r"loop = tube.*", read(
            "hand_line_%s_band.part.txt" % name)).group(0)))
        work = np.array(vectors(re.search(r"working = tube.*", read(
            "hand_line_%s_ring.part.txt" % name)).group(0)))
        house = np.array(vectors(re.search(r"housing = tube.*", read(
            "hand_housing_%s.part.txt" % name)).group(0)))
        # Where each straight strand meets the band: the first point past the middle joint
        # at which the drawn path has turned by more than 12 degrees from the strand.
        def meets(path):
            a = path[len(path) // 6] - path[2]
            a /= np.linalg.norm(a)
            for k in range(4, len(path) - 1):
                d = path[k + 1] - path[k]
                if d @ a / np.linalg.norm(d) < np.cos(np.radians(12)):
                    return k
        n, f = meets(loop), meets(loop[::-1])
        w = lambda p: self.band_o + self.band_m @ p
        self.near = (w(loop[0]), w(loop[n]))            # ring end, band end
        self.far = (w(loop[-1]), w(loop[-1 - f]))
        # Direction of the line where it leaves the ring, and where it enters the band.
        u = lambda v: v / np.linalg.norm(v)
        self.leave = u(self.ring_m @ (work[-1] - work[-2]))
        self.enter_near = u(self.band_m @ (loop[n + 1] - loop[n]))
        self.enter_far = u(self.band_m @ (loop[-2 - f] - loop[-1 - f]))
        self.turn_ring = turning(work)
        self.turn_band = turning(loop[n:len(loop) - f])
        self.turn_housing = turning(house)


def hull(points):
    from scipy.spatial import ConvexHull
    return points[ConvexHull(points).vertices]


def sleeve(w, h, taper, length, side, palm, back):
    """Outline of a ring or band as a convex solid: oval, slightly rounded at its ends."""
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    out = []
    for z, less in ((-length / 2, 0.7), (-length / 2 + 0.8, 0), (length / 2 - 0.8, 0), (length / 2, 0.7)):
        sw, sh = (w - taper * z / length) / 2, (h - taper * z / length) / 2
        up = np.where(np.sin(a) > 0, back, palm)
        out.append(np.column_stack([(sw + side - less) * np.cos(a), (sh + up - less) * np.sin(a),
                                    np.full(40, z)]))
    return np.concatenate(out)


def fmt(v):
    return " ".join("%.6g" % x for x in np.ravel(v))


def quat(m):
    import mujoco
    q = np.zeros(4)
    mujoco.mju_mat2Quat(q, np.asarray(m, float).ravel())
    return fmt(q)


def build(diameter=50.0, friction=0.5, handle=True, glove=True, step=0.001, handle_at=None,
          tilt=12.0, stiff=0.0025,
          tip_soft=0.012, band_soft=0.007,
          pad=0.0, ring_pad=0.0):
    """Returns the model's XML and the list of fingers. diameter in mm.
    pad, ring_pad: extra thickness on the palm side of the bands and rings, mm."""
    F = [Finger(n) for n in FINGERS]
    assets, bodies, acts, sens, tend, excl = [], [], [], [], [], []

    def add_mesh(name, points):
        assets.append('<mesh name="%s" vertex="%s" inertia="convex"/>' % (name, fmt(points * MM)))

    # The palm: the arm's skin cut into small blocks, each made convex.
    arm = mesh("arm.stl.txt")
    pts = arm.reshape(-1, 3)
    centre = arm.mean(1)
    palm = []
    xs, ys = np.linspace(-46, 40, 7), np.linspace(-52, 42, 7)
    for i in range(6):
        for j in range(6):
            inside = ((centre[:, 0] >= xs[i]) & (centre[:, 0] < xs[i + 1])
                      & (centre[:, 1] >= ys[j]) & (centre[:, 1] < ys[j + 1]))
            block = arm[inside].reshape(-1, 3)
            if len(block) > 20:
                name = "palm_%d%d" % (i, j)
                add_mesh(name, hull(block))
                palm.append('<geom name="%s" type="mesh" mesh="%s" class="palm"/>' % (name, name))
    assets.append('<mesh name="arm_look" vertex="%s" face="%s"/>' % (
        fmt(pts * MM), " ".join(map(str, range(len(pts))))))

    for f in F:
        n = f.name
        bodies.append('<body name="%s_1" pos="%s">' % (n, fmt(f.knuckle * MM)))
        bodies.append('<joint name="%s_knuckle" class="finger" axis="%s" range="-18 88"/>' % (n, fmt(f.knuckle_axis)))
        add_mesh(n + "_s1", hull(f.skin[0].reshape(-1, 3) - f.knuckle))
        bodies.append('<geom name="%s_s1" type="mesh" mesh="%s_s1" class="skin"/>' % (n, n))
        if glove:
            r = f.ring
            add_mesh(n + "_ring", (f.ring_m @ sleeve(r["finger_w"], r["finger_h"], r["taper"],
                     r["ring_w"], 1.8, 2.0 + ring_pad, 3.0).T).T + f.ring_o - f.knuckle)
            bodies.append('<geom name="%s_ring" type="mesh" mesh="%s_ring" class="tpu"/>' % (n, n))
        bodies.append('<site name="%s_near_a" pos="%s"/>' % (n, fmt((f.near[0] - f.knuckle) * MM)))
        bodies.append('<site name="%s_far_a" pos="%s"/>' % (n, fmt((f.far[0] - f.knuckle) * MM)))

        bodies.append('<body name="%s_2" pos="%s">' % (n, fmt((f.mid - f.knuckle) * MM)))
        bodies.append('<joint name="%s_middle" class="finger" axis="%s" range="%.1f %.1f"/>' % (
            n, fmt(f.mid_axis), -f.drawn, f.mid_limit))
        add_mesh(n + "_s2", hull(f.skin[1].reshape(-1, 3) - f.mid))
        bodies.append('<geom name="%s_s2" type="mesh" mesh="%s_s2" class="skin"/>' % (n, n))
        if glove:
            b = f.band
            add_mesh(n + "_band", (f.band_m @ sleeve(b["finger_w"], b["finger_h"], b["taper"],
                     b["band_w"], 1.8, 2.0 + pad, 3.0).T).T + f.band_o - f.mid)
            bodies.append('<geom name="%s_band" type="mesh" mesh="%s_band" class="tpu"/>' % (n, n))
            at = f.band_o + f.band_m @ np.array([0, -(b["finger_h"] / 2 + 2.3 + pad), b["sensor_z"]]) - f.mid
            m = f.band_m @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float).T
            bodies.append('<geom name="%s_pad" type="cylinder" size="0.0045 0.0003" pos="%s" quat="%s" class="tpu"/>'
                          % (n, fmt(at * MM), quat(m)))
        bodies.append('<site name="%s_near_b" pos="%s"/>' % (n, fmt((f.near[1] - f.mid) * MM)))
        bodies.append('<site name="%s_far_b" pos="%s"/>' % (n, fmt((f.far[1] - f.mid) * MM)))

        bodies.append('<body name="%s_3" pos="%s">' % (n, fmt((f.end - f.mid) * MM)))
        bodies.append('<joint name="%s_end" class="finger" axis="%s" range="-12 42" stiffness="0.15"/>' % (n, fmt(f.end_axis)))
        add_mesh(n + "_s3", hull(f.skin[2].reshape(-1, 3) - f.end))
        bodies.append('<geom name="%s_s3" type="mesh" mesh="%s_s3" class="fingertip"/>' % (n, n))
        bodies.append('</body></body></body>')

        for kind in KINDS:
            top, a, b_, c = MUSCLES[n][kind]
            tend.append('<fixed name="%s_%s"><joint joint="%s_knuckle" coef="%g"/><joint joint="%s_middle" coef="%g"/>'
                        '<joint joint="%s_end" coef="%g"/></fixed>' % (n, kind, n, a * MM, n, b_ * MM, n, c * MM))
            acts.append('<motor name="%s_%s" tendon="%s_%s" ctrlrange="0 %g"/>' % (n, kind, n, kind, 3 * SCALE * top))
        for s in ("near", "far"):
            tend.append('<spatial name="%s_%s" width="0.0005" rgba=".95 .95 .85 1"><site site="%s_%s_a"/>'
                        '<site site="%s_%s_b"/></spatial>' % (n, s, n, s, n, s))
            acts.append('<motor name="%s_%s" tendon="%s_%s" gear="-1" ctrlrange="0 200"/>' % (n, s, n, s))
        # Two neighbouring segments never push on each other: their skin is cut to overlap.
        excl += ['<exclude body1="world" body2="%s_1"/>' % n]

    # The handle lies across the palm just below the knuckles, along the line of the knuckles.
    # It may move toward or away from the palm and along the hand, but not turn.
    if handle:
        k = [f.knuckle for f in F]
        along = k[0] - k[3]
        along /= np.linalg.norm(along)
        palmward = np.array([0, 0, 1.0]) - along * along[2]
        palmward /= np.linalg.norm(palmward)            # from the handle to the palm
        distal = np.cross(along, palmward)
        distal = distal if distal[1] < 0 else -distal
        t = np.radians(tilt)
        along = along * np.cos(t) + distal * np.sin(t)
        distal = np.cross(palmward, along)
        distal = distal if distal[1] < 0 else -distal
        near = pts[(np.abs((pts - np.mean(k, 0)) @ distal) < 12) & (np.abs((pts - np.mean(k, 0)) @ along) < 36)]
        low = np.percentile((near - np.mean(k, 0)) @ palmward, 4)
        diameter = diameter / HAND                     # the handle does not grow with the hand
        at = np.mean(k, 0) + palmward * (low - diameter / 2 - 0.5) + distal * (-12.0 if handle_at is None else handle_at)
        m = np.column_stack([palmward, np.cross(along, palmward), along])
        bodies.append('<body name="handle" pos="%s" quat="%s"><joint name="to_palm" type="slide" axis="1 0 0" damping="15"/>'
                      '<joint name="along_hand" type="slide" axis="0 1 0" damping="15"/>'
                      '<geom name="handle" type="cylinder" size="%g 0.06" class="handle"/></body>'
                      % (fmt(at * MM), quat(m), diameter / 2 * MM))
        sens = [m, at]

    xml = """<mujoco model="grip glove">
<compiler angle="degree"/>
<option timestep="%g" gravity="0 0 0" integrator="implicitfast" cone="elliptic" iterations="80" noslip_iterations="4" impratio="5"/>
<size memory="60M"/>
<visual><global offwidth="1600" offheight="1100"/><quality shadowsize="4096"/><headlight ambient=".45 .45 .45" diffuse=".5 .5 .5"/></visual>
<default>
 <geom condim="4" friction="%g 0.003 0.0001" solref="%g 1" solimp=".95 .99 .0005" density="1050"/>
 <default class="finger"><joint type="hinge" damping="0.004" armature="0.00004" stiffness="0.06" springref="0" limited="true"/></default>
 <default class="skin"><geom contype="1" conaffinity="2" rgba=".86 .67 .55 1"/></default>
 <default class="fingertip"><geom contype="1" conaffinity="2" rgba=".86 .67 .55 1" solref="%g 1" priority="2"/></default>
 <default class="tpu"><geom solref="%g 1" priority="1" contype="1" conaffinity="2" rgba=".18 .36 .94 1" density="1200"/></default>
 <default class="palm"><geom contype="1" conaffinity="2" rgba=".86 .67 .55 0"/></default>
 <default class="handle"><geom contype="2" conaffinity="1" rgba=".25 .27 .3 1" density="400"/></default>
 <site size="0.0008" rgba="1 .8 .1 1"/>
</default>
<asset>
 <texture type="skybox" builtin="gradient" rgb1="1 1 1" rgb2=".86 .9 .95" width="64" height="64"/>
 %s
</asset>
<worldbody>
 <light pos=".15 -.2 .4" dir="-.3 .3 -1" diffuse=".5 .5 .5"/>
 <geom name="arm_look" type="mesh" mesh="arm_look" contype="0" conaffinity="0" rgba=".86 .67 .55 1"/>
 %s
 %s
</worldbody>
<tendon>%s</tendon>
<actuator>%s</actuator>
</mujoco>""" % (step, friction, stiff, tip_soft, band_soft, "\n ".join(assets), "\n ".join(palm), "\n ".join(bodies),
               "\n".join(tend), "\n".join(acts))
    return xml, F, sens


if __name__ == "__main__":
    import mujoco
    xml, F, _ = build()
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    print("bodies %d, geoms %d, joints %d" % (m.nbody, m.ngeom, m.njnt))
    for f in F:
        print("%-7s turns: housing %.0f, ring %.0f, band %.0f deg; bend as drawn %.0f"
              % (f.name, *np.degrees([f.turn_housing, f.turn_ring, f.turn_band]), f.drawn))
    print("line's lever arm at the middle joint, mm, near/far, bend 0..80 deg from straight")
    for f in F:
        j = m.joint(f.name + "_middle")
        row = []
        for bend in range(0, 81, 20):
            d.qpos[:] = 0
            d.qpos[j.qposadr[0]] = np.radians(bend - f.drawn)
            mujoco.mj_forward(m, d)
            arms = []
            for s in ("near", "far"):
                t = m.tendon("%s_%s" % (f.name, s)).id
                h = 1e-4
                a = d.ten_length[t]
                d.qpos[j.qposadr[0]] += h
                mujoco.mj_forward(m, d)
                arms.append((a - d.ten_length[t]) / h * 1000)
                d.qpos[j.qposadr[0]] -= h
                mujoco.mj_forward(m, d)
            row.append("%d: %.1f/%.1f" % (bend, *arms))
        print("  %-7s %s" % (f.name, "  ".join(row)))
