#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Interferences, courses et raideur de la variante plus grande (reutilise les scripts de L8)."""
import sys
from itertools import product
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ICI = Path(__file__).parent
sys.path.insert(0, str(ICI.parents[1]/"cad"/"grande")); sys.path.insert(0, str(ICI.parent/"L8-compacte"))
import grande as G       # noqa: E402  (doit preceder assemblage)
import assemblage as A   # noqa: E402

Y_MAX = 10.0             # au-dela, l'axe C amene le point devant l'outil


def points():
    r, bas, top = G.RAYON, G.BAS, G.BAS+G.HAUT
    for y in (-Y_MAX, 0, Y_MAX):
        for x in (-r, -r/2, 0, r/2, r):
            yield np.array([x*np.sqrt(1-(y/r)**2), y, top]), np.array([0, 0, 1.0])
        for s, z in product((-1, 1), (0, (top)/2, top)):
            yield np.array([s*np.sqrt(r*r-y*y), y, z]), np.array([s*np.sqrt(1-(y/r)**2), y/r, 0])


A.points = points
_domaine = A.domaine


def domaine():
    """Regle d'usage : l'axe C amene le point a usiner du cote haut (x piece <= 0 des que le berceau penche)."""
    for bp, bo, q in _domaine():
        n = np.array([0, 0, 1.0]) if q[2] >= G.BAS+G.HAUT else np.array([q[0], q[1], 0])/G.RAYON
        abord = (A.Ry(bp) @ n) @ (A.Ry(bo) @ [0, 0, 1])    # cos(angle normale / outil) : <= 70 deg (nez de broche)
        if abord >= 0.34 and (bp == 0 or q[0] <= 1e-9):
            yield bp, bo, q


A.domaine = domaine

if __name__ == "__main__":
    pieces = A.charge()
    pire, courses, n = {}, [], 0
    for bp, bo, q in A.domaine():
        x, y, z = A.axes(bp, bo, q); courses.append((x, y, z)); n += 1
        for k, v in A.interferences(pieces, A.poses(bp, bo, x, y, z)).items():
            if v > pire.get(k, (0,))[0]:
                pire[k] = (v, bp, bo, q.round(1).tolist())
    c = np.array(courses)
    print(f"piece Ø{2*G.RAYON:.0f} x {G.HAUT:.0f} : {len(pieces)} solides, {n} poses")
    for i, a in enumerate("XYZ"):
        print(f"  course {a} utilisee : {c[:, i].min():6.1f} a {c[:, i].max():5.1f} mm")
    print(f"paires qui se penetrent (> 1 mm3) : {len(pire)}")
    for k, v in sorted(pire.items(), key=lambda t: -t[1][0]):
        print(f"  {k[0]:20s} {k[1]:20s} {v[0]:8.0f} mm3  Bp={v[1]} Bo={v[2]} q={v[3]}")
    # pieces flottantes : chaque solide doit toucher (a 0,6 mm) au moins un autre
    T = A.poses(0, 0, *A.axes(0, 0, np.array([0, 0, G.BAS+G.HAUT])))
    objs = {n: p[3].transform(T[p[0]][:3].tolist()) for n, p in pieces.items()}
    seuls = [(n, round(min(m.min_gap(o, 20.0) for k, o in objs.items() if k != n), 1)) for n, m in objs.items()]
    print("solides sans contact (jeu au plus proche, mm) :", [(n, d) for n, d in seuls if d > 0.6])
    # montage : chaque roulement d'inclinaison doit pouvoir sortir de son logement le long de y
    for nom, sens, logement in (("roulement_bp_av", 1, "montant_avant"), ("roulement_bp_ar", -1, "montant_arriere"),
                                ("roulement_bo_av", -1, "chariot_z"), ("roulement_bo_ar", 1, "chariot_z")):
        v = max((pieces[nom][3].translate((0, sens*d, 0)) ^ pieces[logement][3]).volume() for d in (2, 5, 9))
        print(f"  extraction {nom:16s} hors de {logement:16s}: {'libre' if v < 1 else f'BLOQUEE ({v:.0f} mm3)'}")
