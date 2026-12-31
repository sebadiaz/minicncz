#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""L'outil atteint-il la matiere, tous les axes et angles combines ? Lancer controle.py avant.
Tournage : pointe du barreau posee le long du brut, du bout jusqu'au nez, a plusieurs rayons, barreau des deux cotes, outil incline.
Fraisage : pointe posee sur le bout et sur le dessus du brut, pour Bp 0-90 et Bo +-45, puis recul de 20 mm suivant l'outil.
Seul contact admis : outil / brut. Sortie : acces_outil.csv ; code 1 si une zone annoncee n'est pas atteinte."""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import trimesh.transformations as tf
from controle import CACHE, ICI, scad, solide
import trajectoires as T
NEZ = {"tournage": 76, "fraisage": 76, "ER40": 82, "mandrin50": 132, "arbreT1": 84, "arbreT2": 84}      # ou commence le brut degage (mors de 12 compris)
DECALE = 45            # mandrin50 : axe X revisse 45 mm plus loin sur la planche (second jeu de trous, aucune piece changee)
RAYON = {"tournage": 9, "fraisage": 9, "ER40": 12.5, "mandrin50": 15, "arbreT1": 12.5, "arbreT2": 15}
SORTIE = {"tournage": 24, "fraisage": 24, "ER40": 24, "mandrin50": 24, "arbreT1": 15, "arbreT2": 25}   # brut degage devant la pince ou les mors
TOURS = ("tournage", "ER40", "mandrin50", "arbreT1", "arbreT2")
FRAISES = ("fraisage", "ER40", "mandrin50", "arbreT1", "arbreT2")
LT, EB = 85, 12        # pointe du barreau sous le pivot de l'outil, excentration
LF = (45, 30)          # pointe de la fraise sous le pivot : dessin, et mini-perceuse remontee de 15 dans le collier
ARETE = (-4, 4)        # arete coupante affutee sur un flanc ou l'autre du barreau de 8
Q = lambda **k: {**T.REPOS, **k}


def regle(p, bp, bo, dx, L, py=0):
    """Positions px, pz qui posent la pointe (dx, -L) de l'outil sur le point p = (a, r) du brut."""
    a, b = np.radians(bp), np.radians(bo)
    X = p[0]*np.cos(a)-p[1]*np.sin(a)
    Z = T.HC+T.PB+p[0]*np.sin(a)+p[1]*np.cos(a)
    tx, tz = dx*np.cos(b)-L*np.sin(b), -dx*np.sin(b)-L*np.cos(b)
    return Q(px=float(tx-X), pz=float(Z-tz), bp=bp, bo=bo, py=py)


def dans_course(q, nez):
    q = dict(q, px=q["px"]+(DECALE if nez == "mandrin50" else 0))
    return all(T.COURSE[k][0]-1e-6 <= q[k] <= T.COURSE[k][1]+1e-6 for k in q)


def tourne(q, cfg, nez, cote):
    """Collisions en tournage avec le nez de `nez` et le barreau du cote voulu (+1 comme exporte, -1 demi-tour)."""
    if (cfg, nez, cote) not in T.S:
        T.S.clear()
        S = {o: solide(CACHE/"tournage"/f"{o}.stl") for o in T.OBJ if T.attendu(o, "tournage")}
        if nez != "tournage":
            for o in ("porte_pince", "brut", "corps_broche", "poulie_c", "vis_poulie", "vis_blocage_c", "roulements_c", "bague_c", *(("arbre",) if nez.startswith("arbre") else ())):
                S[o] = solide(CACHE/nez/f"{o}.stl")
        if nez == "mandrin50":                                       # le module X a recule avec la piece
            S = {o: m for o, m in S.items() if not o.startswith("x_")}
        if cote < 0:
            for o in ("outil", "porte_barreau", "vis_barreau"):
                S[o] = S[o].scale((-1, -1, 1))                   # demi-tour autour de l'axe de l'outil (x = 0, y = 0)
            droite = CACHE/"cable_droite.stl"
            droite.exists() or scad(droite, quel="cable_barreau", mode="tournage", cote_barreau=-1)
            S["cable_barreau"] = solide(droite)          # vis a droite : ancrage au guide haut
        T.S[(cfg, nez, cote)] = S
    return T.touche((cfg, nez, cote), q)


def fraise(cfg, q, lf):
    if (cfg, lf) not in T.S:
        T.S.clear()
        S = {o: solide(CACHE/cfg/f"{o}.stl") for o in T.OBJ if T.attendu(o, cfg)}
        for o in ("perceuse", "outil"):
            S[o] = S[o].translate((0, 0, LF[0]-lf))
        T.S[(cfg, lf)] = S
    return T.touche((cfg, lf), q, ("bague",) if lf != LF[0] else ())       # la bague se remet a la bonne hauteur


def un(t):
    k, q = t
    if not dans_course(q, k[1]):
        return k, q, "hors course"
    r = tourne(q, "t", k[1], k[2]) if k[0] == "tournage" else fraise(k[1], q, k[6])
    return k, q, " ; ".join(r)


