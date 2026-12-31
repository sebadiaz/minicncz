#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Totaux d'inventaire et sensibilite de la matrice (jugements anticipes, pas des mesures).

score = 100 * somme(poids*note) / (3 * somme(poids)) ; bornes basse et haute des intervalles."""
import csv
from pathlib import Path
HERE = Path(__file__).parent
ARCH = "ABCD"
SCENARIOS = {
    "egal": {},
    "FDM x4, masse et cout x2": {"fdm": 4, "masse": 2, "cout": 2},
    "rigidite, jeu, calibration x3": {"rigidite": 3, "jeu": 3, "calibration": 3},
    "acces x5, outils x3": {"acces": 5, "outils": 3},
}
rows = lambda name: list(csv.DictReader((HERE / name).open()))
inv = rows("inventaire.csv")
print("Totaux inventaire (references/pieces)")
print("  " + "  ".join(f"{a}={sum(int(r[a+'_ref']) for r in inv)}/{sum(int(r[a+'_pieces']) for r in inv)}" for a in ARCH))
notes = rows("notes.csv")
print("Scores (min-max)")
for name, w in SCENARIOS.items():
    out = []
    for a in ARCH:
        bounds = []
        for i in (0, -1):
            s = sum(w.get(r["critere"], 1) * int(r[a].split("-")[i]) for r in notes)
            bounds.append(100 * s / (3 * sum(w.get(r["critere"], 1) for r in notes)))
        out.append(f"{a}={bounds[0]:.0f}-{bounds[1]:.0f}")
    print(f"  {name:32s} " + "  ".join(out))
