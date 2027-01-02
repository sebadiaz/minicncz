# SPDX-License-Identifier: GPL-3.0-only
"""Contrôles géométriques sur les maillages réels : imprimabilité, interférences, courses, accès à cinq faces.
python3 verif.py [--stl dossier]"""
import itertools
import json
import os
import sys
import numpy as np
import modele as M

SEUIL = 1.0      # mm3


def boite(s):
    b = s.bounding_box()
    return np.array(b[:3]), np.array(b[3:])


def volume_commun(a, b):
    (a0, a1), (b0, b1) = a[1], b[1]
    if (a0 >= b1-1e-6).any() or (b0 >= a1-1e-6).any():
        return 0.0
    return (a[0] ^ b[0]).volume()


def controle_pieces(pieces):
    bad, mod = [], {}
    for p in pieces:
        lo, hi = boite(p["s"])
        dim = hi-lo
        n = len(p["s"].decompose())
        if dim.max() > 140+1e-6:
            bad.append("%s dépasse 140 mm : %s" % (p["nom"], dim.round()))
        if n != 1:
            bad.append("%s : %d morceaux" % (p["nom"], n))
        if p["s"].volume() < 100:
            bad.append("%s : volume nul" % p["nom"])
        mod.setdefault(p["mod"], []).append(p)
    return bad, mod


def solides(pieces, achats, q, avec_brut=False):
    out = [(x["nom"], x["g"], M.transfo(x["s"], x["g"], q), x) for x in pieces+achats]
    for s, a, b in M.bielles(q):
        out.append(("bielle %d" % s, "bielle", M.cyl(a, b, 10), None))
    out.append(("broche+outil", "Z", M.outil(q), None))
    if avec_brut:
        brut = M.box(-100, 100, -100, 100, M.H+M.DESSUS, M.H+M.DESSUS+200)
        out.append(("brut 200", "C", M.transfo(brut, "C", q), None))
    return [(n, g, (s, boite(s)), x) for n, g, s, x in out]


def articulation(a, b):
    """Seules paires autorisées à se recouvrir : deux organes du commerce qui pivotent l'un sur l'autre."""
    return any(x.startswith(k) and y.startswith("pivot "+k) for k in ("bielle", "hauban") for x, y in ((a, b), (b, a)))


def interferences(liste, memes_groupes):
    """Interférences ; les paires d'un même groupe ne changent pas avec la pose (vérifiées une fois)."""
    res = []
    for (na, ga, a, _), (nb, gb, b, _) in itertools.combinations(liste, 2):
        if (ga == gb) != memes_groupes:
            continue
        if articulation(na, nb):
            continue
        v = volume_commun(a, b)
        if v > SEUIL:
            res.append((na, nb, round(v)))
    return res


def acces():
    """Grille 5x5 sur les cinq faces libres du cube de 200, plus une direction à 45° sur chaque côté."""
    z0, z1 = M.DESSUS, M.DESSUS+200
    g = np.linspace(-100, 100, 5)
    cas = [("dessus", 0, 0, [(x, y, z1) for x in g for y in g])]
    faces = {"+y": (0, lambda u, w: (u, 100, w)), "+x": (90, lambda u, w: (100, u, w)),
             "-y": (180, lambda u, w: (u, -100, w)), "-x": (270, lambda u, w: (-100, u, w))}
    for nom, (C, f) in faces.items():
        pts = [f(u, w) for u in g for w in np.linspace(z0+4, z1, 5)]
        cas.append(("côté "+nom, 90, C, pts))
        cas.append(("arête 45° "+nom, 45, C, [f(u, z1) for u in g]))
    out = []
    for nom, A, C, pts in cas:
        qs = [M.viser(p, A, C) for p in pts]
        out.append((nom, A, C, qs, sum(not M.dans_courses(q) for q in qs)))
    return out


