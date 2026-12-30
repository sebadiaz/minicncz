#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Q3 : meme maillage, memes efforts, CalculiX contre modules.py, plus une poutre de reference (theorie)."""
import csv
import math
import re
import subprocess
import sys
from pathlib import Path
import numpy as np
import modules as M
from geometrie import CACHE


def ccx(nom, X, E, D9, orient, blocs, cload, sortie="U"):
    """Ecrit et lance un calcul lineaire. D9 : (E1,E2,E3,n12,n13,n23,G12,G13,G23)."""
    d = CACHE/"ccx"
    d.mkdir(exist_ok=True)
    f = d/f"{nom}.inp"
    with f.open("w") as o:
        o.write("*NODE,NSET=TOUS\n"+"".join(f"{i+1},{x:.9g},{y:.9g},{z:.9g}\n" for i, (x, y, z) in enumerate(X)))
        o.write("*ELEMENT,TYPE=C3D10,ELSET=P\n"+"".join(f"{i+1},"+",".join(str(n+1) for n in e)+"\n" for i, e in enumerate(E)))
        o.write("*MATERIAL,NAME=M\n*ELASTIC,TYPE=ENGINEERING CONSTANTS\n"+",".join(f"{v:.8g}" for v in D9[:8])+f"\n{D9[8]:.8g}\n*SOLID SECTION,ELSET=P,MATERIAL=M\n")
        o.write("*BOUNDARY\n"+"".join(f"{n+1},{k+1},{k+1}\n" for n, k in blocs))
        o.write("*STEP\n*STATIC\n*CLOAD\n"+"".join(f"{n+1},{k+1},{v:.10g}\n" for n, k, v in cload)+"*NODE PRINT,NSET=TOUS\nU\n*EL PRINT,ELSET=P\nS\n*END STEP\n")
    subprocess.run(["ccx", nom], cwd=d, check=True, capture_output=True)
    t = (d/f"{nom}.dat").read_text()
    i, j = t.index("displacements"), t.index("stresses")
    u = np.array([[float(v) for v in l.split()[1:4]] for l in t[i:j].splitlines()[2:] if len(l.split()) == 4])
    s = np.array([[float(v) for v in l.split()[2:8]] for l in t[j:].splitlines()[2:] if len(l.split()) == 8])
    return u, s.reshape(len(E), 4, 6)[:, :, [0, 1, 2, 3, 5, 4]]          # ccx : xx yy zz xy xz yz


def constantes(ratio, c):
    e = [1000.]*3
    if c is not None:
        e[c] *= ratio
    n = lambda i, j: M.NU*e[i]/max(e[i], e[j])                              # nu_ij/E_i = nu/max(E)
    g = lambda i, j: min(e[i], e[j])/(2*(1+M.NU))
    return e+[n(0, 1), n(0, 2), n(1, 2), g(0, 1), g(0, 2), g(1, 2)]


def main():
    L = []
    for p in ("bout_palier", "collier_outil", "support_outil"):
        r = np.load(CACHE/f"mod_{p}_80.npz")
        X, E, F = r["X"], r["E"], r["F"]
        noms = list(r["noms"])
        a, b = ("tige+1", "tige-1") if p == "bout_palier" else ("alesage", "face") if p == "collier_outil" else ("face", "boulon+1+1")
        # port b tenu en moyenne : on charge a, et on equilibre par b ; deplacement relatif compare apres retrait du mouvement rigide
        f = np.zeros(6*len(noms))
        f[6*noms.index(a)+2] = 5
        f[6*noms.index(a)+0] = 3
        Rp = r["Rp"]
        ib = slice(6*noms.index(b), 6*noms.index(b)+6)
        f[ib] = -np.linalg.solve(Rp[ib].T, Rp.T@f)
        Bs = [M.port(X, M.poids_peau(X, F, M.PORTS[p][n](X)))[0] for n in noms]
        import scipy.sparse as sp
        fn = sp.hstack(Bs)@f
        i = int(np.argmin(X.sum(1)))
        j = int(np.argmax(np.linalg.norm(X-X[i], axis=1)))
        k = int(np.argmax(np.linalg.norm(np.cross(X-X[i], X[j]-X[i]), axis=1)))
        o = np.argsort(-abs(X[j]-X[i]))
        n = np.cross(X[j]-X[i], X[k]-X[i])
        bl = [(i, 0), (i, 1), (i, 2), (j, o[1]), (j, o[2]), (k, int(np.argmax(abs(n))))]
        cl = [(q//3, q % 3, fn[q]) for q in np.flatnonzero(abs(fn) > 1e-12)]
        u, s = ccx(p, X, E, constantes(0.8, M.COUCHES[p]), None, bl, cl)
        R = M.rigide(X, r["cg"])
        u = u.ravel()
        u -= R@np.linalg.solve(R.T@R, R.T@u)
        v = r["U"].astype(float)@f
        D = M.elasticite(1000, 0.8, M.COUCHES[p])
        sm = M.mises(M.contraintes(X, E, v, D))
        L.append([p, "deplacement", f"{100*np.linalg.norm(u-v)/np.linalg.norm(u):.4f}"])
        L.append([p, "von Mises, 99,9e centile", f"{100*abs(np.percentile(M.mises(s), 99.9)/np.percentile(sm, 99.9)-1):.3f}"])
    # poutre de reference : 10 x 10 x 100, bout libre, Timoshenko
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.addBox(0, 0, 0, 100, 10, 10)
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 5)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.model.mesh.generate(3)
    t, x, _ = gmsh.model.mesh.getNodes()
    ix = np.zeros(int(t.max())+1, int)
    ix[t.astype(int)] = np.arange(len(t))
    X = x.reshape(-1, 3)
    E = ix[gmsh.model.mesh.getElementsByType(11)[1].reshape(-1, 10).astype(int)][:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
    F = ix[gmsh.model.mesh.getElementsByType(9)[1].reshape(-1, 6).astype(int)]
    gmsh.finalize()
    import pypardiso
    K = M.raideur(X, E, M.elasticite(1000, 1, None))
    w = M.poids_peau(X, F, abs(X[:, 0]-100) < 1e-6)
    f = np.zeros(3*len(X))
    f[2::3] = w/w.sum()
    libre = np.repeat(X[:, 0] > 1e-6, 3)
    u = np.zeros_like(f)
    u[libre] = pypardiso.spsolve(K[libre][:, libre].tocsr(), f[libre])
    th = 100**3/(3*1000*10**4/12)+100/(1000/2.7*100*5/6)
    L.append(["poutre 10x10x100", "fleche contre theorie de Timoshenko", f"{100*abs(f@u/th-1):.3f}"])
    ok = all(float(l[2]) <= 2 for l in L)
    with open(Path(__file__).parents[1]/"resultats/verif_solveurs.csv", "w", newline="") as h:
        csv.writer(h, lineterminator="\n").writerows([["cas", "grandeur", "ecart_pct"], *L])
    for l in L:
        print(*l)
    print("Q3", "PASS" if ok else "FAIL")
    return not ok


if __name__ == "__main__":
    sys.exit(main())
