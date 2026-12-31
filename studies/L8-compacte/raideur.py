#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Fleche relative outil/piece : chaine en serie. Chaque element deformable a une souplesse 6x6 en un point ;
on la ramene au point de coupe et on additionne. Pieces imprimees : elements finis CalculiX.
Raideurs de composants = HYPOTHESES. Jeux, fluage, vibrations et vis d'assemblage NON comptes."""
import os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
import gmsh
sys.dont_write_bytecode = True
import assemblage as A            # noqa: E402
M = A.M
occ = M.occ
MAILLE, COURBURE = 6.0, 10
F, E_PLA = 30.0, dict(bas=1600.0, moyen=2500.0, haut=3500.0)


def fem(nom, forme, fixe, charge, ref, h=MAILLE):
    """Souplesse 6x6 (mm/N, rad) au point ref, E = 2500 MPa. fixe/charge(type, bbox, centre) -> bool."""
    gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 0)
    forme(); occ.synchronize()
    assert len(gmsh.model.getEntities(3)) == 1, (nom, "plusieurs solides")
    fx, ch = [], []
    for d, t in gmsh.model.getEntities(2):
        args = (gmsh.model.getType(2, t), np.array(gmsh.model.getBoundingBox(2, t)), np.array(occ.getCenterOfMass(2, t)))
        if fixe(*args):
            fx.append(t)
        elif charge(*args):
            ch.append(t)
    aire = lambda ts: sum(occ.getMass(2, t) for t in ts)
    print(f"  {nom:16s} h={h} faces fixees {len(fx):2d} ({aire(fx):6.0f} mm2), chargees {len(ch):2d} ({aire(ch):6.0f} mm2)")
    assert fx and ch, nom
    gmsh.option.setNumber("Mesh.MeshSizeMax", h); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", COURBURE)
    gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
    gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes(); noeuds = dict(zip(tags.astype(int), xyz.reshape(-1, 3)))
    _, et, en = gmsh.model.mesh.getElements(3)
    elems = [(int(e), [int(v) for v in n[[0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]]) for e, n in zip(et[0], en[0].reshape(-1, 10))]
    ens = lambda ts: sorted({int(v) for t in ts for v in gmsh.model.mesh.getNodes(2, t, includeBoundary=True)[0]})
    nf, nc = ens(fx), ens(ch)
    gmsh.finalize()
    print(f"    {len(noeuds)} noeuds", flush=True)
    r = max(noeuds)+1
    lignes = lambda ns: [",".join(map(str, ns[i:i+12])) for i in range(0, len(ns), 12)]
    L = ["*NODE"] + [f"{i},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}" for i, p in noeuds.items()]
    L += [f"{r},{ref[0]},{ref[1]},{ref[2]}", f"{r+1},{ref[0]},{ref[1]},{ref[2]}",
          "*ELEMENT, TYPE=C3D10, ELSET=P"] + [f"{e},"+",".join(map(str, n)) for e, n in elems]
    L += ["*NSET, NSET=FIXE"] + lignes(nf) + ["*NSET, NSET=CHARGE"] + lignes(nc)
    L += [f"*RIGID BODY, NSET=CHARGE, REF NODE={r}, ROT NODE={r+1}", "*NSET, NSET=REF", f"{r},{r+1}",
          "*MATERIAL, NAME=PLA", "*ELASTIC", f"{E_PLA['moyen']},0.35", "*SOLID SECTION, ELSET=P, MATERIAL=PLA"]
    for k in range(6):
        L += ["*STEP", "*STATIC", "*BOUNDARY", "FIXE,1,3", "*CLOAD, OP=NEW",
              f"{r + (k >= 3)},{k % 3 + 1},{1.0 if k < 3 else 1000.0}", "*NODE PRINT, NSET=REF", "U", "*END STEP"]
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp)/"j.inp").write_text("\n".join(L)+"\n")
        p = subprocess.run(["ccx", "j"], cwd=tmp, capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS="4"))
        assert "Job finished" in p.stdout, p.stdout[-1500:]
        dat = (Path(tmp)/"j.dat").read_text()
    C = np.zeros((6, 6))
    for k, bloc in enumerate(dat.split("displacements")[1:]):
        lg = [l.split() for l in bloc.splitlines()[1:] if l.strip()][:2]
        U = {int(l[0]): np.array(l[1:4], float) for l in lg}
        C[:, k] = np.r_[U[r], U[r+1]] / (1.0 if k < 3 else 1000.0)
    d = np.sqrt(np.abs(np.diag(C)))                     # ecart de reciprocite, rapporte aux termes diagonaux
    asym = np.max(np.abs(C-C.T)/np.outer(d, d))
    assert asym < 0.02, (nom, "non symetrique", asym, C)
    return (C+C.T)/2


