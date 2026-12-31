#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Ordres de grandeur des efforts en petites passes et fleche correspondante.
kc1.1 et mc sont des HYPOTHESES prudentes, pas des donnees de matiere verifiees."""
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "L3-double-tripode"))
import etude  # noqa: E402

KC11, MC = 800.0, 0.25          # N/mm2, - ; laiton et aluminium confondus


def kc(h):
    """Kienzle : pression de coupe (N/mm2) pour une epaisseur de copeau h (mm)."""
    return KC11 * h**-MC


print("== Tournage : Fc = kc(f) x ap x f (arete a 90 deg) ==")
for ap, f in [(0.1, 0.02), (0.2, 0.05), (0.5, 0.05), (1.0, 0.1)]:
    print(f"ap={ap:4.2f} mm  f={f:4.2f} mm/tr : Fc = {kc(f)*ap*f:5.1f} N")

print("\n== Fraisage de meplat : une dent engagee, Fc = kc(fz) x ap x fz ==")
for ap, fz in [(0.2, 0.01), (0.5, 0.01), (1.0, 0.02)]:
    print(f"ap={ap:4.2f} mm  fz={fz:5.3f} mm : Fc = {kc(fz)*ap*fz:5.1f} N")

print("\n== Percage axial : poussee ~ 0,63 x kc(h) x f x D/2, h = f/2 x sin(59 deg) ==")
for D, f in [(2, 0.01), (3, 0.02), (6, 0.02), (8, 0.02)]:
    print(f"D={D} mm  f={f:4.2f} mm/tr : F = {0.63*kc(f/2*np.sin(np.radians(59)))*f*D/2:5.1f} N")

print("\n== Pire fleche outil/piece (um), beta=30, gamma 0/45/90, k=10 N/um ==")
geos = {"compacte 45/45/90": dict(a=45.0, Rb=45.0, L=90.0), "moyenne 55/55/110": etude.GEOS["55/55/110"]}
for nom, g in geos.items():
    for kt in (10.0, 1.0):
        pire = max(etude.souplesse(gamma, 30, g, np.radians(c), kt=kt, F=1.0)
                   for gamma in (0, 45, 90) for c in range(0, 120, 15))
        print(f"{nom} kt={kt:4.1f} : " + "  ".join(f"{F} N -> {pire*F:5.1f}" for F in (10, 30, 50)))

g = geos["compacte 45/45/90"]
print("\n== Variante compacte ==")
print("emprise plateforme %.0f mm, tige en diagonale %.0f mm" % etude.emprise(g))
print(f"premiere singularite {etude.singularite(g):.0f} deg ; rotule a 30 deg {etude.rotule(g, 30):.1f} deg")
x, y, qo, qp = etude.courses(30, g, True)
print(f"courses beta=30 : X={x:.0f}  Y={y:.0f}  actionneurs O={qo:.0f}  P={qp:.0f} mm")

print("\n== Percage etage : poussee du foret final, approximation haute (ame supposee pleine) ==")
for D in (2, 4, 5, 7):
    for f in (0.01, 0.02):
        print(f"D={D} mm  f={f:4.2f} mm/tr : F <= {0.63*kc(f/2*np.sin(np.radians(59)))*f*D/2:5.1f} N")

print("\n== Barre d'alesage en console : fleche F L^3 / (3 E I), F = 5 N radial (HYPOTHESE) ==")
for d, long_ in [(1.5, 18), (4, 18), (5, 18), (4, 28), (5, 28), (6, 28)]:
    I = np.pi*d**4/64
    v = [5*long_**3/(3*E*I)*1000 for E in (210e3, 600e3)]      # N/mm2 : acier rapide, carbure
    print(f"d={d} mm  porte-a-faux={long_} mm : acier rapide {v[0]:6.1f} um ; carbure {v[1]:6.1f} um")
