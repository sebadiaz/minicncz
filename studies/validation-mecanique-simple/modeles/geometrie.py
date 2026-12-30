#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""simple.scad -> .csg (OpenSCAD) -> solide exact (OCC, dans Gmsh) -> maillage quadratique. Aucune cote n'est recopiee a la main.
Deux simplifications : fentes en arc dessinees d'un trait au lieu de segments de 5 degres ; voiles du chariot deja scies."""
import math
import re
import subprocess
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
CACHE = ICI.parent/"cache"
PIECES = ("bout_moteur", "bout_palier", "chariot", "colonne", "berceau", "corps_broche", "support_outil", "collier_outil", "bague_reduction", "porte_barreau")


VARIANTE = {}                                 # piece -> [(texte de simple.scad, texte corrige)] : essais de corrections.py, sans toucher au dessin


def csg(piece):
    CACHE.mkdir(exist_ok=True)
    s = (RACINE/"cad/simple/simple.scad").read_text()
    s, n = re.subn(r"module arc\(.*\n", "module arc(r, l, a0, a1, h) { rotate([0,0,a0]) rotate_extrude(angle=a1-a0,$fn=72) translate([r-l/2,0]) square([l,h]); "
                   "for (a=[a0,a1]) rotate(a) translate([r,0,0]) cylinder(d=l,h=h); }\n", s)
    s, m = re.subn(r'if \(f == "chariot"\) chariot\(\);', 'if (f == "chariot") chariot_plein();', s)
    assert n == 1 and m == 1
    for a, b in VARIANTE.get(piece, ()):
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    nom = piece+("_var" if piece in VARIANTE else "")
    t = CACHE/f"{nom}.scad"
    t.write_text(s)
    subprocess.run(["openscad", "-q", "-o", str(CACHE/f"{nom}.csg"), "-D", f'piece="{piece}"', "-D", 'sens="natif"', str(t)], check=True)
    return (CACHE/f"{nom}.csg").read_text()


def arbre(txt):
    """Analyse le format csg en arbre (nom, arguments, enfants)."""
    jet = re.compile(r"\s*([a-z_]\w*)\s*\(")
    i = 0

    def liste():
        nonlocal i
        L = []
        while True:
            while i < len(txt) and txt[i] in " \t\r\n;":
                i += 1
            if i >= len(txt) or txt[i] == "}":
                return L
            m = jet.match(txt, i)
            nom, i, d, j = m.group(1), m.end(), 1, m.end()
            while d:
                d += {"(": 1, ")": -1}.get(txt[i], 0)
                i += 1
            args = txt[j:i-1]
            while txt[i] in " \t\r\n":
                i += 1
            enf = []
            if txt[i] == "{":
                i += 1
                enf = liste()
                i += 1
            L.append((nom, args, enf))
    return liste()


def val(args, cle, defaut=None):
    m = re.search(rf"(?<![\w$]){re.escape(cle)}\s*=\s*(\[[^=]*\]|[^,\)]+)", args)
    return defaut if not m else eval(m.group(1), {"true": True, "false": False, "undef": None})


def mat(args):
    return np.array(eval(args, {}), float)


def solide(occ, noeud, M, plan=False):
    """Rend une liste de (dim, tag). M : matrice 4x4 cumulee, appliquee aux primitives."""
    nom, a, enf = noeud
    if nom in ("group", "union", "color", "render"):
        L = [t for e in enf for t in solide(occ, e, M, plan)]
        return occ.fuse(L[:1], L[1:])[0] if nom == "union" and len(L) > 1 else L
    if nom == "multmatrix":
        return [t for e in enf for t in solide(occ, e, M@mat(a), plan)]
    if nom == "difference":
        A = [t for e in enf[:1] for t in solide(occ, e, M)]
        B = [t for e in enf[1:] for t in solide(occ, e, M)]
        A = occ.fuse(A[:1], A[1:])[0] if len(A) > 1 else A
        return occ.cut(A, B)[0] if B and A else A

    def pose(L):
        occ.affineTransform(L, list(M[:3].flatten())+[0, 0, 0, 1])
        return L
    if nom == "cube":
        s = val(a, "size")
        s = [s]*3 if not isinstance(s, list) else s
        return pose([(3, occ.addBox(0, 0, 0, *s))])
    if nom == "cylinder":
        h, r, n = val(a, "h"), val(a, "r1"), val(a, "$fn") or int(re.search(r"\$fn = (\d+)", a).group(1))
        assert abs(r-val(a, "r2")) < 1e-9 and not val(a, "center")
        n = int(re.search(r"\$fn = (\d+)", a).group(1))
        if n == 6:
            return pose(prisme(occ, [(r*math.cos(k*math.pi/3), r*math.sin(k*math.pi/3)) for k in range(6)], h))
        return pose([(3, occ.addCylinder(0, 0, 0, 0, 0, h, r))])
    if nom == "linear_extrude":
        h = val(a, "height")
        return [t for e in enf for t in solide2d(occ, e, np.eye(4), h, pose)]
    if nom == "rotate_extrude":
        ang = math.radians(val(a, "angle"))
        (n1, a1, e1), = [x for x in enf]
        T = mat(a1)
        l, hh = val(e1[0][1], "size")
        return pose([(3, t) for t in [secteur(occ, T[0, 3], T[0, 3]+l, hh, ang)]])
    if nom == "hull":
        P = np.array([p for e in enf for p in points(e, M)])
        return polyedre(occ, P)
    raise ValueError(nom)


