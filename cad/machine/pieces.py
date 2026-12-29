#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Pieces de la machine 2 x 6 tiges (mm). Genere STL + STEP, listes de coupe, et calcule par elements
finis la chape et les chariots. Cotes du commerce = HYPOTHESES a verifier sur pieces recues."""
import json, subprocess, sys, tempfile
from pathlib import Path
import gmsh
import numpy as np

ICI = Path(__file__).parent
ETUDE = ICI.parents[1]/"studies"/"L7-hexapode"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ETUDE))
import geometrie as G                      # noqa: E402
from machine import GEO, DESSIN, DEBORD, H, COL_L, noeuds_cage  # noqa: E402

DEPORT = DESSIN["deport"]                  # axe de colonne -> centre de rotule
FACE_PATIN, FACE_PF = 28.0, 32.0           # face du patin MGN12H ; faces d'appui des chapes (plateforme)
occ = gmsh.model.occ
VIS = (FACE_PATIN+4, 26.0)                 # axe de la vis T8 dans le repere du chariot


# ---------- outils ----------
def box(x0, y0, z0, x1, y1, z1):
    return (3, occ.addBox(x0, y0, z0, x1-x0, y1-y0, z1-z0))


def cyl(p0, p1, r):
    p0 = np.array(p0, float); return (3, occ.addCylinder(*p0, *(np.array(p1, float)-p0), r))


def union(objs):
    return objs if len(objs) == 1 else occ.fuse(objs[:1], objs[1:])[0]


def moins(a, b):
    return occ.cut(a, b)[0]


def b_optimaux():
    """Axe d'alesage de l'embout de chaque chariot, dans le repere du chariot (x vers l'axe machine)."""
    A, B = G.points(GEO); U = [[] for _ in range(6)]
    for R, p in G.poses(True):
        _, u, _ = G.resout(GEO, R, p)
        for i in range(6):
            U[i].append(u[i])
    out = []
    for i in range(6):
        t = np.arctan2(B[i, 1], B[i, 0])
        Q = np.array([[-np.cos(t), -np.sin(t), 0], [np.sin(t), -np.cos(t), 0], [0, 0, 1]])
        V = np.array(U[i]) @ Q.T
        b, a = G.axe_optimal(V)
        if b[0] < 0:
            b = -b
        moy = V.mean(0); moy /= np.linalg.norm(moy)
        out.append((b, moy, a))
    return out


def cote_vis(i):
    """Vis du cote oppose a la colonne la plus proche (+1 ou -1 en y du chariot)."""
    _, B = G.points(GEO)
    t = [np.arctan2(p[1], p[0]) for p in B]
    d = [(np.angle(np.exp(1j*(t[j]-t[i]))), j) for j in range(6) if j != i]
    proche = min(d, key=lambda x: abs(x[0]))[0]
    # y du chariot = sens des azimuts decroissants
    return 1.0 if proche > 0 else -1.0


# ---------- pieces ----------
def chape():
    """Repere : centre de rotule a l'origine, vis de pivot M5 suivant x, boulon M6 de l'embout suivant y."""
    corps = union([box(-22, -12, -12, -10.5, 12, 12), box(-11.5, 5.5, -12, 0, 12, 12), box(-11.5, -12, -12, 0, -5.5, 12),
                   cyl([0, 5.5, 0], [0, 12, 0], 8), cyl([0, -12, 0], [0, -5.5, 0], 8)])
    return moins(corps, [cyl([-25, 0, 0], [-9, 0, 0], 2.65), cyl([0, -14, 0], [0, 14, 0], 3.1),
                         cyl([-15.5, 0, 0], [-10.5, 0, 0], 4.8)])


def plateforme():
    """Triangle : trois faces a FACE_PF du centre, deux vis de pivot paralleles par face."""
    corps = [cyl([0, 0, -7], [0, 0, 7], 46)]
    a, _, _, ap, _ = GEO
    dy = a*np.sin(np.radians(ap))
    trous = []
    for c in (90, 210, 330):
        e = np.array([np.cos(np.radians(c)), np.sin(np.radians(c)), 0]); t = np.array([-e[1], e[0], 0])
        coupe = box(FACE_PF, -60, -10, 80, 60, 10); occ.rotate([coupe], 0, 0, 0, 0, 0, 1, np.radians(c))
        corps = moins(corps, [coupe])
        for s in (-1, 1):
            p = FACE_PF*e + s*dy*t
            trous.append(cyl(p+e, p-16*e, 2.15))                     # avant-trou M5
        q = 18*np.array([np.cos(np.radians(c+60)), np.sin(np.radians(c+60)), 0])
        trous.append(cyl(q+[0, 0, -9], q+[0, 0, 9], 2.2))             # fixation de la tete M4
    trous.append(cyl([0, 0, -9], [0, 0, 9], 8))
    return moins(corps, trous)


def chariot(i, b, u):
    """Repere : axe de colonne = z, x vers l'axe machine, plan du patin x = FACE_PATIN."""
    c = np.array([DEPORT, 0, 0.0]); s = cote_vis(i)
    base = box(FACE_PATIN, -14, -50, FACE_PATIN+8, 14, 50)
    p0, p1 = c - 4.6*b, c - 13.0*b
    bossage = [cyl(p0, p1, 11.0)]
    m = c - 9.0*b
    bossage.append(box(FACE_PATIN+4, m[1]-13, -20, max(m[0]+3, FACE_PATIN+8), m[1]+13, 20))
    oreille = box(FACE_PATIN, min(12*s, 34*s), -12, FACE_PATIN+16, max(12*s, 34*s), 12)
    corps = union([base, oreille, *bossage])
    trous = [cyl(c+4*b, c-20*b, 3.1)]                                   # boulon M6
    trous.append(cyl(c+30*b, c-4.6*b, 11.5))                            # degagement de la tete d'embout
    # fente laterale pour l'ecrou M6 du boulon d'embout (10,2 x 5,3 sur plats)
    q = np.cross(b, [0, 0, 1.0]); q /= np.linalg.norm(q); r = np.cross(b, q)
    fente = box(0, 0, 0, 5.3, 10.2, 34)
    o = c - 12.0*b - 5.1*q - 6.0*r
    occ.affineTransform([fente], [b[0], q[0], r[0], o[0], b[1], q[1], r[1], o[1], b[2], q[2], r[2], o[2]])
    trous.append(fente)
    vis = np.array([VIS[0], VIS[1]*s, 0])
    trous.append(cyl(vis+[0, 0, -60], vis+[0, 0, 60], 5.3))             # ecrou T8 (corps Ø10,2)
    for dx, dy in ((8.0, 0.0), (0.0, -8.0*s)):                           # bride de l'ecrou T8 (cotes a verifier)
        trous.append(cyl(vis+[dx, dy, -20], vis+[dx, dy, 20], 1.7))
    for z in (-35, -15, 15, 35):
        for y in (-10, 10):
            trous.append(cyl([FACE_PATIN-1, y, z], [FACE_PATIN+9, y, z], 1.7))
            trous.append(cyl([FACE_PATIN+4.5, y, z], [FACE_PATIN+30, y, z], 3.2))
    return moins(corps, trous)


def pied(moteur):
    """Manchon pour tube 30x30 + semelle vissee sur le plateau ; avec ou sans NEMA 17 (vis a x=38, y=22)."""
    corps = [box(-20, -20, 0, 20, 20, 30), box(-35, -20, 0, 35, 20, 6)]
    if moteur:
        corps += [box(10, 0, 0, 56, 52, 6)]
    corps = union(corps)
    trous = [box(-15.15, -15.15, -1, 15.15, 15.15, 31)]
    for x in (-28, 28):
        for y in (-13, 13):
            trous.append(cyl([x, y, -1], [x, y, 7], 2.2))
    trous.append(cyl([0, -25, 18], [0, 25, 18], 2.2))                 # vis traversante du tube
    if moteur:
        v = np.array([VIS[0], VIS[1], 0])
        trous.append(cyl(v+[0, 0, -1], v+[0, 0, 31], 12))
        for dx in (-15.5, 15.5):
            for dy in (-15.5, 15.5):
                trous.append(cyl(v+[dx, dy, -1], v+[dx, dy, 31], 1.7))
    return moins(corps, trous)


def directions_cage():
    """(module, indice, bout) -> directions des tubes dans le repere de la colonne (x vers l'axe machine)."""
    pts = noeuds_cage()
    T0W = __import__("machine").pose_machine(0, 0, 0)[2:4]
    _, B = G.points(GEO)
    out = {k: [] for k in pts}
    for a, b in DESSIN["entretoises"]:
        for k, autre in ((a, b), (b, a)):
            w = np.eye(3) if k[0] == 0 else T0W[1]
            t = np.arctan2(B[k[1], 1], B[k[1], 0])
            Q = np.array([[-np.cos(t), -np.sin(t), 0], [np.sin(t), -np.cos(t), 0], [0, 0, 1]])
            d = Q @ w.T @ (pts[autre]-pts[k])
            out[k].append(d/np.linalg.norm(d))
    return out


def depart_douille(dirs):
    """Distance du noeud au debut des douilles pour que les tubes ne se croisent pas."""
    ang = [np.degrees(np.arccos(np.clip(a @ b, -1, 1))) for i, a in enumerate(dirs) for b in dirs[i+1:]]
    return max(20.0, 14/np.tan(np.radians(min(ang)/2))+3) if ang else 20.0


def noeud(moteur, dirs):
    """Collier de colonne (= pied) + bras radial + douilles 20x20 des tubes de la cage."""
    base = pied(moteur)
    c = np.array([-DEBORD, 0, 15.0])
    ajouts = [box(-DEBORD, -12, 3, -15.2, 12, 27), (3, occ.addSphere(*c, 17))]
    trous, s0 = [], depart_douille(dirs)
    for d in dirs:
        a = np.cross(d, [0, 0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0, 0]); a /= np.linalg.norm(a)
        b = np.cross(d, a)
        M = [d[0], a[0], b[0], c[0], d[1], a[1], b[1], c[1], d[2], a[2], b[2], c[2]]
        douille, trou = box(s0, -13, -13, s0+28, 13, 13), box(s0+3, -10.2, -10.2, s0+29, 10.2, 10.2)
        ajouts.append(douille); trous.append(trou)
        ajouts.append(cyl([0, 0, 0], [s0+2, 0, 0], 11)); 
        occ.affineTransform([douille, ajouts[-1]], M); occ.affineTransform([trou], M)
    corps = union(base+ajouts)
    return moins(corps, trous) if trous else corps


def nom_noeud(k):
    return f"noeud_{'PO'[k[0]]}{k[1]}{'bas' if k[2] == 0 else 'haut'}"


def tete_outil():
    """Collier fendu pour moteur 775 (Ø42) sur la plateforme."""
    oreilles, fente = box(-6, 20, 6, 6, 34, 55), box(-1.2, 15, 6, 1.2, 40, 60)
    percages = [cyl([-10, 30, z], [10, 30, z], 1.7) for z in (18, 45)]
    occ.rotate([oreilles, fente, *percages], 0, 0, 0, 0, 0, 1, np.radians(-60))    # entre deux chapes
    corps = union([cyl([0, 0, 0], [0, 0, 6], 27), cyl([0, 0, 0], [0, 0, 55], 25.5), oreilles])
    trous = [cyl([0, 0, 5], [0, 0, 60], 21.15), cyl([0, 0, -1], [0, 0, 6], 9), fente, *percages]
    for c in (90, 210, 330):
        q = [18*np.cos(np.radians(c+60)), 18*np.sin(np.radians(c+60))]
        trous += [cyl([*q, -1], [*q, 7], 2.2), cyl([*q, 6], [*q, 60], 4)]
    return moins(corps, trous)


MOTEUR_C = 50*np.array([np.cos(np.radians(30)), np.sin(np.radians(30)), 0])


def tete_piece():
    """Palier : deux roulements 6000 (26x8) pour l'arbre Ø10 du mandrin ; platine NEMA 17 pour courroie."""
    platine, voile = box(-21, 15, 14, 21, 72, 20), box(-4, 15, 14, 4, 40, 48)
    occ.rotate([platine, voile], 0, 0, 0, 0, 0, 1, np.radians(-60))
    corps = union([cyl([0, 0, 0], [0, 0, 50], 22), platine, voile])
    trous = [cyl([0, 0, -1], [0, 0, 9], 13.1), cyl([0, 0, 41], [0, 0, 51], 13.1), cyl([0, 0, 8], [0, 0, 42], 8)]
    m = MOTEUR_C
    trous.append(cyl(m+[0, 0, 13], m+[0, 0, 21], 12))
    for dx in (-15.5, 15.5):
        for dy in (-15.5, 15.5):
            trous.append(cyl(m+[dx, dy, 13], m+[dx, dy, 21], 1.7))
    for c in (90, 210, 330):
        q = [18*np.cos(np.radians(c+60)), 18*np.sin(np.radians(c+60))]
        trous += [cyl([*q, -1], [*q, 51], 2.2), cyl([*q, 8], [*q, 51], 4.3)]   # lamage ouvert
    return moins(corps, trous)


def liste():
    out = {"chape": (chape, 12), "plateforme": (plateforme, 2), "tete_outil": (tete_outil, 1),
           "tete_piece": (tete_piece, 1)}
    for k, d in directions_cage().items():
        out[nom_noeud(k)] = (lambda k=k, d=d: noeud(k[2] == 0, d), 1)
    for i, (b, u, _) in enumerate(b_optimaux()):
        out[f"chariot_{i}"] = (lambda i=i, b=b, u=u: chariot(i, b, u), 2)
    return out


def genere():
    info = {}
    for f in [*ICI.glob("*.stl"), *ICI.glob("*.step")]:
        f.unlink()
    for nom, (f, n) in liste().items():
        gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 0)
        solides = f(); occ.synchronize()
        assert len(gmsh.model.getEntities(3)) == 1, f"{nom} : {len(gmsh.model.getEntities(3))} solides"
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(3, solides[0][1])
        dim = (x1-x0, y1-y0, z1-z0); assert max(dim) <= 140, (nom, dim)
        vol = occ.getMass(3, solides[0][1])
        gmsh.option.setNumber("Mesh.MeshSizeMax", 8); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 12)
        gmsh.write(str(ICI/f"{nom}.step"))
        gmsh.model.mesh.generate(2); gmsh.option.setNumber("Mesh.Binary", 1)
        gmsh.write(str(ICI/f"{nom}.stl"))
        gmsh.finalize()
        info[nom] = dict(qte=n, x=round(dim[0]), y=round(dim[1]), z=round(dim[2]), cm3=round(vol/1000))
    return info


