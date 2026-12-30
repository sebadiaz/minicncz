#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Volumes enveloppes PROPOSES autour de Bp et Bo, lus par cao.py (gardes) et dessin.py. mm, repere L10, relatifs au pivot
pour x et z, absolus pour y : (x0, x1, y0, y1, z0, z1). Etude, pas un plan.
vis_tangente : evolution, du cote oppose au moteur (Bo dessous, Bp dessus) ; son moteur n est pas place."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]/"cad"/"modules"))
import interfaces as I              # noqa: E402

RD = 40.0                           # rayon du disque commun
R_POULIE = 26.5
VOL = {
    "Bo": dict(pivot=I.v("tete", "bo_z"), disque=(28.0, 36.0), poulie=(36.0, 45.0),
               frein=[(-50, -29.5, 36.5, 47.9, -45, 13), (-50, -28.3, 47.9, 74, -45, 13), (-50, -30, 20.8, 27.5, -45, 13),
                      (-50, -42, 20.8, 74, -45, 13)],
               doigt=[(29.5, 50, 36.5, 47.9, -45, 13), (28.3, 50, 47.9, 74, -45, 13)],
               vis_tangente=[(-20, 20, 24, 40, -58, -42)]),
    "Bp": dict(pivot=I.v("porte_piece", "bp_z"), disque=(-91.0, -83.0), poulie=(-83.0, -74.0),
               frein=[(-57, -35.3, -82.5, -50, -45, 13), (-57, -30, -99, -91.5, -45, 13), (-57, -42, -99, -50, -45, 13)],
               doigt=[(35.3, 57, -82.5, -50, -45, 13), (30, 57, -82.5, -71, -13, 13)],
               vis_tangente=[(-20, 20, -95, -79, 42, 58)]),
}