cyl_r = lambda r, cond=lambda c: True: (lambda ty, bb, c: ty == "Cylinder" and abs(max(bb[3:]-bb[:3]-0)-0) >= 0 and
                                        sorted(bb[3:]-bb[:3])[1] > 2*r-0.6 and sorted(bb[3:]-bb[:3])[1] < 2*r+0.6 and cond(c))
plan = lambda i, v, cond=lambda c: True: (lambda ty, bb, c: ty == "Plane" and abs(bb[i]-v) < 1e-3 and abs(bb[i+3]-v) < 1e-3 and cond(c))


def pieces_fem():
    z, zo = M.ZP, M.ZO
    P = M.pieces()
    out = {}

    def support():
        o = M.table_x(); a = M.montant(-1); b = M.montant(1)
        return occ.fuse(o, a+b)[0]
    out["support_berceau"] = (fem("support_berceau", support, plan(2, 23.0), cyl_r(21.15, lambda c: c[2] > z-20), (0, 0, z)), (0, 0, z))
    def berceau():
        o = M.berceau(); a = M.tourillon_avant()                  # collage suppose parfait
        return occ.fuse(o, a)[0]
    out["berceau"] = (fem("berceau", berceau, cyl_r(15, lambda c: abs(c[1]) > 47), cyl_r(20.15), (0, 0, z-60)), (0, 0, z-60))

    def fourreau(ty, bb, c):                     # faces interieures du fourreau de colonne
        return (ty == "Plane" and bb[0] > -40.3 and bb[3] < 40.3 and bb[1] > 114.7 and bb[4] < 155.3
                and 34.9 < c[2] < 64)
    out["table_y"] = (fem("table_y", M.table_y, plan(2, 13.0), fourreau, (0, 135, 50)), (0, 135, 50))
    def chariot():
        o = M.chariot_z(); patins = [M.box(sx-13.5, 102, zo+dz-22.5, sx+13.5, 103, zo+dz+22.5) for sx in (-25, 25) for dz in getattr(M, "DZ_PATIN", (-24, 40))]
        return occ.fuse(o, patins)[0]
    out["chariot_z"] = (fem("chariot_z", chariot, plan(1, 103.0), lambda ty, bb, c: cyl_r(21.15, lambda c: c[1] < 56)(ty, bb, c) or
                            cyl_r(getattr(M, "R_AR_BO", 21.15), lambda c: 80 < c[1] < 96)(ty, bb, c), (0, 70, zo)), (0, 70, zo))
    def portees(ty, bb, c):
        return (cyl_r(15, lambda c: 45 < c[1] < 57)(ty, bb, c)
                or cyl_r(getattr(M, "R_AR_TETE", 15), lambda c: 80 < c[1] < 95)(ty, bb, c))
    out["tete"] = (fem("tete", M.tete, portees, cyl_r(20.15), (0, 0, zo+5)), (0, 0, zo+5))
    return out


def vers(C6, ref, P):
    r = P-ref
    S = np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])
    J = np.hstack([np.eye(3), -S])
    return J @ C6 @ J.T


def tourne(C6, R):
    T = np.zeros((6, 6)); T[:3, :3] = R; T[3:, 3:] = R
    return T @ C6 @ T.T


def ressorts(ref, liaisons):
    """liaisons : (position, raideurs de translation (3), de rotation (3))."""
    K = np.zeros((6, 6))
    for pos, kt, kr in liaisons:
        r = np.array(pos, float)-ref
        S = np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])
        J = np.hstack([np.eye(3), -S])
        K += J.T @ np.diag(kt) @ J
        K[3:, 3:] += np.diag(kr)
    return np.linalg.inv(K)


def poutre(a, b, E, G, Iv, Iw, J, aire, haut):
    """Souplesse 6x6 au bout b d'une console encastree en a. haut : direction de la section liee a Iv."""
    d = b-a; L = np.linalg.norm(d); e1 = d/L
    e2 = np.array(haut, float); e2 -= (e2 @ e1)*e1; e2 /= np.linalg.norm(e2); e3 = np.cross(e1, e2)
    C = np.zeros((6, 6))
    C[0, 0] = L/(E*aire); C[3, 3] = L/(G*J)
    for u, th, I, s in ((1, 5, Iv, 1), (2, 4, Iw, -1)):       # fleche suivant e2 (I=Iv), e3 (I=Iw)
        C[u, u] = L**3/(3*E*I); C[th, th] = L/(E*I); C[u, th] = C[th, u] = s*L**2/(2*E*I)
    T = np.zeros((6, 6)); R = np.column_stack([e1, e2, e3]); T[:3, :3] = R; T[3:, 3:] = R
    return T @ C @ T.T


