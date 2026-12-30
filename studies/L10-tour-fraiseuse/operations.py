#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Operations temoins sur la piece T2 (ou T1) : sequences (etiquette, coupe autorisee, x, y, z, bp, bo, c).
Poses HYPOTHESES de gamme, sans valeur de procede. Origine piece au pivot Bp ; face finie a h = l10.FACE."""
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from cinematique import inverse, l10, A     # noqa: E402

FACE = l10.FACE
RF, RA = l10.T["fini"][0]/2, l10.T["alesage"]/2
RB = l10.T["brut"][0]/2
BAS = FACE - l10.T["fini"][1]              # bas de la partie finie
GARDE = 8.0                                # approche/retrait le long de l'axe outil
Z_SUR = 44.0                               # altitude de transition


def etape(p, bp=0.0, bo=0.0, c=0.0):
    return np.array([*inverse(np.array(p, float), bp, bo, c), bp, bo, c])


def recule(e, d=GARDE):
    """Meme pose, outil recule de d le long de son axe."""
    a = A.Ry(e[4]) @ [0, 0, 1.0]
    r = e.copy(); r[0] -= a[0]*d; r[2] += a[2]*d
    return r


def tours(e, angle=360.0):
    """Meme position, la broche piece tourne (les mors et les vis ne sont pas de revolution)."""
    f = e.copy(); f[5] = angle
    return [f, e]


def operation(nom, travail):
    """approche, travail, retrait : la coupe (contact outil/brut) n'est autorisee que sur ces trois segments."""
    s = [(f"{nom}: approche", True, recule(travail[0]))]
    s += [(f"{nom}: travail", True, e) for e in travail]
    return s + [(f"{nom}: retrait", True, recule(travail[-1]))]


def gamme(mode):
    bas_outil = max(BAS, l10.MORS + 3)           # toute la longueur finie, a 3 mm au moins des mors
    if mode == "tournage":
        d0, d1 = etape((-RB-1, 0, FACE)), etape((0, 0, FACE))      # jusqu'au centre
        h0, h1 = etape((-RF, 0, FACE+1)), etape((-RF, 0, bas_outil))
        dehors = etape((-RB-1, 0, bas_outil))               # degagement radial avant de remonter
        return [("dressage", operation("dressage", [d0, *tours(d0), d1, *tours(d1)])),
                ("chariotage", operation("chariotage", [h0, h1, *tours(h1), dehors]))]
    if mode == "alesage":
        fond = FACE - 12                        # barre Ø4 : porte-a-faux limite
        a0, a1 = etape((-(RA-2), 0, FACE+1)), etape((-(RA-2), 0, fond))
        return [("alesage", operation("alesage", [a0, a1, *tours(a1), a0]))]     # ressort par le meme chemin
    h = FACE - 9
    ops = []
    for c in (0.0, 180.0):
        # Bp = 90 : axe piece horizontal ; point q du repere berceau -> p = Rz(-c) q
        pts = [etape(A.Rz(c).T @ np.array([-(RF-2), y, hh]), 90, 0, c) for hh, sens in ((h-3, 1), (h+3, -1))
               for y in (-10*sens, 10*sens)]
        ops.append((f"meplat {c:.0f}", operation(f"meplat {c:.0f}", pts)))
    q = np.array([-RF, 0.0, h]); prof = np.array([4.0, 0, 0])
    ops.append(("percage radial", operation("percage radial", [etape(A.Rz(90).T @ q, 90, 0, 90),
                                                               etape(A.Rz(90).T @ (q+prof), 90, 0, 90)])))
    q = np.array([-9.0, 0.0, FACE])
    fin = q + A.Ry(45).T @ np.array([0, 0, -4.0])          # plongee le long de l'axe outil vu de la piece
    ops.append(("percage 45", operation("percage 45", [etape(q, 45, 0, 0), etape(fin, 45, 0, 0), etape(q, 45, 0, 0)])))
    return ops


def sequence(mode):
    """Enchaine les operations avec degagement : montee a Z_SUR avant tout changement d'orientation."""
    depart = np.array([0.0, 0.0, Z_SUR, 0, 0, 0])
    s = [("depart", False, depart)]
    for _, op in gamme(mode):
        entree, sortie = op[0][2], op[-1][2]
        haut = lambda e, o: np.array([o[0], o[1], Z_SUR, o[3], o[4], o[5]])
        s.append(("transition: orientation", False, np.array([s[-1][2][0], s[-1][2][1], Z_SUR, *entree[3:]])))
        s.append(("transition: au-dessus", False, haut(None, entree)))
        s += op
        s.append(("transition: degagement", False, haut(None, sortie)))
    s.append(("retour", False, depart))
    return s
