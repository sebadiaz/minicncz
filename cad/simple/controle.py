#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Pieces et montage : STL (sens d'impression), maillages, <= 140 mm, appui, puis interferences de TOUS les objets, visserie
comprise, dans chaque configuration. Code 1 si defaut. OpenSCAD requis. Sorties : stl/, pieces.csv, cache/ (utilise par
trajectoires.py)."""
import csv
import itertools
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import manifold3d as mf
import numpy as np
import trimesh
ICI = Path(__file__).resolve().parent
CACHE = ICI/"cache"
QTE = dict(piece_de_reglage=1, bout_moteur=3, bout_palier=3, chariot=3, molette=3, berceau=1, corps_broche=1, poulie_c=1,
           colonne=2, support_outil=1, collier_outil=1, bague_reduction=1, porte_barreau=1)
CONFIGS = {"fraisage": {}, "tournage": dict(mode="tournage"), "motorise": dict(motorise="true"),
           "ER40": dict(serrage="ER40"), "mandrin50": dict(serrage="mandrin50"),
           "arbreT1": dict(serrage="arbreT1"), "arbreT2": dict(serrage="arbreT2")}
COMMUN = ("bout_moteur bout_palier chariot tiges vis roulements bagues douilles ecrous ressort visserie visserie_c molette vis_molette "
          "butees accouplement moteur").split()
OBJ = [t+"_"+n for t in "xyz" for n in COMMUN if n != "butees"]+(
    "berceau vis_berceau corps_broche poulie_c roulements_c bague_c porte_pince brut vis_pivot_bp vis_blocage_c vis_poulie c_moteur c_pignon c_courroie goupille_bp "
    "colonne0 colonne1 tirants support_outil retenue_fixe retenue_ecrous retenue_corniere plaques_colonne cable_perceuse cable_barreau collier_inox arbre vis_support goupille_bo collier_outil vis_collier bague perceuse outil porte_barreau vis_barreau planche").split()
# objets qui changent avec la configuration ; les autres sont repris de "fraisage"
PROPRES = {"tournage": ("outil", "porte_barreau", "vis_barreau", "cable_barreau"), "motorise": ("z_vis", "tirants", "retenue_fixe"), "mandrin50": ("porte_pince", "brut"), "arbreT1": ("brut", "arbre"), "arbreT2": ("brut", "arbre"),
           "ER40": ("corps_broche", "poulie_c", "vis_poulie", "vis_blocage_c", "roulements_c", "bague_c", "porte_pince", "brut")}
MOTEURS = tuple(t+n for t in "xyz" for n in ("_accouplement", "_moteur"))+("c_moteur", "c_pignon", "c_courroie")
# seuls contacts admis : vis a bois dans la planche, courroie sur ses poulies, outil dans le brut
VOULUS = [("_visserie", "planche"), ("c_courroie", "poulie_c"), ("c_courroie", "c_pignon"), ("outil", "brut")]


def attendu(o, cfg):
    if o in MOTEURS:
        return cfg == "motorise"
    if o == "arbre":
        return cfg.startswith("arbre")
    if o in ("bague", "perceuse", "cable_perceuse", "collier_inox"):
        return cfg != "tournage"
    if o in ("porte_barreau", "vis_barreau", "cable_barreau"):
        return cfg == "tournage"
    return o not in ("z_molette", "z_vis_molette") or cfg != "motorise"


def scad(sortie, **v):
    d = [x for k, w in v.items() for x in ("-D", f"{k}={w}" if w in ("true", "false") or not isinstance(w, str) else f'{k}="{w}"')]
    r = subprocess.run(["openscad", "-q", "-o", str(sortie), *d, str(ICI/"simple.scad")], capture_output=True, text=True)
    vide = "empty" in r.stderr
    if r.returncode and not vide:
        sys.exit(f"openscad {v} : {r.stderr[-300:]}")
    return not vide


def solide(p):
    m = trimesh.load(p)
    return mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))


def admis(a, b):
    va = lambda o, m: o.endswith(m) if m[0] == "_" else o == m
    return any((va(a, x) and va(b, y)) or (va(a, y) and va(b, x)) for x, y in VOULUS)


def interferences(S, propres=None):
    """Paires qui se touchent ; hors de "fraisage", les paires d'objets identiques, deja comparees, sont sautees."""
    B = {o: np.array(s.bounding_box()) for o, s in S.items()}
    for a, b in itertools.combinations(S, 2):
        if propres is not None and a not in propres and b not in propres:
            continue
        if (B[a][:3] > B[b][3:]).any() or (B[b][:3] > B[a][3:]).any() or admis(a, b):
            continue
        v = (S[a] ^ S[b]).volume()
        if v > 0.5:
            yield a, b, round(v, 1)