def chaine(fe, niveau, bp, bo, q):
    """Liste (nom, souplesse 3x3 au point de coupe) pour une pose."""
    kc, kv, kb, kbr, kbl, kpied = dict(bas=(2e4, 5e3, 8e3, 5e3, 4e6, 2e7), moyen=(5e4, 1e4, 2e4, 1e4, 1.2e7, 5e7),
                                        haut=(1e5, 2.5e4, 4e4, 2.5e4, 3e7, 2e8))[niveau]
    e = E_PLA["moyen"]/E_PLA[niveau]
    x, y, z = A.axes(bp, bo, q)
    zp, zo = M.ZP, M.ZO
    X, Y, Z = np.array([x, 0, 0.]), np.array([0, y, 0.]), np.array([0, y, z])
    P = X + [0, 0, zp] + A.Ry(bp) @ q
    out = []
    add = lambda n, C6, ref: out.append((n, vers(C6, ref, P)))
    mm = 1e9

    def axe(nom, patins, i, vis, ref):
        kt = [kc]*3; kt[i] = 1e-3
        l = [(p, kt, [5e6]*3) for p in patins]
        kv3 = [1e-3]*3; kv3[i] = kv
        l.append((vis, kv3, [0, 0, 0]))
        add(nom, ressorts(ref, l), ref)

    axe("guidage X + vis", [X+[sx, sy, 18] for sx in (-30, 30) for sy in (-35, 35)], 0, X+[0, 0, 22], X+[0, 0, 23])
    C6, ref = fe["support_berceau"]; add("table X + montants", C6*e, X+ref)
    piv = X+[0, 0, zp]
    add("roulements Bp + blocage", ressorts(piv, [(piv+[0, s, 0], [kb]*3, [0, kbl/2, 0]) for s in (-51.5, 51.5)]), piv)
    R = A.Ry(bp)
    C6, ref = fe["berceau"]; add("berceau", tourne(C6*e, R), piv + R @ (np.array(ref)-[0, 0, zp]))
    broche = np.diag([1/kbr]*3+[0]*3)
    add("broche piece", broche, P)
    # embase : de sous les patins Y a sous les patins X
    a, b = np.array([0, 137.5+y, -25]), np.array([x, 0, -25.0])
    Et, Gt = 70e3, 26e3
    add("embase tube 150x50", poutre(a, b, Et, Gt, 5.4e5, 3.2e6, 1.48e6, 1140, (0, 0, 1)), b)
    axe("guidage Y + vis", [Y+[sx, sy, 8] for sx in (-55, 55) for sy in (113.5, 161.5)], 1, Y+[0, 137.5, 12], Y+[0, 137.5, 13])
    C6, ref = fe["table_y"]; add("table Y", C6*e, Y+ref)
    pied = Y+[0, 135, 50]
    add("fixation pied colonne", np.diag([1e-6]*3+[1/kpied]*3), pied)
    haut = Y+[0, 135, zo+z+5]
    add("colonne tube 80x40", poutre(pied, haut, Et, Gt, 1.84e5, 5.6e5, 4.3e5, 670, (0, 1, 0)), haut)
    cz = np.array([0, y+107, zo+z+5])
    axe("guidage Z + vis", [np.array([sx, y+107, zo+z+dz]) for sx in (-25, 25) for dz in getattr(M, "DZ_PATIN", (-24, 40))], 2,
        np.array([62, y+111, zo+z]), cz)
    C6, ref = fe["chariot_z"]; add("chariot Z", C6*e, Z+ref)
    pt = Z+[0, 0, zo]
    add("roulements Bo + blocage", ressorts(pt+[0, 70, 0], [(pt+[0, s, 0], [kb]*3, [0, kbl/2, 0]) for s in (53.5, 86.5)]), pt+[0, 70, 0])
    R = A.Ry(bo)
    C6, ref = fe["tete"]; add("tete", tourne(C6*e, R), pt + R @ (np.array(ref)-[0, 0, zo]))
    add("broche outil", broche, P)
    return out


def fleche(C):
    return np.linalg.eigvalsh(C)[-1]*F*1000


if __name__ == "__main__":
    print("Elements finis des pieces imprimees")
    fe = pieces_fem()
    poses = [(bp, bo, q) for bp, bo, q in A.domaine() if bp in (0, 45, 90) and bo in (-30, 0, 30)]
    print(f"\nPire fleche outil/piece sous {F:.0f} N sur {len(poses)} poses, um")
    pires = {}
    for n in ("bas", "moyen", "haut"):
        v, pose = max(((fleche(sum(c for _, c in chaine(fe, n, *p))), p) for p in poses), key=lambda t: t[0])
        pires[n] = pose
        print(f"  {n:6s} : 30 N {v:6.1f} | 10 N {v/3:5.1f} | 5 N {v/6:5.1f}   (Bp={pose[0]} Bo={pose[1]})")
    el = chaine(fe, "moyen", *pires["moyen"]); ref = fleche(sum(c for _, c in el))
    print(f"\nA la pire pose (moyen, {ref:.0f} um) : gain si l'element etait rigide")
    for nom, c in sorted(el, key=lambda t: fleche(sum(c for n, c in el if n != t[0]))):
        print(f"  {nom:24s} {ref-fleche(sum(c for n, c in el if n != nom)):6.1f}")
