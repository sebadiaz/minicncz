#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Robustesse des resultats L1 : marge a la singularite, hypotheses de raideur,
courses avec et sans C, debattement de rotule. Geometries et raideurs = HYPOTHESES."""
import numpy as np
from tripode import *
PSI = np.radians(np.arange(0, 360, 5))
rd = np.radians

def geo(Rb): return dict(a=75.0, Rb=Rb, L=150.0)

def contraintes(th, ps, g, h):
    _, B, A, R, p = ik(0, th, ps, g); P = p + R @ (h*Z); G = []; uz = []
    for i, f in enumerate(AZ):
        u = (A[i]-B[i])/g["L"]
        G += [np.r_[u, np.cross(A[i]-P, u)], np.r_[tang(f), np.cross(A[i]-P, tang(f))]]; uz.append(u[2])
    return np.array(G), uz

def pire_um(th, g, h=100.0, kt=10.0, krot=None, k=10.0, F=100.0):
    """Fleche max (um) sous F (N) ; raideurs en N/um."""
    worst = 0
    for ps in PSI:
        G, uz = contraintes(th, ps, g, h); kk = []
        for c in uz:
            ka = k/c**2
            if krot: ka = 1/(1/ka + 1/krot)
            kk += [ka, kt]
        C = np.linalg.inv(G.T @ np.diag(kk) @ G)[:3, :3]
        worst = max(worst, np.linalg.eigvalsh(C)[-1])
    return worst*F

print("== Premiere inclinaison singuliere (det G change de signe), pas 0,5 deg ==")
for Rb in [75, 105, 120]:
    g = geo(Rb); found = []
    for ps in PSI:
        G, _ = contraintes(0, ps, g, 100); s0 = np.sign(np.linalg.det(G))
        for th in np.arange(0.5, 85, 0.5):
            try: G, _ = contraintes(rd(th), ps, g, 100)
            except AssertionError: break
            if np.isnan(G).any(): break
            if np.sign(np.linalg.det(G)) != s0: found.append((th, np.degrees(ps))); break
    print(f"Rb={Rb}: " + (f"theta={min(found)[0]:.1f} deg (psi={min(found)[1]:.0f})" if found else "aucune trouvee"))

print("\n== Pire fleche d'un tripode (um), theta = 0 / 30 / 45 deg ==")
cases = [("reference k_t=10", {}), ("k_t=3", dict(kt=3)), ("k_t=1", dict(kt=1)),
         ("rotule 10 N/um en serie", dict(krot=10)), ("h=150 mm", dict(h=150))]
for name, kw in cases:
    for Rb in [120, 75]:
        print(f"{name:26s} Rb={Rb:3d} : " + " / ".join(f"{pire_um(rd(t), geo(Rb), **kw):4.0f}" for t in [0, 30, 45]))
print("Rb=120, reference, theta = 35/40/45/48/50 : " + " / ".join(f"{pire_um(rd(t), geo(120)):.0f}" for t in [35, 40, 45, 48, 50]))

print("\n== Courses (mm), a=75 Rb=120 L=150, h=100, pointe tenue en un point ; hors course d'usinage ==")
g = geo(120); h = 100
def point(th, ps):
    q, _, _, R, p = ik(170, th, ps, g); tip = p + R @ (h*Z)
    return tip[:2], q - (tip[2] - (170+h))   # actionneurs apres compensation en Z de la pointe
for tmax in [30, 45]:
    for name, azs in [("sans C, tous azimuts", PSI), ("avec C, azimut psi=0", [0.0]), ("avec C, azimut psi=90", [rd(90)])]:
        xy, q = [], []
        for ps in azs:
            for th in np.linspace(0, rd(tmax), 46):
                a, b = point(th, ps); xy.append(a); q.extend(b)
        xy = np.array(xy)
        print(f"theta<={tmax} {name:24s}: X={np.ptp(xy[:,0]):5.1f}  Y={np.ptp(xy[:,1]):5.1f}  actionneurs={np.ptp(q):5.1f}")

print("\n== Rotule : demi-cone minimal (logement oriente au mieux), a=75 Rb=120 L=150 ==")
for tmax in [30, 45]:
    half = 0
    for i in range(3):
        d = []
        for th in np.linspace(0, rd(tmax), 19):
            for ps in PSI:
                _, B, A, R, _ = ik(0, th, ps, g); d.append(R.T @ (A[i]-B[i])/150)
        d = np.array(d); c = d.mean(0); c /= np.linalg.norm(c)
        for n in range(1, 4000):   # centre du plus petit cone englobant (iteratif)
            far = d[np.argmin(d @ c)]; c += (far - c)/(n+1); c /= np.linalg.norm(c)
        half = max(half, np.degrees(np.arccos(np.clip(d @ c, -1, 1))).max())
    print(f"theta<={tmax}: {half:.1f} deg")
