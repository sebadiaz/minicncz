#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Assemblage 3D complet, pose par pose : distances entre volumes non lies, angles des embouts.
Moteurs, broches, mandrin, vis, colonnes : volumes enveloppes (HYPOTHESES)."""
import sys
from pathlib import Path
import fcl
import numpy as np
import trimesh
sys.dont_write_bytecode = True
ICI = Path(__file__).parent; CAO = ICI.parents[1]/"cad"/"machine"
sys.path.insert(0, str(CAO))
import machine as mc            # noqa: E402
import geometrie as G           # noqa: E402
import pieces                   # noqa: E402

MAILLES = {f.stem: trimesh.load(f) for f in CAO.glob("*.stl")}
BA = pieces.b_optimaux()
A, B = G.points(mc.GEO)
NOEUDS = True                 # False pendant le choix des tubes (les noeuds en dependent)


def T(R, p):
    m = np.eye(4); m[:3, :3] = R; m[:3, 3] = p; return m


def cyl(p0, p1, r):
    return trimesh.creation.cylinder(radius=r, segment=[p0, p1], sections=20)


def bvh(m):
    b = fcl.BVHModel(); b.beginModel(len(m.vertices), len(m.faces)); b.addSubModel(m.vertices, m.faces); b.endModel()
    return fcl.CollisionObject(b, fcl.Transform()), m.bounds


def module(nom, T0, W, p, R, col_l):
    """Liste (nom, maillage monde, lies) d'un module."""
    obj = []
    ajoute = lambda n, m, M: obj.append((nom+n, m.copy().apply_transform(T(W, T0) @ M)))
    P, u, q = G.resout(mc.GEO, R, p)
    ajoute("plat", MAILLES["plateforme"], T(R, p))
    if nom == "O:":
        ajoute("tete", MAILLES["tete_outil"], T(R, p+R @ [0, 0, 7]))
        ajoute("broche", cyl([0, 0, 13], [0, 0, 80], 21), T(R, p))
        ajoute("outil", cyl([0, 0, 80], [0, 0, mc.H-1], 8), T(R, p))
    else:
        ajoute("tete", MAILLES["tete_piece"], T(R, p+R @ [0, 0, 7]))
        ajoute("broche", cyl([0, 0, 57], [0, 0, 92], 17), T(R, p))
        ajoute("outil", cyl([0, 0, 92], [0, 0, mc.H-1], 15), T(R, p))
        mot = trimesh.creation.box((42, 42, 40), T(np.eye(3), pieces.MOTEUR_C+[0, 0, 47]))
        ajoute("moteurC", mot, T(R, p))
    ang = []
    rc = mc.GEO[1]+mc.DESSIN["deport"]
    for i in range(6):
        t = np.arctan2(B[i, 1], B[i, 0]); c = np.array([rc*np.cos(t), rc*np.sin(t), 0])
        Q = np.array([[-np.cos(t), -np.sin(t), 0], [np.sin(t), -np.cos(t), 0], [0, 0, 1]])
        base = np.array([B[i, 0], B[i, 1], q[i]])
        ajoute(f"chariot{i}", MAILLES[f"chariot_{i}"], T(Q.T, c+[0, 0, q[i]]))
        # chape : x = normale de la face, y = boulon perpendiculaire a la tige
        az = np.radians((90, 210, 330)[i//2]); e = np.array([np.cos(az), np.sin(az), 0]); tg = np.array([-e[1], e[0], 0])
        ul = R.T @ u[i]
        a = np.arctan(-(ul @ tg)/ul[2])
        y = np.cos(a)*tg + np.sin(a)*np.array([0, 0, 1.0]); z = np.cross(e, y)
        Pl = A[i]
        ajoute(f"chape{i}", MAILLES["chape"], T(R, p) @ T(np.column_stack([e, y, z]), Pl))
        d = u[i]; L = mc.GEO[2]
        ajoute(f"tige{i}", cyl(base+22*d, base+(L-22)*d, 5), np.eye(4))
        bb = Q.T @ BA[i][0]
        ajoute(f"oeilB{i}", trimesh.util.concatenate([cyl(base-4.5*bb, base+4.5*bb, 10), cyl(base+9*d, base+22*d, 6)]), np.eye(4))
        yw = R @ y
        ajoute(f"oeilH{i}", trimesh.util.concatenate([cyl(P[i]-4.5*yw, P[i]+4.5*yw, 9.8), cyl(P[i]-22*d, P[i]-9*d, 6)]), np.eye(4))
        ang.append((np.degrees(np.arcsin(abs(u[i] @ bb))), abs(np.degrees(a))))
        v = Q.T @ [pieces.VIS[0], pieces.VIS[1]*pieces.cote_vis(i), 0]
        ajoute(f"chariot{i}", cyl(c+v+[0, 0, q[i]+12], c+v+[0, 0, q[i]+17], 11), np.eye(4))
        ajoute(f"vis{i}", cyl(c+v, c+v+[0, 0, col_l], 4), np.eye(4))
        ajoute(f"moteurZ{i}", trimesh.creation.box((42, 42, 40), T(np.eye(3), [0, 0, -20])), T(Q.T, c+v))
        ajoute(f"colonne{i}", trimesh.creation.box((30, 30, col_l), T(np.eye(3), [0, 0, col_l/2])), T(Q.T, c))
        m = 0 if nom == "P:" else 1
        if NOEUDS:
            ajoute(f"piedB{i}", MAILLES[pieces.nom_noeud((m, i, 0))], T(Q.T, c))
            ajoute(f"piedH{i}", MAILLES[pieces.nom_noeud((m, i, 1))], T(Q.T, c+[0, 0, col_l-30]))
    anneau = trimesh.creation.annulus(r_min=rc-20, r_max=rc+20, height=18, sections=6)
    ajoute("socle", anneau, T(np.eye(3), [0, 0, -9]))
    return obj, ang


def lies(a, b):
    """Paires en contact par construction."""
    if "T:" in (a[:2], b[:2]):                       # un tube ne touche que ses deux noeuds
        if a[:2] == b[:2]:
            return False
        tube, autre = (a, b) if a[:2] == "T:" else (b, a)
        bouts = mc.DESSIN["entretoises"][int(tube[6:])]
        return autre in {f"{'PO'[m]}:pied{'BH'[h]}{i}" for m, i, h in bouts}
    if a[:2] != b[:2]:
        return False
    x, y = a[2:], b[2:]
    ind = lambda s: s[-1] if s[-1].isdigit() else ""
    typ = lambda s: s.rstrip("012345")
    t = {typ(x), typ(y)}; meme = ind(x) == ind(y)
    if t <= {"plat", "tete", "broche", "outil", "moteurC"}:
        return True
    if t == {"plat", "chape"}:
        return True
    if t <= {"colonne", "piedB", "piedH", "vis", "moteurZ"} and meme:
        return True
    if "socle" in t and t <= {"colonne", "piedB", "vis", "socle"}:
        return True
    if meme and (t <= {"chariot", "colonne", "vis", "oeilB"} or t <= {"tige", "oeilB", "oeilH"} or t <= {"chape", "oeilH", "tige"}):
        return True
    if t == {"oeilB", "tige"} or t == {"oeilH", "tige"}:
        return meme
    return False


def poses(gammas=range(0, 91, 15)):
    for g in gammas:
        for dx in (-15, 0, 15):
            for dy in (-10, 0, 10):
                yield (g, dx, dy), *mc.pose_machine(g, dx, dy)


def tubes():
    """Tubes 20x20 de la cage (volume cylindrique Ø24), entre les fonds de douille."""
    pts, dirs = mc.noeuds_cage(), pieces.directions_cage()
    out = []
    for n, (a, b) in enumerate(mc.DESSIN["entretoises"]):
        d = pts[b]-pts[a]; d /= np.linalg.norm(d)
        out.append((f"T:tube{n}", cyl(pts[a]+d*(pieces.depart_douille(dirs[a])+4),
                                      pts[b]-d*(pieces.depart_douille(dirs[b])+4), 12)))
    return out


def longueurs_tubes():
    return [float(np.linalg.norm(m.bounding_box_oriented.extents.max())) for _, m in tubes()]


def analyse(seuil=2.0, col_l=None, verbeux=False, **kw):
    col_l = col_l or mc.COL_L
    pire, angles, qs, hits = {}, np.zeros(2), [], {}
    for cle, pP, R, T0, W, pO in poses(**kw):
        oP, aP = module("P:", np.zeros(3), np.eye(3), pP, R, col_l)
        oO, aO = module("O:", T0, W, pO, R, col_l)
        angles = np.maximum(angles, np.max(aP+aO, axis=0))
        qs += list(G.resout(mc.GEO, R, pP)[2]) + list(G.resout(mc.GEO, R, pO)[2])
        objs = [(n, *bvh(m)) for n, m in oP+oO+tubes()]
        lo = np.array([o[2][0] for o in objs]); hi = np.array([o[2][1] for o in objs])
        gap = np.maximum(0, np.maximum(lo[:, None]-hi[None], lo[None]-hi[:, None]))
        proches = np.argwhere(np.triu(np.sqrt((gap**2).sum(-1)) < seuil, 1))
        for i, j in proches:
            a, b = objs[i][0], objs[j][0]
            if lies(a, b) or {a, b} == {"O:outil", "P:outil"}:
                continue
            d = fcl.distance(objs[i][1], objs[j][1], fcl.DistanceRequest(), fcl.DistanceResult())
            if d < seuil:
                k = tuple(sorted((a.rstrip("012345"), b.rstrip("012345"))))
                hits.setdefault(k, set()).add(cle)
                pire[k] = min(pire.get(k, 9), d)
    return hits, pire, angles, (min(qs), max(qs))


def rapport(res):
    hits, pire, ang, q = res
    print(f"glissieres q : {q[0]:.0f} a {q[1]:.0f} mm ; embout chariot {ang[0]:.1f} deg ; rotation chape {ang[1]:.1f} deg")
    print(f"paires a moins de 2 mm : {len(hits)}")
    for k, v in sorted(hits.items(), key=lambda t: -len(t[1])):
        g = sorted({c[0] for c in v})
        print(f"  {k[0]:16s} {k[1]:16s} d_min {max(pire[k], 0):4.1f}  poses {len(v):2d}  gamma {g}")


if __name__ == "__main__":
    rapport(analyse())
