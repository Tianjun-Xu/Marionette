"""Current and voltage drop in the circuit board's copper, solved with scikit-fem.

Reads the finished Gerber files and the drill file, so it checks the copper that would be
made, not the drawing behind it. Each copper layer is meshed with square elements, and the
layers are joined by the plated holes. All four motors pull at once.

Usage: python board_current.py            (about three minutes; writes the two pictures in media/)
"""
import json
import os
import re
import time

import numpy as np
import pyamg
import scipy.sparse as sp
from PIL import Image, ImageDraw
from scipy.sparse.linalg import cg
from skfem import Basis, BilinearForm, ElementQuad1, MeshQuad
from skfem.helpers import dot, grad

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CACHE = os.path.join(ROOT, "analysis", ".cache")
SRC = os.path.join(ROOT, "pcb", "source")
LAYERS = ("F_Cu.gtl", "In1_Cu.g2", "In2_Cu.g3", "B_Cu.gbl")
THICK = (0.035, 0.0175, 0.0175, 0.035)      # mm: 1 oz outside, 0.5 oz inside
COPPER = 1.72e-5                            # ohm mm at 20 C
PLATING = 0.020                             # wall of a plated hole, mm
DEPTH = (0.0, 0.2, 1.4, 1.6)                # depth of each layer in a 1.6 mm board, mm. Assumed stack
CELL = 2                                    # raster pixels per element side
S = 25                                      # raster pixels per mm
X0, Y0, W, H = -34.0, 8.0, 57 * S, 75 * S
MOTOR = 0.275                               # A in each of the four motors, as in power-cut
LOGIC = 0.06                                # A into the 5 V converter


def px(x, y):
    return (x - X0) * S, (y - Y0) * S


def render(name):
    """Draw one Gerber file. True is copper (or ink)."""
    im = Image.new("1", (W, H), 0)
    d = ImageDraw.Draw(im)
    tools, cur, ink, region, pos = {}, None, 1, None, (0, 0)
    for l in open(os.path.join(SRC, "gerber", name)):
        l = l.strip()
        m = re.match(r"%ADD(\d+)([CRO]),([\d.X]+)\*%", l)
        if m:
            tools[m[1]] = (m[2], [float(v) for v in m[3].split("X")])
        elif l.startswith("%LP"):
            ink = int(l[3] == "D")
        elif l == "G36*":
            region = []
        elif l == "G37*":
            d.polygon(region, fill=ink)
            region = None
        elif re.match(r"D\d+\*$", l):
            cur = tools[l[1:-1]]
        else:
            for x, y, c in re.findall(r"X(-?\d+)Y(-?\d+)D0([123])\*", l):
                q = px(int(x) / 1e6, int(y) / 1e6)
                if region is not None:
                    region.append(q)
                    continue
                if c == "3":
                    k, v = cur
                    w, h = v[0] * S / 2, (v[1] if len(v) > 1 else v[0]) * S / 2
                    at = [q[0] - w, q[1] - h, q[0] + w, q[1] + h]
                    if k == "R":
                        d.rectangle(at, fill=ink)
                    elif k == "C":
                        d.ellipse([q[0] - w, q[1] - w, q[0] + w, q[1] + w], fill=ink)
                    else:
                        d.rounded_rectangle(at, radius=min(w, h), fill=ink)
                if c == "1":
                    r, a, b = cur[1][0] * S / 2, np.array(pos), np.array(q)
                    n = np.hypot(*(b - a))
                    if n > 1e-6:
                        t = (b - a) / n * r
                        o = np.array([-t[1], t[0]])
                        d.polygon([tuple(a + o), tuple(b + o), tuple(b - o), tuple(a - o)], fill=ink)
                    for z in (a, b):
                        d.ellipse([z[0] - r, z[1] - r, z[0] + r, z[1] + r], fill=ink)
                pos = q
    return np.array(im)


def drills():
    """Plated holes: x, y, diameter in mm."""
    size, out, cur = {}, [], 0
    for l in open(os.path.join(SRC, "gerber", "drill_plated.drl")):
        m = re.match(r"T(\d+)C([\d.]+)", l)
        if m:
            size[m[1]] = float(m[2])
            continue
        m = re.match(r"T(\d+)$", l.strip())
        if m:
            cur = size.get(m[1], 0)
            continue
        m = re.match(r"X(-?[\d.]+)Y(-?[\d.]+)", l)
        if m:
            out.append((float(m[1]), float(m[2]), cur))
    return out


