"""Picture of the stress found by stress.py, drawn with PyVista (VTK).

Usage: python picture.py            (about three minutes; writes media/part_stress.png)

The colour is the highest pull in the plastic, in MPa. The bending is drawn larger than it is.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyvista as pv
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize

import stress

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = os.path.join(os.path.dirname(os.path.dirname(HERE)), "media")
CACHE = os.path.join(os.path.dirname(HERE), ".cache")
TOP, COLORS = 14.0, "YlOrRd"                # colour scale, MPa
INK, SOFT = "#1f2328", "#59636e"

# test, camera direction, point looked at, width shown (mm), how much larger the bending is drawn
CASES = (
    ("spool_spread", (-1.0, -2.0, 0.5), (0, 0, 11), 27, 10,
     "Spool, two turns of the tendon side by side, 47 N"),
    ("catch", (-1.5, -1.0, 1.5), (-1.5, 9, 4), 27, 10,
     "Front of the sled, 47 N on the release pin"),
)


def solve(name):
    """Points, outside triangles, movement, highest pull at each point, loads. Kept for the next run."""
    keep = os.path.join(CACHE, "stress_%s.npz" % name)
    if not os.path.exists(keep) or "--again" in sys.argv:
        mesh, basis, u, s, test = stress.main(name)
        pull = np.linalg.eigvalsh(np.moveaxis(s, (0, 1), (-2, -1)))[..., 2].mean(1)
        vol = basis.dx.sum(1)
        total, weight = np.zeros(mesh.p.shape[1]), np.zeros(mesh.p.shape[1])
        for k in range(4):                              # average over the elements round each point
            np.add.at(total, mesh.t[k], pull * vol)
            np.add.at(weight, mesh.t[k], vol)
        os.makedirs(CACHE, exist_ok=True)
        np.savez_compressed(keep, p=mesh.p.T, t=mesh.t.T, pull=total / weight,
                            move=np.array([u[basis.nodal_dofs[k]] for k in range(3)]).T,
                            spot=[f.get("spot") or f["through"] for f in test["forces"]], force=[f["newtons"] for f in test["forces"]])
    return np.load(keep)


def draw(name, eye, look, width, scale, title):
    r = solve(name)
    cells = np.hstack([np.full((len(r["t"]), 1), 4), r["t"]]).ravel()
    grid = pv.UnstructuredGrid(cells, np.full(len(r["t"]), pv.CellType.TETRA), r["p"] + scale * r["move"])
    grid["pull"] = np.maximum(r["pull"], 0)
    skin = grid.extract_surface(algorithm="dataset_surface").compute_normals(feature_angle=35, split_vertices=True)
    p = pv.Plotter(off_screen=True, window_size=(1000, 900))
    p.set_background("white")
    p.add_mesh(skin, scalars="pull", cmap=COLORS, clim=(0, TOP), smooth_shading=True, show_scalar_bar=False,
               ambient=0.35, diffuse=0.75, specular=0.05)
    for a, n in zip(r["spot"], r["force"]):
        if np.linalg.norm(n) > 1:
            n = n / np.linalg.norm(n)
            p.add_mesh(pv.Arrow(start=a - 5.0 * n, direction=n, scale=4.6, tip_length=0.28, tip_radius=0.08,
                                shaft_radius=0.03), color="#2a78d6")
    c, e = np.array(look, float), np.array(eye, float)
    p.camera.focal_point = c
    p.camera.position = c + e / np.linalg.norm(e) * 100
    p.camera.up = (0, 0, 1)
    p.camera.parallel_projection = True
    p.camera.parallel_scale = width / 2
    p.camera.clipping_range = (1, 300)
    p.enable_anti_aliasing("ssaa")
    im = p.screenshot(return_img=True)
    p.close()
    return im


def main():
    fig = plt.figure(figsize=(14, 7.1), dpi=130, facecolor="white")
    for k, case in enumerate(CASES):
        ax = fig.add_axes([0.01 + 0.495 * k, 0.13, 0.485, 0.82])
        ax.imshow(draw(*case))
        ax.axis("off")
        ax.set_title(case[-1], fontsize=12.5, color=INK, loc="left", x=0.02)
    b = fig.colorbar(ScalarMappable(Normalize(0, TOP), COLORS), cax=fig.add_axes([0.3, 0.085, 0.4, 0.025]),
                     orientation="horizontal")
    b.set_label("highest pull in the plastic, MPa. Blue arrows: load. Bending drawn 10 times larger", fontsize=10.5, color=SOFT)
    b.ax.tick_params(colors=SOFT)
    b.outline.set_visible(False)
    fig.savefig(os.path.join(MEDIA, "part_stress.png"), facecolor="white")


if __name__ == "__main__":
    main()
