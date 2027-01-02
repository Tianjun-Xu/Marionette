"""The glove on the simulated hand: finger lines with friction, contact forces, muscles."""
import mujoco
import numpy as np

import model
from model import FINGERS, KINDS, MUSCLES, SCALE, build

# Line stiffness, N per mm. The braid alone is far stiffer. These include the give of the
# housing, the soft ring and band and the skin under them. Estimates.
LITTLE_N = 19.6                 # the little finger's motor is tuned to less (2.0 kg), to spare the finger
STIFF_HOUSING = 14.0
STIFF_STRAND = 30.0


class Glove:
    def __init__(self, diameter=50.0, line_friction=0.12, skin_friction=0.5, wrist_bend=0.0, small_muscles=1.0, **more):
        dress = more.pop("dress", None)                 # adds the CAD model's parts for pictures, see worn.py
        xml, self.F, (self.axes, self.at) = build(diameter, skin_friction, **more)
        xml, files = dress(xml, self.F) if dress else (xml, {})
        self.m = mujoco.MjModel.from_xml_string(xml, files)
        self.d = mujoco.MjData(self.m)
        self.mu = line_friction
        m = self.m
        self.dt = m.opt.timestep
        self.wrist = np.radians(wrist_bend)
        self.act = {k: np.array([m.actuator("%s_%s" % (f, k)).id for f in FINGERS]) for k in KINDS}
        self.top = {k: SCALE * model.HAND ** 2 * np.array([MUSCLES[f][k][0] for f in FINGERS], float) for k in KINDS}
        self.top["small"] *= small_muscles
        self.line_act = np.array([[m.actuator("%s_%s" % (f, s)).id for s in ("near", "far")] for f in FINGERS])
        self.line_ten = np.array([[m.tendon("%s_%s" % (f, s)).id for s in ("near", "far")] for f in FINGERS])
        self.site = np.array([[[m.site("%s_%s_%s" % (f, s, e)).id for e in "ab"] for s in ("near", "far")] for f in FINGERS])
        self.q = {k: np.array([m.joint("%s_%s" % (f, k)).qposadr[0] for f in FINGERS]) for k in ("knuckle", "middle", "end")}
        self.owner = {}                                 # geom id -> (finger or -1, part)
        for g in range(m.ngeom):
            n = m.geom(g).name
            if n.startswith("palm"):
                self.owner[g] = (4, 0)
            for i, f in enumerate(FINGERS):
                if n.startswith(f + "_"):
                    self.owner[g] = (i, {"s1": 0, "ring": 0, "s2": 1, "band": 1, "pad": 1, "s3": 2}[n.split("_")[1]])
        self.handle = m.geom("handle").id
        self.fixed_turn = np.array([[f.turn_housing + f.turn_ring, f.turn_band] for f in self.F])
        self.body = np.array([[m.body("%s_%d" % (f, k)).id for k in (1, 2)] for f in FINGERS])
        self.leave = np.array([f.leave for f in self.F])
        self.enter = np.array([[f.enter_near, f.enter_far] for f in self.F])
        mujoco.mj_forward(m, self.d)
        self.length0 = self.d.ten_length[self.line_ten] * 1000      # strands as drawn, mm
        # Line taken from: the housing part by the motor, the near strand, the far strand.
        self.wound = np.zeros(4)
        self.s1 = np.zeros(4)
        self.s2 = np.zeros(4)
        self.pull = np.zeros((4, 3))                    # tension: at the pack, near, far strand
        self.give = np.zeros(4)                         # housing end let go by the red lever, mm
        self.effort = {k: np.zeros(4) for k in KINDS}   # 0 to 1
        self.used = dict(self.effort)
        self.hold_knuckle = None
        self.free_handle = False
        self.on_step = None

    # ------------------------------------------------------------ the lines
    def slack_line(self, slack=2.0):
        """Fit the lines to the hand as it is now, with this much slack, mm."""
        L = self.d.ten_length[self.line_ten] * 1000
        self.length0 = L + slack / 2
        self.wound[:] = self.s1[:] = self.s2[:] = 0

    def corners(self):
        """Angles by which the line turns at the ring's mouth and at the band's two mouths."""
        x = self.d.site_xpos[self.site]                 # finger, strand, end, xyz
        way = x[:, :, 1] - x[:, :, 0]
        way /= np.linalg.norm(way, axis=2)[:, :, None]
        R = self.d.xmat.reshape(-1, 3, 3)
        leave = np.einsum("fij,fj->fi", R[self.body[:, 0]], self.leave)
        enter = np.einsum("fij,fsj->fsi", R[self.body[:, 1]], self.enter)
        a = np.arccos(np.clip((leave * way[:, 0]).sum(1), -1, 1))
        b = np.arccos(np.clip((enter * way).sum(2), -1, 1))
        return a, b.sum(1)

    def lines(self):
        L = self.d.ten_length[self.line_ten] * 1000
        knuckle = np.maximum(0, self.d.qpos[self.q["knuckle"]])
        at_ring, at_band = self.corners()
        c1 = np.exp(self.mu * (self.fixed_turn[:, 0] + at_ring + knuckle + self.wrist))
        c2 = np.exp(self.mu * (self.fixed_turn[:, 1] + at_band))
        e1 = self.wound - self.give
        e2, e3 = L[:, 0] - self.length0[:, 0], L[:, 1] - self.length0[:, 1]
        k1, k2 = STIFF_HOUSING, STIFF_STRAND
        for _ in range(6):                              # let the line slip where friction gives way
            t1 = k1 * np.maximum(0, e1 - self.s1)
            t2 = k2 * np.maximum(0, e2 + self.s1 - self.s2)
            t3 = k2 * np.maximum(0, e3 + self.s2)
            # slip toward the pack (+) or toward the finger (-)
            self.s1 += np.where(t1 > t2 * c1, (t1 - t2 * c1) / (k1 + k2 * c1), 0)
            self.s1 -= np.where(t2 > t1 * c1, (t2 - t1 * c1) / (k2 + k1 * c1), 0)
            t2 = k2 * np.maximum(0, e2 + self.s1 - self.s2)
            self.s2 += np.where(t2 > t3 * c2, (t2 - t3 * c2) / (k2 + k2 * c2), 0)
            self.s2 -= np.where(t3 > t2 * c2, (t3 - t2 * c2) / (k2 + k2 * c2), 0)
        self.pull[:, 0] = k1 * np.maximum(0, e1 - self.s1)
        self.pull[:, 1] = k2 * np.maximum(0, e2 + self.s1 - self.s2)
        self.pull[:, 2] = k2 * np.maximum(0, e3 + self.s2)

    # ------------------------------------------------------------ one step
    def step(self):
        d = self.d
        self.lines()
        d.ctrl[self.line_act] = self.pull[:, 1:]
        for k in KINDS:
            e = self.effort[k]
            if self.hold_knuckle is not None and k == "small":
                # The wearer braces the knuckle with the small muscles, up to their full strength.
                sag = self.hold_knuckle - d.qpos[self.q["knuckle"]]
                e = np.clip(e + 15.0 * np.clip(sag, 0, None), 0, 1)
            self.used[k] = e
            d.ctrl[self.act[k]] = e * self.top[k]
        # The palm, the heel of the hand and the thumb hold the handle in its place. What they
        # carry is the grip force. (free_handle lets go of it, for the pull-out test.)
        for j, still in (("to_palm", not self.free_handle), ("along_hand", not self.free_handle)):
            a, v = self.m.joint(j).qposadr[0], self.m.joint(j).dofadr[0]
            d.qfrc_applied[v] = -40000 * d.qpos[a] - 120 * d.qvel[v] if still else 0
        mujoco.mj_step(self.m, d)
        if self.on_step:
            self.on_step(self)

    def run(self, seconds, each=None):
        for k in range(int(round(seconds / self.dt))):
            if each:
                each(k * self.dt)
            self.step()

    # ------------------------------------------------------------ what is felt
    def forces(self):
        """Push of every finger segment on the handle, N (4 x 3), and the grip force: the total
        with which the fingers press the handle into the hand, as a hand dynamometer reads it."""
        out, f6 = np.zeros((4, 3)), np.zeros(6)
        total = np.zeros(3)
        for c in range(self.d.ncon):
            con = self.d.contact[c]
            if self.handle not in (con.geom1, con.geom2):
                continue
            first = con.geom1 == self.handle
            i, part = self.owner.get(con.geom2 if first else con.geom1, (4, 0))
            if i == 4:
                continue
            mujoco.mj_contactForce(self.m, self.d, c, f6)
            out[i, part] += f6[0]
            total += con.frame.reshape(3, 3).T @ f6[:3] * (-1 if first else 1)
        along = self.axes[:, 2]
        return out, total - along * (total @ along)

    def averaged(self, seconds=0.1):
        """Forces averaged over a short time: per segment, and the size of the grip force."""
        a, b, n = np.zeros((4, 3)), np.zeros(3), 0
        for k in range(int(seconds / self.dt)):
            self.step()
            if k % 5 == 0:
                x, y = self.forces()
                a, b, n = a + x, b + y, n + 1
        return a / n, float(np.linalg.norm(b / n))

    def bends(self):
        q = self.d.qpos
        return np.degrees(np.array([q[self.q["knuckle"]],
                                    q[self.q["middle"]] + np.radians([f.drawn for f in self.F]),
                                    q[self.q["end"]]])).T

    def set_effort(self, share, small=None):
        for k in KINDS:
            self.effort[k][:] = share if k != "small" or small is None else small

    def close_on_handle(self, share=0.15, seconds=0.8):
        """Start with an open hand, then close gently until all fingers rest on the handle."""
        for k, deg in (("knuckle", -10), ("middle", -15), ("end", -10)):
            self.d.qpos[self.q[k]] = np.radians(deg)
        mujoco.mj_forward(self.m, self.d)
        def knuckles_first(t):
            self.set_effort(share * np.clip((t - 0.25) / 0.3, 0, 1), small=max(share, 0.35) * min(1, t / 0.2))
        self.run(seconds, knuckles_first)
        self.set_effort(share)
        self.run(0.4)

    def picture(self, path, size=(1100, 800), azimuth=130, elevation=-15, distance=0.33, look=(0, -0.05, -0.01)):
        from PIL import Image
        with mujoco.Renderer(self.m, size[1], size[0]) as r:
            cam = mujoco.MjvCamera()
            cam.lookat[:] = look
            cam.distance, cam.azimuth, cam.elevation = distance, azimuth, elevation
            r.update_scene(self.d, cam)
            Image.fromarray(r.render()).save(path)
