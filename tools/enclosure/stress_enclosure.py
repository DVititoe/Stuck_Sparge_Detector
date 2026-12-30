"""Stress analysis of the printed parts: linear finite elements, quadratic tetrahedra.

Usage: python stress_enclosure.py [relay-hood | arduino-hood | relay-tray | arduino-tray] ...
Needs: pip install cadquery gmsh scikit-fem pypardiso

Prints, for each load, the peak tension, the peak tension across the printed layers, and
the largest movement. Assumes solid PETG at room temperature. The hood is held only at
its four bracket screws: the adhesive, the brackets' own stiffness and the support from the Solo
above are left out. The tray is held only at its six screws. Points within 2 mm of a held surface are
ignored, because the model's stress there is not real.
"""
import math
import os
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import cadquery as cq
import gmsh
import numpy as np
import pypardiso
from scipy.spatial import cKDTree
from skfem import Basis, ElementTetP2, ElementVector, FacetBasis, LinearForm, MeshTet, asm
from skfem.models.elasticity import lame_parameters, linear_elasticity

import make_enclosure as m

E_PETG, POISSON = 2000.0, 0.38      # MPa
KG = 9.81
SIZE = 5.0                          # largest element, mm


def mesh_of(shape):
    with tempfile.TemporaryDirectory() as d:
        step, msh = os.path.join(d, "p.step"), os.path.join(d, "p.msh")
        cq.exporters.export(shape, step)
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setNumber("Mesh.MeshSizeMax", SIZE)
        gmsh.option.setNumber("Mesh.MeshSizeMin", 1.0)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 10)
        gmsh.model.occ.importShapes(step)
        gmsh.model.occ.synchronize()
        gmsh.model.mesh.generate(3)
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        _, _, conn = gmsh.model.mesh.getElements(3)
        gmsh.finalize()
    index = np.zeros(int(tags.max()) + 1, dtype=int)
    index[tags.astype(int)] = np.arange(len(tags))
    t = index[conn[0].astype(int)].reshape(-1, 4)
    used, t = np.unique(t, return_inverse=True)
    return MeshTet(xyz.reshape(-1, 3)[used].T, t.reshape(-1, 4).T)


def untilt(p):
    """Points in the floor's frame."""
    a = math.radians(m.ANGLE)
    return np.array([p[0], p[1] * math.cos(a) - p[2] * math.sin(a), p[1] * math.sin(a) + p[2] * math.cos(a)])


def cases(name):
    """Return the shape, the held surface, and loads: (label, kg, direction, surface). Surfaces are tests on points."""
    relay = name.startswith("relay")
    m.configure(relay)
    a = math.radians(m.ANGLE)
    if name.endswith("hood"):
        m.engrave = lambda *_: m.box(-50, -49, 0, 1, 0, 1)       # leave the lettering out
        held = lambda p: np.any([(p[1] > m.DEPTH - m.BACK - 0.01) & (np.hypot(p[0] - x, p[2] - z) < m.BOLT_HEAD / 2)
                                 for x, z in m.bolts()], axis=0)
        z0 = m.FLOOR + m.FIT
        boss = lambda p: (lambda q: np.any([(abs(q[2] - z0) < 0.05) & (np.hypot(q[0] - x, q[1] - y) < 4.5)
                                            for x, y in m.corners()], axis=0))(untilt(p))
        press = lambda x, z, nut: (lambda p: (p[1] < 0.01) & (np.hypot(p[0] - x, p[2] - z) < nut / 2))
        switches = [(f"pushing on the {name}", 5, (0, 1, 0), press(x, z, nut)) for name, _, x, z, _, nut in m.front_switches()]
        side = lambda p: (p[0] < 0.01)
        ring = lambda n: (lambda p: (p[1] > m.FACE_D - 0.01) & (p[1] < m.FACE_D + 0.01)
                          & (np.hypot(p[0] - m.REAR_HOLES[n][0], p[2] - m.REAR_HOLES[n][1]) < 8.7))
        foot = lambda p: (p[2] < m.bottom_z(m.DEPTH) + 0.01) & (p[1] > m.FACE_D + 2) & (p[0] < 50) & (p[0] > 16)
        at, tip = (np.array(m.on_corner(m.POWER_AT[0], d, m.POWER_AT[1])) for d in (0, 1))
        inward = tip - at
        power = lambda p: (abs((p.T - at) @ inward).reshape(p.shape[1:]) < 0.05) & (np.linalg.norm(p - at[:, None], axis=0) < 14)
        return m.hood(not relay, not relay), held, [
            ("pulling down on the front edge", 10, (0, 0, -1), lambda p: (p[1] < 0.01) & (p[2] < 6)),
            ("hanging from the tray screws", 10, (0, 0, -1), boss),
            *switches,
            ("pushing on one side", 10, (1, 0, 0), side),
            ("pulling down on the float cable", 5, (0, 0, -1), ring("FLOAT")),
            ("pushing up under one leg", 5, (0, 0, 1), foot),
            ("pushing on the power switch", 5, tuple(inward), power)]
    held = lambda p: (lambda q: np.any([(q[2] < 0.01) & (np.hypot(q[0] - x, q[1] - y) < 2.9)
                                        for x, y in m.corners()], axis=0))(untilt(p))
    up = (0, math.sin(a), math.cos(a))
    spot = lambda x, y, r: (lambda p: (lambda q: (q[2] < 0.01) & (np.hypot(q[0] - x, q[1] - y) < r))(untilt(p)))
    loads = [("pushing up on the middle of the floor", 10, up, spot(m.WIDTH / 2, 62, 15)),
             ("pushing up on the front edge", 5, up, spot(m.WIDTH / 2, 8, 12)),
             ("pushing up on the back edge", 5, up, spot(m.WIDTH / 2, m.back_y() - 14, 10))]
    if relay:
        loads.append(("pushing the relay socket's upright back", 5, (0, math.cos(a), -math.sin(a)),
                      lambda p: (lambda q: (abs(q[1] - m.SOCKET_BACK - 0.3) < 0.05) & (q[2] > 18))(untilt(p))))
    return m.tray(relay), held, loads


