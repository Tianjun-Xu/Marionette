"""Runs the glove's own program (firmware/) on the simulated hand.

The program reads eight simulated sensors and drives four simulated motors, exactly as it
would on the Pico. The hand, the handle and the lines follow the physics in glove.py.

Usage: python run_program.py [picture folder]
"""
import os
import sys

import mujoco
import numpy as np

from glove import LITTLE_N, Glove

HERE = os.path.dirname(os.path.abspath(__file__))
FIRMWARE = os.environ.get("GLOVE_FIRMWARE") or os.path.join(os.path.dirname(os.path.dirname(HERE)), "firmware")
sys.path.insert(0, os.path.join(FIRMWARE, "tests"))
import sim as pretend                                                       # noqa: E402

RETURN_N = 0.6                  # pull of the elastic that keeps a slack line in place


class HandHardware(pretend.SimHardware):
    """The program's pretend hardware, with the hand and lines replaced by the physics."""

    def __init__(self, c, size=50.0, place=(-12, 12), friction=0.12, **more):
        super().__init__(c)
        self.g = g = Glove(size, line_friction=friction, handle_at=place[0], tilt=place[1], **more)
        for k, deg in (("knuckle", -10), ("middle", -15), ("end", -8)):
            g.d.qpos[g.q[k]] = np.radians(deg)
        mujoco.mj_forward(g.m, g.d)
        g.run(0.3)
        g.slack_line(4.0)
        self.felt = np.zeros((4, 3))
        self.goal = 0.0                       # effort the wearer aims for, 0 to 1
        self.small = None                     # effort of the small palm muscles, if it is set apart
        self.effort = 0.0
        self.trace = []
        self.lever_open_mm = 0.0              # housing ends let go by the red lever

    def tension(self, i):
        return float(self.g.pull[i, 0])

    def motor_pull(self, i):
        most = super().motor_pull(i)
        return min(most, LITTLE_N) if i == 3 else most

    # The sensors stop rising a little above the force they are made for.
    def palm_force(self, i):                  # the band's sensor sits under the middle segment
        return float(min(self.felt[i, 1], 60.0))

    def tip_force(self, i):
        return float(min(self.felt[i, 2], 40.0))

    def _move_line(self, i, step):
        """Same motor as in the program's own tests, but the hand decides what pulls back."""
        g, was = self.g, self.wound_mm[i]
        super()._move_line(i, step)
        self.wound_mm[i] = max(self.wound_mm[i], -6.0)
        g.wound[i] += self.wound_mm[i] - was

    def advance(self, ms):
        """The wearer changes effort smoothly. The hand moves in steps of 1 ms."""
        while ms > 0:
            step = min(5, ms)
            ms -= step
            super().advance(step)
            g = self.g
            for _ in range(int(step)):
                self.effort += np.clip(self.goal - self.effort, -0.004, 0.0015)
                small = max(self.effort, 0.25 if self.effort > 0.01 else 0)
                g.set_effort(max(self.effort, 0.0), small=small if self.small is None else self.small)
                g.give[:] += np.clip(self.lever_open_mm - g.give, -0.05, 0.05)
                g.step()
            f, _ = g.forces()
            self.felt += (f - self.felt) * 0.12      # skin and sensor lag, about 40 ms
            if self.time_ms % 50 < 5:
                total = np.linalg.norm(g.forces()[1])
                self.trace.append([self.time_ms / 1000, self.effort, total, *g.pull[:, 0], *self.felt[:, 1],
                                   *self.felt[:, 2], *self.wound_mm])


class HandRig(pretend.Rig):
    def __init__(self, size=50.0, place=(-12, 12), friction=0.12, small_muscles=1.0, skin_friction=0.5, **changes):
        self.c = pretend.settings(**changes)
        self.hw = HandHardware(self.c, size, place, friction, small_muscles=small_muscles, skin_friction=skin_friction)
        self.watch = None
        self.boot()
        self.log = []

    def trip(self):
        was = self.state
        super().trip()
        if self.state != was:
            self.log.append((self.hw.time_ms / 1000, was, self.state))

    def want(self, effort):
        self.hw.goal = effort


def session(size=50.0, place=(-12, 12), friction=0.12, effort=0.35, relax=None, lever=False, brace=False,
            pictures=None, **changes):
    """Put the glove on, grip, hold (relaxing a little if asked), then open the hand.
    brace: while the glove pulls, the wearer keeps the knuckles where they are, as in run_grip.py."""
    r = HandRig(size, place, friction, **changes)
    hw, g = r.hw, r.hw.g
    out = dict(size=size, place=place, friction=friction, effort=effort, relax=relax)
    snap = lambda name: pictures and g.picture(os.path.join(pictures, name + ".png"), azimuth=25, elevation=-18, distance=0.30, look=(0, -0.055, -0.015))
    snap("1_open")
    out["ready"] = r.run(6000, lambda: r.state == "READY")
    r.run(300)
    r.want(effort)
    out["started"] = r.run(3000, lambda: r.state == "CLOSING")
    t0 = hw.time_ms
    if brace:
        g.hold_knuckle = g.d.qpos[g.q["knuckle"]].copy()
    out["held"] = r.run(9000, lambda: r.state == "HOLDING")
    out["seconds_to_hold"] = (hw.time_ms - t0) / 1000
    r.run(700)
    snap("2_grip")
    out["grip"], out["own_palm"] = float(np.linalg.norm(g.forces()[1])), None
    out["line"] = g.pull[:, 0].round(1).tolist()
    out["small"] = np.array(g.used["small"]).tolist()
    if relax is not None:                    # still holding on, with less effort
        r.want(relax)
        # (The glove may let its lines go to feel the squeeze again, and then pull again.)
        r.run(14000, lambda: r.state == "HOLDING" and hw.time_ms > t0 + 1000 * out["seconds_to_hold"] + 9000)
        out["kept_while_relaxed"] = r.state in ("HOLDING", "CLOSING")
        out["felt_again"] = any("feel your squeeze again" in e for e in r.ctl.events)
        out["grip_relaxed"] = float(np.linalg.norm(g.forces()[1]))
    out["state_before_open"] = r.state
    g.hold_knuckle = None
    if lever:
        hw.supply_on, hw.lever_open_mm = False, lever
        t1 = hw.time_ms
        r.run(1500)
        out["line_after_lever"] = g.pull[:, 0].round(1).tolist()
        out["grip_after_lever"] = float(np.linalg.norm(g.forces()[1]))
        out["state_after_lever"] = r.state
        r.want(0.0)
        r.run(1200)
        out["grip_after_opening"] = float(np.linalg.norm(g.forces()[1]))
        snap("4_lever")
    else:
        r.want(0.0)
        t1 = hw.time_ms
        out["let_go"] = r.run(6000, lambda: r.state in ("RELEASING", "READY"))
        out["seconds_to_notice"] = (hw.time_ms - t1) / 1000
        r.run(5000, lambda: r.state == "READY")
        out["line_after"] = g.pull[:, 0].round(1).tolist()
        out["grip_after"] = float(np.linalg.norm(g.forces()[1]))
        snap("3_released")
    out["log"] = r.log
    out["events"] = [str(e) for e in r.ctl.events[-6:]]
    out["trace"] = np.round(hw.trace, 3).tolist()
    return out


if __name__ == "__main__":
    pics = sys.argv[1] if len(sys.argv) > 1 else None
    o = session(pictures=pics)
    o.pop("trace")
    for k, v in o.items():
        print(k, v)
