#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Vues de la machine assemblee (apercu.png) et maillage assemblage.stl."""
import sys
from pathlib import Path
import numpy as np
import trimesh
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True
ICI = Path(__file__).parent
sys.path.insert(0, str(ICI.parents[1]/"studies"/"L7-hexapode"))
import collisions as C            # noqa: E402
import machine as mc              # noqa: E402

COULEURS = [("chariot", (230, 140, 40)), ("chape", (200, 60, 60)), ("plat", (200, 60, 60)), ("tete", (150, 40, 90)),
            ("broche", (90, 90, 90)), ("outil", (220, 200, 40)), ("moteur", (60, 60, 60)), ("tige", (150, 150, 155)),
            ("oeil", (120, 120, 125)), ("vis", (170, 170, 175)), ("colonne", (110, 125, 140)), ("tube", (80, 140, 90)),
            ("pied", (50, 110, 190)), ("socle", (200, 170, 120))]


def scene(gamma=45):
    pP, R, T0, W, pO = mc.pose_machine(gamma, 0, 0)
    oP, _ = C.module("P:", np.zeros(3), np.eye(3), pP, R, mc.COL_L)
    oO, _ = C.module("O:", T0, W, pO, R, mc.COL_L)
    return [(n, m, next((c for k, c in COULEURS if n[2:].startswith(k)), (128, 128, 128)))
            for n, m in oP+oO+C.tubes()]


def rend(objs, az, el, taille=(900, 900)):
    a, e = np.radians(az), np.radians(el)
    vue = np.array([np.cos(e)*np.cos(a), np.cos(e)*np.sin(a), np.sin(e)])
    d = np.array([-np.sin(a), np.cos(a), 0]); h = np.cross(vue, d)
    tri = np.concatenate([m.triangles for _, m, _ in objs])
    nor = np.concatenate([m.face_normals for _, m, _ in objs])
    col = np.concatenate([np.tile(c, (len(m.faces), 1)) for _, m, c in objs])
    p = np.stack([tri @ d, tri @ h], axis=-1)
    lo, hi = p.reshape(-1, 2).min(0), p.reshape(-1, 2).max(0)
    ech = 0.95*min(taille[0]/(hi-lo)[0], taille[1]/(hi-lo)[1])
    xy = (p-(lo+hi)/2)*ech*[1, -1] + np.array(taille)/2
    im = Image.new("RGB", taille, "white"); dr = ImageDraw.Draw(im)
    lum = 0.45+0.55*np.abs(nor @ (vue+[0.2, 0.3, 0.4])/np.linalg.norm(vue+[0.2, 0.3, 0.4]))
    for k in np.argsort((tri @ vue).mean(1)):
        dr.polygon([tuple(v) for v in xy[k]], fill=tuple((col[k]*lum[k]).astype(int)))
    return im


if __name__ == "__main__":
    objs = scene()
    # grands triangles (colonnes, tubes) subdivises pour le tri en profondeur
    fins = []
    for n, m, c in objs:
        v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, 12, max_iter=14)
        fins.append((n, trimesh.Trimesh(v, f, process=False), c))
    im = Image.new("RGB", (1800, 900), "white")
    im.paste(rend(fins, -90, 8), (0, 0)); im.paste(rend(fins, -55, 28), (900, 0))
    im.save(ICI/"apercu.png")
    trimesh.util.concatenate([m for _, m, _ in objs]).export(ICI/"assemblage.stl")
