#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""L3 : double tripode 3-PRS, les deux cotes inclinables. Unites mm, degres affiches.
Toutes les geometries et raideurs sont des HYPOTHESES. Ni collisions ni encombrements reels."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "L1-benchmark-architectures" / "cinematique"))
sys.dont_write_bytecode = True
import tripode  # noqa: E402
from tripode import AZ, Z, radial, tang, rot, ik, pose  # noqa: E402


def parasite(theta, psi, a):
    """Formule analytique, verifiee en L1 contre la resolution numerique (ecart 1,6e-14)."""
    r = a*(1-np.cos(theta))/2
    return np.array([-r*np.cos(2*psi), r*np.sin(2*psi), 0.0])


assert np.allclose(parasite(0.7, 0.4, 55), tripode.parasite_numeric(0.7, 0.4, 55), atol=1e-9)
tripode.parasite_numeric = parasite          # meme resultat, sans iterations

rd, dg = np.radians, np.degrees
M = np.diag([1.0, -1.0, -1.0])                 # module outil retourne face a la piece
H = 100.0                                       # plan des rotules -> point de coupe, chaque cote
PSI = rd(np.arange(0, 360, 10))
ENV, MARGE_ROTULE = 140.0, 10.0                 # enveloppe d'impression ; matiere autour d'un centre de rotule
GEOS = {"55/55/110": dict(a=55.0, Rb=55.0, L=110.0),   # candidates comparees, aucune retenue
        "55/44/110": dict(a=55.0, Rb=44.0, L=110.0),
        "70/70/150": dict(a=70.0, Rb=70.0, L=150.0)}

def contraintes(th, ps, g):
    _, B, A, R, p = ik(0, th, ps, g); P = p + R @ (H*Z); G = []; uz = []
    for i, f in enumerate(AZ):
        u = (A[i]-B[i])/g["L"]
        G += [np.r_[u, np.cross(A[i]-P, u)], np.r_[tang(f), np.cross(A[i]-P, tang(f))]]; uz.append(u[2])
    return np.array(G), np.array(uz)

def singularite(g):
    """Plus petite inclinaison ou det(G) change de signe (pas 1 deg), tous azimuts ; 0 si non assemblable."""
    with np.errstate(invalid="ignore"):
        first = 90.0
        for ps in PSI:
            s0 = None
            for th in range(0, int(first)):
                G, _ = contraintes(rd(th), ps, g)
                if np.isnan(G).any(): first = min(first, th); break
                s = np.sign(np.linalg.det(G))
                if s0 is None: s0 = s
                elif s != s0: first = min(first, th); break
    return first

def rotule(g, tmax):
    """Demi-cone de rotule de plateforme (deg), logement oriente au mieux."""
    half = 0
    for i in range(3):
        d = []
        for th in np.linspace(0, rd(tmax), 10):
            for ps in PSI:
                _, B, A, R, _ = ik(0, th, ps, g); d.append(R.T @ (A[i]-B[i])/g["L"])
        d = np.array(d); c = d.mean(0); c /= np.linalg.norm(c)
        for n in range(1, 1500):
            c += (d[np.argmin(d @ c)] - c)/(n+1); c /= np.linalg.norm(c)
        half = max(half, dg(np.arccos(np.clip(d @ c, -1, 1))).max())
    return half

def module(theta, chi, g, k, kt):
    """Compliance translation (um/N) au point de coupe, theta signe, plan d'inclinaison vers psi=pi."""
    th, ps = abs(theta), (np.pi if theta >= 0 else 0.0) + chi
    G, uz = contraintes(th, ps, g)
    kk = np.ravel([[k/c**2, kt] for c in uz])
    C = np.linalg.inv(G.T @ np.diag(kk) @ G)[:3, :3]
    Q = rot(Z, -chi)                            # calage angulaire des jambes par rapport au plan d'inclinaison
    return Q @ C @ Q.T

def souplesse(gamma, beta, g, chi, k=10.0, kt=10.0, F=100.0):
    """Pire fleche (um) outil/piece sous F (N), les deux modules se partagent gamma - beta."""
    th = rd(gamma-beta)/2
    W = rot(np.array([0, 1.0, 0]), rd(beta)) @ M
    C = module(th, chi, g, k, kt) + W @ module(th, chi, g, k, kt) @ W.T
    return np.linalg.eigvalsh(C)[-1]*F

def axes(gamma, beta, g, chi=0.0):
    """Verifie la convention : angle reel entre axe piece et axe outil."""
    th = rd(gamma-beta)/2
    ps = (np.pi if th >= 0 else 0.0)
    _, R = pose(0, abs(th), ps, g["a"])
    W = rot(np.array([0, 1.0, 0]), rd(beta)) @ M
    return dg(np.arccos(np.clip((R @ Z) @ -(W @ R @ Z), -1, 1)))

def emprise(g):
    """Cote (mm) du plus petit carre contenant chaque piece, marge de rotule comprise.
    Plateforme : triangle equilateral d'un bloc ; tige : posee en diagonale."""
    w = 2*MARGE_ROTULE
    plateforme = g["a"]*np.sqrt(3)*np.cos(rd(15)) + w
    tige = (g["L"] + w + w)/np.sqrt(2)          # longueur hors tout L+w, largeur w
    return plateforme, tige

