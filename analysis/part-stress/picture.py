"""Picture of the stress found by stress.py, drawn with PyVista (VTK).

Usage: python picture.py            (about six minutes the first time; writes media/part_stress.png)

The colour is the highest pull in the plastic, in MPa. The bending is drawn larger than it is.
"""
import os
import sys

import numpy as np
import pyvista as pv
from matplotlib import colormaps
from PIL import Image, ImageDraw

import stress

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import studio                                                               # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = os.path.join(os.path.dirname(os.path.dirname(HERE)), "media")
CACHE = os.path.join(os.path.dirname(HERE), ".cache")
TOP, COLORS = 16.0, "YlOrRd"                # colour scale, MPa

# test, camera direction, point looked at, width shown (mm), how much larger the bending is drawn
CASES = (
    ("spool_spread", (-1.0, -2.0, 0.5), (0, 0, 11), 26, 10, ("Spool", "47 N in the tendon, two turns side by side")),
    ("catch", (-1.5, -1.0, 1.5), (-1.5, 9, 3), 31, 10, ("Front of the sled", "47 N on the release pin")),
    ("red_lever", (-0.5, -1.5, 0.9), (13, 0, 2), 36, 10, ("Red lever", "13 N at its end, lid pushing back")),
    ("strap_front", (1.6, -1.2, 0.8), (27, 9, 34), 42, 10, ("Strap slot of the pack", "50 N tug on the strap")),
)


def place(force):
    """Where a load is drawn: its point, or the middle of the face that it presses on."""
    return force.get("spot") or force.get("through") or list(stress.box(force["faces"][0]).reshape(2, 3).mean(0))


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
                            spot=[place(f) for f in test["forces"]], force=[f["newtons"] for f in test["forces"]])
    return np.load(keep)


def draw(name, eye, look, width, scale, title, size):
    r = solve(name)
    cells = np.hstack([np.full((len(r["t"]), 1), 4), r["t"]]).ravel()
    grid = pv.UnstructuredGrid(cells, np.full(len(r["t"]), pv.CellType.TETRA), r["p"] + scale * r["move"])
    grid["pull"] = np.maximum(r["pull"], 0)
    skin = grid.extract_surface(algorithm="dataset_surface").compute_normals(feature_angle=35, split_vertices=True)
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("#2a303a", top=studio.FLOOR)
    p.add_mesh(skin, scalars="pull", cmap=COLORS, clim=(0, TOP), smooth_shading=True, show_scalar_bar=False,
               ambient=0.35, diffuse=0.75, specular=0.05)
    for a, n in zip(r["spot"], r["force"]):
        if np.linalg.norm(n) > 1:
            n = n / np.linalg.norm(n)
            p.add_mesh(pv.Arrow(start=a - 5.0 * n, direction=n, scale=4.6, tip_length=0.28, tip_radius=0.08,
                                shaft_radius=0.03), color="#4fa3ff")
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
    wide, high, head = 1000, 660, 110
    sheet = Image.new("RGB", (2 * wide + 6, 2 * (head + high) + 120), studio.BACK)
    draw_on = ImageDraw.Draw(sheet)
    for k, case in enumerate(CASES):
        x, y = (k % 2) * (wide + 6), (k // 2) * (high + head)
        sheet.paste(Image.fromarray(draw(*case, (wide, high))), (x, y + head))
        title, load = case[-1]
        draw_on.text((x + 34, y + 38), title, font=studio.font(30, True), fill=studio.INK, anchor="lm")
        draw_on.text((x + 34, y + 77), load, font=studio.font(22), fill=studio.SOFT, anchor="lm")
    x, y, n = sheet.size[0] // 2 - 260, 2 * (head + high) + 58, 520
    for k in range(n):
        draw_on.line([(x + k, y), (x + k, y + 14)], fill=tuple(int(255 * c) for c in colormaps[COLORS](k / n)[:3]))
    draw_on.text((x, y - 22), "Highest pull in the plastic, MPa", font=studio.font(22, True), fill=studio.INK, anchor="lm")
    for v in range(0, int(TOP) + 1, 2):
        draw_on.text((x + n * v / TOP, y + 32), str(v), font=studio.font(20), fill=studio.SOFT, anchor="mm")
    sheet.save(os.path.join(MEDIA, "part_stress.png"), optimize=True)


if __name__ == "__main__":
    main()
