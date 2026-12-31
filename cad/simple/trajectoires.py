#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Courses et angles : tous les objets reels (visserie, courroie, outil) sont deplaces par petits pas sur toute la course.
Lancer controle.py avant (il remplit cache/). Mouvements : X et Y et Z seuls, X-Z couples, Bp 0-90, Bo +-45.
Sorties : trajectoires.csv, code 1 si un domaine annonce LIBRE touche. Ce n'est PAS une preuve pour toute trajectoire
d'usinage : seuls la grille ecrite ici et le brut/outil modelises sont controles."""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import trimesh.transformations as tf
from controle import PROPRES, MOTEURS, CACHE, CONFIGS, ICI, OBJ, admis, attendu, solide
PB, HC, DO, OF = 92, 48, 72, 52
REPOS = dict(px=-90, py=0, pz=215, bp=0, bo=0)
COURSE = dict(px=(-105, 6), py=(-10, 51), pz=(178, 280), bp=(0, 90), bo=(-45, 45))
CH = "chariot douilles ecrous ressort visserie_c".split()
G = {"X": ["x_"+c for c in CH]+["berceau", "vis_berceau"],
     "Bp": "corps_broche poulie_c roulements_c bague_c porte_pince brut arbre vis_pivot_bp vis_blocage_c vis_poulie c_moteur c_pignon c_courroie goupille_bp".split(),
     "Y": ["y_"+c for c in CH]+["colonne0", "colonne1", "tirants", "retenue_fixe", "plaques_colonne"]+[o for o in OBJ if o.startswith("z_") and o[2:] not in CH],
     "Z": ["z_"+c for c in CH]+["retenue_ecrous", "retenue_corniere", "cable_perceuse", "cable_barreau", "support_outil", "vis_support", "goupille_bo"],
     "Bo": "collier_outil vis_collier bague perceuse collier_inox outil porte_barreau vis_barreau".split()}
GR = {o: g for g, l in G.items() for o in l}                  # le reste est fixe
S = {}


def pose(q, base):
    """Matrices de chaque groupe depuis la position ou les maillages ont ete exportes."""
    T = lambda *v: tf.translation_matrix(v)
    d = {k: q[k]-base[k] for k in q}
    M = {"fixe": np.eye(4), "X": T(d["px"], 0, 0), "Y": T(0, d["py"], 0)}
    M["Z"] = T(0, d["py"], d["pz"])
    c = np.array([base["px"], 0, HC+PB])
    M["Bp"] = M["X"] @ tf.rotation_matrix(np.radians(-d["bp"]), [0, 1, 0], c)
    M["Bo"] = M["Z"] @ tf.rotation_matrix(np.radians(d["bo"]), [0, 1, 0], [0, 0, base["pz"]])
    return M


def touche(cfg, q, sans=(), propres=None):
    if cfg not in S:
        S.clear()
        S[cfg] = {o: solide(CACHE/cfg/f"{o}.stl") for o in OBJ if attendu(o, cfg)}
    base = {**REPOS, **{k: v for k, v in CONFIGS.get(cfg, {}).items() if k in REPOS}}
    M = pose(q, base)
    s = {o: m.transform(M[GR.get(o, "fixe")][:3]) for o, m in S[cfg].items()
         if not (o == "goupille_bp" and q["bp"] % 15) and not (o == "goupille_bo" and q["bo"] % 15) and not (o.startswith("cable") and q["bo"]) and o not in sans}
    B = {o: np.array(m.bounding_box()) for o, m in s.items()}
    n, r = list(s), []
    for i, a in enumerate(n):
        for b in n[i+1:]:
            if propres is not None and a not in propres and b not in propres:
                continue                                         # memes solides, meme pose : deja compares dans "fraisage"
            if GR.get(a) == GR.get(b) or (B[a][:3] > B[b][3:]).any() or (B[b][:3] > B[a][3:]).any() or admis(a, b):
                continue
            if (s[a] ^ s[b]).volume() > 0.5:
                r.append(f"{a}/{b}")
    return r


