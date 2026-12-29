#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Raideur laterale attendue : barre PLA pleine contre triangle de deux tiges M8, liaisons EXCLUES.
E et section resistante = valeurs usuelles supposees, non mesurees."""
import numpy as np
F, L, W = 30.0, 110.0, 60.0
for b, h in [(20, 20), (40, 20), (60, 20)]:
    d = F*L**3/(3*3000.0*h*b**3/12)
    print(f"barre PLA {b}x{h} mm : {d*1000:6.1f} um sous {F:.0f} N, kt = {F/d/1000:5.2f} N/um")
lg = np.hypot(L, W/2)
kt = 2*200e3*36.6/lg*((W/2)/lg)**2/1000
print(f"triangle 2 tiges M8 (base {W:.0f} mm) : kt = {kt:4.1f} N/um, soit {F/kt:4.1f} um sous {F:.0f} N")
