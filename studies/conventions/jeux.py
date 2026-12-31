#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Convention UNIQUE des jeux et des erreurs a la piece (voir README.md). Longueurs en mm, erreurs en um.
Toute etude posterieure au 2026-12-30 importe ces fonctions au lieu de refaire la conversion."""
import math
import sys


def demi(total_mm):
    """Jeu total (crete a crete, celui des catalogues) en mm -> demi-largeur en um."""
    if total_mm < 0:
        raise ValueError("jeu total negatif : une precharge se declare a part, pas comme un jeu")
    return 500.0*total_mm


def deux_paliers(total_mm, entraxe, porte_a_faux, axial=False):
    """Demi-largeur (um) au point situe a porte_a_faux du palier le plus proche, hors de l'intervalle des deux
    paliers. Pire cas : les deux paliers se decalent en sens opposes. axial=True : pas de bras de levier, et total_mm
    est alors le jeu AXIAL total (voir axial_depuis_radial), jamais le jeu radial du catalogue."""
    if entraxe <= 0 or porte_a_faux < 0:
        raise ValueError("entraxe > 0 et porte_a_faux >= 0 exiges")
    return demi(total_mm)*(1.0 if axial else 1.0+2.0*porte_a_faux/entraxe)


def axial_depuis_radial(radial_total_mm, d_bille, conformite=0.52):
    """Jeu axial total (mm) d'un roulement a gorge profonde. A = (2f-1).D ; cos a0 = 1 - Jr/(2A) ; Ja = 2.A.sin a0.
    conformite f = rayon de gorge / diametre de bille : hypothese (0,515 a 0,53 courants, a sourcer)."""
    if radial_total_mm < 0 or d_bille <= 0 or not 0.5 < conformite < 0.6:
        raise ValueError("entree absurde")
    a = (2*conformite-1)*d_bille
    c = 1-radial_total_mm/(2*a)
    if c <= 0:
        raise ValueError("jeu radial incompatible avec la gorge")
    return 2*a*math.sqrt(1-c*c)


def angulaire(total_au_rayon_mm, rayon, distance):
    """Jeu total mesure au rayon d'une transmission (courroie, engrenage) -> demi-largeur (um) a la distance."""
    return demi(total_au_rayon_mm)*distance/rayon


def sur_cote(radial_um, cote):
    """Erreur radiale ou lineaire (demi-largeur) -> demi-largeur sur la cote ('diametre' ou 'lineaire')."""
    return radial_um*{"diametre": 2.0, "lineaire": 1.0}[cote]


def pire_cas(termes):
    return sum(abs(t) for t in termes)


def quadratique(termes):
    """Seulement pour des termes independants : l'independance doit etre justifiee par l'etude."""
    return math.sqrt(sum(t*t for t in termes))


def autotest():
    proche = lambda a, b: abs(a-b) < 1e-9
    assert proche(demi(0.010), 5.0)
    # broche L10 : 6806 centres a -59,5 et -84,5 du pivot, face finie a +25 : 38,8 um et non 81 (total crete a crete)
    x = deux_paliers(0.010, 25.0, 84.5)
    assert proche(x, 38.8)
    assert proche(deux_paliers(0.010, 25.0, 0.0), 5.0)
    assert proche(deux_paliers(0.010, 25.0, 84.5, axial=True), 5.0)
    # verification independante par deplacement solide des deux paliers
    a, b = 0.005, -0.005
    assert proche(1000*(a+(a-b)/25.0*84.5), x)
    assert proche(sur_cote(x, "diametre"), 77.6)
    assert proche(angulaire(0.1, 19.1, 19.1), 50.0)
    ja = axial_depuis_radial(0.010, 3.969)          # bille d'un 608 (hypothese) : environ 8 fois le jeu radial
    assert 0.07 < ja < 0.09, ja
    # reciproque : a l'angle a0, la bille touche les deux gorges -> le jeu radial est retrouve
    A = 0.04*3.969
    assert proche(2*(A-math.sqrt(A*A-(ja/2)**2)), 0.010) and axial_depuis_radial(0, 4) == 0
    assert proche(quadratique([3, 4]), 5.0) and proche(pire_cas([3, -4]), 7.0)
    for faux in (lambda: demi(-0.01), lambda: deux_paliers(0.01, 0, 10)):
        try:
            faux()
        except ValueError:
            continue
        raise AssertionError("valeur absurde acceptee")
    print("autotest conventions : PASS")


if __name__ == "__main__":
    autotest()
    sys.exit(0)
