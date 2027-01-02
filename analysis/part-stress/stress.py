"""Stress in the printed parts, worked out with gmsh (mesh) and scikit-fem (solver).

A second opinion on the strength tests in cad/source/test_*.test.txt, and on the loads in the
test_*.json files here. It reads the same loads and clamps from those files, and the plastic and the
printing direction from the part's source, but shares no code with the CAD program.

Usage: python stress.py                    all tests, one after the other (about 25 minutes)
       python stress.py TEST_NAME ...      for example: python stress.py spool_spread catch
       python stress.py --beam             checks the solver against a beam with a known answer
"""
import json
import os
import re
import sys
import time

import gmsh
import numpy as np
import pyamg
from scipy.sparse.linalg import cg
from scipy.spatial import cKDTree
from skfem import Basis, BilinearForm, ElementTetP2, ElementVector, FacetBasis, LinearForm, MeshTet, asm
from skfem.helpers import ddot, eye, sym_grad, trace

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.join(os.path.dirname(os.path.dirname(HERE)), "cad", "source")
NU = 0.38
# printed plastic: stiffness, strength along and across the layers, MPa. Assumed, typical data-sheet values
PLASTIC = {"PETG": (1900.0, 40.0, 22.0), "PC": (2100.0, 53.0, 29.0)}
SPOT = 0.76                     # a load at one point is spread over the skin within this distance, mm

# test: part, largest and finest element in mm, distance from the load that gets the finest ones
TESTS = {
    "spool_spread": ("spool", 0.9, 0.35, 1.6), "drum_point": ("spool", 0.9, 0.35, 1.6),
    "drum_hold": ("spool", 0.9, 0.35, 1.6), "drum_motor": ("spool", 0.9, 0.35, 1.6),
    "catch": ("sled", 0.9, 0.3, 1.6), "post_full": ("sled", 1.1, 0.4, 2.5), "post_motor": ("sled", 1.1, 0.4, 2.5),
    "lever": ("catch", 0.7, 0.3, 2.0), "red_lever": ("red_lever", 1.0, 0.4, 2.5),
    "axle": ("sled", 1.1, 0.4, 2.5), "lid_seat": ("lid", 2.0, 0.5, 3.0), "bat_catch": ("box", 1.4, 0.3, 2.5),
    "red_tongue": ("plate", 2.0, 0.35, 4.0), "strap_front": ("base", 2.0, 0.5, 3.0), "strap_rear": ("base", 2.0, 0.5, 3.0),
    "tower": ("base", 1.6, 0.6, 3.0), "box_strap": ("box", 2.0, 0.5, 3.0),
}
# The pack base and the box are large: only the piece round the load is used (two corners, mm). Its cut
# sides are left free, so the piece is a little weaker than the whole part.
CUT = {
    "strap_front": ((6, -13, 15), (45, 30, 60)), "strap_rear": ((6, 82, 15), (45, 121, 60)),
    "tower": ((6, -13, 25), (45, 25, 60)), "box_strap": ((-2, 14, -25), (45, 76, 20)),
    "bat_catch": ((-14, 68, -4), (19, 87, 14)),
}


def box(face):
    a = re.search(r"from \[([^\]]*)\] to \[([^\]]*)\]", face)
    return np.array([float(v) for k in (1, 2) for v in a.group(k).split(",")])


def axis(face):
    """The direction of a hole, or None for any other face."""
    return [float(v) for v in re.search(r"\[([^\]]*)\] from", face).group(1).split(",")] if " hole " in face else None