def main():
    t0 = time.time()
    board = json.load(open(os.path.join(SRC, "board.json")))
    pads = {}
    for p in board["pads"]:
        pads.setdefault((p["ref"], str(p["pin"])), []).append(p)
    fine = [render(f) for f in LAYERS]
    h, w = H // CELL, W // CELL
    cu = np.array([f[:h * CELL, :w * CELL].reshape(h, CELL, w, CELL).mean((1, 3)) >= 0.5 for f in fine])
    size = CELL / S                                         # element side, mm
    # One scikit-fem mesh for all layers, each moved far to the side of the last
    node = -np.ones((4, h + 1, w + 1), int)
    quads, sheet, where, n = [], [], [], 0
    for l in range(4):
        iy, ix = np.nonzero(cu[l])
        c = np.array([iy * (w + 1) + ix, iy * (w + 1) + ix + 1, (iy + 1) * (w + 1) + ix + 1, (iy + 1) * (w + 1) + ix])
        used, back = np.unique(c, return_inverse=True)
        node[l].reshape(-1)[used] = n + np.arange(len(used))
        quads.append(back.reshape(4, -1) + n)
        where.append(np.array([used % (w + 1) * size + l * 100.0, used // (w + 1) * size]))
        sheet.append(np.full(len(iy), THICK[l] / COPPER))
        n += len(used)
    mesh = MeshQuad(np.hstack(where), np.hstack(quads), validate=False, sort_t=False)
    sheet = np.concatenate(sheet)
    basis = Basis(mesh, ElementQuad1())

    @BilinearForm
    def conduct(u, v, x):
        return x["sheet"] * dot(grad(u), grad(v))

    K = conduct.assemble(basis, sheet=np.repeat(sheet[:, None], basis.dx.shape[1], 1)).tocsr()
    print("%d elements, %d nodes, %.0f s" % (mesh.t.shape[1], n, time.time() - t0), flush=True)
    # Plated holes join the layers: every node on the hole's rim, through the copper of its wall
    jj, ii = np.mgrid[0:h + 1, 0:w + 1]
    xx, yy = ii * size + X0, jj * size + Y0
    rows, cols, vals = [], [], []

    def near(x, y, r):
        a, b = int((y - r - Y0) / size) - 1, int((y + r - Y0) / size) + 3
        c, d = int((x - r - X0) / size) - 1, int((x + r - X0) / size) + 3
        a, c = max(a, 0), max(c, 0)
        m = (xx[a:b, c:d] - x) ** 2 + (yy[a:b, c:d] - y) ** 2 <= r * r
        return (slice(a, b), slice(c, d)), m

    for x, y, d in drills():
        s, m = near(x, y, d / 2 + 0.12)
        last = None
        for l in range(4):
            k = node[l][s][m]
            k = k[k >= 0]
            if not len(k):
                continue
            if last is not None:
                g = np.pi * d * PLATING / COPPER / (DEPTH[l] - last[1])
                pairs = max(len(k), len(last[0]))
                a, b = np.resize(k, pairs), np.resize(last[0], pairs)
                rows += [a, b, a, b]
                cols += [a, b, b, a]
                vals += [np.full(pairs, v * g / pairs) for v in (1, 1, -1, -1)]
            last = (k, DEPTH[l])
    holes = sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), K.shape).tocsr()
    K = K + holes
    # Current into (+) and out of (-) the copper at each pad
    total = 4 * MOTOR + LOGIC
    flow = [("J_BAT", "1", total), ("F1", "1", -total), ("F1", "2", total), ("Q1", "S", -total), ("Q1", "D", total),
            ("J_CUT", "1", -4 * MOTOR), ("U6", "IN+", -LOGIC), ("J_CUT", "2", 4 * MOTOR),
            ("U2", "12", -2 * MOTOR), ("U3", "12", -2 * MOTOR),
            ("U6", "IN-", LOGIC), ("U5", "P-", -total), ("U5", "B-", total), ("J_BAT", "2", -total)]
    for chip, one, two in (("U2", ("2", "4", "J_M1"), ("5", "7", "J_M2")), ("U3", ("2", "4", "J_M3"), ("5", "7", "J_M4"))):
        for (a, b, plug), sense, rs in ((one, "3", "RS_A"), (two, "6", "RS_B")):
            flow += [(chip, a, MOTOR), (plug, "1", -MOTOR), (plug, "2", MOTOR), (chip, b, -MOTOR),
                     (chip, sense, MOTOR), (rs + chip[1], "1", -MOTOR), (rs + chip[1], "2", MOTOR)]
    f = np.zeros(n)
    spot = {}
    for ref, pin, amps in flow:
        p = pads[(ref, pin)][0]
        l = 3 if p["layer"] == "B" else 0
        if p["drill"]:
            s, m = near(p["x"], p["y"], p["drill"] / 2 + 0.12)
        else:
            s, _ = near(p["x"], p["y"], max(p["w"], p["h"]) / 2)
            m = (abs(xx[s] - p["x"]) <= p["w"] / 2 * 0.8) & (abs(yy[s] - p["y"]) <= p["h"] / 2 * 0.8)
        k = node[l][s][m]
        k = k[k >= 0]
        assert len(k), (ref, pin)
        f[k] += amps / len(k)
        spot[(ref, pin)] = (k, p["net"])
    # Solve piece by piece: each connected piece of copper that carries current
    _, piece = sp.csgraph.connected_components(K, directed=False)
    v = np.zeros(n)
    nets = {}
    for (ref, pin), (k, net) in spot.items():
        nets.setdefault(int(piece[k[0]]), {"net": net, "pads": []})["pads"].append((ref, pin))
    for c, info in nets.items():
        idx = np.nonzero(piece == c)[0]
        assert abs(f[idx].sum()) < 1e-9, (info, f[idx].sum())
        A = K[idx][:, idx].tocsr()
        keep = np.arange(1, len(idx))                       # the first node is the zero
        A, b = A[keep][:, keep], f[idx][keep]
        M = pyamg.ruge_stuben_solver(A, max_coarse=200).aspreconditioner() if len(keep) > 2000 else None
        x, bad = cg(A, b, rtol=1e-8, maxiter=2000, M=M)
        assert bad == 0, info
        v[idx[keep]] = x
        u = [v[spot[q][0]].mean() for q in info["pads"]]
        info["drop"] = max(u) - min(u)
    print("solved, %.0f s" % (time.time() - t0), flush=True)
    for info in sorted(nets.values(), key=lambda q: -q["drop"]):
        print("  %-9s %5.1f mV  %s" % (info["net"], 1000 * info["drop"], " ".join("%s.%s" % q for q in info["pads"])))
    chain = ("BATP", "BATF", "VSW", "VM", "GND", "BATN")
    drop = {i["net"]: 1000 * i["drop"] for i in nets.values()}
    shared = sum(drop[n] for n in chain)
    for k, sense in enumerate(("ISA2", "ISB2", "ISA3", "ISB3"), 1):
        print("battery to motor %d and back: %.0f mV" % (k, shared + drop["M%dA" % k] + drop["M%dB" % k] + drop[sense]))
    # Current density, A/mm2, at the middle of each element
    g = np.array(basis.interpolate(v).grad).mean(2)
    J = np.hypot(g[0], g[1]) / COPPER
    live = np.isin(piece[mesh.t[0]], list(nets))
    dens, at = np.full((4, h, w), np.nan), 0
    warm = 1000 * v @ (holes @ v)
    for l in range(4):
        iy, ix = np.nonzero(cu[l])
        part = slice(at, at + len(iy))
        dens[l][iy, ix] = np.where(live[part], J[part], 0)
        at += len(iy)
        heat = np.nansum(dens[l] ** 2) * COPPER * size * size * THICK[l]
        warm += 1000 * heat
        print("  layer %d: 99.9%% of the live copper under %.0f A/mm2, heat %.1f mW" % (
            l + 1, np.nanpercentile(dens[l][dens[l] > 0], 99.9), 1000 * heat))
    # Check: the power that goes in at the pads must turn up as heat in the sheets and the holes
    print("power in %.1f mW, heat in the sheets and holes %.1f mW" % (1000 * f @ v, warm))
    os.makedirs(CACHE, exist_ok=True)
    np.savez_compressed(os.path.join(CACHE, "board_current.npz"), dens=dens.astype(np.float32))
    return dens


if __name__ == "__main__":
    dens = main()
    from picture import draw
    draw(dens)
