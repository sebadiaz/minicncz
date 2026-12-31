#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Ordre de montage et acces aux vis, sur les vrais solides (lancer controle.py avant).
1) chaque piece est retiree en ligne droite, a rebours du guide, sans toucher celles deja montees ;
2) une cle droite de 60 mm est posee dans la tete de chaque vis, avec tout ce qui est monte a ce moment. Code 1 si defaut."""
import sys

import manifold3d as mf
import numpy as np
from controle import CACHE, OBJ, attendu, solide
S = {o: solide(CACHE/"fraisage"/f"{o}.stl") for o in OBJ if attendu(o, "fraisage")}
X, Y, Z = np.eye(3)
somme = lambda l: mf.Manifold.batch_boolean(list(l), mf.OpType.Add)


def part(o, x0=-1e9, x1=1e9, axe=0):
    """Morceaux d'un objet dont le centre est entre x0 et x1."""
    m = [c for c in S[o].decompose() if x0 < np.mean(np.array(c.bounding_box()).reshape(2, 3)[:, axe]) < x1]
    assert m, (o, x0, x1)
    return somme(m)


# repere machine : bloc moteur X de -215 a -145, partie libre jusqu a 55, palier 55-75, chariot centre en px = -90
C = -90
# (etape, ce qui bouge, direction de sortie, longueur)
ETAPES = [
    ("0 socle", {"x_chariot": S["x_chariot"]}, None, 0),
    ("1a douilles cote -", {"x_douilles-": part("x_douilles", x1=C)}, -X, 60),
    ("1b douilles cote +", {"x_douilles+": part("x_douilles", x0=C)}, X, 60),
    ("1d vis et rondelles des douilles", {"x_visserie_c0": somme(c for c in S["x_visserie_c"].decompose() if c.bounding_box()[3]-c.bounding_box()[0] < 12 and c.bounding_box()[2] > 30 and c.bounding_box()[5] < 43)}, None, 0),
    ("1c vis de serrage", {"x_visserie_c1": somme([c for c in S["x_visserie_c"].decompose() if c.bounding_box()[5]-c.bounding_box()[2] > 30])}, Z, 60),
    ("2a ecrou fixe", {"x_ecrou-": part("x_ecrous", x1=C)}, -X, 40),
    ("2b vis M3 x 16", {"x_visserie_c2": somme([c for c in part("x_visserie_c", x1=C).decompose() if c.bounding_box()[3]-c.bounding_box()[0] > 15 and c.bounding_box()[5]-c.bounding_box()[2] < 9])}, -X, 40),
    ("3a ressort", {"x_ressort": S["x_ressort"]}, X, 60),
    ("3b ecrou mobile", {"x_ecrou+": part("x_ecrous", x0=C)}, X, 60),
    ("3c vis M3 x 30", {"x_visserie_c3": somme([c for c in part("x_visserie_c", x0=C).decompose() if c.bounding_box()[3]-c.bounding_box()[0] > 25])}, X, 60),
    ("3d vis trapezoidale", {"x_vis": S["x_vis"]}, X, 320),
    ("4 tiges", {"x_tiges": S["x_tiges"]}, X, 320),
    ("5a bague et cale cote chariot", {"x_bague+": part("x_bagues", x0=-169)}, -X, 80),
    ("5b bloc moteur garni", {"x_bout_moteur": S["x_bout_moteur"], "x_608": part("x_roulements", x1=0), "x_bague-": part("x_bagues", x1=-169)}, -X, 90),
    ("5c vis des tiges", {"x_visserie_m": somme([c for c in part("x_visserie", x1=0).decompose() if c.bounding_box()[5]-c.bounding_box()[2] < 20])}, Z, 60),
    ("6a palier", {"x_bout_palier": S["x_bout_palier"]}, X, 90),
    ("6b roulement du palier", {"x_608p": part("x_roulements", x0=0)}, X, 60),
    ("6c vis du palier", {"x_visserie_p": somme([c for c in part("x_visserie", x0=0).decompose() if c.bounding_box()[5]-c.bounding_box()[2] < 10])}, X, 40),
    ("6d vis des tiges", {"x_visserie_q": somme([c for c in part("x_visserie", x0=0).decompose() if 10 < c.bounding_box()[5]-c.bounding_box()[2] < 20])}, Z, 60),
    ("6e molette", {"x_molette": S["x_molette"], "x_vis_molette": S["x_vis_molette"]}, X, 60),
    ("7a planche", {"planche": S["planche"]}, None, 0),
    ("7b vis a bois", {"x_visserie_b": somme([c for c in S["x_visserie"].decompose() if c.bounding_box()[5]-c.bounding_box()[2] > 40])}, Z, 80),
    ("8a berceau", {"berceau": S["berceau"]}, Z, 150),
    ("8b vis du berceau", {"vis_berceau": somme([c for c in S["vis_berceau"].decompose() if c.bounding_box()[5]-c.bounding_box()[2] > 20])}, Z, 150),
    ("9a corps de broche garni", {o: S[o] for o in ("corps_broche", "roulements_c", "bague_c", "porte_pince", "poulie_c")}, Z, 150),
]
# vis, et ce qui est encore absent quand on la serre
ABSENT = {"z_visserie_c": ("brut", "porte_pince", "retenue_ecrous", "cable_perceuse"),   # piece reculee, tete sur cale, ecrous de butee descendus de 25, cable decroche
          "x_visserie": ("x_molette", "x_vis_molette"), "y_vis_molette": ("z_bout_palier", "z_visserie", "z_tiges", "z_roulements"),   # Y recule
          "vis_collier": ("bague", "perceuse", "outil"),
          "vis_support": ("brut", "porte_pince", "collier_outil", "vis_collier", "bague", "perceuse", "outil", "goupille_bo"),
          "vis_berceau": ("corps_broche", "roulements_c", "bague_c", "porte_pince", "poulie_c", "brut", "vis_pivot_bp", "goupille_bp"),
          "z_visserie": tuple(o for o in S if o.startswith(("collier", "vis_collier", "support", "vis_support", "z_molette", "z_vis_molette", "goupille_bo"))) + ("bague", "perceuse", "outil"),
          "y_visserie": tuple(o for o in S if o.startswith(("y_molette", "y_vis_molette", "z_", "colonne", "tirants", "support", "vis_support", "collier", "vis_collier", "goupille_bo"))) + ("bague", "perceuse", "outil"),
          "x_visserie_c": tuple(o for o in S if o in ("berceau", "vis_berceau", "x_vis", "x_bout_moteur", "x_bout_palier", "x_tiges", "x_bagues", "x_roulements", "x_visserie", "x_molette", "x_vis_molette", "corps_broche", "vis_pivot_bp", "goupille_bp"))}


