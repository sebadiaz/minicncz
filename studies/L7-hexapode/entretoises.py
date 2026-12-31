#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Bati en cage : chaque colonne porte, en pied et en tete, un bras radial de DEBORD mm. Des tubes 20x20
relient ces noeuds. On garde les tubes qui ne touchent rien sur les 63 poses, puis les plus utiles
pour la raideur (selection gloutonne). Ecrit entretoises.json."""
import json, sys
from itertools import combinations
import fcl
import numpy as np
sys.dont_write_bytecode = True
import collisions as C          # noqa: E402
import machine as mc            # noqa: E402

MOBILES = ("plat", "tete", "broche", "outil", "moteurC", "chape", "tige", "oeil", "chariot")
ANGLE_MIN = 35.0                # entre deux tubes d un meme noeud
NB = 24                         # nombre d'entretoises retenues


def angle(u, v):
    return np.degrees(np.arccos(np.clip(u @ v/np.linalg.norm(u)/np.linalg.norm(v), -1, 1)))


def vers_colonne(k):
    """Direction monde du bras, du noeud vers sa colonne."""
    T0, W = mc.pose_machine(0, 0, 0)[2:4]
    w = np.eye(3) if k[0] == 0 else W
    t = np.arctan2(C.B[k[1], 1], C.B[k[1], 0])
    return w @ [-np.cos(t), -np.sin(t), 0]


def conflits(choix, pts):
    """Indices des tubes trop proches d'un autre au meme noeud (< 40 deg)."""
    mauvais = set()
    for i, j in combinations(range(len(choix)), 2):
        for n in set(choix[i]) & set(choix[j]):
            u = pts[choix[i][1] if choix[i][0] == n else choix[i][0]]-pts[n]
            v = pts[choix[j][1] if choix[j][0] == n else choix[j][0]]-pts[n]
            if angle(u, v) < ANGLE_MIN:
                mauvais |= {i, j}
    return mauvais


def candidates():
    pts = mc.noeuds_cage()
    segs = {}
    for a, b in combinations(pts, 2):
        p, q = pts[a], pts[b]; L = np.linalg.norm(q-p)
        if L < 60 or L > 700 or (a[0] == b[0] == 0 and a[2] == b[2] == 0):
            continue
        if angle(q-p, vers_colonne(a)) < 55 or angle(p-q, vers_colonne(b)) < 55:
            continue
        d = (q-p)/L
        segs[(a, b)] = C.bvh(C.cyl(p+22*d, q-22*d, 14))
    for n, (cle, pP, R, T0, W, pO) in enumerate(C.poses()):
        oP, _ = C.module("P:", np.zeros(3), np.eye(3), pP, R, mc.COL_L)
        oO, _ = C.module("O:", T0, W, pO, R, mc.COL_L)
        for nom, m in oP+oO:
            if n and not nom[2:].startswith(MOBILES):
                continue
            obj, bb = C.bvh(m)
            for k, (s, sb) in list(segs.items()):
                if np.any(bb[0] > sb[1]+2) or np.any(sb[0] > bb[1]+2):
                    continue
                if fcl.distance(s, obj, fcl.DistanceRequest(), fcl.DistanceResult()) < 2:
                    del segs[k]
    return list(segs)


if __name__ == "__main__":
    C.NOEUDS = False
    libres = candidates()
    print(len(libres), "tubes sans contact sur 63 poses")
    kr = mc.raideurs("moyen")
    f = lambda choix: mc.balaie(kr, opt=dict(mc.DESSIN, entretoises=choix))
    print(f"tous les tubes : {f(libres):.1f} um")
    # elimination : on part de tous et on retire le moins utile jusqu'a NB tubes
    pts = mc.noeuds_cage()
    choix = list(libres)
    while len(choix) > NB or conflits(choix, pts):
        cand = conflits(choix, pts) or range(len(choix))
        v, k = min((f(choix[:k]+choix[k+1:]), k) for k in cand)
        choix.pop(k)
        if len(choix) % 6 == 0:
            print(f"{len(choix):3d} tubes : {v:.1f} um", flush=True)
    # on rajoute ensuite les tubes compatibles les plus utiles
    while len(choix) < NB:
        essais = [(f(choix+[s]), k) for k, s in enumerate(libres) if s not in choix and not conflits(choix+[s], pts)]
        if not essais:
            break
        v, k = min(essais); choix.append(libres[k])
        print(f"{len(choix):3d} tubes : {v:.1f} um", flush=True)
    L = [np.linalg.norm(pts[b]-pts[a]) for a, b in choix]
    print(f"{len(choix)} tubes retenus : {f(choix):.1f} um, longueur {sum(L)/1000:.1f} m, le plus long {max(L):.0f} mm")
    (mc.ICI/"entretoises.json").write_text(json.dumps(choix)+"\n")
