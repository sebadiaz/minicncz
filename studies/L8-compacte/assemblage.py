#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Mouvements et interferences : volume d'intersection de TOUTES les paires de pieces, sans aucune exclusion."""
import sys
from itertools import combinations, product
from pathlib import Path
import numpy as np
import manifold3d as mf
import trimesh
sys.dont_write_bytecode = True
ICI = Path(__file__).parent
sys.path.insert(0, str(ICI.parents[1]/"cad"/"compacte"))
import modele as M  # noqa: E402


def Ry(a):
    a = np.radians(a); return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])


def Rz(a):
    a = np.radians(a); return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.0]])


def autour(R, c):
    T = np.eye(4); T[:3, :3] = R; T[:3, 3] = np.array(c)-R @ c; return T


def trans(v):
    T = np.eye(4); T[:3, 3] = v; return T


def axes(bp, bo, q):
    """Positions X, Y, Z amenant la pointe d'outil sur le point q du repere piece (origine au centre piece)."""
    d = Ry(bp) @ q
    tip = np.array([0, 0, M.ZO]) + Ry(bo) @ [0, 0, -M.LO]
    return tip[0]-d[0], d[1], M.ZP+d[2]-tip[2]           # x (table piece), y et z (cote outil)


def poses(bp, bo, x, y, z, c=0.0, s=0.0):
    """Transformation de chaque corps."""
    X = trans([x, 0, 0]); Y = trans([0, y, 0]); Z = trans([0, y, z])
    B = X @ autour(Ry(bp), [0, 0, M.ZP]); T = Z @ autour(Ry(bo), [0, 0, M.ZO])
    return dict(bati=np.eye(4), X=X, berceau=B, C=B @ autour(Rz(c), [0, 0, 0]), Y=Y, Z=Z, tete=T,
                outil=T @ autour(Rz(s), [0, 0, 0]))


def charge():
    pieces = {}
    for nom, (corps, mat, f) in M.pieces().items():
        v, fa, n = M.maille(f, 6.0, 48)
        t = trimesh.Trimesh(v, fa, process=True); trimesh.repair.fix_normals(t)
        assert n == 1, (nom, f"{n} solides")
        assert t.is_watertight, (nom, "non etanche")
        if mat == "pla":
            assert max(t.extents) <= 140.01, (nom, "trop grand pour la Tronxy", t.extents.round(1))
        man = mf.Manifold(mf.Mesh(np.array(t.vertices, np.float32), np.array(t.faces, np.uint32)))
        assert man.volume() > 0, (nom, man.status())
        pieces[nom] = (corps, mat, t, man)
    return pieces


def interferences(pieces, Ts, seuil=1.0):
    objs = []
    for nom, (corps, _, t, man) in pieces.items():
        T = Ts[corps]; m = man.transform(T[:3].tolist()); b = m.bounding_box()
        objs.append((nom, corps, m, np.array(b[:3]), np.array(b[3:])))
    out = {}
    for a, b in combinations(objs, 2):
        if np.any(a[3] >= b[4]) or np.any(b[3] >= a[4]):
            continue
        v = (a[2] ^ b[2]).volume()
        if v > seuil and {a[0], b[0]} != {"piece", "fraise"}:      # seule exception : la coupe
            out[(a[0], b[0])] = v
    return out


def points():
    """Points de la surface de la piece Ø25 x 15 (tenue par le bas) et leur normale."""
    for y in (-8, 0, 8):
        for x in (-12.5, 0, 12.5):
            yield np.array([x*np.cos(np.arcsin(abs(y)/12.5)), y, 7.5]), np.array([0, 0, 1.0])
        for s, z in product((-1, 1), (0, 7.5)):
            yield np.array([s*np.sqrt(12.5**2-y*y), y, z]), np.array([s*np.sqrt(1-(y/12.5)**2), y/12.5, 0])


def domaine():
    """Poses ou l'outil aborde la surface par l'exterieur (angle normale / axe outil <= 75 deg)."""
    for bp in range(0, 91, 15):
        for bo in (-30, -15, 0, 15, 30):
            for q, n in points():
                if (Ry(bp) @ n) @ (Ry(bo) @ [0, 0, 1]) >= 0.25:
                    yield bp, bo, q


if __name__ == "__main__":
    pieces = charge()
    print(f"{len(pieces)} solides")
    pire, courses, n = {}, [], 0
    for bp, bo, q in domaine():
        x, y, z = axes(bp, bo, q); courses.append((x, y, z)); n += 1
        for k, v in interferences(pieces, poses(bp, bo, x, y, z)).items():
            if v > pire.get(k, (0,))[0]:
                pire[k] = (v, bp, bo, q.tolist())
    c = np.array(courses)
    print(f"{n} poses (Bp 0..90, Bo -30..30, points de surface de la piece, abord <= 75 deg)")
    for i, a in enumerate("XYZ"):
        print(f"  course {a} utilisee : {c[:, i].min():6.1f} a {c[:, i].max():5.1f} mm")
    print(f"paires qui se penetrent (> 1 mm3) : {len(pire)}")
    for k, v in sorted(pire.items(), key=lambda t: -t[1][0]):
        print(f"  {k[0]:20s} {k[1]:20s} {v[0]:8.0f} mm3  Bp={v[1]} Bo={v[2]} q={v[3]}")