def operations():
    """Points (gamma, rayon, hauteur depuis la face de prise, balayage Y) des temoins, approche 10 mm.
    HYPOTHESE : meplats sur T2 seulement, traverses en Y de -(R+10) a +(R+10) ; percages sans Y."""
    ops = []
    for nom, R, long_, bore in [("T1", 12.5, 15.0, 3.0), ("T2", 15.0, 25.0, 4.0)]:
        base = H - long_
        for r in (0, R+10):           ops.append((0, r, H, 0))              # dressage face
        for s in (base, H+10):        ops += [(0, bore, s, 0), (90, R, s, 0)]  # alesage, exterieur
        if nom == "T2":
            for r in (bore, R+10):    ops.append((90, r, base+long_/2, 0))  # percage radial
            for r in (R-2, R+10):     ops.append((90, r, base+long_/2, R+10))  # meplat
            for r in (bore, R+10):    ops.append((45, r, H-5, 0))           # percage oblique (phase 2)
    return ops

def courses(beta, g, x_incline):
    """Courses X, Y, actionneurs outil et piece. x_incline : glissiere X perpendiculaire a l'axe
    de la base outil (sinon horizontale dans le repere du bati piece)."""
    W = rot(np.array([0, 1.0, 0]), rd(beta)) @ M
    ex = rot(np.array([0, 1.0, 0]), rd(beta)) @ np.array([1.0, 0, 0]) if x_incline else np.array([1.0, 0, 0])
    X, Y, QO, QP = [], [], [], []
    for gamma, r, s, balayage_y in operations():
        th = rd(gamma-beta)/2; ps = np.pi if th >= 0 else 0.0
        qP, _, _, RP, pP = ik(0, abs(th), ps, g)
        qO, _, _, RO, pO = ik(0, abs(th), ps, g)
        for y in {-balayage_y, 0, balayage_y}:
            cible = pP + RP @ np.array([r, 0, s]) + np.array([0, y, 0])
            tip0 = W @ (pO + RO @ (H*Z)) + np.array([0, 0, 2*H])
            x, yy, zo = np.linalg.solve(np.column_stack([ex, [0, 1, 0], W @ Z]), cible - tip0)
            X.append(x); Y.append(yy); QO.extend(qO + zo); QP.extend(qP)
    return np.ptp(X), np.ptp(Y), np.ptp(QO), np.ptp(QP)

def balayage():
    out = []
    for a in (45, 55, 70):
        for ratio in (0.8, 1.0, 1.25):
            for L in (90, 110, 150):
                g = dict(a=float(a), Rb=ratio*a, L=float(L))
                out.append((a, ratio*a, L, singularite(g), g))
    return out

if __name__ == "__main__":
    print("== Convention : angle outil/piece demande -> obtenu ==")
    g = dict(a=55.0, Rb=55.0, L=110.0)
    for beta in (0, 30, 45):
        for gamma in (0, 45, 90):
            assert abs(axes(gamma, beta, g)-gamma) < 1e-6
    print("OK (beta 0/30/45, gamma 0/45/90)")

    print(f"\n== Emprise par piece (limite {ENV:.0f} mm) : plateforme d'un bloc / tige en diagonale ==")
    for nom, g in list(GEOS.items()) + [("L1 75/120/150", dict(a=75.0, Rb=120.0, L=150.0))]:
        pl, ti = emprise(g)
        print(f"{nom:14s} plateforme {pl:5.1f}  tige {ti:5.1f}")

    print("\n== Balayage a, Rb, L ==")
    print("  a    Rb    L | singularite | rotule a 22.5 / 30 / 45 deg")
    for a, Rb, L, sing, g_bal in balayage():
        assert max(emprise(g_bal)) <= ENV
        rot_ = " / ".join(f"{rotule(g_bal, t):4.1f}" if t < sing else "  --" for t in (22.5, 30, 45))
        print(f"{a:3.0f} {Rb:5.1f} {L:4.0f} |  {sing:4.0f} deg   | {rot_}")

    print("\n== Inclinaison relative beta entre bases : chaque cote va de -beta/2 a (90-beta)/2 ==")
    for beta in (0, 30, 45):
        print(f"beta={beta:2d} : theta max par cote {max(beta, 90-beta)/2:4.1f} deg")

    print("\n== Pire fleche outil/piece (um), deux modules, F=100 N, k=10 N/um ; min..max sur le calage ==")
    for nom, g in GEOS.items():
        for beta in (0, 30, 45):
            for kt in (10.0, 3.0, 1.0):
                row = []
                for gamma in (0, 45, 90):
                    v = [souplesse(gamma, beta, g, rd(c), kt=kt) for c in range(0, 120, 15)]
                    row.append(f"gamma={gamma:2d}: {min(v):5.1f}..{max(v):5.1f}")
                print(f"{nom} beta={beta:2d} kt={kt:4.1f} | " + " | ".join(row))

    print("\n== Courses (mm) sur les operations temoins, sans garde de collision ==")
    for nom, g in GEOS.items():
        for beta in (0, 30, 45):
            for incline, txt in ((False, "X horizontal"), (True, "X sur base outil")):
                x, y, qo, qp = courses(beta, g, incline)
                print(f"{nom} beta={beta:2d} {txt:16s}: X={x:6.1f}  Y={y:5.1f}  actionneurs O={qo:6.1f}  P={qp:5.1f}")
