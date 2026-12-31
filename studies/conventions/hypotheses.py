#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Entrees communes a toutes les etudes posterieures au 2026-12-30. HYPOTHESES (favorable, central, defavorable), sauf mention.
Jeux TOTAUX en mm (README.md). Aucune mesure, aucune fiche ouverte. Une etude qui s'en ecarte doit dire pourquoi."""
from jeux import axial_depuis_radial

JEU = dict(
    patin=(.002, .005, .015),            # MGN12H sans precharge prouvee
    ecrou_tr8=(.05, .15, .30),           # ecrou simple ; L10 donnait 0,05 a 0,15 ; remplace 0,005/0,02/0,10
    roulement_radial=(.003, .010, .030),
    rotule=(.005, .02, .05),
    courroie_primitif=(.05, .10, .25),
)
# designation : alesage, exterieur, largeur (normalises) ; bille (H, a sourcer)
ROULEMENTS = dict(r688=dict(d=8, D=16, b=5, bille=2.0), r6806=dict(d=30, D=42, b=7, bille=3.969),
                  r6805=dict(d=25, D=37, b=7, bille=3.969), r6001=dict(d=12, D=28, b=8, bille=4.762))
PALIER_VIS = "r688"                      # CAO (cad/grande) et bom B024 ; pas 608
FREIN = dict(mu=0.15, marge=3.0)          # H, tout frein, pince ou serrage ; valeurs prudentes des deux modules, a mesurer
EFFORT_FINITION = 5.0                    # N, exigence ADR-002 ; tout effort superieur est une SENSIBILITE, pas un cas admis


def axial(roulement, niveau):
    """Jeu axial total (mm) d'un roulement a gorge non precharge."""
    return axial_depuis_radial(JEU["roulement_radial"][niveau], ROULEMENTS[roulement]["bille"])


if __name__ == "__main__":
    for t in JEU.values():
        assert 0 < t[0] <= t[1] <= t[2] < 1, "mm attendus"
    for n, r in ROULEMENTS.items():
        assert r["d"] < r["D"] and 0 < 2*r["bille"] < r["D"]-r["d"]+1e-9, n
        print(n, "jeu axial total mm :", [round(axial(n, i), 3) for i in range(3)])
