#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Courses 200 x 200 x 200 : machine de reference allongee, avec ou sans rail haut tenu par une cage. CALCUL seulement.
Memes modules condenses que studies/validation-mecanique-simple, sans la planche (sol rigide pour toutes les variantes).
Lancer avec OMP_NUM_THREADS=1. Sortie : resultats.csv."""
import csv
import itertools
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent/"validation-mecanique-simple"/"modeles"))
import machine as A

TOUS = ("X", "piece", "Y", "colonne", "Z", "outil")
# raideur laterale du rail haut ET de la cage, N/mm : HYPOTHESE. 2 tiges Ø12 de 330 encastrees font environ 2000 sans la cage
K_CAGE = dict(raide=1500., nominal=800., souple=300.)
L = 280                                                                # partie libre des trois axes : 200 de course + 80 de chariot


def grande(q, P, mode, cage=None):
    axe0, piece0, joint0, masse0 = A.axe, A.Modele.piece, A.Modele.joint, A.Modele.masse

    def axe(m, t, _, c, Q, o, P, **k):
        if t == "X":
            c, o = q["px"]+190, np.array([-260., 0, 0])
        elif t == "Y":
            c, o = 230-q["py"], np.array([0., A.YC+300, 0])
        else:                                                          # Z : moteur 80 plus haut
            c, o = c+80, o+[0, 0, 80]
        return axe0(m, t, L, c, Q, o, P, **k)

    def piece(self, nom, p, Q=np.eye(3), t=(0, 0, 0), E=None):
        piece0(self, nom, p, Q, t, E)
        if nom == "colonne1":                                          # troisieme troncon
            piece0(self, "colonne2", p, Q, np.array(t, float)+[0, 0, 140], E)
            for a, b in itertools.product((-1, 1), (-1, 1)):
                joint0(self, f"colonne1.haut{a:+d}{b:+d}", f"colonne2.bas{a:+d}{b:+d}", (0, 0, 1), np.pi*(12**2-4.3**2), 9, "joint entre troncons")

    def joint(self, a, b, *r, **k):
        if b.startswith("Z/bout_moteur"):                              # ports les plus proches des pattes, a 27 mm pres (approximation)
            a = a.replace("colonne1.z100", "colonne2.z15").replace("colonne1.z133", "colonne2.z100")
        return joint0(self, a, b, *r, **k)

    def masse(self, N, mm, cg, I=None):
        if isinstance(N, list) and N[0].startswith("colonne1.haut"):
            N, mm, cg = [n.replace("colonne1", "colonne2") for n in N], mm+.5e-3, np.array(cg)+[0, 0, 140]
        return masse0(self, N, mm, cg, I)

    def rail(m):
        for a, b in itertools.product((-1, 1), (-1, 1)):               # libre en Y (il coulisse), tenu en X et Z
            m.ressort("SOL", f"colonne2.haut{a:+d}{b:+d}", [cage/4, 0, cage/4, 0, 0, 0], "rail haut et cage")
    A.axe, A.Modele.piece, A.Modele.joint, A.Modele.masse = axe, piece, joint, masse
    try:
        return A.machine(q, P, mode, TOUS, plus=rail if cage else None)
    finally:
        A.axe, A.Modele.piece, A.Modele.joint, A.Modele.masse = axe0, piece0, joint0, masse0


ACTUELLE = dict(px=(-105, -49, 6), py=(-10, 20, 51), pz=(178, 229, 280))
GRANDE = dict(px=(-150, -50, 50), py=(-10, 90, 190), pz=(165, 265, 365))
DESSINS = ("actuelle", "200, sans cage", "200, cage", "200, cage rigide")


def un(t):
    dessin, jeu, mode, v = t
    q = dict(zip(("px", "py", "pz"), v), bp=0, bo=0)
    if dessin == "actuelle":
        m = A.machine(q, A.parametres(jeu), mode, TOUS)
    else:
        m = grande(q, A.parametres(jeu), mode, {"200, sans cage": None, "200, cage": K_CAGE[jeu], "200, cage rigide": 1e5}[dessin])
    C = A.souplesse(m, *A.points(None, mode))[0]
    return 5e3*A.pire(C)[0], float(m.modes(1)[0][0]), m.q1


def main():
    lig = []
    with ProcessPoolExecutor(4) as ex:
        for dessin, jeu, mode in itertools.product(DESSINS, A.JEUX, ("fraisage", "tournage")):
            G = ACTUELLE if dessin == "actuelle" else GRANDE
            R = np.array(list(ex.map(un, [(dessin, jeu, mode, v) for v in itertools.product(*G.values())], chunksize=3)))
            lig.append([dessin, jeu, mode, f"{R[:, 0].min():.0f}", f"{np.median(R[:, 0]):.0f}", f"{R[:, 0].max():.0f}", f"{R[:, 1].min():.1f}", f"{R[:, 2].max():.0e}"])
            print(*lig[-1], flush=True)
    with open(ICI/"resultats.csv", "w", newline="") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow("dessin,jeu,mode,min_5N_um,median_5N_um,max_5N_um,premier_mode_min_Hz,equilibre".split(","))
        w.writerows(lig)


if __name__ == "__main__":
    main()
