#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Alternative : 6 tiges a deux rotules par plateau (6 glissieres verticales), aucune flexion.
Meme effort, meme h, meme beta=30 et memes raideurs axiales que machine.py. Sans jeux, bati, collisions."""
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "L3-double-tripode"))
from etude import Z, M, H, rot, rd  # noqa: E402

A, RB, LT, F = 55.0, 75.0, 110.0, 30.0


def jambes(theta, psi, ecart_plat, ecart_base):
    """Points de plateforme et de base (paires a 120 deg), inclinaison theta dans l'azimut psi."""
    R = rot(np.array([-np.sin(psi), np.cos(psi), 0]), theta)
    out = []
    for c in (0, 120, 240):
        for s in (-1, 1):
            a = R @ (A*np.array([np.cos(rd(c+s*ecart_plat)), np.sin(rd(c+s*ecart_plat)), 0]))
            b = RB*np.array([np.cos(rd(c+s*ecart_base)), np.sin(rd(c+s*ecart_base)), 0])
            d2 = np.sum((a[:2]-b[:2])**2)
            if d2 >= LT**2:
                return None
            b[2] = a[2]-np.sqrt(LT**2-d2)
            out.append((a, (a-b)/LT, R))
    return out


def compliance(theta, psi, geo, k_act, k_tige):
    j = jambes(abs(theta), psi if theta >= 0 else psi-np.pi, *geo)
    if j is None:
        return None
    P = j[0][2] @ (H*Z)
    G = np.array([np.r_[u, np.cross(a-P, u)] for a, u, _ in j])
    k = [1/(u[2]**2/k_act + 1/k_tige) for _, u, _ in j]
    K = G.T @ np.diag(k) @ G
    if np.linalg.cond(K) > 1e10:
        return None
    return np.linalg.inv(K)[:3, :3]


def pire(geo, k_act, k_tige):
    W = rot(np.array([0, 1.0, 0]), rd(30)) @ M
    v = 0
    for gamma in (0, 45, 90):
        th = rd(gamma-30)/2
        for c in range(0, 120, 15):
            Q = rot(Z, rd(c))                        # calage de l'ensemble autour de son axe
            C = compliance(th, np.pi-rd(c), geo, k_act, k_tige)
            if C is None:
                return np.inf
            C = Q @ C @ Q.T
            v = max(v, np.linalg.eigvalsh(C + W @ C @ W.T)[-1]*F)
    return v


GEOS = [(p, b) for p in (10, 20, 30) for b in (30, 45, 55)]
best = min(GEOS, key=lambda g: pire(g, 30, 9))
print(f"a={A:.0f} Rb={RB:.0f} L={LT:.0f}, meilleur ecartement (plateforme, base) = {best} deg parmi {len(GEOS)}")
print(f"Pire fleche outil/piece sous {F:.0f} N (um), actionneur 5 / 30 N/um")
for nom, k in [("tige + 2 rotules, k=4 (bas)", 4), ("tige + 2 rotules, k=9", 9), ("tige + 2 rotules, k=20 (haut)", 20)]:
    print(f"{nom:32s}: {pire(best, 5, k):6.0f} / {pire(best, 30, k):6.0f}")