def make_mesh(step, size, fine, reach, faces, spots, cut=None):
    """Mesh, and for every named face the triangles on it. Faces are found by their bounding boxes."""
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(step)
    if cut:
        a, b = np.array(cut, float)
        gmsh.model.occ.intersect(gmsh.model.occ.getEntities(3), [(3, gmsh.model.occ.addBox(*a, *(b - a)))])
    gmsh.model.occ.synchronize()
    have = {s: np.array(gmsh.model.occ.getBoundingBox(2, s)) for _, s in gmsh.model.getEntities(2)}
    found = {}
    for f in faces:
        off = {s: np.abs(b - box(f)).max() for s, b in have.items()}
        s = min(off, key=off.get)
        if off[s] <= 0.12:
            found[f] = s
    fields = gmsh.model.mesh.field
    ids = []
    for s in spots:                                 # finer round each loaded spot
        b = fields.add("Ball")
        for k, v in zip(("XCenter", "YCenter", "ZCenter", "Radius", "Thickness", "VIn", "VOut"), (*s, reach, 2.5, fine, size)):
            fields.setNumber(b, k, v)
        ids.append(b)
    for f, loaded in faces.items():                 # and round each loaded face that is small enough
        b = box(f)
        if loaded and (b[3:] - b[:3]).max() < 25:
            k = fields.add("Box")
            for key, v in zip(("XMin", "YMin", "ZMin", "XMax", "YMax", "ZMax"), np.r_[b[:3] - reach / 2, b[3:] + reach / 2]):
                fields.setNumber(k, key, v)
            for key, v in (("Thickness", 2 * reach), ("VIn", fine), ("VOut", size)):
                fields.setNumber(k, key, v)
            ids.append(k)
    if ids:
        m = fields.add("Min")
        fields.setNumbers(m, "FieldsList", ids)
        fields.setAsBackgroundMesh(m)
    for o in ("MeshSizeExtendFromBoundary", "MeshSizeFromPoints"):
        gmsh.option.setNumber("Mesh." + o, 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 14 if size < 2 else 0)
    gmsh.option.setNumber("Mesh.MeshSizeMin", fine * 0.6)
    gmsh.option.setNumber("Mesh.MeshSizeMax", size)
    gmsh.option.setNumber("Mesh.Algorithm3D", 10)
    gmsh.model.mesh.generate(3)
    n, x, _ = gmsh.model.mesh.getNodes()
    row = np.zeros(int(n.max()) + 1, int)
    row[n.astype(int)] = np.arange(len(n))

    def cells(dim, tag=-1):
        kind, _, nodes = gmsh.model.mesh.getElements(dim, tag)
        kind = list(kind)
        return row[nodes[kind.index({2: 2, 3: 4}[dim])].astype(int)].reshape(-1, dim + 1)
    t = cells(3)
    tri = {f: cells(2, s) for f, s in found.items()}
    skin = cells(2)
    gmsh.finalize()
    x = x.reshape(-1, 3)
    # A face that the STEP file divides differently: the skin inside its box that looks the same way.
    a, b, c = (x[skin[:, k]] for k in range(3))
    look = np.cross(b - a, c - a)
    look /= np.linalg.norm(look, axis=1)[:, None]
    for f in faces:
        if f not in tri:
            b, mid = box(f), x[skin].mean(1)
            way = np.array([float(v) for v in re.search(r"\[([^\]]*)\] from", f).group(1).split(",")])
            along = np.abs(look @ way) / np.linalg.norm(way)
            round_face = re.search(" (hole|concave|convex) ", f)          # named by its axis, others by the way they look
            tri[f] = skin[((mid >= b[:3] - 0.1) & (mid <= b[3:] + 0.1)).all(1) & (along < 0.2 if round_face else along > 0.9)]
    for f, loaded in faces.items():
        if loaded and f not in found:           # part of a loaded face would take the whole load: too high a stress
            raise SystemExit("the loaded face %s has moved: correct it in the test's file" % f)
    used, back = np.unique(t, return_inverse=True)
    new = -np.ones(len(n), int)
    new[used] = np.arange(len(used))
    mesh = MeshTet(x[used].T, back.reshape(t.shape).T)
    key = {tuple(f): i for i, f in enumerate(np.sort(mesh.facets, axis=0).T)}
    return mesh, {f: np.array([key[tuple(sorted(new[q]))] for q in v], int) for f, v in tri.items()}


