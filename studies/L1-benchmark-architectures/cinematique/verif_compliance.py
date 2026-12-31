#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Controle independant de la raideur d'actionneur ramenee sur la tige.

Voie 1 (torseurs) : G^T diag(k/u_z^2, k_tangentiel) G, tangentes quasi rigides.
Voie 2 (cinematique inverse) : C = P diag(1/k) P^T, P = d(position pointe)/dq,
obtenue par differences finies, sans torseurs ni formule de tige.
Les deux matrices de compliance translation doivent coincider."""
import numpy as np
from tripode import *
a = GEO["a"]; k = 10e3; h = 100.0; Z0 = 170.0

def tip(x):  # x = (z, tx, ty)
    p, R = pose(x[0], np.hypot(x[1], x[2]), np.arctan2(x[2], x[1]), a)
    return p + R @ (h * Z)

def q_of(x):
    return ik(x[0], np.hypot(x[1], x[2]), np.arctan2(x[2], x[1]))[0]

worst = 0.0
for th, ps in [(10, 20), (30, 60), (45, 180), (45, 37)]:
    th, ps = np.radians(th), np.radians(ps)
    x = np.array([Z0, th*np.cos(ps), th*np.sin(ps)])
    E = 1e-5*np.eye(3)
    Jt = np.column_stack([(tip(x+e)-tip(x-e))/2e-5 for e in E])
    Jq = np.column_stack([(q_of(x+e)-q_of(x-e))/2e-5 for e in E])
    P = Jt @ np.linalg.inv(Jq)
    C2 = P @ P.T / k
    _, B, A, _, _ = ik(Z0, th, ps); tp = tip(x); G = []; kk = []
    for i, f in enumerate(AZ):
        u = (A[i]-B[i])/GEO["L"]
        G += [np.r_[u, np.cross(A[i]-tp, u)], np.r_[tang(f), np.cross(A[i]-tp, tang(f))]]
        kk += [k/u[2]**2, 1e9*k]
    G = np.array(G)
    C1 = np.linalg.inv(G.T @ np.diag(kk) @ G)[:3, :3]
    err = np.abs(C1-C2).max()/np.abs(C2).max(); worst = max(worst, err)
    print(f"theta={np.degrees(th):4.0f} psi={np.degrees(ps):4.0f} : ecart relatif {err:.1e}")
assert worst < 1e-4, "les deux voies divergent"
print("OK")
