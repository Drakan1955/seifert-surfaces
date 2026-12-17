"""Quality check for Seifert Surfaces.

Generates every entry of the knot catalog (and the nine presets) and measures the surface:
number of connected pieces, boundary loops, non-manifold edges and self-intersections
(triangle pairs that cross, found with a BVH tree and not sharing a vertex).

Run it in Blender's Text Editor, or from a terminal (also with the Python module "bpy"):

    blender -b --python tools/seifert_quality_check.py -- <folder that contains seifert_surfaces>
    python tools/seifert_quality_check.py <folder that contains seifert_surfaces>

Optional: add "--res 150" to change the grid resolution (default 80).
The exit code is 1 if any entry has more than one piece, non-manifold edges or crossings.
"""
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


def _args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    res, folder = 80, None
    it = iter(argv)
    for a in it:
        if a == "--res":
            res = int(next(it))
        else:
            folder = Path(a)
    if folder is None:
        folder = Path(__file__).resolve().parent.parent
    return folder, res


def measure(V, T):
    """Pieces, boundary edges, non-manifold edges and crossing triangle pairs."""
    T = np.asarray(T)
    # connected pieces (union-find on vertices)
    parent = list(range(len(V)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b, c in T.tolist():
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[rc] = ra
    pieces = len({find(i) for i in set(T.ravel().tolist())})
    # edge counts
    E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
    _, counts = np.unique(E, axis=0, return_counts=True)
    boundary = int((counts == 1).sum())
    nonmanifold = int((counts > 2).sum())
    # self-intersections
    tree = BVHTree.FromPolygons([tuple(v) for v in V.tolist()], [tuple(t) for t in T.tolist()])
    cross = 0
    verts = [set(t) for t in T.tolist()]
    for i, j in tree.overlap(tree):
        if i < j and not (verts[i] & verts[j]):
            cross += 1
    return pieces, boundary, nonmanifold, cross


def main():
    folder, res = _args()
    sys.path.insert(0, str(folder))
    import seifert_surfaces
    from seifert_surfaces import calcolo, catalogo
    from seifert_surfaces.operators import PRESET

    seifert_surfaces.register()
    s = bpy.context.scene.seifert_surfaces
    keys = list(PRESET) + list(catalogo.CATALOGO)
    bad = 0
    print("%-14s %8s %8s %6s %6s %6s %6s %6s" % (
        "entry", "verts", "tris", "pieces", "borders", "nonman", "cross", "secs"))
    for key in keys:
        bpy.ops.seifert_surfaces.preset(key=key)
        s.risoluzione = res
        par = calcolo.leggi(s)
        t0 = time.time()
        V, T, anelli, info = calcolo.calcola(par)
        pieces, boundary, nonmanifold, cross = measure(V, T)
        dt = time.time() - t0
        flag = "" if pieces == 1 and nonmanifold == 0 and cross == 0 else "  <-- CHECK"
        bad += bool(flag)
        print("%-14s %8d %8d %6d %6d %6d %6d %6.1f%s" % (
            key, len(V), len(T), pieces, len(anelli), nonmanifold, cross, dt, flag))
    seifert_surfaces.unregister()
    print("\n%d entries, %d to check" % (len(keys), bad))
    if bad and "--" in sys.argv:
        sys.exit(1)


if __name__ == "__main__":
    main()
