#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Test ajoute apres la revue : un bloc rigide sur quatre appuis, loin de l'origine, doit basculer comme la formule a la main.
Le premier modele ramenait tous les appuis du sol a l'origine ; l'equilibre des efforts ne le voyait pas."""
import sys
import numpy as np
import machine as A

m = A.Modele(A.parametres())
m.noeud("SOL", (0, 0, 0))
m.sol.append("SOL")
C, a, b, h, k, F = np.array([-250., 300., 40.]), 30., 20., 100., 5000., 10.
m.noeud("tete", C+[0, 0, h])
for i in (-1, 1):
    for j in (-1, 1):
        n = m.noeud(f"p{i}{j}", C+[a*i, b*j, 0])
        m.rigide(n, "tete")
        m.ressort("SOL", n, [k, k, k, 0, 0, 0], "appui")
m.assemble()
faux = 0
for axe, l in ((0, a), (1, b)):
    u = m.resout(m.force("tete", F*np.eye(3)[axe]))[0][6*m.nom["tete"]+axe, 0]
    main = F/(4*k)+F*h*h/(4*k*l*l)
    e = abs(u/main-1)
    faux |= e > .005
    print("xy"[axe], f"modele {u:.6f} mm, a la main {main:.6f} mm, ecart {100*e:.2f} %", "FAIL" if e > .005 else "PASS")
sys.exit(faux)
