#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Module porte-piece seul : pieces imprimees (F1), basculement A (K2), distance pivot-brut (K3), rayons balayes."""
import csv
import numpy as np
import trimesh
from commun import ICI, stl, solide, T, Ry

QTE = dict(corps_c=1, flasque=2, plateau_b=1, palier_b=1, potence_a=1)


def main():
    lig = []
    for n, q in QTE.items():
        m = trimesh.load(stl(f"p_{n}", "porte_piece.scad", quoi=n))
        e = m.extents
        lig.append([f"F1 {n} (x{q})", " x ".join(f"{x:.0f}" for x in e), "140 mm, un corps", "PASS" if max(e) <= 140.05 and len(m.split()) == 1 else "FAIL", f"{m.volume*1.24e-3*q:.0f} g plein"])
    G = {g: solide(stl(f"g_{g}", "porte_piece.scad", quoi=g)) for g in "ABCS"}
    mobile = {"corps A": G["A"], "broche C": G["C"]}
    fixe = {"plateau et flasques B": G["B"], "palier B": G["S"]}
    V0 = {(a, b): (x ^ y).volume() for a, x in mobile.items() for b, y in fixe.items()}       # contacts voulus : tourillons dans les roulements
    libres, detail = [], {}
    for A in range(-120, 121, 3):
        v = {(a, b): (x.transform(T(Ry(A))) ^ y).volume() for a, x in mobile.items() for b, y in fixe.items()}
        choc = {k: w-V0[k] for k, w in v.items() if w-V0[k] > 5}
        libres.append((A, not choc))
        if choc:
            detail[A] = choc
    ok = [a for a, l in libres if l]
    bas, haut = 0, 0
    while bas-3 in ok:
        bas -= 3
    while haut+3 in ok:
        haut += 3
    lig.append(["K2 basculement A libre (module seul)", f"{bas} a {haut} degres", "-90 a 90", "PASS" if bas <= -90 and haut >= 90 else "FAIL",
                "; ".join(f"A={a}: {'/'.join(sorted({k[0]+' x '+k[1] for k in c}))}" for a, c in list(detail.items())[:2])])
    d = 30+28                                                                                    # SP + (76+LIBRE/2) - 76... : s du milieu = 88, P a s = 30
    lig.append(["K3 distance P - milieu du brut degage", f"{d} mm", "60 mm", "PASS" if d <= 60 else "FAIL", "0,1 degre donne %.0f um au milieu du brut" % (1e3*d*np.radians(.1))])
    for nom, g, axe in (("rayon balaye par la broche autour de A", ("A", "C"), (0, 2)), ("rayon balaye par le module autour de B", ("A", "C", "B"), (0, 1))):
        r = max(np.hypot(*np.array(G[k].to_mesh().vert_properties)[:, axe].T).max() for k in g)
        lig.append([nom, f"{r:.0f} mm", "-", "INFO", ""])
    with open(ICI/"module.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["controle", "valeur", "critere", "etat", "note"])
        w.writerows(lig)
    for l in lig:
        print(*l, sep=" | ")


if __name__ == "__main__":
    main()
