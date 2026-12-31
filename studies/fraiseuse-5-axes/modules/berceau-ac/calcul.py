#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Berceau A/C charge par le cube de 200 : masses, couples, inerties, reactions, fleches (modele reduit a poutres).
Repere du berceau a A = 0 : origine au croisement des axes (centre du cube), mm. Tout est CALCUL sur HYPOTHESES.
    python3 calcul.py"""
import csv
import itertools
import json
from pathlib import Path
import numpy as np
from poutres import Treillis, rectangle, rond, caisson

ICI = Path(__file__).resolve().parent
G = 9.81
RHO = dict(aluminium=2700, acier=7850, laiton=8500, POM=1410)                       # kg/m3, valeurs usuelles (hypothese)
MAT = dict(aluminium=(70000, .33), acier=(210000, .3), PLA=(3000, .35))             # MPa ; PLA : hypothese de piece imprimee, fluage ignore
# masses tournantes hors cube (hypotheses d'avant-projet) : nom : (kg, z)
MASSES = {"plateau C alu O300x20": (np.pi*150**2*20*2.7e-6, -155), "interface 180x180x45 alu": (180*180*45*2.7e-6, -122.5),
          "palier C (bague, arbre)": (3.0, -175), "moteur et reducteur C": (2.5, -210), "traverse alu caisson 180x60x10": (398*(180*60-160*40)*2.7e-6, -201),
          "joues alu 2x caisson 36x140x8": (2*(36*140-20*124)*195*2.7e-6, -92.5)}
# raideurs : souple, nominal, raide (HYPOTHESES, aucune fiche lue)
JEU = dict(souple=dict(radial=5e4, bascC=2e7, torsC=3e6, freinA=1e7), nominal=dict(radial=2e5, bascC=1e8, torsC=2e7, freinA=5e7),
           raide=dict(radial=5e5, bascC=5e8, torsC=1e8, freinA=2e8))                 # N/mm ; N.mm/rad
FIXE, ROT = 1e9, 1e12


def rx(a):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rz(a):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def cube(mat):
    return RHO[mat]*8e-3


def modele(mat="aluminium", t_trav=30, t_joue=20, jeu="nominal", cor=()):
    E, nu = MAT[mat]
    k = JEU[jeu]
    T = Treillis()
    for s, n in ((-1, "g"), (1, "d")):
        T.noeud("pal"+n, (s*230, 0, 0))
        xj = 181 if "joues" in cor else 185
        T.noeud("haut"+n, (s*xj, 0, 0))
        T.noeud("bas"+n, (s*xj, 0, -201))
        T.poutre("pal"+n, "haut"+n, *rond(40), 210000, .3)                            # tourillon acier O40
        sj = caisson(36, 140, 8) if "joues" in cor else rectangle(t_joue, 86)         # joue : epaisseur en x, largeur en y
        T.poutre("haut"+n, "bas"+n, *sj, E, nu, y=(1, 0, 0))
    T.noeud("mil", (0, 0, -201))
    for n in "gd":
        st = caisson(180, 60, 10) if "traverse" in cor else rectangle(130, t_trav)
        T.poutre("bas"+n, "mil", *st, E, nu, y=(0, 1, 0))
    T.noeud("sousC", (0, 0, -173))
    T.noeud("surC", (0, 0, -173))
    T.poutre("mil", "sousC", *rond(150), 70000, .33, y=(1, 0, 0))                     # logement du palier C, alu
    tc = k["torsC"]*(10 if "brideC" in cor else 1)                                    # bride sur la peripherie du plateau C
    bc = k["bascC"]*(3 if "palierC" in cor else 1)                                    # palier C plus large ou precharge
    T.ressort("sousC", "surC", [FIXE, FIXE, FIXE, bc, bc, tc])
    # paliers A : gauche libre axialement ; droite positionne en x et tient la rotation (frein serre)
    T.ressort("palg", None, [0, k["radial"], k["radial"], k["freinA"] if "frein2" in cor else 0, 0, 0])
    T.ressort("pald", None, [k["radial"], k["radial"], k["radial"], k["freinA"], 0, 0])
    return T


def charge(T, noeud, point, F):
    """Force F appliquee au point, liee rigidement au noeud."""
    f = np.zeros(6*len(T.X))
    i = 6*T.n[noeud]
    f[i:i+3] = F
    f[i+3:i+6] = np.cross(np.array(point)-T.X[T.n[noeud]], F)
    return f


def fleche(T, u, noeud, point):
    i = 6*T.n[noeud]
    return u[i:i+3]+np.cross(u[i+3:i+6], np.array(point)-T.X[T.n[noeud]])


def poids(T, A, mcube):
    g = rx(A).T@np.array([0, 0, -G])                                                 # gravite vue du berceau
    f = charge(T, "surC", (0, 0, 0), mcube*g)
    for nom, (m, z) in MASSES.items():
        n = "surC" if z >= -170 else "mil"
        f += charge(T, n, (0, 0, z), m*g)
    return f


def bilan(mat_cube):
    m = cube(mat_cube)
    mt = sum(v for v, _ in MASSES.values())
    zg = sum(v*z for v, z in MASSES.values())/(m+mt)
    I = m*.2**2/6
    IA = I+sum(v*(z/1000)**2 for v, z in MASSES.values())                            # inertie propre des autres masses negligee sauf plateau
    IA += (np.pi*150**2*20*2.7e-6)*.15**2/4
    IC = I+(np.pi*150**2*20*2.7e-6)*.15**2/2+.03
    return dict(cube_kg=m, tournant_kg=m+mt, cg_z_mm=zg, couple_gravite_A_Nm=(m+mt)*G*abs(zg)/1000,
                inertie_A=IA, inertie_C=IC, couple_accel_A=IA*np.radians(200), couple_accel_C=IC*np.radians(200),
                excentration_C_par_mm_Nm=m*G*1e-3)


def points():
    return [np.array(p, float)*100 for p in itertools.product((-1, 0, 1), repeat=3) if sum(map(abs, p)) in (1, 3) and p != (0, 0, -1)]


def etude(mat="aluminium", t_trav=30, t_joue=20, jeu="nominal", mat_cube="aluminium", Fc=50, cor=()):
    T = modele(mat, t_trav, t_joue, jeu, cor)
    S = np.linalg.inv(T.K())
    As, Cs = range(-110, 111, 10), range(0, 360, 45)
    dg, pire = [], (0, None)
    for A in As:
        ug = S@poids(T, A, cube(mat_cube))
        dg.append([fleche(T, ug, "surC", rz(C)@p0) for C in Cs for p0 in points()])
        for C in Cs:
            for p0 in points():
                p = rz(C)@p0
                for d in range(3):
                    F = rx(A).T@np.eye(3)[d]*Fc                                      # effort fixe dans le repere machine
                    e = np.linalg.norm(fleche(T, S@charge(T, "surC", p, F), "surC", p))
                    if e > pire[0]:
                        pire = (e, dict(A=A, C=C, point=p0.tolist(), direction="XYZ"[d]))
    dg = np.array(dg)                                                                # (A, point, 3) : pire point, pires deux orientations
    D = max(np.linalg.norm(dg-a, axis=2).max() for a in dg)
    return 1e3*pire[0], pire[1], 1e3*D


def controles():
    """Verification du solveur : console, puis equilibre du berceau."""
    T = Treillis()
    T.noeud("a", (0, 0, 0))
    T.noeud("b", (300, 0, 0))
    T.poutre("a", "b", *rond(20), 210000)
    T.ressort("a", None, [1e14]*3+[1e18]*3)
    u = np.linalg.solve(T.K(), charge(T, "b", (300, 0, 0), np.array([0, 0, 100.])))
    ana = 100*300**3/(3*210000*np.pi*20**4/64)
    assert abs(u[8]/ana-1) < 1e-3, (u[8], ana)
    T = modele()
    f = poids(T, 90, cube("acier"))
    u = np.linalg.solve(T.K(), f)
    R = sum(-np.array(k[:3])*u[6*i:6*i+3] for i, j, k in T.res if j is None)
    assert np.allclose(R, -sum(f[6*i:6*i+3] for i in range(len(T.X))), rtol=1e-6)
    return "solveur : console analytique et equilibre verifies"


def reactions(mat_cube, Fc=100):
    """Charges statiques des paliers (bornes) : A radial par palier, moment et charge du palier C."""
    b = bilan(mat_cube)
    W = b["tournant_kg"]*G
    MC = (cube(mat_cube)*G*173+(MASSES["plateau C alu O300x20"][0]*18+MASSES["interface 180x180x45 alu"][0]*50)*G)/1000
    return dict(radial_A_N=W/2+Fc*(230+173)/460, moment_C_Nm=MC+Fc*.30, charge_C_N=W+Fc, couple_A_Nm=b["couple_gravite_A_Nm"]+Fc*.173, couple_C_Nm=Fc*.141)


def main():
    print(controles())
    res = dict(bilans={m: bilan(m) for m in RHO}, reactions={m: reactions(m) for m in RHO})
    lig = []
    for mat, tt, tj in (("aluminium", 30, 20), ("aluminium", 44, 28), ("acier", 30, 20), ("PLA", 44, 28)):
        for jeu in JEU:
            e, ou, dg = etude(mat, tt, tj, jeu)
            lig.append(dict(berceau=mat, traverse_mm=tt, joue_mm=tj, raideurs=jeu, fleche_50N_um=round(e, 1), position=json.dumps(ou),
                            poids_cube_alu_um=round(dg, 1), poids_cube_acier_um=round(etude(mat, tt, tj, jeu, "acier", 0)[2], 1),
                            B2="PASS" if e <= 20 else "FAIL", B7="PASS" if dg <= 100 else "FAIL"))
            print(*list(lig[-1].values()), sep=" | ")
    res["par_effort_nominal_um"] = {F: round(etude(Fc=F)[0], 1) for F in (20, 50, 100)}
    res["bascC_infini_um"] = None
    base = JEU["nominal"]
    sens = {}
    for k in base:                                                                   # qui domine : chaque raideur rendue quasi infinie
        JEU["essai"] = dict(base, **{k: base[k]*1e4})
        sens[k] = round(etude(jeu="essai")[0], 1)
    JEU.pop("essai")
    res["sensibilite_um_si_parfait"] = sens
    del res["bascC_infini_um"]
    echelle, cor = [], []                                                            # corrections cumulees, acier soude/visse
    for nom in ("concept", "frein2", "traverse", "joues", "brideC", "palierC"):
        if nom != "concept":
            cor.append(nom)
        for jeu in JEU:
            e, ou, dg = etude("aluminium", 30, 20, jeu, cor=tuple(cor))
            dga = etude("aluminium", 30, 20, jeu, "acier", 0, tuple(cor))[2]
            echelle.append(dict(ajout=nom, raideurs=jeu, fleche_50N_um=round(e, 1), poids_cube_alu_um=round(dg, 1), poids_cube_acier_um=round(dga, 1),
                                B2="PASS" if e <= 20 else "FAIL", B7="PASS" if max(dg, dga) <= 100 else "FAIL"))
            print(*echelle[-1].values(), sep=" | ")
    for jeu in JEU:                                                                  # memes corrections en acier
        e, ou, dg = etude("acier", 30, 20, jeu, cor=tuple(cor))
        dga = etude("acier", 30, 20, jeu, "acier", 0, tuple(cor))[2]
        echelle.append(dict(ajout="toutes, en acier", raideurs=jeu, fleche_50N_um=round(e, 1), poids_cube_alu_um=round(dg, 1), poids_cube_acier_um=round(dga, 1),
                            B2="PASS" if e <= 20 else "FAIL", B7="PASS" if max(dg, dga) <= 100 else "FAIL"))
        print(*echelle[-1].values(), sep=" | ")
    with open(ICI/"corrections.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=echelle[0], lineterminator="\n")
        w.writeheader()
        w.writerows(echelle)
    with open(ICI/"fleches.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=lig[0], lineterminator="\n")
        w.writeheader()
        w.writerows(lig)
    (ICI/"bilan.json").write_text(json.dumps(res, indent=1)+"\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
