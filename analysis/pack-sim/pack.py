"""MuJoCo model of the motor pack: four motors pull, the gears hold, the red lever lets go.

The shapes come from the CAD model. The release is a real contact: each housing's brass end
rests against a filed steel pin, and slides free only once the red lever has turned the pin far enough.

Units here are mm, g and ms, which makes forces come out in N and torques in N mm.
Fingers are always in this order: index, middle, ring, little.
"""
import os
import re
import sys

import mujoco
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))
import cad_parts

FINGERS = ("index", "middle", "ring", "little")

# ---- from the design
RADIUS = 3.05                   # spool radius to the middle of the tendon
PULL = np.array([37.0, 37.0, 37.0, 19.6])   # N each motor is tuned to, where the tendon leaves the pack
SPEED = 36 * 2 * np.pi / 60000              # free speed of the 380:1 motor at 6 V, rad/ms
DRAWN = 46.0                    # where the sleds stand in the CAD model, mm from the front stop
TRAVEL = 14.5                   # how far a freed housing can slide back in its sled, mm
# ---- assumed
HOLD = 36.0                     # N on the tendon at which the gears of a stopped motor turn, by rough estimate
STRETCH = 11.0                  # mm of tendon between slack and full pull: the worst grip in ../grip-sim/run_release.py
HOUSING = 40.0                  # N/mm, housing pressed together along its length
CORD = 0.10                     # N/mm, silicone return cord
ELASTIC = (0.5, 0.5, 8.0)       # elastic loop on a release lever: N, N/mm, lever arm mm
DRAG = 8.0                      # N per mm/ms, rubbing that slows a sled and its tendon when they jump
STEEL = 0.2                     # friction, pin against ferrule and pin in its bore
PLASTIC = 0.3                   # friction, red lever's front end against the lid
MASS = dict(sled=17.0, ferrule=3.0, catch=0.6, plate=6.0, red=3.0)


def vectors(text):
    return [np.array([float(x) for x in v.split(",")]) for v in re.findall(r"\[(-?[\d.]+, -?[\d.]+, -?[\d.]+)\]", text)]


def source(name):
    with open(os.path.join(ROOT, "cad", "source", name), encoding="utf8") as f:
        return f.read()


def frame(text, name):
    o, z, x = vectors(re.search(r"frame %s = place\((.*)\)" % name, text).group(1))
    z = z / np.linalg.norm(z)
    x = x - z * (x @ z)
    x /= np.linalg.norm(x)
    return o, np.column_stack([x, np.cross(z, x), z])


def fmt(v):
    return " ".join("%.7g" % x for x in np.ravel(v))


def cam(angle):
    """How far the red lever pulls its screw out when it is flipped by this angle (rad), mm.
    Its front end, 9.1 mm from the screw and 5 mm thick with rounded edges, turns on the lid."""
    corner = [(-9.1, -2.2, 0.6), (-9.1, 2.8, 1.2), (24.0, -2.2, 0.0)]
    reach = [-(x + np.sign(-x) * r) * np.sin(angle) - (z - np.sign(z) * r) * np.cos(angle) * 1.0 + r for x, z, r in corner]
    return np.max(reach, axis=0) - 2.2


PAINT = (       # first match wins: words in the part's path, colour, which body it moves with
    ("Pack base", ".33 .37 .47 1", "base"), ("Pack foam pad", ".15 .15 .17 1", "base"), ("Pack lid", ".10 .24 .78 1", "lid"),
    ("M2 self-tapping", ".75 .77 .8 1", "lid"), ("Release plate", ".62 .68 .78 1", "plate"),
    ("Red lever's screw", ".8 .82 .85 1", "pull"), ("Red release lever", ".93 .22 .13 1", "red"), ("Red lever's magnet", ".7 .7 .74 1", "red"),
    ("Reed switch/", ".55 .75 .6 1", "lid"), ("Reed switch wires", ".8 .2 .2 1", "lid"),
    ("Pack sled", ".55 .60 .70 1", "sled"), ("gearbox", ".85 .66 .25 1", "sled"), ("motor can", ".74 .76 .80 1", "sled"),
    ("magnets", ".35 .36 .4 1", "sled"), ("end cap", ".93 .93 .9 1", "sled"), ("Pack spool/", ".20 .45 .95 1", "spool"),
    ("output shaft", ".8 .82 .85 1", "spool"), ("steel pin", ".8 .82 .85 1", "sled"), ("ferrule", ".82 .62 .22 1", "ferrule"),
    ("armature", ".72 .42 .2 1", "sled"), ("N20 gear", ".6 .62 .66 1", "sled"), ("Release lever", ".72 .78 .88 1", "catch"),
    ("Trip pin", ".85 .86 .88 1", "catch"), ("Line housing, end inside the pack/", ".38 .40 .44 1", "ferrule"),
    ("Finger line in the pack", ".96 .96 .90 1", "tendon"), ("Lever's elastic loop", ".92 .92 .92 1", "sled"),
    ("Motor wires, on the sled", ".75 .15 .12 1", "sled"), ("Return cord, end on the sled", ".93 .93 .9 1", "sled"),
)