# hors des crans de 15 degres, la goupille d'index est retiree (l'angle est alors tenu par les vis M5)
def balayages():
    L = []
    pas = lambda k, n: np.linspace(*COURSE[k], n)
    loin = dict(REPOS, pz=280)
    for cfg in CONFIGS:
        if cfg.startswith("arbre"):                              # seule la piece change : angles, puis acces_outil.py
            L += [(cfg, "Bp x Bo, X recule", dict(REPOS, px=-105, pz=280, bp=a, bo=b)) for a in (0, 30, 60, 90) for b in (-45, 0, 45)]
            continue
        L += [(cfg, "Y x Z x Bo, X recule", dict(REPOS, px=-105, py=a, pz=b, bo=c)) for a in (-10, 0, 20, 51) for b in (215, 247, 280) for c in (-45, 0, 45)]
        L += [(cfg, "X seul", dict(loin, px=v)) for v in pas("px", 25)]
        L += [(cfg, "Y seul", dict(loin, py=v)) for v in pas("py", 15)]
        L += [(cfg, "Z seul, nez retire", dict(REPOS, px=-105, pz=v)) for v in pas("pz", 25)]
        L += [(cfg, "Bp seul", dict(REPOS, px=-60, pz=280, bp=v)) for v in np.arange(0, 91, 5)]
        L += [(cfg, "Bo seul", dict(REPOS, px=-105, pz=280, bo=v)) for v in np.arange(-45, 46, 5)]
        L += [(cfg, "Bp x Bo", dict(REPOS, px=-60, pz=280, bp=a, bo=b)) for a in (15, 30, 45, 60, 75, 90) for b in (-45, -30, -15, 15, 30, 45)]
        L += [(cfg, "Bp x Bo, X recule", dict(REPOS, px=-105, pz=280, bp=a, bo=b)) for a in (0, 15, 30, 45, 60, 75, 90) for b in (-45, -30, -15, 0, 15, 30, 45)]
        L += [(cfg, "carte X-Z", dict(REPOS, px=a, pz=b)) for a in pas("px", 9) for b in pas("pz", 9)]
        L += [(cfg, "carte X-Z, Bp 90", dict(REPOS, px=a, pz=b, bp=90)) for a in pas("px", 7) for b in pas("pz", 7)]
    return L


def un(t):
    return t[0], t[1], t[2], touche(t[0], t[2], ("porte_pince", "brut", "outil") if "nez retire" in t[1] else (),
                                      None if t[0] == "fraisage" else (*PROPRES[t[0]], *MOTEURS))


def main():
    if not (CACHE/"fraisage").exists():
        sys.exit("Lancer d'abord controle.py")
    L = balayages()
    with ProcessPoolExecutor(4) as ex:
        R = list(ex.map(un, L, chunksize=12))
    with (ICI/"trajectoires.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["configuration", "mouvement", *REPOS, "contacts"])
        w.writerows([c, m, *[round(float(q[k]), 2) for k in REPOS], " ; ".join(r)] for c, m, q, r in R)
    assert touche("fraisage", dict(REPOS, px=6, pz=178)), "controle positif aveugle"
    for cfg in CONFIGS:
        for m in dict.fromkeys(x[1] for x in R):
            r = [x for x in R if x[0] == cfg and x[1] == m]
            if not r:
                continue
            k = [x for x in r if x[3]]
            print(f"{cfg:10} {m:24} {len(r)-len(k):3}/{len(r):3} libres", "| "+", ".join(sorted({p for x in k for p in x[3]})[:4]) if k else "")
    lim = [x for x in R if x[3] and x[0] == "tournage" and x[1] == "Bp x Bo"]
    print(f"LIMITE CONNUE, non comptee : en tournage, X a -60, {len(lim)} couples d'angles sur 36 touchent le nez. Regle : reculer X a fond et monter Z avant de changer un angle")
    bas = [x for x in R if x[3] and x[0] == "tournage" and x[1].startswith("Y x Z") and x[2]["pz"] < 280]
    print(f"LIMITE CONNUE, non comptee : en tournage, outil incline avant de monter Z, {len(bas)} positions sur 24 touchent le nez")
    ko = [x for x in R if x[3] and "carte" not in x[1] and not (x[0] == "tournage" and x[1] in ("Bp x Bo", "Y x Z x Bo, X recule") and (x[1] == "Bp x Bo" or x[2]["pz"] < 280)) and x[0] != "mandrin50"]
    print("mandrin50 : gabarit d'etude, contacts affiches mais non comptes ; ne travaille que Bp couche (voir mandrin.md)")
    print("FAIL : contacts sur un mouvement simple" if ko else "PASS : mouvements simples libres ; les cartes disent ou il ne faut pas aller")
    return bool(ko)


if __name__ == "__main__":
    sys.exit(main())