def cas():
    L = []
    for nez in TOURS:
        R = RAYON[nez]
        for c in (1, -1):
            for s in ((0, 3, 7.5, 12, 15) if nez == "arbreT1" else (0, 3, 8, 12.5, 17, 22, 25) if nez == "arbreT2" else (1, 3, 5, 9, 14, 19, 23)):                # distance au nez
                for r in (R, R*0.6):
                    for bo in (0, -15, 15):
                        for t in ARETE:
                            L.append((("tournage", nez, c, float(s), round(r, 1), bo, t), regle((NEZ[nez]+s, r), 0, bo, c*EB+t, LT)))
            for r in ((R*0.75,) if nez.startswith("arbre") else (R*0.5, 0.0)):                               # dressage du bout jusqu'au centre
                L.append((("dressage", nez, c, float(SORTIE[nez]), r, 0, -4), regle((NEZ[nez]+SORTIE[nez], r), 0, 0, c*EB-4, LT)))
    for nez in FRAISES:
        R, f = RAYON[nez], NEZ[nez]
        for bp in range(0, 91, 15):
            for bo in range(-45, 46, 15):
                for lieu, p, e in (("bout", (f+SORTIE[nez], 0), 90-bp-bo), ("dessus", (f+SORTIE[nez]/2, R), -bp-bo)):
                    if abs(e) > 46 or (lieu == "bout" and nez.startswith("arbre")):
                        continue                                 # outil trop couche, ou vis dans l'axe
                    for y in (0, 0.7*R) if lieu == "bout" else (0,):
                        for lf, d in ((LF[0], 0), (LF[0], 20), (LF[1], 0), (LF[1], 20)):       # pose, puis recul dans l'axe de l'outil
                            q = regle(p, bp, bo, 0, lf, y)
                            q["px"] -= d*np.sin(np.radians(bo))
                            q["pz"] += d*np.cos(np.radians(bo))
                            L.append((("fraisage "+lieu, nez, bp, bo, y, d, lf), q))
    return L


def main():
    L = cas()
    for i, (k, q) in enumerate(L):
        if k[0] == "dressage":
            L[i] = (("tournage", *k[1:3], "bout", k[4], 0, -4), q)
    L.sort(key=lambda x: (x[0][0][0], x[0][1], x[0][2] if x[0][0] == "tournage" else x[0][6]))   # evite de recharger les solides
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(un, L, chunksize=25))
    with (ICI/"acces_outil.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["operation", "serrage", "barreau_ou_Bp", "distance_au_nez_ou_Bo", "rayon_ou_y", "inclinaison_ou_recul", "arete_ou_sortie_outil", *T.REPOS, "resultat"])
        w.writerows([*k, *[round(float(q[c]), 1) for c in T.REPOS], r or "libre"] for k, q, r in R)
    ko = 0
    for nez in TOURS:
        ok = {}
        for k, q, r in R:
            if k[0] == "tournage" and k[1] == nez:
                ok[(k[3], k[4], k[5])] = ok.get((k[3], k[4], k[5]), False) or not r
        droit = [x for x in ok if x[2] == 0]
        man = [x for x in droit if not ok[x]]
        inc = [x for x in ok if x[2] != 0]
        ko += len(man)
        print(f"tournage {'ER32' if nez == 'tournage' else nez:10} barreau droit : {len(droit)-len(man)}/{len(droit)} points atteints, un cote ou l'autre ;"
              f" incline +-15 : {sum(ok[x] for x in inc)}/{len(inc)}", man[:6])
        for c in (1, -1):
            v = sorted({k[3] for k, q, r in R if k[0] == "tournage" and k[1] == nez and k[2] == c and k[5] == 0 and k[3] != "bout" and not r})
            print("    barreau", "cote bout" if c > 0 else "cote mandrin", ":", f"{v[0]:.0f} a {v[-1]:.0f} mm du nez" if v else "rien")
    for nez in FRAISES:
        for lieu in ("fraisage bout", "fraisage dessus"):
            if lieu == "fraisage bout" and nez.startswith("arbre"):
                continue
            P = {}
            for k, q, r in R:
                if k[:2] == (lieu, nez):
                    P.setdefault((k[2], k[3]), {}).setdefault(k[6], []).append(r)
            bon = [p for p, d in P.items() if any(not any(r) for r in d.values())]
            droit = [p for p in bon if (p[0]+p[1] == 90 if lieu == "fraisage bout" else p[0]+p[1] == 0)]
            print(f"{lieu:16} {'ER32' if nez == 'fraisage' else nez:10} couples (Bp, Bo) praticables {len(bon)}/{len(P)}, dont d'equerre : {droit}")
            ko += not droit and nez != "mandrin50"
    print("motifs :", {m: sum(1 for *_, r in R if m in r) for m in ("hors course", "berceau", "porte_pince/", "retenue", "z_", "brut")})
    print("FAIL" if ko else "PASS : tout le brut degage est atteint en tournage, barreau droit")
    return bool(ko)


if __name__ == "__main__":
    sys.exit(main())