def secteur(occ, r0, r1, h, ang):
    """Fente en arc : grand cylindre partiel moins petit."""
    a, b = occ.addCylinder(0, 0, 0, 0, 0, h, r1, angle=ang), occ.addCylinder(0, 0, 0, 0, 0, h, r0, angle=ang)
    return occ.cut([(3, a)], [(3, b)])[0][0][1]


def prisme(occ, pts, h):
    p = [occ.addPoint(x, y, 0) for x, y in pts]
    l = [occ.addLine(p[i], p[(i+1) % len(p)]) for i in range(len(p))]
    f = occ.addPlaneSurface([occ.addCurveLoop(l)])
    return [t for t in occ.extrude([(2, f)], 0, 0, h) if t[0] == 3]


def solide2d(occ, noeud, T, h, pose):
    nom, a, enf = noeud
    if nom == "group":
        return [t for e in enf for t in solide2d(occ, e, T, h, pose)]
    if nom == "multmatrix":
        return [t for e in enf for t in solide2d(occ, e, T@mat(a), h, pose)]
    if nom == "offset":                                   # rectangle arrondi
        r = val(a, "r")
        L = []
        for n, b, _ in enf:
            assert n == "square"
            w, d = val(b, "size")
            f = occ.addRectangle(T[0, 3]-r, T[1, 3]-r, 0, w+2*r, d+2*r, roundedRadius=r)
            L += [t for t in occ.extrude([(2, f)], 0, 0, h) if t[0] == 3]
        return pose(L)
    if nom == "square":
        w, d = val(a, "size")
        return pose([(3, occ.addBox(T[0, 3], T[1, 3], 0, w, d, h))])
    if nom == "polygon":
        return pose(prisme(occ, [tuple((T@np.array([*q, 0, 1]))[:2]) for q in val(a, "points")], h))
    if nom == "hull":
        P = np.array([p[:2] for e in enf for p in points(e, T)])
        return pose(prisme(occ, [tuple(P[i]) for i in ConvexHull(P).vertices], h))
    raise ValueError(nom)


def points(noeud, M):
    """Sommets d'une primitive, pour une enveloppe convexe."""
    nom, a, enf = noeud
    if nom in ("group", "union"):
        return [p for e in enf for p in points(e, M)]
    if nom == "multmatrix":
        return [p for e in enf for p in points(e, M@mat(a))]
    if nom == "linear_extrude":
        h = val(a, "height")
        return [p for e in enf for z in (0, h) for p in points(e, M@np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, z], [0, 0, 0, 1.]]))]
    if nom == "offset":
        r, n = val(a, "r"), 24
        Q = [q for e in enf for q in points(e, np.eye(4))]
        return [tuple((M@np.array([q[0]+r*math.cos(2*math.pi*k/n), q[1]+r*math.sin(2*math.pi*k/n), q[2], 1]))[:3]) for q in Q for k in range(n)]
    if nom in ("cube", "square"):
        s = list(val(a, "size"))+([0] if nom == "square" else [])
        return [tuple((M@np.array([x, y, z, 1]))[:3]) for x in (0, s[0]) for y in (0, s[1]) for z in (0, s[2])]
    if nom in ("cylinder", "circle"):
        n = int(re.search(r"\$fn = (\d+)", a).group(1))
        r = val(a, "r1") if nom == "cylinder" else val(a, "r")
        Z = (0, val(a, "h")) if nom == "cylinder" else (0,)
        return [tuple((M@np.array([r*math.cos(2*math.pi*k/n), r*math.sin(2*math.pi*k/n), z, 1]))[:3]) for k in range(n) for z in Z]
    raise ValueError(nom)


