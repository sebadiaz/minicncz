#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Exporte les STL (sens d'impression) et controle la CAO simple : etanche, <= 140 mm, a plat, collisions entre toutes les
pieces dans plusieurs positions. Code 1 si defaut. OpenSCAD requis, 1 min."""
import csv
import itertools
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import manifold3d as mf
import numpy as np
import trimesh
ICI = Path(__file__).resolve().parent
QTE = dict(piece_de_reglage=1, bout_moteur=3, bout_palier=3, chariot=3, molette=2, berceau=1, corps_broche=1, poulie_c=1,
           colonne=2, support_outil=1, collier_outil=1, bague_reduction=1, porte_barreau=1)
POSES = {"depart": dict(), "piece verticale": dict(bp=90, px=0, pz=290), "piece a 45": dict(bp=45, px=-60, pz=275),
         "outil a 45": dict(bo=45, px=-115, pz=235), "outil a -45": dict(bo=-45, px=-60, pz=235),
         "tout incline": dict(bp=45, bo=-45, px=-30, pz=285), "Y avant": dict(py=-7), "Y arriere": dict(py=43),
         "Z haut": dict(pz=290), "X fin": dict(px=15, bp=90, pz=290)}
AXES = [t+"_"+n for t in "xyz" for n in ("bout_moteur", "bout_palier", "chariot", "tiges", "vis", "608", "accouplement", "ecrou", "moteur",
                                          "molette") if (t, n) != ("z", "molette")]
OBJ = AXES+["berceau", "corps_broche", "poulie_c", "6004", "porte_pince", "brut", "c_moteur", "colonne0", "colonne1", "tirants", "support_outil",
            "collier_outil", "bague", "perceuse", "outil", "planche"]
# contacts voulus : ajustements dessines (serrages, filetages) ; le reste doit etre libre
VOULUS = [("vis", "ecrou"), ("outil", "brut"), ("608", "vis"), ("accouplement", "vis"), ("accouplement", "moteur")]


def scad(sortie, **v):
    d = [x for k, w in v.items() for x in ("-D", f'{k}="{w}"' if isinstance(w, str) else f"{k}={w}")]
    r = subprocess.run(["openscad", "-q", "-o", str(sortie), *d, str(ICI/"simple.scad")], capture_output=True, text=True)
    if r.returncode or not Path(sortie).exists():
        sys.exit(f"openscad {v} : {r.stderr[-300:]}")
    return Path(sortie)


def solide(p):
    m = trimesh.load(p)
    return mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))


def main():
    tmp = Path(tempfile.mkdtemp())
    err = []
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda n: scad(tmp/f"{n}.stl", piece=n, sens="natif"), QTE))
        list(ex.map(lambda n: scad(ICI/"stl"/f"{n}.stl", piece=n, brut=str(tmp)), QTE))
        lig, tot = [], 0.0
        for n, q in QTE.items():
            m = trimesh.load(ICI/"stl"/f"{n}.stl")
            e, v = m.extents, m.volume/1000
            tot += v*q
            lig.append([n, q, *[round(float(x), 1) for x in e], round(v), round(v*1.04)])
            if not m.is_watertight:
                err.append(f"{n} : maillage ouvert")
            if max(e) > 140.01:
                err.append(f"{n} : {max(e):.0f} mm > 140")
            if abs(m.bounds[0, 2]) > 0.01:
                err.append(f"{n} : ne pose pas sur le plateau")
            if len(m.split()) != 1:
                err.append(f"{n} : {len(m.split())} morceaux")
            sol = m.area_faces[(m.triangles_center[:, 2] < m.bounds[0, 2]+0.01)].sum()
            if sol < 100:
                err.append(f"{n} : appui sur le plateau de {sol:.0f} mm2 seulement")
        with (ICI/"pieces.csv").open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([["piece", "quantite", "x_mm", "y_mm", "z_mm", "volume_plein_cm3", "masse_ABS_pleine_g"], *lig])

        def objet(a):
            k, o = a
            r = subprocess.run(["openscad", "-q", "-o", str(tmp/f"{k}-{o}.stl"), "-D", f'quel="{o}"', "-D", f'brut="{tmp}"', "-D", 'piece="machine"',
                                *[x for c, w in POSES[k].items() for x in ("-D", f"{c}={w}")], str(ICI/"simple.scad")], capture_output=True, text=True)
            if r.returncode:
                sys.exit(f"{a} : {r.stderr[-300:]}")
        noms = list(POSES)
        list(ex.map(objet, itertools.product(noms, OBJ)))
    vus = set()
    for k in noms:
        S = {o: solide(tmp/f"{k}-{o}.stl") for o in OBJ}
        B = {o: np.array(s.bounding_box()) for o, s in S.items()}
        assert all(s.volume() > 1 for s in S.values()), (k, [o for o, s in S.items() if s.volume() <= 1])
        for a, b in itertools.combinations(OBJ, 2):
            if (B[a][:3] > B[b][3:]).any() or (B[b][:3] > B[a][3:]).any():
                continue
            v = (S[a] ^ S[b]).volume()
            if v > 1 and not any((a.endswith(x) and b.endswith(y)) or (a.endswith(y) and b.endswith(x)) for x, y in VOULUS):
                vus.add((k, a, b, round(v)))
        if k == "depart":                                       # controle positif : un outil descendu de 60 mm doit toucher
            assert (S["outil"].translate((0, 0, -60)) ^ S["brut"]).volume() > 1 or (S["perceuse"].translate((0, 0, -60)) ^ S["brut"]).volume() > 1
    err += [f"collision [{k}] {a} / {b} : {v} mm3" for k, a, b, v in sorted(vus)]
    print(f"{sum(QTE.values())} pieces imprimees, {len(QTE)} modeles, {tot:.0f} cm3 pleins, {len(noms)} positions")
    print("\n".join(err) or "PASS : etanches, <= 140 mm, a plat, aucune collision")
    return bool(err)


if __name__ == "__main__":
    sys.exit(main())
