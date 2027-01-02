# SPDX-License-Identifier: GPL-3.0-only
"""STL orientés pour l'impression + tranchage PrusaSlicer (filament et durée ESTIMÉS). python3 export.py"""
import csv
import json
import os
import re
import shutil
import subprocess
import tempfile
import numpy as np
import trimesh
import modele as M

ICI = os.path.dirname(os.path.abspath(__file__))
# réglages de tranchage : hypothèses, à régler sur la Tronxy réelle
REGLAGES = ["--layer-height", "0.24", "--first-layer-height", "0.24", "--perimeters", "5", "--top-solid-layers", "5",
            "--bottom-solid-layers", "5", "--fill-density", "35%", "--fill-pattern", "gyroid", "--nozzle-diameter", "0.4",
            "--filament-diameter", "1.75", "--filament-density", "1.27", "--temperature", "240", "--bed-temperature", "70",
            "--first-layer-temperature", "240", "--first-layer-bed-temperature", "70", "--bed-shape", "0x0,150x0,150x150,0x150",
            "--max-print-height", "150", "--support-material", "--support-material-auto", "--support-material-buildplate-only",
            "--perimeter-speed", "40", "--infill-speed", "60", "--travel-speed", "120"]


def maillage(p):
    m = p["s"].to_mesh()
    return trimesh.Trimesh(np.array(m.vert_properties)[:, :3], np.array(m.tri_verts))


def orienter(t, haut):
    """Met l'axe 'haut' vertical, du côté qui pose la plus grande surface plane."""
    out = []
    for sens in (1, -1):
        u = t.copy()
        v = np.zeros(3)
        v[haut] = sens
        u.apply_transform(trimesh.geometry.align_vectors(v, [0, 0, 1]))
        u.apply_translation(-u.bounds[0])
        bas = (u.face_normals[:, 2] < -.999) & (u.triangles_center[:, 2] < .01)
        out.append((u.area_faces[bas].sum(), u))
    surf, u = max(out, key=lambda c: c[0])
    return u, surf


def duree(txt):
    h = 0.0
    for n, unite in re.findall(r"(\d+)([dhms])", txt):
        h += int(n)*dict(d=24, h=1, m=1/60, s=1/3600)[unite]
    return h


def main():
    pieces, _ = M.construire()
    stl = os.path.join(ICI, "stl")
    shutil.rmtree(stl, ignore_errors=True)
    os.makedirs(stl)
    lignes, vus = [], {}
    for p in pieces:
        t, surf = orienter(maillage(p), p["haut"])
        cle = (p["mod"], round(float(t.volume)/50))
        if cle in vus:                                    # même modèle, même volume (miroirs comptés ensemble)
            vus[cle]["quantite"] += 1
            continue
        n = sum(1 for k in vus if k[0] == p["mod"])
        nom = p["mod"]+("" if n == 0 else "_v%d" % (n+1))
        f = os.path.join(stl, nom+".stl")
        t.export(f)
        with tempfile.TemporaryDirectory() as d:
            g = os.path.join(d, "a.gcode")
            r = subprocess.run(["prusa-slicer", "--export-gcode", "--center", "75,75", *REGLAGES, "-o", g, f], capture_output=True, text=True)
            if not os.path.exists(g):
                raise SystemExit("tranchage impossible : %s\n%s%s" % (nom, r.stdout, r.stderr))
            code = open(g).read()
        masse = float(re.search(r"; filament used \[g\] = ([\d.]+)", code).group(1))
        temps = duree(re.search(r"; estimated printing time \(normal mode\) = (.*)", code).group(1))
        ex = t.extents
        vus[cle] = dict(piece=nom, exemple=p["nom"], quantite=1, x=round(ex[0], 1), y=round(ex[1], 1), z=round(ex[2], 1),
                        appui_cm2=round(surf/100, 1), supports="SUPPORT" if ";TYPE:Support material" in code else "non",
                        g_unite=round(masse, 1), h_unite=round(temps, 2))
        lignes.append(vus[cle])
    with open(os.path.join(ICI, "pieces.csv"), "w", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(lignes[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    tot = dict(exemplaires=sum(l["quantite"] for l in lignes), fichiers=len(lignes),
               kg=round(sum(l["g_unite"]*l["quantite"] for l in lignes)/1000, 2),
               heures=round(sum(l["h_unite"]*l["quantite"] for l in lignes), 1),
               avec_supports=sum(l["quantite"] for l in lignes if l["supports"] == "SUPPORT"))
    json.dump(tot, open(os.path.join(ICI, "impression.json"), "w"))
    print(tot)
    for l in lignes:
        print(l["piece"], l["quantite"], l["x"], l["y"], l["z"], l["appui_cm2"], l["supports"], l["g_unite"], l["h_unite"])


if __name__ == "__main__":
    main()