def steel_pin(a, b, at, thick, E):
    """How a steel pin that sticks out of its hole (a to b) presses along it, for 1 N at the place at.
    The pin bends on a bed of plastic, so it presses mostly near the mouth."""
    n = 400
    x = np.linspace(a, b, n + 1)
    L = (b - a) / n
    K = np.zeros((2 * n + 2, 2 * n + 2))
    bar = 210000 * np.pi * thick ** 4 / 64 / L ** 3 * np.array([[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L],
                                   [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]])
    w = np.full(n + 1, L)
    w[[0, -1]] /= 2
    for i in range(n):
        K[2 * i:2 * i + 4, 2 * i:2 * i + 4] += bar
    K[range(0, 2 * n + 2, 2), range(0, 2 * n + 2, 2)] += 0.8 * E * w          # the bed: about 0.8 E per mm of pin
    f = np.zeros(2 * n + 2)
    end = 2 * n if at > b else 0
    f[end], f[end + 1] = 1, at - x[end // 2]
    return x, 0.8 * E * np.linalg.solve(K, f)[::2]


def pin_push(side, axis, force, through, E):
    """What a close-fitting pin does in its hole: it presses on the side it is pushed to. If the force acts
    outside the hole, at the point through, it presses as a bending steel pin does."""
    n, x, w = np.array(side.normals), np.array(side.global_coordinates()), side.dx
    F = np.linalg.norm(force)
    d = np.array(force, float) / F
    look, s = np.einsum("i,i...->...", d, n), np.einsum("i,i...->...", np.array(axis, float), x)
    at = s.mean() if through is None else np.dot(axis, through)
    if through is not None and not s.min() < at < s.max():
        c = np.interp(s, *steel_pin(s.min(), s.max(), at, np.ptp(np.einsum("i,i...->...", d, x)), E))
        c *= F / (look ** 2 * (look * c < 0) * w * c).sum()
        return -n * np.abs(c) * np.maximum(0, -look * np.sign(c))
    c = np.ones_like(s)
    for _ in range(60):                             # pressure = a + b s along the hole, on the side it points to
        area = look ** 2 * (look * c < 0) * w
        M = np.array([[area.sum(), (area * s).sum()], [(area * s).sum(), (area * s * s).sum()]])
        a, b = (F / M[0, 0], 0.0) if through is None else np.linalg.solve(M, [F, F * at])
        c = 0.5 * c + 0.5 * (a + b * s)
    return -n * np.abs(c) * np.maximum(0, -look * np.sign(c))


def solve(mesh, clamped, loads, spots=(), E=1900.0):
    """loads: [(facets, force, axis of the hole or None, point or None)]. spots: [(point, force)], on the skin within SPOT mm."""
    element = ElementVector(ElementTetP2())
    basis = Basis(mesh, element)
    lam, mu = E * NU / (1 + NU) / (1 - 2 * NU), E / 2 / (1 + NU)
    stress = lambda e: 2 * mu * e + lam * eye(trace(e), 3)

    @BilinearForm
    def stiffness(u, v, w):
        return ddot(stress(sym_grad(u)), sym_grad(v))

    K = asm(stiffness, basis).tocsr()
    X = basis.doflocs
    comp = np.zeros(basis.N, int)
    for k in range(3):
        for d in (basis.nodal_dofs, basis.edge_dofs):
            comp[d[k]] = k
    b = np.zeros(basis.N)
    for facets, force, axis, through in loads:
        side = FacetBasis(mesh, element, facets=facets)
        if axis is None:
            pull = np.array(force, float)[:, None, None] * np.ones_like(side.dx) / side.dx.sum()
        else:
            pull = pin_push(side, axis, force, through, E)
        b += asm(LinearForm(lambda v, w: w["pull"][0] * v[0] + w["pull"][1] * v[1] + w["pull"][2] * v[2]), side, pull=pull)
    on_skin = np.zeros(basis.N, bool)
    on_skin[basis.get_dofs(mesh.boundary_facets()).flatten()] = True
    for spot, force in spots:
        near = on_skin & (np.linalg.norm(X.T - spot, axis=1) < SPOT)
        for k in range(3):
            d = np.where(near & (comp == k))[0]
            b[d] += force[k] / len(d)
    fixed = np.zeros(basis.N, bool)
    fixed[basis.get_dofs(clamped).flatten()] = True
    free = np.where(~fixed)[0]
    B = np.zeros((basis.N, 6))                      # rigid-body motions help the multigrid solver
    for k in range(3):
        B[comp == k, k] = 1
    x, y, z = X
    B[comp == 0, 3], B[comp == 1, 3] = -y[comp == 0], x[comp == 1]
    B[comp == 1, 4], B[comp == 2, 4] = -z[comp == 1], y[comp == 2]
    B[comp == 0, 5], B[comp == 2, 5] = z[comp == 0], -x[comp == 2]
    A = K[free][:, free]
    M = pyamg.smoothed_aggregation_solver(A, B=B[free], max_coarse=500).aspreconditioner()
    u = np.zeros(basis.N)
    u[free], info = cg(A, b[free], rtol=1e-7, maxiter=1500, M=M)
    if info:
        raise SystemExit("the solver did not converge")
    s = np.array(stress(sym_grad(basis.interpolate(u))))      # 3 x 3 x elements x points
    push = np.array([b[comp == k].sum() for k in range(3)])
    return basis, u, s, push, X.T[fixed]


def source(part):
    with open(os.path.join(CAD, "ctrl_box.part.txt" if part == "box" else "pack_%s.part.txt" % part), encoding="utf8") as f:
        return f.read()


def printing_direction(text):
    """The way the layers are stacked, from the frame print_bed in the part's source."""
    m = re.search(r"frame print_bed = place\(.*?z: \[([^\]]*)\]", text)
    n = np.array([float(v) for v in m.group(1).split(",")]) if m else np.array([0, 0, 1.0])      # the spool stands on its end
    return n / np.linalg.norm(n)


def main(name, size=None, fine=None, show=True):
    t0 = time.time()
    part, big, small, reach = TESTS[name]
    size, fine = size or big, fine or small
    own = os.path.join(HERE, "test_%s.json" % name)       # three loads that are not among the CAD program's tests
    with open(own if os.path.exists(own) else os.path.join(CAD, "test_%s.test.txt" % name), encoding="utf8") as f:
        test = json.load(f)
    text = source(part)
    E, flat, layer = PLASTIC[re.search(r'material "([^"]+)"', text).group(1)]
    clamps = [q for c in test["clamps"] for q in c["faces"]]
    spread = [f for f in test["forces"] if not f.get("spot")]
    spots = [(np.array(f["spot"], float), np.array(f["newtons"], float)) for f in test["forces"] if f.get("spot")]
    faces = {**{q: False for q in clamps}, **{f["faces"][0]: True for f in spread}}
    mesh, on = make_mesh(os.path.join(HERE, part + ".step"), size, fine, reach, faces, [s for s, _ in spots], CUT.get(name))
    basis, u, s, push, held = solve(mesh, np.unique(np.concatenate([on[q] for q in clamps])),
                                    [(on[f["faces"][0]], f["newtons"], axis(f["faces"][0]), f.get("through"))
                                     for f in spread], spots, E)
    S = s.reshape(3, 3, -1).transpose(2, 0, 1)
    P = np.array(basis.global_coordinates()).reshape(3, -1).T
    along = np.linalg.eigvalsh(S)[:, 2]
    n = printing_direction(text)
    across = np.einsum("i,kij,j->k", n, S, n)
    # Leave out the points right under a spot load and right at a clamp: there the exact value
    # depends on how the load is drawn, not on the part. The load is spread over SPOT mm, and from
    # about 1.2 mm on, making that patch larger or smaller no longer changes the stress.
    away = cKDTree(held).query(P)[0] > 0.3
    for q, _ in spots:
        away &= np.linalg.norm(P - q, axis=1) > 2 * SPOT
    vol = np.abs(np.repeat(basis.dx.sum(1) / basis.dx.shape[1], basis.dx.shape[1]))

    def top(v):                                        # value passed by only 0.02 mm3 of plastic
        o = np.argsort(-v)
        o = o[away[o]]
        k = o[np.searchsorted(np.cumsum(vol[o]), 0.02)]
        return v[k], P[k]
    a, pa = top(along)
    l, pl = top(across)
    hold = 1.0 if test["seconds"] < 60 else 0.7 if test["seconds"] <= 600 else 0.62
    factor = min(flat * hold / a, layer * hold / l)
    want = np.sum([f["newtons"] for f in test["forces"]], 0)
    assert np.allclose(push, want, atol=0.02 * max(np.abs(f["newtons"]).max() for f in test["forces"])), (push, want)
    if show:
        print("%-13s factor %.2f | %.1f MPa along at %s, %.1f MPa across at %s | moves %.3f mm | %d tetrahedra, %.0f s" % (
            name, factor, a, pa.round(1).tolist(), l, pl.round(1).tolist(), np.abs(u).max(), mesh.t.shape[1], time.time() - t0), flush=True)
    return mesh, basis, u, s, test


def beam():
    """A 40 x 4 x 4 mm bar held at one end, 10 N at the other, against beam theory."""
    L, h, F, E = 40.0, 4.0, 10.0, PLASTIC["PETG"][0]
    step = os.path.join(HERE, "beam.step")
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.addBox(0, 0, 0, L, h, h)
    gmsh.model.occ.synchronize()
    gmsh.write(step)
    gmsh.finalize()
    a, b = "from [0,0,0] to [0,4,4]", "from [40,0,0] to [40,4,4]"
    mesh, on = make_mesh(step, 1.0, 1.0, 1.0, {a: False, b: False}, [])
    os.remove(step)
    basis, u, s, _, _ = solve(mesh, on[a], [(on[b], (0, 0, -F), None, None)], E=E)
    I, G = h ** 4 / 12, E / 2 / (1 + NU)
    end = np.abs(mesh.p[0] - L) < 1e-6
    bend = -u[basis.nodal_dofs[2][end]].mean()
    theory = F * L ** 3 / (3 * E * I) + 1.2 * F * L / (G * h * h)
    P = np.array(basis.global_coordinates())
    mid = (np.abs(P[0] - L / 2) < 2) & (P[2] > h - 0.6)
    ratio = (s[0, 0][mid] / (F * (L - P[0][mid]) * (P[2][mid] - h / 2) / I)).mean()
    print("bends %.4f mm, theory %.4f mm (%+.1f%%); stress at the middle %+.1f%% from theory" % (
        bend, theory, 100 * (bend / theory - 1), 100 * (ratio - 1)))


if __name__ == "__main__":
    if "--beam" in sys.argv:
        beam()
    else:
        for name in sys.argv[1:] or TESTS:
            main(name)