# ---------- elements finis ----------
def nacelle(tete):
    """Plateforme et tete fusionnees (collage parfait : hypothese optimiste)."""
    a = plateforme(); b = tete()
    occ.translate(b, 0, 0, 7)
    return occ.fuse(a, b)[0]


def raideur_nacelle(tete, rayon, h=3.0):
    """Faces des vis de pivot fixes ; charge sur l'alesage porteur, appliquee au point de coupe (0,0,H)."""
    def face_pivot(bb):
        for c in (90, 210, 330):
            e = np.array([np.cos(np.radians(c)), np.sin(np.radians(c))])
            coins = [np.array([x, y]) @ e for x in (bb[0], bb[3]) for y in (bb[1], bb[4])]
            if bb[5]-bb[2] > 13 and abs(np.mean(coins)-FACE_PF) < 0.05 and (abs(e[0]) < 0.1 or bb[3]-bb[0] > 5):
                return True
        return False

    def alesage(bb, t):
        return gmsh.model.getType(2, t) == "Cylinder" and abs((bb[3]-bb[0])-2*rayon) < 1.5 and bb[5] > 8
    return min(fem(lambda: nacelle(tete), face_pivot, alesage, (0, 0, H), d, 2500, h=h)
               for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))


def fem(f, est_fixe, est_charge, point, direction, E, h=2.0):
    """Raideur (N/mm) au point de charge suivant direction ; faces choisies par leur boite englobante."""
    gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 0)
    f(); occ.synchronize()
    fixes, charges = [], []
    for d, t in gmsh.model.getEntities(2):
        bb = gmsh.model.getBoundingBox(d, t)
        if est_fixe(bb):
            fixes.append(t)
        elif est_charge(bb, t):
            charges.append(t)
    assert fixes and charges, (fixes, charges)
    gmsh.option.setNumber("Mesh.MeshSizeMax", h); gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
    gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes(); noeuds = dict(zip(tags.astype(int), xyz.reshape(-1, 3)))
    types, et, en = gmsh.model.mesh.getElements(3)
    elems = [(int(e), [int(v) for v in n[[0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]]) for e, n in zip(et[0], en[0].reshape(-1, 10))]
    ens = lambda ts: sorted({int(v) for t in ts for v in gmsh.model.mesh.getNodes(2, t, includeBoundary=True)[0]})
    nf, nc = ens(fixes), ens(charges)
    gmsh.finalize()
    r = max(noeuds)+1
    lignes = lambda ns: [",".join(map(str, ns[i:i+12])) for i in range(0, len(ns), 12)]
    L = ["*NODE"] + [f"{i},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}" for i, p in noeuds.items()]
    L += [f"{r},{point[0]},{point[1]},{point[2]}", f"{r+1},{point[0]},{point[1]},{point[2]}",
          "*ELEMENT, TYPE=C3D10, ELSET=P"] + [f"{e},"+",".join(map(str, n)) for e, n in elems]
    L += ["*NSET, NSET=FIXE"] + lignes(nf) + ["*NSET, NSET=CHARGE"] + lignes(nc)
    L += [f"*RIGID BODY, NSET=CHARGE, REF NODE={r}, ROT NODE={r+1}", "*NSET, NSET=REF", str(r),
          "*MATERIAL, NAME=PLA", "*ELASTIC", f"{E},0.35", "*SOLID SECTION, ELSET=P, MATERIAL=PLA",
          "*STEP", "*STATIC", "*BOUNDARY", "FIXE,1,3", "*CLOAD"]
    d = np.array(direction, float); d /= np.linalg.norm(d)
    L += [f"{r},{k+1},{30*d[k]}" for k in range(3)] + ["*NODE PRINT, NSET=REF", "U", "*END STEP"]
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp)/"j.inp").write_text("\n".join(L)+"\n")
        p = subprocess.run(["ccx", "j"], cwd=tmp, capture_output=True, text=True)
        assert "Job finished" in p.stdout, p.stdout[-1500:]
        dat = (Path(tmp)/"j.dat").read_text()
    u = np.array([l for l in dat.split("displacements")[1].splitlines()[1:] if l.strip()][0].split()[1:4], float)
    return 30/abs(u @ d)


