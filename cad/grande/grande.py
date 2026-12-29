#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Variante plus grande de la machine a deux berceaux : piece Ø60 x 40. Seules les pieces qui changent
sont redefinies ; le reste vient de cad/compacte/modele.py. mm."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parents[1]/"compacte"))
import modele as M  # noqa: E402

RAYON, HAUT = 30.0, 40.0          # piece : rayon, hauteur ; sa base est 7,5 sous le pivot
BAS = -7.5
XM = 165.0                        # face du moteur X (130 sur la petite machine)

box, cyl, U, D, occ = M.box, M.cyl, M.U, M.D, M.occ
_petite = M.pieces
_table_x = M.table_x
_montant = M.montant


# ---------- corrections issues de la revue L8 ----------
def portee(y0, y1, z, r=15):
    return cyl((0, y0, z), "y", y1-y0, r)


def montant(s):
    """Arriere : portee ouverte cote interieur, puis collier fendu qui pince le tourillon (blocage Bp)."""
    if s < 0:
        return _montant(-1)
    z = M.ZP
    corps = box(-35, 48, 61, 35, 70, z+25)
    return D(corps, portee(48, 55, z, 21.15), portee(55, 70, z, 14.65), box(-1, 55, z, 1, 70, z+26),
             cyl((-36, 62.5, z+20), "x", 72, 2.2))


def tourillon_avant():
    """Flasque logee dans le bras, arbre Ø29 ; 2 vis mises depuis l'interieur du berceau."""
    z = M.ZP
    corps = U(box(-18, -47, z-18, 18, -40, z+18), portee(-83, -47, z, 14.5), portee(-54.5, -47.5, z))
    return D(corps, *[cyl((dx, -60, z), "y", 21, 1.25) for dx in (-11, 11)])


def berceau():
    z = M.ZP
    arriere = [portee(46, 70, z, 14.5), portee(48, 55, z), portee(46, 48, z, 18)]
    corps = U(box(-26, -46, z-75, 26, 46, z-45), box(-18, -46, z-75, 18, -34, z+18), box(-18, 34, z-75, 18, 46, z+18),
              *arriere, box(24, -23, z-99, 74, 23, z-95), box(24, -23, z-99, 28.6, 23, z-60))
    trous = [cyl((0, 0, z-100), "z", 71, 20.15), cyl((50, 0, z-100), "z", 6, 12),
             box(-18.1, -46, z-18.1, 18.1, -40, z+18.1), cyl((-27, 0, z-60), "x", 8, 1.7)]     # vis pointeau cartouche
    trous += [cyl((dx, -41, z), "y", 8, 1.7) for dx in (-11, 11)]
    trous += [cyl((50+dx, dy, z-100), "z", 6, 1.7) for dx in (-15.5, 15.5) for dy in (-15.5, 15.5)]
    return D(corps, *trous)


def chariot_z():
    """Portees ouvertes vers l'avant et vers l'arriere ; fente + vis = blocage Bo."""
    z = M.ZO
    corps = U(box(-50, 92, z-47, 66, 102, z+93), box(-28, 48, z-28, 28, 92, z+28),
              box(-24, 52, z+47, 24, 56, z+93), box(-24, 56, z+91, 24, 92, z+93), box(47, 102, z-12, 75, 122, z+12))
    trous = [portee(47, 55, z, 21.15), portee(85, 103, z, 21.15), portee(55, 60, z, 16.5),
             portee(60, 80, z, 14.65), portee(80, 85, z, 16.5),
             box(-1, 60, z, 1, 80, z+29), cyl((-29, 70, z+21), "x", 58, 2.2),
             cyl((62, 111, z-13), "z", 26, 5.2), box(-21.3, 91, z+48.7, 21.3, 97, z+91), cyl((0, 51, z+70), "y", 6, 12)]
    trous += [cyl((dx, 51, z+70+dz), "y", 6, 1.7) for dx in (-15.5, 15.5) for dz in (-15.5, 15.5)]
    return D(corps, *trous)


def tete():
    z = M.ZO
    corps = U(box(-28, -28, z-25, 28, 34, z+35), portee(34, 97, z, 14.5), portee(47.5, 54.5, z), portee(85, 92, z),
              box(26, -23, z+37, 76, 23, z+41), box(26, 14, z-25, 30.6, 23, z+41))
    trous = [cyl((0, 0, z-26), "z", 62, 20.15), cyl((52, 0, z+36), "z", 6, 9), cyl((-29, 0, z+5), "x", 10, 1.7)]
    trous += [cyl((52+dx, 0, z+36), "z", 6, 1.7) for dx in (-14.5, 14.5)]
    return D(corps, *trous)