def cles(o, L=60):
    """Pour chaque vis : cylindre de cle dans l'axe, cote tete."""
    for c in S[o].decompose():
        b = np.array(c.bounding_box()).reshape(2, 3)
        e = b[1]-b[0]
        k = int(np.argmax(e))
        lat = [i for i in range(3) if i != k]
        if e[k] < 1.35*max(e[lat]):
            continue                                              # ecrou ou rondelle
        def bout(z0, z1):
            lo, hi = b[0]-1, b[1]+1
            lo[k], hi[k] = z0, z1
            return (c ^ mf.Manifold.cube(list(hi-lo)).translate(list(lo))).volume()
        haut = bout(b[1, k]-1, b[1, k]) > bout(b[0, k], b[0, k]+1)
        cyl = mf.Manifold.cylinder(L, 0.29*max(e[lat]))
        if k == 0:
            cyl = cyl.rotate((0, 90, 0))
        if k == 1:
            cyl = cyl.rotate((-90, 0, 0))
        p = b.mean(0)
        p[k] = b[1, k]+0.05 if haut else b[0, k]-L-0.05
        yield p, cyl.translate(list(p)), e[k]


def main():
    err, monte = [], {}
    for nom, bouge, d, L in ETAPES:
        if d is not None:
            for pas in np.arange(2, L+1, 2.0):
                for n, m in bouge.items():
                    for a, f in monte.items():
                        v = (m.translate(list(d*pas)) ^ f).volume()
                        if v > 0.5 and not (n == "x_visserie_b" and a == "planche"):
                            err.append(f"{nom} : {n} accroche {a} a {pas:.0f} mm ({v:.0f} mm3)")
        monte.update(bouge)
    n = 0
    for o in [o for o in S if "vis" in o and o not in ("x_vis", "y_vis", "z_vis")]:
        reste = {a: m for a, m in S.items() if a != o and a not in ABSENT.get(o, ())}
        for p, k, long in cles(o, 28 if o in ("y_visserie_c", "vis_blocage_c") else 60):
            n += 1
            # les petites vis M3 du palier se posent sur l'axe seul, avant de le fixer a la machine
            # celles du chariot aussi, SAUF les M4 des douilles : reglage possible machine montee (cle coudee de 3, 28 mm)
            etabli = (o[1:] == "_visserie" and long < 13) or (o[1:] == "_visserie_c" and long < 34)
            if o[1:] == "_visserie_c" and etabli:                     # vis M3 du chariot : sur le chariot nu, a l'etabli
                g = sorted(c for c in ("chariot", "douilles", "ecrous") if (k ^ S[o[:2]+c]).volume() > 0.5)
                if g:
                    err.append(f"cle bloquee : {o} en {np.round(p).astype(int).tolist()} par {', '.join(g)}")
                continue
            g = sorted(a for a, m in reste.items() if (not etabli or a[:2] == o[:2]) and (k ^ m).volume() > 0.5)
            if g:
                err.append(f"cle bloquee : {o} en {np.round(p).astype(int).tolist()} par {', '.join(g)}")
    # une vis de blocage doit toucher la tige AVANT que sa tete ne touche le plastique
    for t in "xyz":
        v = {"x": Z, "y": Z, "z": -Y}[t]
        for o, but, corps in ((t+"_visserie", t+"_tiges", (t+"_bout_moteur", t+"_bout_palier")),):
            cr = somme(c for c in S[o].decompose() if abs(max(np.array(c.bounding_box())[3:]-np.array(c.bounding_box())[:3])-15.6) < 0.2).translate(list(-1.0*v))
            if len(cr.decompose()) != 4 or (cr ^ S[but]).volume() < 4 or any((cr ^ S[c]).volume() > 0.5 for c in corps):
                err.append(f"{o} : la vis de blocage ne serre pas la tige")
    # bagues interieures : 27 mm pour 6004, 12 mm pour 608 (valeurs usuelles) ; ne doivent toucher aucun plastique
    for o, corps, d in (("roulements_c", "corps_broche", 27), ("x_roulements", "x_bout_moteur", 12), ("x_roulements", "x_bout_palier", 12)):
        for c in S[o].decompose():
            b = np.array(c.bounding_box())
            f = mf.Manifold.cylinder(b[3]-b[0]+1, d/2).rotate((0, 90, 0)).translate([b[0]-0.5, (b[1]+b[4])/2, (b[2]+b[5])/2])
            if (f ^ S[corps]).volume() > 0.5:
                err.append(f"{o} : la bague interieure touche {corps}")
    assert (S["x_molette"].translate((-40, 0, 0)) ^ S["x_bout_palier"]).volume() > 1, "controle positif aveugle"
    vus = {}
    for e in err:
        vus.setdefault(e.split(" a ")[0], e)
    print(f"{len(ETAPES)} etapes, {n} vis avec leur cle")
    print("\n".join(vus.values()) or "PASS : montage en ligne droite et cles libres")
    return bool(err)


if __name__ == "__main__":
    sys.exit(main())
