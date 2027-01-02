"""Picture of the stress found by stress.py, in the light of ../studio.py.

Usage: python picture.py            (about six minutes the first time, then one; writes media/part_stress.png)

The colour is the highest pull in the plastic, in MPa. The bending is drawn larger than it is.
"""
import os
import sys
from io import BytesIO

import mujoco
import numpy as np
import pyvista as pv
from PIL import Image

import stress

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import studio                                                               # noqa: E402

MEDIA = os.path.join(os.path.dirname(os.path.dirname(HERE)), "media")
CACHE = os.path.join(os.path.dirname(HERE), ".cache")
TOP, LARGER = 16.0, 10                      # end of the colour scale, MPa; how much larger the bending is drawn

# test, direction of the camera (azimuth, elevation), middle of the picture (mm), height shown (mm), height over the floor (mm), title
CASES = (
    ("spool_spread", (63, -20), (0, 0, 11), 29, 0, ("Spool", "47 N in the tendon, two turns side by side")),
    ("catch", (34, -40), (-1, 13, 3), 32, 0, ("Front of the sled", "47 N on the release pin")),
    ("red_lever", (72, -28), (14, 0, 3), 36, 9, ("Red lever", "13 N at its end, lid pushing back")),
    ("strap_front", (143, -22), (27, 9, 34), 40, 0, ("Strap slot of the pack", "50 N tug on the strap")),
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


def scale(level):
    """HEAT as a picture that MuJoCo lays over the part."""
    row = np.array([studio.rgb(studio.HEAT(k / 255)) * level for k in range(256)])
    out = BytesIO()
    Image.fromarray((np.repeat(row[None], 8, 0) * 255 + 0.5).astype(np.uint8)).save(out, "PNG")
    return out.getvalue()


def draw(name, view, look, tall, lift, title, size):
    r = solve(name)
    cells = np.hstack([np.full((len(r["t"]), 1), 4), r["t"]]).ravel()
    grid = pv.UnstructuredGrid(cells, np.full(len(r["t"]), pv.CellType.TETRA), r["p"] + LARGER * r["move"])
    grid["pull"] = np.clip(r["pull"] / TOP, 0.002, 0.998)
    skin = grid.extract_surface(algorithm="dataset_surface").triangulate().compute_normals(feature_angle=35, split_vertices=True, cell_normals=False)
    up = lift - skin.points[:, 2].min()                 # the part stands on the floor, or floats where a load comes from below
    line = lambda a: " ".join("%.6g" % v for v in np.ravel(a))
    v = skin.points + [0, 0, up]
    xml = """<mujoco><size memory="60M"/><visual><global offwidth="2400" offheight="1600"/><quality offsamples="8"/>%s</visual>
<asset>%s<texture name="heat" type="2d" file="heat.png"/><material name="heat" texture="heat" specular="0.12" shininess="0.3"/>
<mesh name="part" inertia="shell" vertex="%s" normal="%s" texcoord="%s" face="%s"/></asset>
<worldbody>%s<geom type="mesh" mesh="part" material="heat" contype="0" conaffinity="0"/></worldbody></mujoco>""" % (
        studio.HEADLIGHT, studio.materials(()), line(v), line(skin.point_data["Normals"]), line(np.column_stack([skin["pull"], np.full(len(v), 0.5)])),
        line(skin.faces.reshape(-1, 4)[:, 1:]), studio.LIGHT % (60000, 60000, 0))
    m = mujoco.MjModel.from_xml_string(xml, {"heat.png": scale(studio.level())})
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)

    def loads(scene):
        for a, n in zip(r["spot"], r["force"]):
            if np.linalg.norm(n) > 1:
                studio.arrow(scene, a + [0, 0, up], n, 0.19 * tall, 0.011 * tall)
    s = studio.Studio(m, size, 1000).aim(np.array(look) + [0, 0, up], tall / 2000 / np.tan(np.radians(10)), *view, reach=tall / 400)
    image = s.photo(d, lens=0.0002, extra=loads)
    s.close()
    return image


def main():
    shots = [draw(*case, (studio.WIDE // 2, 620)) for case in CASES]
    sheet = studio.heat(studio.panels(shots, [c[-1] for c in CASES]), "Highest pull in the plastic, MPa", range(0, int(TOP) + 1, 4))
    studio.save(sheet, os.path.join(MEDIA, "part_stress.png"))


if __name__ == "__main__":
    main()
