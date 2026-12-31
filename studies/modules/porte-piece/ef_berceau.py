#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Souplesse du berceau PLA vue de la face finie : EF C3D10 (gmsh + ccx), 5 N a +25. Repris de l'EF du relecteur
(meme principe, geometrie parametree). Ecrit ef_berceau.csv. Plusieurs minutes. Lecture seule de cad/l10.
E = 2300 MPa, nu 0,35, isotrope, plein (H). Bague = corps rigide lie au demi-logement comprime (arc 180) ;
rouleaux croises : logement entier (arc 360, OPTIMISTE). fix = bp : tourillons Bp bloques ; local : bras encastres
sous z = -50 (deformation propre des portees). Corps allonge : epaulements 3, chambre et fenetre de courroie."""
import csv
import os
import subprocess
import sys
import tempfile
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[2]/"cad/l10"))
import gmsh                 # noqa: E402
gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 0)
import l10                  # noqa: E402
occ, Z, F, E = gmsh.model.occ, l10.Z, 5.0, 2300.0
# cas : z avant, z arriere (None = palier unique), rayon de bague, largeur, demi-largeur x du corps
CAS = {"L10": (-59.5, -84.5, 21.0, 7.0, 26), "6806 L47": (-59.5, -106.5, 21.0, 7.0, 26),
       "6806 moyeu L25": (-74.5, -99.5, 21.0, 7.0, 26), "47 L40": (-62.0, -102.0, 23.5, 12.0, 30),
       "47 L37": (-63.5, -100.5, 23.5, 15.0, 30), "RB3010": (-61.0, None, 27.5, 10.0, 34)}


def corps(cas):
    z1, z0, r, b, ex = CAS[cas]
    if cas == "L10":
        return l10.berceau()
    box, cyl, G, r = l10.box, l10.cyl, l10.G, r+0.15
    bas = (z0 if z0 else z1-20)-b/2
    v = l10.U(box(-ex, -46, Z+bas, ex, 46, Z-56), box(-18, -46, Z+bas, 18, -34, Z+18), box(-18, 34, Z+bas, 18, 46, Z+18),
              G.portee(46, 70, Z, 14.5), G.portee(48, 55, Z), G.portee(46, 48, Z, 18))
    trous = [cyl((0, 0, Z+z1-b/2), "z", -z1+b/2-55, r), cyl((0, 0, Z+bas), "z", -55-bas, r-2.15)]
    if z0:
        haut, fond = z1-b/2-3, z0+b/2+3                  # chambre entre les deux epaulements
        trous += [cyl((0, 0, Z+bas), "z", b, r), cyl((0, 0, Z+fond), "z", haut-fond, 23), box(0, -23, Z+fond, ex+1, 23, Z+haut)]
    return l10.D(v, *trous)


def calcule(cas, fix, h, dos):
    z1, z0, r, b, ex = CAS[cas]
    occ.remove(occ.getEntities(3), recursive=True); occ.synchronize(); gmsh.model.mesh.clear()
    v = corps(cas); v = v if isinstance(v, list) else [v]
    occ.remove([x for x in occ.getEntities(3) if x not in [tuple(q) for q in v]], recursive=True); occ.synchronize()
    for k, x in (("MeshSizeMax", h), ("MeshSizeMin", h/3), ("ElementOrder", 2), ("MeshSizeFromCurvature", 12), ("HighOrderOptimize", 1)):
        gmsh.option.setNumber("Mesh."+k, x)
    gmsh.model.mesh.generate(3)
    n, x, _ = gmsh.model.mesh.getNodes(); x = x.reshape(-1, 3)
    e = gmsh.model.mesh.getElements(3)[2][0].reshape(-1, 10)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
    m = np.isin(n, np.unique(e)); n, x = n[m], x[m]
    y = x-[0, 0, Z]
    paliers = [z1]+([z0] if z0 else [])
    if fix == "local":
        B = n[(abs(abs(y[:, 1])-46) < .02) & (y[:, 2] < -50)]
    else:
        B = n[(y[:, 1] > 47.9) | ((y[:, 1] < -39.9) & (y[:, 2] > -18.2) & (abs(y[:, 0]) < 18.2))]
    res = []
    for d in (0, 1):                                      # effort suivant x, puis y
        S = []
        for i, zc in enumerate(paliers):
            k = (abs(np.hypot(y[:, 0], y[:, 1])-r-.15) < .02) & (abs(y[:, 2]-zc) < b/2+.1)
            if z0:
                k &= (1-2*i)*y[:, d] >= -1e-6
            S.append(n[k])
        assert all(map(len, S)) and len(B)
        N, a = int(n.max()), 25-z1
        ch = [F*(1+a/(z1-z0)), -F*a/(z1-z0)] if z0 else [F]
        t = ["*NODE,NSET=ALL"]+[f"{i},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}" for i, p in zip(n, x)]
        refs = [N+1+2*i for i in range(len(S))]
        for q, zc in zip(refs, paliers):
            t += [f"{q},0,0,{Z+zc}", f"{q+1},0,0,{Z+zc}"]
        t += ["*ELEMENT,TYPE=C3D10,ELSET=E"]+[f"{i+1},"+",".join(map(str, q)) for i, q in enumerate(e)]
        for k, s in [(f"S{i}", s) for i, s in enumerate(S)]+[("B", B)]:
            t += [f"*NSET,NSET={k}"]+[f"{i}," for i in s]
        t += ["*NSET,NSET=R"]+[f"{q},\n{q+1}," for q in refs]
        t += ["*MATERIAL,NAME=P", "*ELASTIC", f"{E},0.35", "*SOLID SECTION,ELSET=E,MATERIAL=P"]
        t += [f"*RIGID BODY,NSET=S{i},REF NODE={q},ROT NODE={q+1}" for i, q in enumerate(refs)]
        t += ["*BOUNDARY", "B,1,3", "*STEP", "*STATIC", "*CLOAD"]+[f"{q},{d+1},{c}" for q, c in zip(refs, ch)]
        if not z0:                                        # moment F.a : +y pour Fx, -x pour Fy
            t.append(f"{refs[0]+1},{2 if d == 0 else 1},{F*a if d == 0 else -F*a}")
        t += ["*NODE PRINT,NSET=R", "U", "*END STEP", ""]
        (dos/"c.inp").write_text("\n".join(t))
        subprocess.run(["ccx", "c"], cwd=dos, check=True, stdout=subprocess.DEVNULL, env=dict(os.environ, OMP_NUM_THREADS="4"))
        u = {int(q[0]): [float(w) for w in q[1:]] for q in (li.split() for li in open(dos/"c.dat")) if len(q) == 4 and q[0].isdigit()}
        if z0:
            u1, u2 = u[refs[0]][d], u[refs[1]][d]
            res.append(1000*(u1+(u1-u2)*a/(z1-z0)))
        else:
            res.append(1000*(u[refs[0]][d]+(u[refs[0]+1][1]*a if d == 0 else -u[refs[0]+1][0]*a)))
    return len(n), res


if __name__ == "__main__":
    lignes = [["cas", "fixation", "maille_mm", "noeuds", "face_um_5N_x", "face_um_5N_y"]]
    essais = [(c, f, 5.0) for c in CAS for f in ("bp", "local")]+[(c, "bp", h) for c in ("L10", "6806 L47", "RB3010") for h in (6.5, 4.0)]
    with tempfile.TemporaryDirectory() as td:
        for c, f, h in essais:
            nn, r = calcule(c, f, h, Path(td))
            lignes.append([c, f, h, nn, *(f"{q:.2f}" for q in r)]); print(*lignes[-1], flush=True)
    with open(ICI/"ef_berceau.csv", "w", newline="", encoding="utf-8") as g:
        csv.writer(g, lineterminator="\n").writerows(lignes)
    gmsh.finalize()
