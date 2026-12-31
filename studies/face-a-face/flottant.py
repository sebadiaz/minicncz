#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Rien ne flotte : dans chaque groupe mobile (et le banc), tout morceau du dessin touche, de proche en proche, le morceau principal
(tolerance 0,6 mm : jeux et dents non dessines). Les morceaux d'un groupe portes par le groupe voisin sont comptes avec lui."""
import itertools
import numpy as np
from commun import stl, solide

GROUPES = dict(F=("F",), X=("X",), Y=("Y",), Z=("Z",), B=("B",), A=("A",), C=("C", "A"))


def touche(a, b, tol=.6):
    for d in itertools.product((-tol, 0, tol), repeat=3):
        if sum(map(abs, d)) <= tol and (a.translate(d) ^ b).volume() > 1e-3:
            return True
    return False


def main():
    S = {g: solide(stl(f"m_{g}", "machine.scad", quel=g)) for g in GROUPES}
    faux = 0
    for g, L in GROUPES.items():
        P = [p for n in L for p in S[n].decompose() if p.volume() > 1]
        B = [np.array(p.bounding_box()) for p in P]
        vus = {int(np.argmax([p.volume() for p in P]))}
        pile = list(vus)
        while pile:
            i = pile.pop()
            for j in range(len(P)):
                if j not in vus and not ((B[i][:3] > B[j][3:]+1).any() or (B[j][:3] > B[i][3:]+1).any()) and touche(P[i], P[j]):
                    vus.add(j)
                    pile.append(j)
        seuls = [j for j in range(len(P)) if j not in vus]
        faux += len(seuls)
        print(g, f"{len(P)} morceaux, {len(seuls)} flottant(s)", [tuple(np.round((B[j][:3]+B[j][3:])/2).astype(int).tolist()) for j in seuls][:6])
    print("PASS" if not faux else "FAIL")
    return faux


if __name__ == "__main__":
    raise SystemExit(bool(main()))
