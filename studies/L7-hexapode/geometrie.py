#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Cinematique d'un module a 6 tiges (6-PUS, glissieres verticales). mm, degres.
Choix de la geometrie par recherche aleatoire sous contraintes. Toutes les limites sont des HYPOTHESES."""
import numpy as np

# Espace de travail demande a CHAQUE module.
# Plateforme : chaque embout est dans une chape pivotante (cardan), seul l angle cote glissiere est limite.
TILT, DX, DY, DZ = 30.0, 25.0, 10.0, 25.0
TIGE_MIN, GLISS_MIN = 12.0, 32.0    # entraxe mini entre tiges ; corde mini entre glissieres voisines


def Rt(th, ps):
    th, ps = np.radians(th), np.radians(ps)
    k = np.array([-np.sin(ps), np.cos(ps), 0]); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3)+np.sin(th)*K+(1-np.cos(th))*K@K


def points(g):
    a, rb, L, ap, ab = g
    A, B = [], []
    for c in (90, 210, 330):
        for s in (-1, 1):
            A.append(a*np.array([np.cos(np.radians(c+s*ap)), np.sin(np.radians(c+s*ap)), 0]))
            B.append(rb*np.array([np.cos(np.radians(c+s*ab)), np.sin(np.radians(c+s*ab)), 0]))
    return np.array(A), np.array(B)


def poses(fin=False):
    """(R, translation) couvrant l'espace de travail ; la hauteur est relative."""
    out = []
    tilts = [(0, 0)] + [(t, p) for t in ((10, 20, TILT) if fin else (TILT,)) for p in range(0, 360, 30 if fin else 45)]
    vals = lambda m: (-m, 0, m)
    for th, ps in tilts:
        R = Rt(th, ps)
        for x in vals(DX):
            for y in vals(DY):
                out.append((R, np.array([x, y, 0.0])))
    return out


def resout(g, R, p):
    """Retourne (points de plateforme, directions des tiges glissiere->plateforme, q) ou None."""
    A, B = points(g); P = p + A @ R.T
    d2 = np.sum((P[:, :2]-B[:, :2])**2, axis=1)
    if np.any(d2 >= (0.97*g[2])**2):
        return None
    q = P[:, 2]-np.sqrt(g[2]**2-d2)
    base = B.copy(); base[:, 2] = q
    return P, (P-base)/g[2], q


def dist_segments(p0, p1, q0, q1, n=15):
    s = np.linspace(0.08, 0.92, n)[:, None]
    a = p0+s*(p1-p0); b = q0+s*(q1-q0)
    return np.sqrt(((a[:, None, :]-b[None, :, :])**2).sum(-1).min())


def axe_optimal(U):
    """Axe d'alesage d'un embout qui minimise max |angle hors plan|, et cet angle (deg)."""
    w, v = np.linalg.eigh(U.T @ U); b = v[:, 0]
    for i in range(1, 300):
        j = np.argmax(np.abs(U @ b))
        b = b - 0.3/np.sqrt(i)*np.sign(U[j] @ b)*(U[j]-(U[j] @ b)*b)*0.2
        b /= np.linalg.norm(b)
    return b, np.degrees(np.arcsin(min(1, np.abs(U @ b).max())))


def evalue(g, fin=False, collisions=True):
    A, B = points(g)
    ordre = np.argsort(np.arctan2(B[:, 1], B[:, 0])); Bo = B[ordre]
    if min(np.linalg.norm(Bo[i]-Bo[i-1]) for i in range(6)) < GLISS_MIN:
        return None
    Ub, Up, Q, smin, dmin = [[] for _ in range(6)], [[] for _ in range(6)], [], 1e9, 1e9
    for R, p in poses(fin):
        r = resout(g, R, p)
        if r is None:
            return None
        P, u, q = r; Q.append(q)
        G = np.array([np.r_[u[i], np.cross(P[i]-p, u[i])/g[0]] for i in range(6)])
        smin = min(smin, np.linalg.svd(G, compute_uv=False)[-1])
        for i in range(6):
            Ub[i].append(u[i]); Up[i].append(R.T @ u[i])
        if collisions:
            base = B.copy(); base[:, 2] = q
            for i in range(6):
                for j in range(i+1, 6):
                    dmin = min(dmin, dist_segments(base[i], P[i], base[j], P[j]))
    Q = np.array(Q)
    bas, haut = [axe_optimal(np.array(x)) for x in Ub], [axe_optimal(np.array(x)) for x in Up]
    return dict(smin=smin, dmin=dmin, angle_bas=max(x[1] for x in bas), angle_haut=max(x[1] for x in haut),
                course=np.ptp(Q)+2*DZ, axes_bas=[x[0] for x in bas], axes_haut=[x[0] for x in haut])


def score(e):
    # raideur (smin) penalisee par le debattement des embouts
    return e["smin"] / (1 + max(0, e["angle_bas"]-10)/3)


if __name__ == "__main__":
    rng = np.random.default_rng(1)
    bons = []
    for _ in range(6000):
        g = (rng.uniform(45, 58), rng.uniform(65, 90), rng.uniform(95, 130), rng.uniform(14, 40), rng.uniform(25, 50))
        e = evalue(g, collisions=False)
        if e is None or e["course"] > 140:
            continue
        bons.append((score(e), g))
    bons.sort(reverse=True)
    print(f"{len(bons)} geometries faisables sur 6000 (accessibilite, place des glissieres, course <= 140 mm)")
    retenues = []
    for s, g in bons[:200]:
        e = evalue(g)
        if e and e["dmin"] >= TIGE_MIN:
            retenues.append((score(e), g))
        if len(retenues) == 15:
            break
    final = []
    for _, g in retenues:
        g = tuple(float(round(x)) for x in g)
        e = evalue(g, fin=True)
        if e and e["dmin"] >= TIGE_MIN and e["course"] <= 140:
            final.append((score(e), g, e))
    final.sort(key=lambda t: t[0], reverse=True)
    for s, g, e in final[:5]:
        print("a=%.0f Rb=%.0f L=%.0f ap=%.0f ab=%.0f" % g,
              f"| smin={e['smin']:.3f} tiges>={e['dmin']:.0f} embouts bas/haut {e['angle_bas']:.0f}/{e['angle_haut']:.0f} deg course={e['course']:.0f}")
    # geometrie finalement retenue : ap porte a 18 deg (place des chapes), rayons et longueur ajustes
    e = evalue((57.0, 78.0, 105.0, 18.0, 48.0), fin=True)
    print("retenue a=57 Rb=78 L=105 ap=18 ab=48",
          f"| smin={e['smin']:.3f} tiges>={e['dmin']:.0f} embout bas {e['angle_bas']:.1f} deg course={e['course']:.0f}")