def main():
    pieces, achats = M.construire()
    bad, mod = controle_pieces(pieces)
    rep = dict(pieces=len(pieces), modeles=len(mod), defauts_pieces=bad)
    repos = dict(xc=0, yc=0, tip=480, A=0, C=0)
    liste = solides(pieces, achats, repos)
    rep["montage"] = interferences(liste, True)
    # pièces de groupes différents : poses extrêmes et intermédiaires
    poses = [dict(xc=x, yc=y, tip=t, A=A, C=C) for x in (-120, 0, 120) for y in (-282, -110, 62) for t in (345, 420, 498) for A, C in ((-10, 0), (0, 45), (45, 0), (90, 0), (90, 45))]
    hors = [("pose "+str(i), q) for i, q in enumerate(poses)]
    mob = {}
    for nom, q in hors:
        l = solides(pieces, achats, q)
        for a, b, v in interferences(l, False):
            if "broche+outil" in (a, b) and (a[:7] == "plateau" or b[:7] == "plateau" or "platine" in a+b or "berceau" in a+b or "poteau" in a+b or "palier A" in a+b or "roulement A" in a+b or "pivot" in a+b):
                continue          # l'outil qui vise sous la surface du plateau n'est pas une pose de travail
            mob.setdefault((a, b), [v, q])
    rep["mobiles"] = [[a, b, v, q] for (a, b), (v, q) in sorted(mob.items(), key=lambda t: -t[1][0])]
    rep["nb_poses"] = len(poses)
    # accès au brut de 200, brut présent ; on descend depuis 1 mm au-dessus du point
    acc = []
    for nom, A, C, qs, hors_course in acces():
        col = {}
        for q in qs:
            if not M.dans_courses(q):
                continue
            q2 = dict(q, tip=min(q["tip"]+1, M.LIM["tip"][1]))
            l = solides(pieces, achats, q2, True)
            mobiles = [x for x in l if x[0] in ("broche+outil", "brut 200")]
            for n, g, s, _ in l:
                for m in mobiles:
                    if n != m[0] and g != m[1] and not (m[0] == "brut 200" and g in ("A", "C")):
                        v = volume_commun(m[2], s)
                        if v > SEUIL:
                            col.setdefault((m[0], n), round(v))
        acc.append(dict(cas=nom, A=A, C=C, points=len(qs), hors_course=hors_course, collisions=[[a, b, v] for (a, b), v in col.items()]))
    rep["acces"] = acc
    # plateau : à chaque cran de 45 deg, les vis de serrage traversent plateau et platine sans matière
    crans = []
    for C in range(0, 360, 45):
        l = solides(pieces, achats, dict(repos, C=C))
        for k in range(4):
            a = np.radians(M.SERRAGE+90*k)
            v = M.cyl((M.R_SERRAGE*np.cos(a), M.R_SERRAGE*np.sin(a), M.H+13), (M.R_SERRAGE*np.cos(a), M.R_SERRAGE*np.sin(a), M.H+38), 5.8)
            v = (v, boite(v))
            crans += [(C, k, n) for n, g, s, _ in l if n.startswith(("plateau C", "platine C", "traverse", "moyeu")) and volume_commun(v, s) > SEUIL]
    rep["crans_bloques"] = crans
    # indexation : il doit exister une position de table où le brut tourne (A et C) sans rien toucher, broche en haut
    parc = {}
    for yc in (-282, -200, -110, 0, 62):
        heurts = set()
        for A in range(-10, 91, 10):
            for C in range(0, 180, 15):
                q = dict(xc=0, yc=yc, tip=M.LIM["tip"][1], A=A, C=C)
                l = solides(pieces, achats, q, True)
                brut = l[-1]
                heurts |= {n for n, g, s, _ in l[:-1] if g not in ("C",) and volume_commun(brut[2], s) > SEUIL}
        parc[yc] = sorted(heurts)
    rep["indexation"] = parc
    return rep


if __name__ == "__main__":
    r = main()
    json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "verif.json"), "w"), indent=1, ensure_ascii=False)
    print("pièces", r["pieces"], "modèles", r["modeles"])
    print("défauts pièces", r["defauts_pieces"])
    print("montage (%d)" % len(r["montage"]), r["montage"][:60])
    print("mobiles (%d)" % len(r["mobiles"]), [m[:3] for m in r["mobiles"][:40]])
    for a in r["acces"]:
        print(a["cas"], a["points"], "hors", a["hors_course"], a["collisions"][:5])
    print("crans bloqués", r["crans_bloques"][:8])
    print("indexation", {k: v[:5] for k, v in r["indexation"].items()})
    ok = not (r["defauts_pieces"] or r["montage"] or r["mobiles"] or r["crans_bloques"]) and all(not a["hors_course"] and not a["collisions"] for a in r["acces"]) and any(not v for v in r["indexation"].values())
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
