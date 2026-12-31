#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Convergence de maillage de la tete : terme de souplesse sous la pointe d'outil."""
import sys
import numpy as np
sys.dont_write_bytecode = True
import raideur as R  # noqa: E402

zo = R.M.ZO
for h, courbure in ((6.0, 10), (4.0, 14), (3.0, 18)):
    R.COURBURE = courbure
    C = R.fem("tete", R.M.tete, R.cyl_r(15, lambda c: c[1] > 45), R.cyl_r(20.15), (0, 0, zo+5), h=h)
    v = np.linalg.eigvalsh(R.vers(C, np.array([0, 0, zo+5.]), np.array([0, 0, zo-R.M.LO])))[-1]*R.F*1000
    print(f"  h={h} : {v:.1f} um sous {R.F:.0f} N", flush=True)