def vis_nema(c, axe):
    """4 trous M3 (entraxe 31) et le degagement Ø23 du bossage, autour du centre c d'une face NEMA17."""
    i = "xyz".index(axe); j, k = [a for a in range(3) if a != i]
    out = []
    for dj, dk in [(0, 0)] + [(a, b) for a in (-15.5, 15.5) for b in (-15.5, 15.5)]:
        p = list(c); p[i] -= 6; p[j] += dj; p[k] += dk
        out.append(cyl(p, axe, 12, 1.7 if dj else 11.5))
    return out


M.montant, M.berceau, M.tourillon_avant, M.chariot_z, M.tete = montant, berceau, tourillon_avant, chariot_z, tete


def pieces():
    P = _petite()

    def remplace(nom, f):
        P[nom] = (*P[nom][:2], f)
    remplace("platine_x", lambda: [box(-XM, -60, 0, XM-4, 60, 10)])
    for s, y in (("a", -35), ("b", 35)):
        remplace(f"rail_x{s}", lambda y=y: M.rail("x", (0, y, 10), 2*XM-10))
    remplace("vis_x", lambda: [cyl((-XM+5, 0, 22), "x", 2*XM-27, 4)])
    remplace("moteur_x", lambda: M.nema((XM, 0, 22), "x", -1))
    remplace("support_moteur_x", lambda: D(U(box(XM-4, -23, 0, XM, 23, 44), box(XM-25, -23, 10, XM, -12, 14),
                                             box(XM-25, 12, 10, XM, 23, 14)), *vis_nema((XM, 0, 22), "x")))
    remplace("support_moteur_y", lambda: D(U(box(-23, 211, -30, 23, 215, 34), box(-23, 185, 0, -14, 211, 4),
                                             box(14, 185, 0, 23, 211, 4)), *vis_nema((0, 215, 12), "y")))
    remplace("palier_moteur_z", lambda: D(U(box(40, 90, 130, 84, 134, 134), box(40, 134, 100, 84, 155, 134)),
                                          box(-40, 115, 35, 40, 155, 385), *vis_nema((62, 111, 130), "z")))
    remplace("table_x", _table_x)
    remplace("piece", lambda: D(cyl((0, 0, M.ZP+BAS), "z", HAUT, RAYON),
                                box(RAYON-4, -RAYON-1, M.ZP+BAS-1, RAYON+1, RAYON+1, M.ZP+BAS+HAUT+1)))
    z, zo = M.ZP, M.ZO
    # roulements d'inclinaison et poulies replaces
    remplace("roulement_bp_av", lambda: M.grand_palier((0, -54.5, z)))
    remplace("roulement_bo_av", lambda: M.grand_palier((0, 47.5, zo)))
    remplace("roulement_bo_ar", lambda: M.grand_palier((0, 85, zo)))
    remplace("poulie_bo", lambda: M.poulie((0, 37, zo), "y", 10.5, 26, 14.6))
    # porte-piece : plateau sur le nez de la broche
    remplace("arbre_c", lambda: U(cyl((0, 0, z-114), "z", 88, 6), cyl((0, 0, z-26), "z", 12.5, 9.5)))
    P["plateau_piece"] = ("C", "alu", lambda: [cyl((0, 0, z+BAS-6), "z", 6, 25)])
    P["poulie_c_moteur"] = ("berceau", "pla", lambda: M.poulie((50, 0, z-113), "z", 11, 8, 2.6))
    # arrets axiaux
    for n, corps, zz, ep in (("bague_c0", "C", z-96, 6), ("bague_c1", "C", z-30, 4),
                             ("bague_o0", "outil", zo-31, 6), ("bague_o1", "outil", zo+35, 4)):
        P[n] = (corps, "acier", lambda zz=zz, ep=ep: M.anneau((0, 0, zz), "z", ep, 9, 6.05))
    P["bague_bo"] = ("tete", "pla", lambda: M.anneau((0, 92, zo), "y", 5, 18, 14.55))
    return P


M.pieces = pieces
