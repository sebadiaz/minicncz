#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Collisions de la machine complete sur les six mouvements (K2, K5). Solides exacts du dessin, contacts de repos deduits.
    python3 collisions.py"""
import csv
import itertools
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from commun import ICI, stl, solide, T, Ry, Rz

H, PX0 = 452, 100
P0 = np.array([PX0, 0, H])
GR = "FXYZBAC"
RANG = dict(F=0, X=1, Y=2, Z=3, B=4, A=5, C=5)
S = {}


def charger():
    if not S:
        for g in GR:
            S[g] = solide(stl(f"m_{g}", "machine.scad", quel=g))
    return S


def pose(g, q):
    X, Y, Z, A, B = q
    r = RANG[g]
    t = np.array([X if r >= 1 else 0, Y if r >= 2 else 0, Z if r >= 3 else 0], float)
    R = Rz(B) if r >= 4 else np.eye(3)
    if r >= 5:
        R = R@Ry(A)
    return T(R, t+P0-R@P0)


# paires : tout ce qui est separe par au moins un mouvement ; (A, C) tournent ensemble ici
PAIRES = [(a, b) for a, b in itertools.combinations(GR, 2) if RANG[a] != RANG[b]]
V0 = {}


def chocs(q, paires=None, seuil=5):
    charger()
    paires = paires or PAIRES
    M = {g: S[g].transform(pose(g, q)) for g in GR}
    out = {}
    for a, b in paires:
        if (a, b) not in V0:
            V0[a, b] = (S[a] ^ S[b]).volume()
        v = (M[a] ^ M[b]).volume()-V0[a, b]
        if v > seuil:
            out[a+b] = round(v)
    return out


def cas(q):
    return q, chocs(q)


def main():
    charger()
    lig = []
    with ProcessPoolExecutor(3) as ex:
        def serie(nom, poses, critere="aucune interference"):
            R = list(ex.map(cas, poses, chunksize=4))
            bad = [(q, c) for q, c in R if c]
            paires = sorted({k for _, c in bad for k in c})
            lig.append([nom, f"{len(bad)} poses en collision sur {len(R)}", critere, "FAIL" if bad else "PASS",
                        f"paires {'/'.join(paires)} ; premiere XYZAB={bad[0][0]}" if bad else ""])
            print(*lig[-1], sep=" | ", flush=True)
            return R
        v = (-100, -50, 0, 50, 100)
        serie("courses X Y Z 200 mm, A=B=0", [(x, y, z, 0, 0) for x in v for y in v for z in v])
        for i, n in ((0, "X"), (1, "Y"), (2, "Z")):
            serie(f"course {n} seule, tous les 10 mm", [tuple(d if k == i else 0 for k in range(3))+(0, 0) for d in range(-100, 101, 10)])
        serie("A -90..90 et B -90..90, XYZ au centre", [(0, 0, 0, a, b) for a in range(-90, 91, 15) for b in range(-90, 91, 15)])
        serie("A -90..90 et B -90..90, piece reculee X=+100", [(100, 0, 0, a, b) for a in range(-90, 91, 15) for b in range(-90, 91, 15)])
        R = serie("domaine complet echantillonne", [(x, y, z, a, b) for x in v for y in (-100, 0, 100) for z in (-100, 0, 100)
                                                  for a in (-90, -45, 0, 45, 90) for b in (-90, -45, 0, 45, 90)])
    libres = sum(not c for _, c in R)
    lig.append(["part du domaine complet sans collision", f"{100*libres/len(R):.0f} %", "-", "INFO", f"{len(R)} poses"])
    print(*lig[-1], sep=" | ")
    with open(ICI/"collisions.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["controle", "valeur", "critere", "etat", "note"])
        w.writerows(lig)


if __name__ == "__main__":
    main()
