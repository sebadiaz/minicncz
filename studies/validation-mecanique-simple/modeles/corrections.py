#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Que gagnerait chaque correction minimale ? Le dessin cad/simple n'est PAS modifie : les variantes sont maillees a part.
    python3 corrections.py mailler     puis     python3 corrections.py"""
import csv
import os
import sys
os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np  # noqa: E402
import geometrie as G  # noqa: E402
import machine as A  # noqa: E402
import modules as M  # noqa: E402
import scenarios as S  # noqa: E402

VAR = {
    "berceau": [("cylinder(d=8.6, h=30); translate([0, 0, 3]) cylinder(d=17, h=30);", "cylinder(d=8.6, h=30); translate([0, 0, 6]) cylinder(d=17, h=30);"),
                ("for (s = [-1, 1]) translate([0, s > 0 ? 30 : -44, 0]) {\n      hull() { translate([-40, 0, 0]) cube([80, 14, 10]); translate([0, 0, PB]) cy(80, 14); }",
                 "for (s = [-1, 1]) translate([0, s > 0 ? 29.2 : -44, 0]) {\n      hull() { translate([-40, 0, 0]) cube([80, 14.8, 10]); translate([0, 0, PB]) cy(80, 14.8); }")],
    "collier_outil": [("rotate([90, 0, 0]) cylinder(d=96, h=10);", "rotate([90, 0, 0]) cylinder(d=96, h=15);"), ("arc(40, 5.6, -50, 50, 12); arc(40, 5.6, 130, 230, 12);", "arc(40, 5.6, -50, 50, 18); arc(40, 5.6, 130, 230, 18);"),
                      ("translate([32, 0, 0]) cylinder(d=5.1, h=12); }", "translate([32, 0, 0]) cylinder(d=5.1, h=18); }")],
}


def mailler():
    for p in [a for a in sys.argv[2:] if a in VAR] or VAR:
        G.VARIANTE = {p: VAR[p]}
        ports = dict(M.PORTS[p])
        if p == "berceau":                                     # la face interne passe de 30 a 29,2
            for s in (-1, 1):
                for n, r0, r1 in (("pivot", None, None), ("petit", None, None)):
                    f = ports[f"{n}{s:+d}"]
                    M.PORTS[p][f"{n}{s:+d}"] = (lambda f, s: lambda X: f(np.where(abs(X[:, [1]]-s*29.2) < .02, X+np.array([0, s*.8, 0]), X)))(f, s)
        c = M.contours(p)
        r = M.condense(p, garder=False, maillage=G.maille(p, M.TAILLE[p], cercles=c[0] if p != "berceau" else [k for k in c[0] if k[1] != 1], rects=c[1]))
        M.PORTS[p] = ports
        np.savez(G.CACHE/f"var_{p}1.npz", **r)
        print(p, r["noeuds"], f"{r['volume']/1e3:.0f} cm3", flush=True)


def main():
    v = {"berceau": "berceau1"}
    c = {"collier_outil": "collier_outil1"}
    T = [("etat actuel", {}), ("1. berceau : 5 mm sous les tetes M8 au lieu de 2, joue a 0,2 mm du corps", dict(variantes=v)), ("2. collier d'outil : disque de 15 mm au lieu de 10", dict(variantes=c)),
         ("3. fraise sortie de 12 mm au lieu de 20 ; barreau de 30 au lieu de 43", dict(porte_a_faux=12, sortie_barreau=30)),
         ("4. planche posee partout (table plane), tiges bien pincees", dict(table=True, tige_dans_bout="pincee", bras_moteur=16.1, bras_palier=9.)),
         ("1 + 2 + 3", dict(variantes={**v, **c}, porte_a_faux=12, sortie_barreau=30)),
         ("1 + 2 + 3 + 4", dict(variantes={**v, **c}, porte_a_faux=12, sortie_barreau=30, table=True, tige_dans_bout="pincee", bras_moteur=16.1, bras_palier=9.))]
    L = []
    for nom, x in T:
        r = [nom]
        for mode in ("fraisage", "tournage"):
            for jeu in A.JEUX:
                w = max(S.cas(None, dict(A.REPOS, px=p, pz=z), mode, P=dict(A.parametres(jeu), **x))[1] for p, z in ((-90, 215), (-49, 247)))
                r.append(f"{5e3*w:.0f}")
        L.append(r)
        print(*r, sep=" | ")
    S.ecrit("corrections.csv", ["correction", *[f"{m}_{j}_5N_um" for m in ("fraisage", "tournage") for j in A.JEUX]], L)


if __name__ == "__main__":
    mailler() if "mailler" in sys.argv else main()
