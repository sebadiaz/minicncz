#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Jambe d'essai en triangle (mm). Plan XY : axe du pivot R suivant X en y=0, centre de rotule en (0, L, 0).
Cotes du commerce = HYPOTHESES : MESURER les pieces recues et corriger avant d'imprimer.
Genere pied.stl, tete.stl, apercu.png et controle les interferences avec la quincaillerie."""
from pathlib import Path
import numpy as np
import trimesh
from PIL import Image, ImageDraw

ICI = Path(__file__).parent
L, DEMI = 110.0, 30.0            # pivot R -> centre de rotule ; demi-largeur des tiges au pivot
OEIL = 20.0                      # A MESURER : centre de la rotule -> face d'appui de la tete (SA6 T/K)
EP = 20.0                        # epaisseur imprimee de la tete
EP_PIED = 28.0                   # le pied entoure des roulements de 22 mm
TIGE, ECROU_M8, RONDELLE_M8 = 8.0, (13.0, 6.5), (16.0, 1.6)   # sur plats, epaisseur
ECROU_M6 = (10.0, 5.0)
ROUL = (22.0, 7.0, 8.0)          # roulement 608 : D, B, d
JEU_AJUST = 0.15                 # A REGLER selon l'imprimante


def boite(x0, x1, y0, y1, z=EP):
    return trimesh.creation.box(bounds=[[x0, y0, -z/2], [x1, y1, z/2]])


def cyl(p0, p1, d, n=64):
    return trimesh.creation.cylinder(radius=d/2, segment=[p0, p1], sections=n)


def diff(a, *b):
    return trimesh.boolean.difference([a, *b], engine="manifold")


def union(*a):
    return trimesh.boolean.union(list(a), engine="manifold")


def axe_tige(s, y):
    """Point de l'axe de la tige du cote s = +-1 a la hauteur y (les deux axes se coupent a la rotule)."""
    return np.array([s*DEMI*(1 - y/L), y, 0.0])


PORTEES = {"pied": [(27, -1), (37, 1)], "tete": [(51, -1), (61, 1)]}   # (y sur l'axe, cote de l'ecrou)


def lamages(nom):
    """Portees de rondelle perpendiculaires aux tiges inclinees."""
    out = []
    for s in (-1, 1):
        u = axe_tige(s, L) - axe_tige(s, 0); u /= np.linalg.norm(u)
        for y0, sens in PORTEES[nom]:
            p = axe_tige(s, y0)
            out.append(cyl(p, p + sens*u*12, RONDELLE_M8[0] + 1.0))
    return out


def pied():
    corps = union(boite(-42, 42, -14, 14, EP_PIED),                       # logement des roulements
                  boite(-42, 42, 24, 40, EP_PIED),                        # semelle des tiges, liee aux joues
                  boite(-5, 5, 13, 25, EP_PIED),                          # ame centrale
                  boite(-42, -35, 13, 40, EP_PIED), boite(35, 42, 13, 40, EP_PIED))  # joues
    trous = [cyl([-50, 0, 0], [50, 0, 0], 11.0)]                 # passage de l'axe M8 et des entretoises
    for s in (-1, 1):
        trous.append(cyl([s*(42-ROUL[1]), 0, 0], [s*43, 0, 0], ROUL[0] + JEU_AJUST))
        trous.append(cyl([s*(42-ROUL[1]-1), 0, 0], [s*(42-ROUL[1]), 0, 0], 19.0))  # degagement bague interieure
        trous.append(cyl(axe_tige(s, 18), axe_tige(s, 46), TIGE + 0.4))
    return diff(corps, *trous, *lamages("pied"))


def tete():
    face = L - OEIL
    corps = union(boite(-23, 23, 48, 64), boite(-23, -20, 63, 75), boite(20, 23, 63, 75),
                  boite(-23, 23, 74, face))
    trous = [cyl([0, 70, 0], [0, face + 1, 0], 6.0 + 0.3),       # tige filetee de la rotule
             boite(-(ECROU_M6[0]+0.3)/2, (ECROU_M6[0]+0.3)/2, 78, 78 + ECROU_M6[1] + 0.3, EP + 2)]
    for s in (-1, 1):
        trous.append(cyl(axe_tige(s, 44), axe_tige(s, 74), TIGE + 0.4))
    return diff(corps, *trous, *lamages("tete"))


def quincaillerie():
    """Volumes occupes par les tiges, ecrous et rondelles (cylindres circonscrits)."""
    out = []
    for s in (-1, 1):
        u = axe_tige(s, L) - axe_tige(s, 0); u /= np.linalg.norm(u)
        out.append(("tige", cyl(axe_tige(s, 18), axe_tige(s, 71), TIGE)))
        for y0, sens in PORTEES["pied"] + PORTEES["tete"]:
            p = axe_tige(s, y0) + sens*u*0.05
            r = p + sens*u*RONDELLE_M8[1]
            out.append(("rondelle", cyl(p, r, RONDELLE_M8[0])))
            out.append(("ecrou", cyl(r, r + sens*u*ECROU_M8[1], ECROU_M8[0]*2/np.sqrt(3))))
    return out


def apercu(pieces):
    ech, w, h = 7, 700, 1000
    im = Image.new("RGB", (w, h), "white"); d = ImageDraw.Draw(im, "RGBA")
    xy = lambda p: (w/2 + p[0]*ech, h - 120 - p[1]*ech)
    for mesh, couleur in pieces:
        for k in np.argsort(mesh.triangles_center[:, 2]):
            n = mesh.face_normals[k]
            if n[2] <= 0.05: continue
            d.polygon([xy(v) for v in mesh.triangles[k]], fill=couleur)
    d.ellipse([*xy((-9, L+9)), *xy((9, L-9))], outline="black", width=5)
    d.ellipse([*xy((-3, L+3)), *xy((3, L-3))], outline="black", width=4)
    d.line([xy((-48, 0)), xy((48, 0))], fill=(200, 0, 0), width=3)
    d.text(xy((-48, -18)), "pivot R : tige M8 (axe rouge), 2 roulements 608", fill="black")
    d.text(xy((12, L+3)), "rotule SA6", fill="black")
    im.save(ICI / "apercu.png")


if __name__ == "__main__":
    pieces = {"pied": pied(), "tete": tete()}
    for nom, m in pieces.items():
        assert m.is_watertight and len(m.split()) == 1, nom
        ext = m.extents
        assert max(ext) <= 140, nom
        print(f"{nom}: {ext[0]:.0f} x {ext[1]:.0f} x {ext[2]:.0f} mm, {m.volume/1000:.0f} cm3 plein")
        for quoi, q in quincaillerie():
            v = trimesh.boolean.intersection([m, q], engine="manifold")
            vol = 0 if v.is_empty else v.volume
            assert vol < 1.0, f"interference {nom}/{quoi}: {vol:.0f} mm3"
        m.export(ICI / f"{nom}.stl")
    print("interferences avec tiges, ecrous, rondelles : aucune")
    y_bas, y_haut = 18.0, 71.0
    lg = np.linalg.norm(axe_tige(1, y_haut) - axe_tige(1, y_bas))
    print(f"tiges M8 : 2 x {lg:.0f} mm (couper a {np.ceil(lg/5)*5:.0f})")
    tiges = [(q, (120, 120, 120, 255)) for n, q in quincaillerie()]
    tiges.append((cyl([0, 80, 0], [0, L - 8, 0], 6.0), (120, 120, 120, 255)))   # queue de la rotule
    apercu([(pieces["pied"], (240, 150, 40, 255)), (pieces["tete"], (240, 150, 40, 255))] + tiges)