def analyse(name):
    shape, held, loads = cases(name)
    mesh = mesh_of(shape)
    basis = Basis(mesh, ElementVector(ElementTetP2()), intorder=2)
    lam, mu = lame_parameters(E_PETG, POISSON)
    K = asm(linear_elasticity(lam, mu), basis)
    fixed = basis.get_dofs(mesh.facets_satisfying(held, boundaries_only=True))
    a = math.radians(m.ANGLE)
    layer = np.array([0, math.sin(a), math.cos(a)])               # across the layers: both parts print on a sloped face
    pts = basis.global_coordinates().value                        # 3 x elements x points
    held_pts = mesh.p[:, np.unique(mesh.facets[:, mesh.facets_satisfying(held, boundaries_only=True)])]
    flat = pts.reshape(3, -1)
    free = (cKDTree(held_pts.T).query(flat.T)[0] > 2.0)
    rows = [f"{name}: {mesh.t.shape[1]} elements"]
    F = []
    for label, kg, direction, where in loads:
        facets = mesh.facets_satisfying(where, boundaries_only=True)
        assert len(facets), label
        fb = FacetBasis(mesh, basis.elem, facets=facets, intorder=2)
        d = np.array(direction, dtype=float)
        f = asm(LinearForm(lambda v, w: sum(d[i] * v[i] for i in range(3))), fb)
        F.append(f * kg * KG / fb.dx.sum())
    free_dofs = np.setdiff1d(np.arange(basis.N), fixed.all())
    U = np.zeros((basis.N, len(F)))
    A = K[free_dofs][:, free_dofs].tocsr()
    A.sort_indices()
    U[free_dofs] = pypardiso.spsolve(A, np.array(F).T[free_dofs])
    for (label, kg, _, _), u in zip(loads, U.T):
        g = basis.interpolate(u).grad
        e = (g + np.swapaxes(g, 0, 1)) / 2
        s = 2 * mu * e + lam * np.trace(e) * np.eye(3)[:, :, None, None]
        s = np.moveaxis(s.reshape(3, 3, -1), -1, 0)[free]
        top = np.linalg.eigvalsh(s)[:, -1]
        across = np.einsum("i,nij,j->n", layer, s, layer)
        at = flat[:, free][:, top.argmax()]
        move = np.linalg.norm(u[basis.nodal_dofs], axis=0).max()
        rows.append(f"  {kg:2d} kg {label:42s} tension {np.sort(top)[-5]:5.1f} MPa at ({at[0]:.0f}, {at[1]:.0f}, {at[2]:.0f}), "
                    f"across layers {np.sort(across)[-5]:5.1f} MPa, movement {move:.1f} mm")
    return "\n".join(rows)


if __name__ == "__main__":
    names = sys.argv[1:] or ["relay-hood", "arduino-hood", "relay-tray", "arduino-tray"]
    with ProcessPoolExecutor(max_workers=2) as pool:
        for text in pool.map(analyse, names):
            print(text, flush=True)
