#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Eprouvette : frein radial de l'inclinaison Bp (memes diametres et vis que la machine) + logements de
roulements 6806 et 6805 pour regler les jeux d'impression. mm."""
import sys
from pathlib import Path
import numpy as np
import trimesh
sys.dont_write_bytecode = True
ICI = Path(__file__).parent
sys.path.insert(0, str(ICI.parent/"compacte"))
import modele as M  # noqa: E402

box, cyl, U, D = M.box, M.cyl, M.U, M.D


def palier_frein():
    """Bloc a brider sur un bord de table : alesage Ø29,3 comme le montant arriere, 2 trous filetes M5."""
    corps = box(-35, 0, -25, 35, 22, 25)
    return D(corps, cyl((0, 0, 0), "y", 22, 14.65), cyl((0, 11, 0), "z", 26, 2.05), cyl((0, 11, 0), "x", 36, 2.05))


def arbre_levier():
    """Arbre Ø29 + levier : trou de suspension a 100 mm de l'axe (imprime a plat, axe vertical)."""
    corps = U(cyl((0, 0, 0), "z", 32, 14.5), box(-10, -10, 26, 110, 10, 32))
    return D(corps, cyl((100, 0, 20), "z", 20, 3))


def bague(d):
    """Logement de roulement : d = diametre exterieur du roulement + jeu."""
    return D(cyl((0, 0, 0), "z", 9, d/2+4), cyl((0, 0, 2), "z", 7, d/2), cyl((0, 0, 0), "z", 2, d/2-3))


PIECES = dict(palier_frein=palier_frein, arbre_levier=arbre_levier,
              logement_6806=lambda: bague(42.3), logement_6805=lambda: bague(37.3))

if __name__ == "__main__":
    (ICI/"stl").mkdir(exist_ok=True)
    for nom, f in PIECES.items():
        v, fa, n = M.maille(f, 3.0, 64)
        t = trimesh.Trimesh(v, fa, process=True); trimesh.repair.fix_normals(t)
        assert n == 1 and t.is_watertight and max(t.extents) <= 140, (nom, n, t.extents)
        t.export(ICI/"stl"/f"{nom}.stl")
        print(f"{nom:16s} {t.extents[0]:5.0f} x {t.extents[1]:4.0f} x {t.extents[2]:4.0f} mm  {t.volume/1000:5.0f} cm3")