def raideurs_pieces():
    out = {"chape": {}, "chariot": {}}
    modules = dict(bas=1600, moyen=2500, haut=3500)
    cyl_y = lambda bb: abs((bb[3]-bb[0])-6.2) < 0.1 and abs((bb[5]-bb[2])-6.2) < 0.1 and bb[1] > -14
    k = min(fem(chape, lambda bb: bb[3] < -21.9, lambda bb, t: cyl_y(bb), (0, 0, 0), d, modules["moyen"], h=1.6) for d in ((0, 0, 1), (0, 1, 0)))
    for n, E in modules.items():
        out["chape"][n] = k*E/modules["moyen"]           # elasticite lineaire : proportionnel a E
    pires = []
    for i, (b, u, _) in enumerate(b_optimaux()):
        c = np.array([DEPORT, 0, 0.0])

        def charge(bb, t, c=c, b=b):                      # face plane d'appui de l'oeil au bout du bossage
            if gmsh.model.getType(2, t) != "Plane":
                return False
            g = np.array(occ.getCenterOfMass(2, t))
            n = np.array(gmsh.model.getNormal(t, gmsh.model.getParametrizationOnClosest(2, t, g)[1]
                                              if False else gmsh.model.getParametrization(2, t, g)))
            return abs((g-(c-4.6*b)) @ b) < 0.01 and abs(n @ b) > 0.99
        pires.append(fem(lambda i=i, b=b, u=u: chariot(i, b, u),
                         lambda bb: abs(bb[0]-FACE_PATIN) < 1e-3 and abs(bb[3]-FACE_PATIN) < 1e-3,
                         charge, c, u, modules["moyen"]))
    for n, E in modules.items():
        out["chariot"][n] = min(pires)*E/modules["moyen"]
    for nom, tete, rayon in (("nacelle_outil", tete_outil, 21.15), ("nacelle_piece", tete_piece, 13.1)):
        k = raideur_nacelle(tete, rayon)
        out[nom] = {n: k*E/modules["moyen"] for n, E in modules.items()}
    return out, pires


if __name__ == "__main__":
    info = genere()
    for n, v in info.items():
        print(f"{n:12s} x{v['qte']:2d}  {v['x']:3d} x {v['y']:3d} x {v['z']:3d} mm  {v['cm3']:3d} cm3")
    print(f"total imprime (plein) : {sum(v['qte']*v['cm3'] for v in info.values())} cm3, "
          f"{sum(v['qte'] for v in info.values())} pieces, {len(info)} references")
    r, pires = raideurs_pieces()
    print("chape, raideur (N/um) :", {k: round(v/1000, 1) for k, v in r["chape"].items()})
    print("chariots, PLA moyen (N/um) :", [round(v/1000, 1) for v in pires])
    for q in ("nacelle_outil", "nacelle_piece"):
        print(f"{q}, raideur au point de coupe, PLA moyen (N/um) : {r[q]['moyen']/1000:.2f}")
    (ETUDE/"pieces_raideurs.json").write_text(json.dumps(r, indent=1)+"\n")