def polyedre(occ, P):
    """Enveloppe convexe 3D : facettes coplanaires regroupees en polygones."""
    P = np.unique(P.round(6), axis=0)
    H = ConvexHull(P)
    G = {}
    for s, e in zip(H.simplices, H.equations):
        for k in G:
            if np.allclose(k, e, atol=1e-5):
                G[k].update(s)
                break
        else:
            G[tuple(e)] = set(s)
    pt, li, F = {}, {}, []
    for e, S in G.items():
        S = np.array(sorted(S))
        n = np.array(e[:3])
        u = np.cross(n, [1, 0, 0] if abs(n[0]) < .9 else [0, 1, 0])
        u /= np.linalg.norm(u)
        Q = np.c_[P[S]@u, P[S]@np.cross(n, u)]
        o = S[ConvexHull(Q).vertices]
        b = []
        for i, j in zip(o, np.roll(o, -1)):
            for k in (i, j):
                if k not in pt:
                    pt[k] = occ.addPoint(*P[k])
            if (j, i) in li:
                b.append(-li[(j, i)])
            else:
                li[(i, j)] = li.get((i, j)) or occ.addLine(pt[i], pt[j])
                b.append(li[(i, j)])
        F.append(occ.addPlaneSurface([occ.addCurveLoop(b)]))
    return [(3, occ.addVolume([occ.addSurfaceLoop(F)]))]


def maille(piece, h, ordre=2, fin=None, sortie=None, cercles=(), rects=(), courbure=10):
    """cercles, rects : contours d'appui graves sur la peau, pour que le maillage les suive. Rend (noeuds, tetraedres a 10 noeuds ordre CalculiX, triangles de peau a 6 noeuds, volume CAO)."""
    import gmsh
    A = arbre(csg(piece)) if piece != "planche" else [("cube", "size = [400, 420, 18], center = false", [])]
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        occ = gmsh.model.occ
        L = [t for n in A for t in solide(occ, n, np.eye(4))]
        if len(L) > 1:
            L = occ.fuse(L[:1], L[1:])[0]
        C = []
        for c, axe, r in cercles:
            C.append((1, occ.addCircle(*c, r, zAxis=[float(i == axe) for i in range(3)])))
        for x, lo, hi in rects:                                 # rectangle dans un plan x = constante
            p = [occ.addPoint(x, y, z) for y, z in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))]
            C += [(1, occ.addLine(p[i], p[(i+1) % 4])) for i in range(4)]
        if C:
            occ.fragment(L, C)
            occ.synchronize()
            peau = {a for v in gmsh.model.getEntities(3) for f in gmsh.model.getBoundary([v], False, False) for a in [e[1] for e in gmsh.model.getBoundary([f], False, False)]}
            occ.remove([e for e in gmsh.model.getEntities(1) if e[1] not in peau], recursive=True)       # bouts de cercle hors matiere
        occ.synchronize()
        V = [t for t in gmsh.model.getEntities(3)]
        vol = sum(occ.getMass(*t) for t in V)
        assert len(V) == 1, f"{piece} : {len(V)} volumes"
        for k, v in (("Mesh.MeshSizeMin", fin or h/3), ("Mesh.MeshSizeMax", h), ("Mesh.MeshSizeFromCurvature", courbure), ("Mesh.MeshSizeExtendFromBoundary", 1),
                     ("Mesh.Algorithm3D", 1), ("Mesh.Optimize", 1), ("Mesh.ElementOrder", ordre), ("Mesh.SecondOrderLinear", 1)):
            gmsh.option.setNumber(k, v)
        gmsh.model.mesh.generate(3)
        t, x, _ = gmsh.model.mesh.getNodes()
        ix = np.zeros(int(t.max())+1, int)
        ix[t.astype(int)] = np.arange(len(t))
        e = gmsh.model.mesh.getElementsByType(11)[1].reshape(-1, 10).astype(int)
        f = gmsh.model.mesh.getElementsByType(9)[1].reshape(-1, 6).astype(int)
        q = gmsh.model.mesh.getElementQualities(gmsh.model.mesh.getElementsByType(11)[0], "minSJ")
        if sortie:
            gmsh.write(str(sortie))
        e = ix[e][:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]       # ordre C3D10 de CalculiX
        return x.reshape(-1, 3), e, ix[f], vol, float(q.min())
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    import sys
    import time
    import trimesh
    for p in sys.argv[2:] or PIECES:
        t0 = time.time()
        X, E, F, vol, q = maille(p, float(sys.argv[1]) if len(sys.argv) > 1 else 8)
        ref = trimesh.load(RACINE/f"cad/simple/stl/{p}.stl").volume
        print(f"{p:16} {len(X):7} noeuds {len(E):7} C3D10  volume {vol/1e3:7.1f} cm3, STL {ref/1e3:7.1f}  qualite mini {q:.2f}  {time.time()-t0:.0f} s", flush=True)
