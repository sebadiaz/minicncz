#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Colonne fixe contre reference : memes modules condenses, memes poses, memes charges que studies/validation-mecanique-simple.
CALCUL seulement. Sortie : resultats.csv. Lancer avec OMP_NUM_THREADS=1."""
import csv
import itertools
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent/"validation-mecanique-simple"/"modeles"))
import machine as A

# compression du bois en travers, sous la colonne serree par ses tirants (raide, nominal, souple), MPa : HYPOTHESE
E_TRAVERS = dict(raide=800., nominal=400., souple=150.)
MONTEE, DY, XT = 84., 10., -60.
REFERENCE = A.machine
TOUS = ("X", "piece", "Y", "colonne", "Z", "outil")


def fixe(q, P, mode="fraisage", groupes=TOUS, cote=1):
    """Table en bois sur le chariot Y, axe X dessus, colonne sur la planche avec un troncon en plus. Planche supposee posee sur du plat."""
    m = A.Modele(P)
    m.noeud("SOL", (0, 0, 0))
    m.sol.append("SOL")
    px, py, pz, bp, bo = (q[k] for k in ("px", "py", "pz", "bp", "bo"))
    pz -= 8.                                                           # le socle donne 8 mm de trop, rattrapes par le Z
    I = np.eye(3)

    def pieds(t, support):
        for c in [f"bout_moteur.pied{i}{s:+d}" for i in (0, 1) for s in (-1, 1)]+[f"bout_palier.pied{s:+d}" for s in (-1, 1)]:
            m.joint(support(f"{t}/{c}"), f"{t}/{c}", (0, 0, 1), A.A_BASE, 7, f"{t}/pieds")
    # axe Y sur la planche
    A.axe(m, "Y", 150, py+54.5, A.rot(2, -90), np.array([XT, 124.5-DY, 0.]), P)
    pieds("Y", lambda n: "SOL")
    # table : poutre suivant x, 110 x 36, portee par les 4 boulons du chariot Y
    A.axe(m, "X", 200, px+149, I, np.array([-219., -py, MONTEE]), P)
    boulons = [f"Y/chariot.boulon{a:+d}{b:+d}" for a in (-1, 1) for b in (-1, 1)]
    pieds_x = [f"X/bout_moteur.pied{i}{s:+d}" for i in (0, 1) for s in (-1, 1)]+[f"X/bout_palier.pied{s:+d}" for s in (-1, 1)]
    xs = sorted({round(float(m.pos(n)[0]), 3) for n in boulons+pieds_x}|{-219., 71.})
    T = [m.noeud(f"table.{i}", (x, -py, 66)) for i, x in enumerate(xs)]
    for i in range(len(xs)-1):
        m.poutre(T[i], T[i+1], P["E_planche"], 110*36, 110*36**3/12, 36*110**3/12, .3*.27*110*36**3, "table")

    def point(n, z):
        p = m.pos(n)
        k = m.noeud("t."+n, (p[0], p[1], z))
        m.rigide(k, T[xs.index(round(float(p[0]), 3))], "table")
        return k
    for n in boulons:
        m.joint(point(n, 48), n, (0, 0, 1), A.A_PATCH, 7.5, "joint table / chariot Y")
    support = {n: point(n, MONTEE) for n in pieds_x}
    pieds("X", lambda n: support[n])
    m.masse(T, .69e-3, (-74, -py, 66))
    # porte-piece, comme la reference
    o = np.array([px, -py, MONTEE+A.HC+A.PB], float)
    m.piece("berceau", "berceau", I, (px, -py, MONTEE+A.HC))
    for a in (-1, 1):
        for b in (-1, 1):
            m.joint(f"X/chariot.boulon{a:+d}{b:+d}", f"berceau.boulon{a:+d}{b:+d}", (0, 0, 1), A.A_PATCH, 7.5, "joint berceau")
            m.joint(f"X/chariot.joue{a:+d}{b:+d}", f"berceau.joue{a:+d}{b:+d}", (0, 0, 1), P["aire_joue"], 6, "joint berceau")
    R = A.rot(1, -bp)
    m.piece("corps_broche", "corps_broche", R, o)
    for s in (-1, 1):
        m.joint(f"berceau.pivot{s:+d}", f"corps_broche.pivot{s:+d}", (0, 1, 0), 1800, 20, "articulation berceau")
    bx, ds = [-72, -36, 14, 22, 52, 76, 100], [20, 20, 20, 40, 50, 18]
    N = [m.noeud(f"broche.{i}", R@[x, 0, 0]+o) for i, x in enumerate(bx)]
    for i, d in enumerate(ds):
        m.rond(N[i], N[i+1], d, "broche et brut", E=2e5 if i < 5 else 7e4, rho=7850 if i < 5 else 2700)
    kr = P["k_6004_radial"]
    m.ressort("corps_broche.rlt_av", N[2], [0, kr, kr, 0, 1, 1], "roulements broche", R)
    m.ressort("corps_broche.rlt_ar", N[1], [kr, kr, kr, 1e7, 1, 1], "roulements broche", R)
    m.masse(N[0], .08e-3, R@[-72, 0, 0]+o)
    # colonne : socle serre sur la planche, puis les deux troncons de la reference
    ap = math.pi*(12**2-4.3**2)
    b0 = np.array([0, A.YC, 140], float)
    m.piece("colonne_s", "colonne", I, b0-[0, 0, 140])
    for i in (0, 1):
        m.piece(f"colonne{i}", "colonne", I, b0+[0, 0, 140*i])
    E_t = next(E_TRAVERS[j] for j in A.JEUX if A.parametres(j)["E_planche"] == P["E_planche"])
    for a in (-1, 1):
        for b in (-1, 1):
            k = f"{a:+d}{b:+d}"
            n = m.noeud(f"bois{k}", m.pos(f"colonne_s.bas{k}"))
            m.joint(n, f"colonne_s.bas{k}", (0, 0, 1), ap, 9, "joint colonne / planche")
            m.joint("SOL", n, (0, 0, 1), ap, 9, "bois sous la colonne", E=E_t/18, f=1.0)
            m.joint(f"colonne_s.haut{k}", f"colonne0.bas{k}", (0, 0, 1), ap, 9, "joint entre troncons")
            m.joint(f"colonne0.haut{k}", f"colonne1.bas{k}", (0, 0, 1), ap, 9, "joint entre troncons")
    m.masse([f"colonne1.haut{a:+d}{b:+d}" for a in (-1, 1) for b in (-1, 1)], 2.2e-3, b0+[0, -20, 285])
    # axe Z et tete : identiques a la reference
    QZ = np.array([[0, -1, 0], [0, 0, -1], [-1, 0, 0]], float)
    zc = pz-A.OF-A.HC
    A.axe(m, "Z", 200, 295-zc-70, QZ, b0+[0, -40.02, 295], P)
    L = [("bout_palier.pied%+d" % s, 0, 15, -s) for s in (-1, 1)]+[("bout_moteur.pied0%+d" % s, 1, 133, -s) for s in (-1, 1)]+[("bout_moteur.pied1%+d" % s, 1, 100, -s) for s in (-1, 1)]
    for c, i, z, s in L:
        m.joint(f"colonne{i}.z{z}{s:+d}", f"Z/{c}", (0, 1, 0), A.A_BASE, 7, "Z/pieds sur colonne")
    oS = b0+[0, -40-A.HC-.05, zc]
    m.piece("support_outil", "support_outil", I, oS)
    for a in (-1, 1):
        for b in (-1, 1):
            m.joint(f"Z/chariot.boulon{-b:+d}{-a:+d}", f"support_outil.boulon{a:+d}{b:+d}", (0, 1, 0), A.A_PATCH, 7.5, "joint support d'outil")
    R = A.rot(1, bo)
    oK = oS+[0, -A.EP-.05, A.OF]
    BR = A.BR
    m.piece("collier_outil", "collier_outil", R, oK)
    m.joint("support_outil.face", "collier_outil.face", (0, 1, 0), 5000, 32, "articulation outil")
    K = lambda *p: R@np.array(p, float)+oK
    if mode == "fraisage":
        m.piece("bague_reduction", "bague_reduction", R@np.diag([1., 1, -1]), K(0, -BR, 20.1))
        m.joint("collier_outil.alesage", "bague_reduction.ext", (0, 0, 1), 1500, 21, "serrage outil")
        N = [m.noeud(f"outil.{i}", K(0, -BR, z)) for i, z in enumerate((65, 1.6, -25, -45))]
        for i, d in enumerate((30, 20, 3)):
            m.rond(N[i], N[i+1], d, "outil" if i == 2 else "corps mini-perceuse", rho=7850 if i == 2 else 1)
        m.joint("bague_reduction.int", N[1], (0, 0, 1), 800, 10, "serrage outil")
        m.masse(N[0], P["masse_mini_perceuse"]*1e-3, K(0, -BR, 55), np.eye(3)*P["masse_mini_perceuse"]*1e-3*900)
    else:
        Rp = R@(np.diag([-1., -1, -1]) if cote > 0 else np.diag([1., 1, -1]))
        m.piece("porte_barreau", "porte_barreau", Rp, K(0, -BR, 20.1))
        m.joint("collier_outil.alesage", "porte_barreau.ext", (0, 0, 1), 1500, 21, "serrage outil")
        o2 = K(0, -BR, 20.1)
        N = [m.noeud(f"outil.{i}", Rp@[-12, 0, z]+o2) for i, z in enumerate((50, 62, 105))]
        for i in (0, 1):
            m.poutre(N[i], N[i+1], 2e5, 64, 8**4/12, 8**4/12, .141*8**4, "outil")
        m.joint("porte_barreau.barreau", N[0], Rp@[1, 0, 0], 200, 14, "serrage outil")
        m.masse(N, .05e-3, Rp@[-12, 0, 56]+o2)
    m.masse([f"support_outil.corniere{s:+d}" for s in (-1, 1)], .75e-3, oS+[0, -10, 0])
    return m.assemble()


def colonne_ideale(fn):
    """Borne favorable : modules de colonne 5 fois plus raides, joints de colonne pleine face, bois sous la colonne rigide.
    Le modele de base tient la colonne par ses seules vis : il la sait 3 a 5 fois trop souple, et la variante en souffre plus."""
    def f(q, P, mode):
        piece, joint, bois = A.Modele.piece, A.Modele.joint, dict(E_TRAVERS)

        def piece5(self, nom, p, Q=np.eye(3), t=(0, 0, 0), E=None):
            return piece(self, nom, p, Q, t, 5*self.P["E"] if nom.startswith("colonne") else E)

        def joint5(self, a, b, axe, aire, r, label, E=None, f=None):
            if "colonne" in label and "pieds" not in label:
                aire, r, f = 5*aire, 30, 1.0
            return joint(self, a, b, axe, aire, r, label, E, f)
        A.Modele.piece, A.Modele.joint = piece5, joint5
        E_TRAVERS.update({j: 1e9 for j in bois})
        try:
            return fn(q, P, mode)
        finally:
            A.Modele.piece, A.Modele.joint = piece, joint
            E_TRAVERS.update(bois)
    return f


DESSINS = {"reference": lambda q, P, mode: REFERENCE(q, P, mode),
           "reference sans planche": lambda q, P, mode: REFERENCE(q, P, mode, TOUS),
           "colonne fixe": fixe}
DESSINS["reference, colonne ideale"] = colonne_ideale(DESSINS["reference"])
DESSINS["colonne fixe, colonne ideale"] = colonne_ideale(fixe)


def un(t):
    dessin, jeu, mode, q = t
    m = DESSINS[dessin](dict(zip(("px", "py", "pz", "bp", "bo"), q)), A.parametres(jeu), mode)
    o, p = A.points(None, mode)
    C, T, u, _ = A.souplesse(m, o, p)
    s, v = A.pire(C)
    e = m.energie(u@v)
    tot = sum(e.values())
    Y = sum(x for k, x in e.items() if k.startswith("Y/"))/tot
    XYZ = sum(x for k, x in e.items() if k[:2] in ("X/", "Y/", "Z/") and "pieds" not in k)/tot
    return 5e3*s, 5e3*A.pire(T)[0], Y, XYZ, m.q1


def poses():
    U = []
    for r in csv.DictReader(open(ICI.parents[1]/"cad/simple/acces_outil.csv")):
        if r["resultat"] == "libre" and r["serrage"] in ("tournage", "fraisage"):
            U.append(("tournage" if r["operation"] == "tournage" else "fraisage", tuple(float(r[k]) for k in ("px", "py", "pz", "bp", "bo"))))
    return dict(utile=sorted(set(U))[::6], repos=[("fraisage", (-90, 0, 215, 0, 0)), ("tournage", (-90, 0, 215, 0, 0))])


def main():
    lig = []
    with ProcessPoolExecutor(4) as ex:
        for dessin, jeu, (nom, U) in itertools.product(DESSINS, A.JEUX, poses().items()):
            for mode in ("fraisage", "tournage"):
                T = [(dessin, jeu, mo, q) for mo, q in U if mo == mode]
                R = np.array(list(ex.map(un, T, chunksize=4)))
                lig.append([dessin, jeu, mode, nom, len(T), f"{R[:, 0].min():.0f}", f"{np.median(R[:, 0]):.0f}", f"{R[:, 0].max():.0f}", f"{R[:, 1].max():.2f}",
                            f"{100*R[:, 2].mean():.0f}", f"{100*R[:, 3].mean():.0f}", f"{R[:, 4].max():.0e}"])
                print(*lig[-1], flush=True)
    for dessin, jeu in itertools.product(DESSINS, A.JEUX):
        f = DESSINS[dessin](A.REPOS, A.parametres(jeu), "fraisage").modes(3)[0]
        lig.append([dessin, jeu, "fraisage", "modes_Hz", *[f"{x:.1f}" for x in f]])
        print(*lig[-1])
    with open(ICI/"resultats.csv", "w", newline="") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow("dessin,jeu,mode,poses,nombre,min_5N_um,median_5N_um,max_5N_um,rotation_max_mrad,part_axe_Y_pct,part_trois_guidages_pct,equilibre".split(","))
        w.writerows(lig)


if __name__ == "__main__":
    main()
