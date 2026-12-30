#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Controle CAO (gmsh/OCC) des volumes nouveaux de la tete contre les pieces L10, lecture seule de cad/l10.
Deux parties : (a) pieces du corps tete, puis corps Z avec Bo = -30, 0, 30 ; (b) berceau, mandrin, brut, montants...
aux poses des gammes (points discrets, PAS les trajets). Volumes = paves enveloppes. Code 1 si une distance < 0,2 mm.
Distances > 8 mm : minorants. Lent (minutes) ; modele.py ne reprend pas le resultat."""
import math
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
R = Path(__file__).resolve().parents[3]
import importlib.util               # noqa: E402
_s = importlib.util.spec_from_file_location("tete_modele", Path(__file__).resolve().parent/"modele.py")   # cad a aussi un modele.py
modele = importlib.util.module_from_spec(_s); _s.loader.exec_module(modele)
sys.path.insert(0, str(R/"studies/L10-tour-fraiseuse"))
import gmsh                         # noqa: E402
import operations                   # noqa: E402
from cinematique import l10, A      # noqa: E402
occ, ZO = gmsh.model.occ, l10.ZO
MIN = 0.2
liste = lambda r: r if isinstance(r, list) else [r]
# remplaces par la solution elle-meme, ou deposes ; le moteur C et le reste sont gardes
IGNORE = ("tete", "porte_outil", "cartouche_outil", "bague_o", "roulement_o", "arbre_outil", "fraise", "barreau", "barre", "H_")


def construit(mode):
    P = l10.pieces(tetes=False, mode=mode)
    return {n: (c, liste(f())) for n, (c, _, f) in P.items() if not n.startswith(IGNORE)}


def pose(sol, T):
    c = occ.copy(sol)
    occ.affineTransform(c, [float(v) for v in T.flatten()])
    return c


UTILE = 8.0                         # au-dela, la distance des boites englobantes (minorant) suffit


def mini(a, b):
    pire = 1e9
    for x in a:
        p = occ.getBoundingBox(*x)
        for y in b:
            q = occ.getBoundingBox(*y)
            d = math.sqrt(sum(max(p[i]-q[i+3], q[i]-p[i+3], 0)**2 for i in range(3)))
            if d < min(UTILE, pire):
                d = occ.getDistance(*x, *y)[0]
            pire = min(pire, d)
    return pire


gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
defaut = False
for mode in ("tournage", "fraisage"):
    gmsh.clear()
    pieces = construit(mode)
    vol = {n: [(3, occ.addBox(x0, y0, z0+ZO, x1-x0, y1-y0, z1-z0)) for x0, x1, y0, y1, z0, z1 in b]
           for n, b in modele.volumes().items()}
    etapes = [e for _, _, e in operations.sequence(mode)]
    uniques = list({tuple(round(float(v), 3) for v in e): e for e in etapes}.values())
    for n, v in vol.items():
        dist = {}
        for q, (c, sol) in pieces.items():
            if c in ("tete", "outil"):
                dist[q] = (mini(v, sol), "corps tete")
        for bo in (-30.0, 0.0, 30.0):
            T = A.poses(0, bo, 0, 0, 0, 0)
            w = pose(v, np.linalg.inv(T["Z"]) @ T["tete"])      # seuls les paves bougent, dans le repere de la piece
            for q, (c, sol) in pieces.items():
                if c == "Z":
                    d = mini(w, sol)
                    dist[q] = min(dist.get(q, (1e9, "")), (d, f"Bo {bo:.0f}"))
            occ.remove(w, recursive=True)
        for e in uniques:
            x, y, z, bp, bo, cc = e
            T = A.poses(bp, bo, x, y, z, cc)
            W = {c: pose(v, np.linalg.inv(T[c]) @ T["tete"]) for c in ("berceau", "C", "X")}
            for q, (c, sol) in pieces.items():
                if c in W:
                    d = mini(W[c], sol)
                    dist[q] = min(dist.get(q, (1e9, "")), (d, f"Bp {bp:.0f} C {cc:.0f} x {x:.0f} z {z:.0f}"))
            for w in W.values():
                occ.remove(w, recursive=True)
        bas = sorted((d, q, p) for q, (d, p) in dist.items())[:4]
        ko = bas[0][0] < MIN
        defaut |= ko
        print(f"{mode} {n} ({len(uniques)} poses) : {'FAIL' if ko else 'PASS'} ; " + " ; ".join(f"{q} {d:.1f} mm ({p})" for d, q, p in bas), flush=True)
gmsh.finalize()
sys.exit(int(defaut))
