#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Machine a deux tripodes avec les raideurs de jambe issues des elements finis (L3 : 55/55/110, beta=30).
Jambe axiale en serie avec l'actionneur (vis T8 + ecrou + butee : raideur HYPOTHESE) ; jeux exclus."""
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "L3-double-tripode"))
import etude  # noqa: E402
from etude import Z, rot, rd, ik  # noqa: E402

G55 = etude.GEOS["55/55/110"]
F = 30.0


def module(theta, chi, k_act, k_leg, kt):
    ps = (np.pi if theta >= 0 else 0.0) + chi
    G, uz = etude.contraintes(abs(theta), ps, G55)
    kk = np.ravel([[1/(c**2/k_act + 1/k_leg), kt] for c in uz])
    C = np.linalg.inv(G.T @ np.diag(kk) @ G)[:3, :3]
    Q = rot(Z, -chi)
    return Q @ C @ Q.T


def pire(k_act, k_leg, kt):
    W = rot(np.array([0, 1.0, 0]), rd(30)) @ etude.M
    v = 0
    for gamma in (0, 45, 90):
        th = rd(gamma-30)/2
        for c in range(0, 120, 15):
            C = module(th, rd(c), k_act, k_leg, kt) + W @ module(th, rd(c), k_act, k_leg, kt) @ W.T
            v = max(v, np.linalg.eigvalsh(C)[-1]*F)
    return v


print(f"Pire fleche outil/piece sous {F:.0f} N, deux tripodes, sans bati, broches ni jeux (um)")
print("raideurs en N/um : k lateral jambe (kt), k axial jambe ; actionneur 5 / 30")
for nom, k_leg, kt in [("jambe V0 (dessin livre), PLA moyen", 4.2, 0.39), ("jambe V2 renforcee, PLA bas", 4.3, 0.38),
                       ("jambe V2 renforcee, PLA moyen", 9.0, 0.70), ("jambe V2 renforcee, PLA haut", 13.6, 0.97),
                       ("noeuds metalliques (borne)", 33.0, 1.96)]:
    print(f"{nom:36s} k={k_leg:5.1f} kt={kt:4.2f} : {pire(5, k_leg, kt):6.0f} / {pire(30, k_leg, kt):6.0f}")
print("\nRaideur laterale de jambe necessaire (k axial 9, actionneur 30) :")
for kt in (1, 2, 4, 8, 16):
    print(f"  kt={kt:2d} N/um : {pire(30, 9.0, kt):5.1f} um")
