# SPDX-License-Identifier: GPL-3.0-only
"""Accès aux éléments finis r6, avec la CORRECTION du palier gauche : dans r4 à r6 ce palier est un bloc plein, l'arbre
et le roulement y sont fondus (collés) et le berceau est tenu des deux côtés. Ici le bloc est alésé au diamètre du roulement."""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
R6 = ICI.parent/"cube-200-r6"
sys.path.insert(0, str(R6/"fem"))
import fem            # noqa: E402
import machine as M   # noqa: E402

_volume = fem._volume


def _volume_alese(s):
    if not s.get("alesage"):
        return _volume(s)
    import gmsh
    o = gmsh.model.occ
    x, y, z = s["pos"]
    a = s["demi"][0]
    zc, d = s["alesage"]
    v = _volume(dict(s, alesage=None))
    v, _ = o.cut(v, [(3, o.addCylinder(x-a-1, y, zc, 2*a+2, 0, 0, d/2))])
    return v


fem._volume = _volume_alese
_piece = M.piece


def piece(dossier, A, C, corrige=True, **kw):
    l, mats = _piece(dossier, A=A, C=C, **kw)
    if corrige:
        o = M.solides(dossier, A=A, C=C, brut=kw.get("brut", 200))["roulement A 6008"]
        p = next(s for s in l if s["nom"] == "palier A -1")
        p["alesage"] = (o["pos"][2], 2*o["demi"][0])
    return l, mats


M.piece = piece
