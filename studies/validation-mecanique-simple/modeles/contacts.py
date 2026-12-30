#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""SC01a : quelles pieces touchent quoi ? Chaque morceau du dessin (y compris chaque vis) est separe, puis relie a ses voisins a moins de JEU mm.
Un morceau sans voisin flotte. Un morceau relie a un seul voisin est liste avec sa portee.
Un contact geometrique ne prouve pas une liaison : la liaison est jugee dans liaisons.csv."""
import csv
import itertools
import sys
from collections import Counter
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R/"cad/simple"))
from controle import CACHE, OBJ, attendu, solide  # noqa: E402
JEU = 0.36                                        # logement de 12,2 pour une tige de 12, trou de 4,5 : contact voulu


def main(cfg="fraisage"):
    M = []
    for o in OBJ:
        f = CACHE/cfg/f"{o}.stl"
        f = f if f.exists() else CACHE/"fraisage"/f"{o}.stl"
        if attendu(o, cfg) and f.exists():
            for i, p in enumerate(sorted(solide(f).decompose(), key=lambda s: -abs(s.volume()))):
                if abs(p.volume()) > 1:
                    M.append((f"{o}#{i}", p, np.array(p.bounding_box())))
    V = {n: {} for n, _, _ in M}
    for (a, p, A), (b, q, B) in itertools.combinations(M, 2):
        if (A[:3]-JEU > B[3:]).any() or (B[:3]-JEU > A[3:]).any():
            continue
        g = p.min_gap(q, JEU+.1)
        if g <= JEU:
            V[a][b] = V[b][a] = round(g, 2)
    vu, pile = {"planche#0"}, ["planche#0"]
    while pile:
        for n in V[pile.pop()]:
            if n not in vu:
                vu.add(n)
                pile.append(n)
    L = []
    for n, p, b in M:
        e = b[3:]-b[:3]
        etat = "relie" if n in vu else "NON RELIE A LA PLANCHE" if V[n] else "FLOTTANT"
        L.append([cfg, n, " x ".join(f"{v:.0f}" for v in e), len(V[n]), etat, " ; ".join(f"{k} ({v})" for k, v in sorted(V[n].items(), key=lambda i: i[1])[:8])])
    print(cfg, len(M), "morceaux", Counter(l[4] for l in L))
    for l in L:
        if l[4] != "relie":
            print("  ", l[1:])
    return L


if __name__ == "__main__":
    L = [l for c in ("fraisage", "tournage") for l in main(c)]
    with open(Path(__file__).parents[1]/"resultats/contacts.csv", "w", newline="") as h:
        csv.writer(h, lineterminator="\n").writerows([["configuration", "morceau", "encombrement_mm", "voisins", "etat", "voisins_les_plus_proches (jeu mm)"], *L])
