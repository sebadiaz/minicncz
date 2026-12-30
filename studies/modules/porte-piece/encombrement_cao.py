#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Place disponible sous le berceau L10, Bp de 0 a 90 deg : distance CAO (gmsh/OCC) entre un cylindre coaxial a C,
partant de -56 mm sous le pivot, et les pieces fixes par rapport au berceau. Lecture seule de cad/l10. mm.
Lent (dizaines de secondes) : a relancer si la CAO change ; modele.py n'en reprend que le resultat."""
import math
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[3]/"cad/l10"))
import gmsh                 # noqa: E402
gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 0)
import l10                  # noqa: E402
occ, Z = gmsh.model.occ, l10.Z
P = l10.pieces(tetes=False)
liste = lambda r: r if isinstance(r, list) else [r]
FIXES = [n for n, (c, _, _) in P.items() if c == "X" and not n.startswith("cable")] + ["platine_x", "vis_x", "rail_xa", "rail_xb"]


def garde(solides, fixes, pas=7.5):
    """Garde minimale et (angle, piece) correspondants, sur Bp = 0..90 par pas (deg)."""
    pire = (1e9, None, None)
    for i in range(int(90/pas)+1):
        s = occ.copy(solides)
        occ.rotate(s, 0, 0, Z, 0, 1, 0, math.radians(i*pas))
        for n, sol in fixes.items():
            for a in s:
                for b in sol:
                    pire = min(pire, (occ.getDistance(*a, *b)[0], i*pas, n))
        occ.remove(s, recursive=True)
    return pire


fixes = {n: liste(P[n][2]()) for n in FIXES}
print("L10 tel que dessine, moteur C   :", "garde %.1f mm a Bp %.0f (%s)" % garde(liste(P["moteur_c"][2]()), fixes))
print("L10 tel que dessine, ecrou/nez  :", "garde %.1f mm a Bp %.0f (%s)" % garde(liste(P["nez"][2]()), fixes))
for r in (25, 27, 32):
    for bas in (108, 120, 127, 130):
        c = occ.addCylinder(0, 0, Z-56, 0, 0, 56-bas, r)
        g = garde([(3, c)], fixes)
        print(f"cylindre R{r}, fond a -{bas} : garde %.1f mm a Bp %.0f (%s)" % g)
gmsh.finalize()
