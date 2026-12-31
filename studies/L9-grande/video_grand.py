#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Video de la grande variante. Usage : video_grand.py sortie.mp4"""
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import simule             # noqa: E402,F401
import video as V         # noqa: E402

G = simule.G
HT = G.BAS+G.HAUT
TOP = np.array([0, 0, HT])


def scenario():
    images = []

    def scene(titre, n, f):
        if images:
            images.extend(V.relie(images[-1][1], f(0, 0.0), titre))
        images.extend(V.segment(n, titre, f))
    cle = V.cle
    scene("Version agrandie : pièce Ø60 × 40", 90, lambda u, t: cle(0, 0, TOP, 30))
    scene("Tournage : la pièce tourne, l’outil avance", 150,
          lambda u, t: cle(90, 0, (-G.RAYON, 0, HT-22*u), 0, c=t*400))
    scene("Fraisage de face : pièce droite, broche en rotation", 150,
          lambda u, t: cle(0, 0, (22*np.cos(4*np.pi*u), 10*np.sin(4*np.pi*u), HT), 0, s=t*900))
    scene("Perçage oblique à 45°", 120, lambda u, t: cle(45, 0, TOP, 10-13*np.sin(np.pi*u), s=t*900))
    scene("La tête et la pièce s’inclinent séparément", 160,
          lambda u, t: cle(45+30*np.sin(2*np.pi*u), -30*np.sin(2*np.pi*u), TOP, 12, s=t*900))
    scene("Simulation : flèche calculée seulement si les freins tiennent, rien de mesuré", 110,
          lambda u, t: cle(0, 0, TOP, 30))
    return images


V.scenario = scenario


def charge_rendu():
    """Maillages legers, pour l'image seulement (le controle d'interferences utilise les maillages fins)."""
    import trimesh
    P = {}
    for nom, (corps, mat, f) in simule.A.M.pieces().items():
        v, fa, _ = simule.A.M.maille(f, 14.0, 14)
        P[nom] = (corps, mat, trimesh.Trimesh(v, fa), None)
    print("triangles rendus :", sum(len(p[2].faces) for p in P.values()))
    return P

if __name__ == "__main__":
    if "--rendu-seul" in sys.argv:
        simule.A.charge = charge_rendu
    V.main(sys.argv[1], controle="--rendu-seul" not in sys.argv)
