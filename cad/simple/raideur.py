#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Ordre de grandeur, a la main, de la machine simple sous 5 N. HYPOTHESES, aucune mesure. Tiges : poutre encastree (bas) ou
simplement appuyee (haut), chariot au milieu. ABS : E 2000 MPa plein, 1000 pour un remplissage partiel (H)."""
import math
F = 5.0


def module(L, H, d, appui, ey=32.0):
    """Fleche a la hauteur H au-dessus des tiges, effort en travers : translation + bascule."""
    EI = 2e5*math.pi*d**4/64
    c = L**3/((192 if appui == 0 else 48)*EI)            # mm/N, une tige
    return F*c/2+(F*H/(2*ey)*c)/ey*H


def barre(L, b, h, E):
    return F*L**3/(3*E*b*h**3/12)


def total(d, appui, E):
    t = {"X (hauteur 125)": module(210, 125, d, appui), "Y (hauteur 130)": module(140, 130, d, appui),
         "Z (deport 100)": module(210, 100, d, appui), "colonne ABS": F*170**3/(3*E*(80*96**3-61*80**3)/12),
         "support et collier": barre(75, 60, 34, E), "berceau, 2 joues": barre(92, 80, 28, E), "broche, corps": barre(68, 56, 56, E)}
    return t


# controle : la bascule seule, bras nul, redonne deux tiges en parallele
assert abs(module(100, 0, 8, 1)-F*100**3/(48*2*2e5*math.pi*8**4/64)) < 1e-12
if __name__ == "__main__":
    for d in (8, 12):
        a, b = total(d, 0, 2000), total(d, 1, 1000)
        print(f"tiges Ø{d} : flexion {sum(a.values()):.2f} a {sum(b.values()):.2f} mm sous {F:.0f} N")
        if d == 12:
            for k in a:
                print(f"   {k:20s} {a[k]*1000:4.0f} a {b[k]*1000:4.0f} um")
    print("jeux a rattraper : ecrou 0,05 a 0,30 mm (rattrape par un second ecrou et un ressort), douilles et trous : a regler")
