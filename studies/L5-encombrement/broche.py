#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Diametre de broche admissible entre les tiges d'un tripode incline (theta <= 30 deg).
HYPOTHESES : broche cylindrique centree sur la plateforme ; tiges de rayon 8 mm ; jeu 3 mm ;
ni glissieres, ni bati, ni carters, ni mandrin, ni l'autre tripode."""
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "L3-double-tripode"))
import etude  # noqa: E402
from tripode import ik, Z  # noqa: E402

R_TIGE, JEU, COLLIER, MARGE = 8.0, 3.0, 6.0, 10.0
GEOS = {"45/45/90": dict(a=45.0, Rb=45.0, L=90.0), "55/55/110": etude.GEOS["55/55/110"],
        "70/70/150": etude.GEOS["70/70/150"]}


def d_max(g, arriere, tmax=30.0):
    """Plus grand diametre de corps depassant de 'arriere' mm derriere le plan des rotules."""
    dmin = 1e9
    s = np.linspace(0, 1, 201)
    for th in np.radians(np.linspace(0, tmax, 16)):
        for ps in np.radians(np.arange(0, 360, 5)):
            _, B, A, R, p = ik(0, th, ps, g)
            axe = R @ Z
            for i in range(3):
                pts = A[i] + s[:, None]*(B[i]-A[i]) - p
                t = np.clip(pts @ axe, -arriere, 0)
                dmin = min(dmin, np.linalg.norm(pts - t[:, None]*axe, axis=1).min())
    return 2*(dmin - R_TIGE - JEU)


print("Diametre maxi du corps de broche (mm), theta <= 30 deg")
print("geometrie   | depassement arriere 0 / 20 / 40 / 60 / 100 mm | limite par la plateforme")
for nom, g in GEOS.items():
    v = " / ".join(f"{d_max(g, x):5.1f}" for x in (0, 20, 40, 60, 100))
    print(f"{nom:11s} | {v}                | {2*(g['a']-MARGE-COLLIER):5.1f}")

print("\nPire fleche outil/piece (um) si la broche est entierement devant : h = distance plan des rotules / coupe")
print("55/55/110, beta=30, F=30 N, k=10 N/um ; h applique aux DEUX cotes (majorant)")
for kt in (10.0, 1.0):
    row = []
    for h in (100.0, 150.0, 230.0):
        etude.H = h
        v = max(etude.souplesse(gm, 30, GEOS["55/55/110"], np.radians(c), kt=kt, F=30.0)
                for gm in (0, 45, 90) for c in range(0, 120, 15))
        row.append(f"h={h:.0f}: {v:5.1f}")
    etude.H = 100.0
    print(f"kt={kt:4.1f} | " + " | ".join(row))