def build(dress=None):
    """dress(xml) may change the look of the model before it is compiled."""
    base = source("pack_base.part.txt")
    o, R = frame(source("pack.asm.txt"), "pack_frame")
    to_pack = lambda p: (p - o) @ R                                     # arm's axes to the pack's axes
    sled_of, catch_of = {}, {}
    for f in FINGERS:
        q, m = frame(base, "track_" + f)
        x, y = m[:, 0], np.array([0, 1.0, 0])
        M = np.column_stack([x, y, np.cross(x, y)])                     # sled's axes in the pack
        sled_of[f] = lambda p, M=M, q=q: q + np.array([0, DRAWN, 0]) + M @ np.asarray(p, float)
        catch_of[f] = -M[:, 2]
    assets, files, geoms = [], {}, {}
    nth = 0
    for i, (path, v, t) in enumerate(cad_parts.load()):
        if not path.startswith("pack/") or "stretching part/Lever" in path:
            continue
        finger = next((f for f in FINGERS if "/%s/" % f in path), None)
        name = "cad%d" % i
        if path.startswith("pack/Motor pack/Line housing, end inside the pack"):
            finger, body, colour = FINGERS[nth // 4], "ferrule", ".38 .40 .44 1"      # four pieces a finger
            nth += 1
        elif finger is None and ("Motor wires" in path or "Return cord" in path):
            continue                                                                  # loose wires and cords are left out
        else:
            hit = next((p for p in PAINT if p[0] in path), None)
            if hit is None:
                continue
            colour, body = hit[1:]
        key = body if finger is None else "%s_%s" % (finger, body)
        files[name + ".stl"] = cad_parts.stl(to_pack(v.astype(float)), t)
        assets.append('<mesh name="%s" file="%s.stl" inertia="shell"/>' % (name, name))
        geoms.setdefault(key, []).append('<geom name="%s" type="mesh" mesh="%s" rgba="%s" class="look"/>' % (name, name, colour))
    look = lambda k: "\n".join(geoms.get(k, []))

    # Filed pin: what is left of a 2.5 mm pin after 1.3 mm is filed off, seen along its length.
    a = np.linspace(0, 2 * np.pi, 240, endpoint=False)
    ring = 1.25 * np.column_stack([np.cos(a), np.sin(a)])
    n = np.array([np.cos(np.radians(30)), np.sin(np.radians(30))])
    half = np.arccos(-0.05 / 1.25)
    ends = np.radians(30) + np.array([half, -half])
    ring = np.vstack([ring[ring @ n <= -0.05], 1.25 * np.column_stack([np.cos(ends), np.sin(ends)])])
    world, ties, acts, pairs = [], [], [], []
    for k, f in enumerate(FINGERS):
        S = sled_of[f]
        pin = np.array([S([-4.63 + p[0], 2.85 + p[1], z]) for z in (0.95, 4.25) for p in ring])
        assets.append('<mesh name="%s_pin" vertex="%s"/>' % (f, fmt(pin)))
        world.append("""
<body name="{f}_sled"><joint name="{f}_slide" type="slide" axis="0 1 0" range="-46 14" stiffness="{cord}" damping="{drag}" frictionloss="0.2"/>
 <inertial pos="{c}" mass="{ms}" diaginertia="5000 5000 1000"/>{sled}{line}
 <body name="{f}_spool"><joint name="{f}_spool" type="hinge" axis="0 1 0" pos="{s}" armature="1.3e6"/>
  <inertial pos="{s}" mass="1" diaginertia="20 20 20"/>{spool}</body>
 <body name="{f}_catch"><joint name="{f}_catch" type="hinge" axis="{a}" pos="{p}" range="0 30" stiffness="{ks}" springref="{ref}" damping="0.5" armature="40"/>
  <inertial pos="{p}" mass="{mc}" diaginertia="30 30 30"/>{catch}
  <geom name="{f}_pin" type="mesh" mesh="{f}_pin" class="solid"/></body>
</body>
<body name="{f}_ferrule"><joint name="{f}_ferrule" type="slide" axis="0 1 0" stiffness="{kh}" damping="0.3"/>
 <inertial pos="{e}" mass="{mf}" diaginertia="50 50 50"/>{ferrule}
 <geom name="{f}_flange" type="cylinder" size="2" fromto="{e0} {e1}" class="solid"/></body>""".format(
            f=f, cord=CORD, drag=DRAG, c=fmt(S([0, 30, 6])), ms=MASS["sled"], sled=look(f + "_sled"), line=look(f + "_tendon"),
            s=fmt(S([0, 9.8, 6.75])), spool=look(f + "_spool"), a=fmt(catch_of[f]), p=fmt(S([-4.63, 2.85, 7.2])),
            ks=ELASTIC[1] * ELASTIC[2] ** 2, ref=-np.degrees(ELASTIC[0] / ELASTIC[1] / ELASTIC[2]), mc=MASS["catch"],
            catch=look(f + "_catch"), kh=HOUSING, e=fmt(S([-2.5, 1.3, 1.9])), mf=MASS["ferrule"], ferrule=look(f + "_ferrule"),
            e0=fmt(S([-2.5, 1.0, 1.9])), e1=fmt(S([-2.5, 1.6, 1.9]))))
        pairs.append('<pair geom1="%s_pin" geom2="%s_flange" condim="3" friction="%g %g 0 0 0" solref="0.2 1" solimp=".95 .995 .01" margin="0.01"/>' % (f, f, STEEL, STEEL))
        # The tendon: wound in by the spool, and let out when the sled runs forward over the housing's end
        ties.append('<fixed name="%s_tendon" stiffness="%g" damping="0.05" springlength="-1000 2"><joint joint="%s_spool" coef="%g"/>'
                    '<joint joint="%s_slide" coef="1"/></fixed>' % (f, PULL[k] / STRETCH, f, RADIUS, f))
        ties.append('<fixed name="%s_tunnel" limited="true" range="-0.02 %g" solreflimit="0.3 1"><joint joint="%s_ferrule" coef="1"/>'
                    '<joint joint="%s_slide" coef="-1"/></fixed>' % (f, TRAVEL, f, f))
        # The plate's slot pushes the release lever's tab, one way only. At 5.2 deg the levers have turned 28.6 deg.
        ties.append('<fixed name="%s_slot" limited="true" range="%g 1000" solreflimit="0.5 1"><joint joint="%s_catch" coef="1"/>'
                    '<joint joint="plate" coef="-5.6"/></fixed>' % (f, -np.radians(0.5), f))
        acts.append('<general name="%s_motor" joint="%s_spool" gaintype="fixed" biastype="affine" gainprm="%g" biasprm="0 0 %g" ctrlrange="0 1"/>'
                    % (f, f, PULL[k] * RADIUS, -PULL[k] * RADIUS / SPEED))
    # Red lever: turning its front end on the lid pulls the screw outward, which turns the plate.
    way, W = frame(source("pack_lid.part.txt"), "lever_way")
    out = W[:, 2]
    turn = np.cross([0, 1.0, 0], out)
    arm = np.hypot(way[0], way[2])
    t = np.linspace(0, np.radians(92), 200)
    fit = np.polynomial.polynomial.polyfit(t, cam(t), [1, 2, 3, 4])
    world.append("""
<body name="plate"><joint name="plate" type="hinge" axis="0 1 0" pos="0 0 0" range="0 8" damping="200"/>
 <inertial pos="0 40 50" mass="{mp}" diaginertia="9000 9000 9000"/>{plate}</body>
<body name="pull"><joint name="pull" type="slide" axis="{o}" damping="0.5"/>
 <inertial pos="{w}" mass="0.5" diaginertia="5 5 5"/>{screw}
 <body name="red"><joint name="flip" type="hinge" axis="{t}" pos="{w}" range="0 95" damping="20" armature="300"/>
  <inertial pos="{w}" mass="{mr}" diaginertia="500 500 500"/>{red}</body></body>""".format(
        mp=MASS["plate"], plate=look("plate"), o=fmt(out), w=fmt(way), screw=look("pull"), t=fmt(turn), mr=MASS["red"], red=look("red")))
    # The screw runs in a slot of the plate's tongue: 1.8 mm pass before it starts to pull.
    ties.append('<fixed name="tongue" limited="true" range="-1.82 1000" solreflimit="0.5 1"><joint joint="plate" coef="%g"/>'
                '<joint joint="pull" coef="-1"/></fixed>' % arm)
    acts.append('<position name="finger" joint="flip" kp="4000" kv="4000"/>')
    xml = """<mujoco model="motor pack">
<compiler angle="degree"/>
<option timestep="0.025" gravity="0 0 0" integrator="implicitfast" cone="elliptic" iterations="100" ccd_tolerance="1e-9"/>
<size memory="40M"/>
<statistic extent="140" center="0 50 45" meanmass="5"/>
<visual><global offwidth="2400" offheight="1600"/><quality shadowsize="4096" offsamples="8"/><map znear="0.02" zfar="20"/>
 <headlight ambient=".36 .36 .36" diffuse=".36 .36 .36" specular=".05 .05 .05"/></visual>
<default>
 <default class="look"><geom contype="0" conaffinity="0" mass="0"/></default>
 <default class="solid"><geom contype="0" conaffinity="0" mass="0" rgba="0 0 0 0"/></default>
</default>
<asset><texture type="skybox" builtin="gradient" rgb1="1 1 1" rgb2=".90 .93 .97" width="64" height="64"/>
%s
</asset>
<worldbody>
 <light pos="120 -60 300" dir="-.35 .35 -.9" diffuse=".55 .55 .55" specular=".15 .15 .15" castshadow="true"/>
 %s
 %s
</worldbody>
<contact>%s</contact>
<tendon>%s</tendon>
<equality><joint joint1="pull" joint2="flip" polycoef="0 %s" solref="0.3 1"/></equality>
<actuator>%s</actuator>
</mujoco>""" % ("\n".join(assets), look("base") + look("lid"), "\n".join(world), "\n".join(pairs), "\n".join(ties),
                fmt(fit[1:]), "\n".join(acts))
    lid = [re.search('name="([^"]*)"', g).group(1) for g in geoms["lid"]]
    line = {f: re.search('name="([^"]*)"', geoms[f + "_tendon"][0]).group(1) for f in FINGERS}
    cover = re.search('name="([^"]*)"', geoms["plate"][0]).group(1)
    return mujoco.MjModel.from_xml_string(dress(xml) if dress else xml, files), lid, line, cover


class Pack:
    def __init__(self, dress=None):
        self.m, self.lid, self.line, self.cover = build(dress)
        self.d = mujoco.MjData(self.m)
        m = self.m
        dof = lambda n: m.joint(n).dofadr[0]
        self.spool = np.array([dof(f + "_spool") for f in FINGERS])
        self.catch = np.array([dof(f + "_catch") for f in FINGERS])
        self.slide = np.array([dof(f + "_slide") for f in FINGERS])
        self.ferrule = np.array([dof(f + "_ferrule") for f in FINGERS])
        self.ten = np.array([m.tendon(f + "_tendon").id for f in FINGERS])
        self.flip, self.out, self.plate = dof("flip"), dof("pull"), dof("plate")
        self.finger = m.actuator("finger").id
        self.pulls = m.tendon("tongue").id
        self.power = True
        mujoco.mj_forward(m, self.d)

    def tension(self):
        return PULL / STRETCH * np.maximum(0, self.d.ten_length[self.ten] - 2)

    def tongue(self):
        """Force with which the red lever's screw pulls the plate's tongue, N."""
        d = self.d
        row = (d.efc_type[:d.nefc] == mujoco.mjtConstraint.mjCNSTR_LIMIT_TENDON) & (d.efc_id[:d.nefc] == self.pulls)
        return float(d.efc_force[:d.nefc][row].sum())

    def step(self, lever=None):
        """One step. lever: angle the hand turns the red lever to, rad. None: nobody touches it."""
        m, d = self.m, self.d
        T = self.tension()
        d.ctrl[:4] = self.power
        m.dof_frictionloss[self.spool] = 0 if self.power else HOLD * RADIUS
        m.dof_frictionloss[self.catch] = STEEL * T * 1.25           # the pin's other side rubs in its bore
        # Front end of the red lever rubbing on the lid, about 9 mm from the screw
        m.dof_frictionloss[self.flip] = PLASTIC * self.tongue() * 9.1
        m.actuator_gainprm[self.finger, 0] = 0 if lever is None else 4000
        m.actuator_biasprm[self.finger, 1:3] = (0, 0) if lever is None else (-4000, -4000)
        d.ctrl[self.finger] = 0 if lever is None else lever
        mujoco.mj_step(m, d)
        return T


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)
