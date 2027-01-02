"""The CAD model's real parts as triangle meshes, for the pictures of the simulations.

Unpacks cad/grip_glove_whole.zip, meshes it with gmsh and keeps the result in analysis/.cache.
The first run takes two to five minutes, later ones a second. Lengths are in mm, in the arm's axes.
"""
import json
import os
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ZIP = os.path.join(os.path.dirname(HERE), "cad", "grip_glove_whole.zip")
CACHE = os.path.join(HERE, ".cache", "cad_parts.npz")


def convert():
    import gmsh
    import pyvista as pv
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with zipfile.ZipFile(ZIP) as z:
        step = z.extract("grip_glove_whole.step", os.path.dirname(CACHE))
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("Geometry.OCCImportLabels", 1)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 14)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 6)
    gmsh.option.setNumber("Mesh.MeshSizeMin", 0.15)
    gmsh.option.setNumber("General.NumThreads", 3)
    gmsh.model.occ.importShapes(step)
    gmsh.model.occ.synchronize()
    gmsh.model.mesh.generate(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    xyz = xyz.reshape(-1, 3)
    row = np.zeros(int(tags.max()) + 1, int)
    row[tags.astype(int)] = np.arange(len(tags))
    names, out = [], {}
    for _, v in gmsh.model.getEntities(3):
        faces = []
        for _, s in gmsh.model.getBoundary([(3, v)], combined=False, oriented=True):
            kinds, _, nodes = gmsh.model.mesh.getElements(2, abs(s))
            for k, n in zip(kinds, nodes):
                if k == 2:
                    q = row[n.astype(int)].reshape(-1, 3)
                    faces.append(q if s > 0 else q[:, ::-1])
        used, back = np.unique(np.concatenate(faces), return_inverse=True)
        out["v%d" % len(names)], out["f%d" % len(names)] = thin(xyz[used], back.reshape(-1, 3), pv)
        names.append(gmsh.model.getEntityName(3, v))
    gmsh.finalize()
    os.remove(step)
    np.savez_compressed(CACHE, names=json.dumps(names), **out)


def thin(v, f, pv):
    """Fewer triangles where the mesh is finer than a picture needs."""
    keep = 6000 + 0.08 * len(f)
    if len(f) > 1.3 * keep:
        m = pv.PolyData(v, np.hstack([np.full((len(f), 1), 3), f]).ravel())
        m = m.decimate(1 - keep / len(f), volume_preservation=True)
        v, f = np.asarray(m.points), m.faces.reshape(-1, 4)[:, 1:]
    return v.astype(np.float32), f.astype(np.int32)


def load():
    """[(path in the assembly, points, triangles), ...] in the order of the CAD file."""
    if not os.path.exists(CACHE) or os.path.getmtime(CACHE) < os.path.getmtime(ZIP):
        print("converting the CAD model, two to five minutes", flush=True)
        convert()
    z = np.load(CACHE)
    skip = "Shapes/Grip glove: motor pack and printed parts/"
    return [(n.replace(skip, ""), z["v%d" % i], z["f%d" % i]) for i, n in enumerate(json.loads(str(z["names"])))]


def stl(v, f):
    """Binary STL, which MuJoCo can load."""
    t = np.zeros(len(f), np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    t["v"] = v[f]
    return b"\0" * 80 + np.uint32(len(f)).tobytes() + t.tobytes()


if __name__ == "__main__":
    convert()
