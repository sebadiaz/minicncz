#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Modele direct et inverse avec C. p : point dans le repere piece (origine au pivot Bp) ; a : axe outil vers la broche.
Verifie contre les transformations de assemblage.poses (code de sortie 1 en cas d'ecart)."""
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ICI = Path(__file__).parent
sys.path.insert(0, str(ICI.parents[1]/"cad"/"l10")); sys.path.insert(0, str(ICI.parent/"L8-compacte"))
import l10                # noqa: E402
import assemblage as A    # noqa: E402

M = l10.M


def Rz(c):
    return A.Rz(c)


def direct(x, y, z, bp, bo, c):
    pointe = np.array([0, y, M.ZO+z]) + A.Ry(bo) @ [0, 0, -M.LO]
    piv = np.array([x, 0, M.ZP])
    p = Rz(c).T @ A.Ry(bp).T @ (pointe-piv)
    a = Rz(c).T @ A.Ry(bp).T @ A.Ry(bo) @ [0, 0, 1.0]
    return p, a


def inverse(p, bp, bo, c):
    """Position des chariots amenant la pointe sur p pour des angles donnes."""
    return A.axes(bp, bo, Rz(c) @ p)


if __name__ == "__main__":
    g = np.random.default_rng(1); pire_ar = pire_as = 0.0
    for _ in range(500):
        bp, bo, c = g.uniform(0, 90), g.uniform(-30, 30), g.uniform(-180, 180)
        p = g.uniform(-30, 30, 3)
        x, y, z = inverse(p, bp, bo, c)
        q, a = direct(x, y, z, bp, bo, c)
        pire_ar = max(pire_ar, np.abs(q-p).max())
        T = A.poses(bp, bo, x, y, z, c)
        piece = T["C"] @ np.r_[p+[0, 0, M.ZP], 1]                 # p, lie a la piece
        pointe = T["tete"] @ [0, 0, M.ZO-M.LO, 1]
        pire_as = max(pire_as, np.abs(piece[:3]-pointe[:3]).max())
    print(f"direct/inverse : {pire_ar:.2e} mm ; contre assemblage.poses : {pire_as:.2e} mm (500 tirages)")
    sys.exit(0 if max(pire_ar, pire_as) < 1e-9 else 1)
