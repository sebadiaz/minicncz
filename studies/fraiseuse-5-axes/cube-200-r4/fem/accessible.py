# SPDX-License-Identifier: GPL-3.0-only
"""Souplesse et efforts aux configurations XYZAC RÉELLEMENT atteignables (configs.js) : outil à SA position (X, Y, Z
interpolés dans une grille d'éléments finis 3 x 3 x 3), pièce à SON orientation. Lancer après etude.py.
python3 accessible.py -> ../resultats/accessible.json"""
import itertools
import json
import math
import subprocess
from multiprocessing import Pool
import numpy as np
import etude as E
import machine as M

TRS = json.loads((M.R4/"resultats/transmissions.json").read_text())
T3 = json.loads((M.R3/"resultats/transmissions.json").read_text())


def configs(rev):
    return json.loads(subprocess.run(["node", str(M.ICI/"configs.js"), str(E.DOSSIER[rev])], capture_output=True, text=True, check=True).stdout)


def grille(valeurs):
    a, b = min(valeurs), max(valeurs)
    return [round(a, 2), round((a+b)/2, 2), round(b, 2)]


def interp(table, axes, q):
    """Interpolation trilinéaire des matrices 3x3."""
    bornes = []
    for g, v in zip(axes, q):
        i = 0 if v <= g[1] else 1
        t = 0.0 if g[i+1] == g[i] else (v-g[i])/(g[i+1]-g[i])
        assert -1e-3 <= t <= 1+1e-3, ("hors grille", v, g)   # grille arrondie au centième
        t = min(1.0, max(0.0, t))
        bornes.append(((g[i], 1-t), (g[i+1], t)))
    res = np.zeros((3, 3))
    for (x, a), (y, b), (z, c) in itertools.product(*bornes):
        res += a*b*c*table[(x, y, z)]
    return res


def travail(job):
    import os
    os.environ["FEM_THREADS"] = "1"
    rev, X, Y, Z = job
    f = E.CACHE and os.path.join(E.CACHE, "acc_%s_%s_%s_%s.json" % job)
    if f and os.path.exists(f):
        return job, json.load(open(f))
    for maille in (20, 19, 21.5, 18):           # un maillage à élément dégénéré est refusé par ccx : on en change
        try:
            res, _ = M.souplesse("outil", E.DOSSIER[rev], [None], maille, Z=Z, X=X, Y=Y)
            break
        except AssertionError as e:
            if "nonpositive jacobian" not in str(e) or maille == 18:
                raise
    if f:
        with open(f, "w") as h:
            json.dump(res[0].tolist(), h)
    return job, res[0].tolist()


def couple_residuel(A):
    """Gravité + vérin autour de A (N.m, valeur absolue), r4."""
    code = ("const MA=require('./calc/masses'),PR=require('./params');const e=require('./resultats/transmissions.json').equilibrage,"
            "A=%d,rm=.08,d=.25,l=Math.sqrt(rm*rm+d*d+2*rm*d*Math.cos(A*Math.PI/180));"
            "console.log(Math.abs(MA.couple(A)+e.sens*e.force_N*rm*d*Math.sin(A*Math.PI/180)/l))" % A)
    return float(subprocess.run(["node", "-e", code], cwd=M.R4, capture_output=True, text=True, check=True).stdout)


def main():
    sortie = dict(statut="CALCUL sur HYPOTHÈSES", methode="8 sommets du brut ; A par 45°, C par 45° ; descente contrôlée ; "
                  "outil interpolé à sa vraie position, pièce à sa vraie orientation", revisions={})
    for rev in E.DOSSIER:
        cf = configs(rev)
        axes = [grille([c[k] for c in cf]) for k in "XYZ"]
        jobs = [(rev, X, Y, Z) for X, Y, Z in itertools.product(*map(lambda g: sorted(set(g)), axes))]
        with Pool(4, maxtasksperchild=4) as pool:
            table = {(j[1], j[2], j[3]): np.array(v) for j, v in pool.imap_unordered(travail, jobs)}
        pieces = [v for p in E.POSES for v in E.travail_cache(("piece", rev, p))[1]]
        bloc = dict(configurations=len(cf), grille_outil=axes,
                    sommets_couverts=len({tuple(c["sommet"]) for c in cf}))
        for mode, (kA, kC) in E.AXES[rev].items():
            lignes = []
            for c in cf:
                # structure tournante à symétrie d'ordre 4 autour de C : on retrouve le calcul C = 0 ou 45° par la position
                p = [v for v in pieces if v["A"] == c["A"] and np.linalg.norm(np.array(v["pos"])-np.array(c["pos"])) < .5]
                assert p, ("pièce non calculée", c)
                A = math.radians(c["A"])
                r = np.array(c["pos"])-E.PIVOT
                uC = (0, -math.sin(A), math.cos(A))
                T = (np.array(p[0]["M"])+E.souplesse_axe((1, 0, 0), r, kA)+E.souplesse_axe(uC, r, kC)
                     + interp(table, axes, (c["X"], c["Y"], c["Z"]))+E.VIS_BROCHE)
                brasA = float(np.linalg.norm(np.cross((1, 0, 0), r)))/1000
                brasC = float(np.linalg.norm(np.cross(uC, r)))/1000
                lignes.append(dict(c, um_par_N=M.norme(T), brasA_m=brasA, brasC_m=brasC))
            pire = max(lignes, key=lambda l: l["um_par_N"])
            vals = sorted(l["um_par_N"] for l in lignes)
            meilleurs = [min(l["um_par_N"] for l in lignes if tuple(l["sommet"]) == s) for s in {tuple(l["sommet"]) for l in lignes}]
            bloc[mode] = dict(um_par_N_pire=round(pire["um_par_N"], 3), um_par_N_median=round(vals[len(vals)//2], 3),
                              um_par_N_si_meilleure_orientation_par_sommet=round(max(meilleurs), 3),
                              pire_cas={k: pire[k] for k in ("sommet", "A", "C", "X", "Y", "Z")},
                              deplacement_pire_um={F: round(pire["um_par_N"]*F) for F in (10, 20, 50, 100)})
        if rev == "r4":
            res = {A: couple_residuel(A) for A in {c["A"] for c in cf}}
            bloc["efforts_aux_axes"] = {F: dict(
                couple_A_max_Nm=round(max(F*l["brasA_m"]+res[l["A"]] for l in lignes), 1),
                couple_C_max_Nm=round(max(F*l["brasC_m"] for l in lignes), 1)) for F in (10, 20, 50, 100)}
        sortie["revisions"][rev] = bloc
    (M.R4/"resultats/accessible.json").write_text(json.dumps(sortie, indent=1, ensure_ascii=False)+"\n")
    print(json.dumps(sortie["revisions"], ensure_ascii=False))


if __name__ == "__main__":
    main()
