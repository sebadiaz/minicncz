#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Fleche de la variante plus grande : memes modeles et hypotheses que L8, geometrie de cad/grande."""
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import simule             # noqa: E402,F401  (installe la geometrie et le domaine)
import raideur as R       # noqa: E402

print("Elements finis des pieces imprimees")
fe = R.pieces_fem()
poses = [(bp, bo, q) for bp, bo, q in R.A.domaine() if bp in (0, 45, 90) and bo in (-30, 0, 30)]
print(f"\nPire fleche outil/piece sous {R.F:.0f} N sur {len(poses)} poses, um")
pires = {}
for n in ("bas", "moyen", "haut"):
    v, pose = max(((R.fleche(sum(c for _, c in R.chaine(fe, n, *p))), p) for p in poses), key=lambda t: t[0])
    pires[n] = pose
    print(f"  {n:6s} : 30 N {v:6.1f} | 10 N {v/3:5.1f} | 5 N {v/6:5.1f}   (Bp={pose[0]} Bo={pose[1]})")
el = R.chaine(fe, "moyen", *pires["moyen"]); ref = R.fleche(sum(c for _, c in el))
print(f"\nA la pire pose (moyen, {ref:.0f} um) : gain si l'element etait rigide")
for nom, c in sorted(el, key=lambda t: R.fleche(sum(c for n, c in el if n != t[0]))):
    print(f"  {nom:24s} {ref-R.fleche(sum(c for n, c in el if n != nom)):6.1f}")
