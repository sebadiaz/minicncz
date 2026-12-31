#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Liste de debit et de visserie principale, deduite de la geometrie (mm)."""
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ICI = Path(__file__).parent
sys.path.insert(0, str(ICI.parents[1]/"studies"/"L7-hexapode"))
import pieces                          # noqa: E402
from machine import COL_L, DEBORD, GEO, noeuds_cage, DESSIN  # noqa: E402

pts, dirs = noeuds_cage(), pieces.directions_cage()
print(f"colonnes : 12 x tube carre 30x30x2, longueur {COL_L:.0f}")
print(f"vis : 12 x T8x8, longueur utile {COL_L-60:.0f} (hypothese : montage moteur a verifier sur piece recue)")
print(f"tiges : 12 x M6, entraxe des rotules REGLE a {GEO[2]:.0f} (+- meme valeur pour les douze)")
print("cage : tube carre 20x20x1,5, coupes (entre fonds de douille) :")
total = 0
for n, (a, b) in enumerate(DESSIN["entretoises"]):
    d = np.linalg.norm(pts[b]-pts[a])
    L = d - sum(pieces.depart_douille(dirs[k])+3 for k in (a, b))
    total += L
    print(f"  T{n:02d} {L:6.1f}  de {pieces.nom_noeud(a)} a {pieces.nom_noeud(b)}")
print(f"  total {total/1000:.2f} m en {len(DESSIN['entretoises'])} tubes")