def main():
    shutil.rmtree(CACHE, ignore_errors=True)
    (CACHE/"natif").mkdir(parents=True)
    (ICI/"stl").mkdir(exist_ok=True)
    err, lig, tot = [], [], 0.0
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda n: scad(CACHE/"natif"/f"{n}.stl", piece=n, sens="natif"), QTE))
        list(ex.map(lambda n: scad(ICI/"stl"/f"{n}.stl", piece=n, brut=str(CACHE/"natif")), QTE))
        taches = []
        for c, v in CONFIGS.items():
            (CACHE/c).mkdir()
            taches += [(c, o, v) for o in OBJ if attendu(o, c) and (c == "fraisage" or o in PROPRES[c] or o in MOTEURS)]
        vides = [t for t, ok in zip(taches, ex.map(lambda t: scad(CACHE/t[0]/f"{t[1]}.stl", piece="machine", quel=t[1], brut="" if t[0] == "ER40" else str(CACHE/"natif"), **t[2]), taches)) if not ok]
        for c, o in itertools.product(list(CONFIGS)[1:], OBJ):
            if attendu(o, c) and not (CACHE/c/f"{o}.stl").exists():
                shutil.copy(CACHE/"fraisage"/f"{o}.stl", CACHE/c)
        err += [f"objet attendu mais absent : {c}/{o}" for c, o, _ in vides]
    for n, q in QTE.items():
        m = trimesh.load(ICI/"stl"/f"{n}.stl")
        e, v = m.extents, m.volume/1000
        tot += v*q
        bas = [a for f, a, k in zip(m.facets, m.facets_area, m.facets_normal) if k[2] < -0.99 and m.triangles_center[f[0]][2] > 0.3]
        lig.append([n, q, *[round(float(x), 1) for x in e], round(v), round(v*1.24), round(max(bas, default=0))])
        sol = m.area_faces[(m.triangles_center[:, 2] < m.bounds[0, 2]+0.01)].sum()
        for mal, txt in ((not m.is_watertight, "maillage ouvert"), (max(e) > 140.01, f"{max(e):.0f} mm > 140"),
                         (abs(m.bounds[0, 2]) > 0.01, "ne pose pas sur le plateau"), (len(m.split()) != 1, "plusieurs morceaux"),
                         (max(bas, default=0) > 800, "grand plafond sans support"), (sol < 100, f"appui de {sol:.0f} mm2 seulement")):
            if mal:
                err.append(f"{n} : {txt}")
    with (ICI/"pieces.csv").open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["piece", "quantite", "x_mm", "y_mm", "z_mm", "volume_plein_cm3", "masse_PLA_pleine_g", "plus_grand_plafond_mm2"], *lig])
    for n in QTE:                                                # chaque modele imprime doit figurer dans le montage
        motif = "bague" if n == "bague_reduction" else n
        if n != "piece_de_reglage" and not any(motif in o and attendu(o, c) for o in OBJ for c in CONFIGS):
            err.append(f"{n} : jamais controle dans le montage")
    for c in CONFIGS:
        S = {o: solide(CACHE/c/f"{o}.stl") for o in OBJ if attendu(o, c) and (c, o) not in {(x, y) for x, y, _ in vides}}
        err += [f"[{c}] {a} / {b} : {v} mm3" for a, b, v in interferences(S, None if c == "fraisage" else (*PROPRES[c], *MOTEURS))]
        if c == "fraisage":                                      # controle positif : une vis deplacee de 3 mm doit etre vue
            assert list(interferences({"a": S["x_visserie_c"].translate((0, 3, 0)), "b": S["x_chariot"]})), "controle aveugle"
        print(f"{c} : {len(S)} objets compares deux a deux")
    print(f"{sum(QTE.values())-1} pieces et 1 piece de reglage, {len(QTE)-1} modeles, {tot:.0f} cm3 pleins")
    print("\n".join(err) or "PASS : pieces et montage au repos")
    return bool(err)


if __name__ == "__main__":
    sys.exit(main())
