# SPDX-License-Identifier: GPL-3.0-only
"""Calculs d'éléments finis r6 (et pesanteur vectorielle r3/r4, jamais conservée). L'assemblage des
résultats est dans assemblage.py. Éléments finis r6 pour les bruts de 50, 100 et 200 mm -> ../resultats/structure.json. Environ 1 h sur 4 cœurs.
FEM_CACHE=/tmp/femcache5 python3 etude.py. r3 et r4 ne sont pas recalculées : on lit leurs résultats archivés."""
import gzip
import itertools
import json
import math
import os
import subprocess
from multiprocessing import Pool
import numpy as np
os.environ.setdefault("GMSH_NUM_THREADS", "1")
import fem
import machine as M
import importlib.util
from empreinte import empreintes

R5 = M.ICI.parent                                                      # dossier r6
def ancien(rev):
    """machine.py de la r4, qui sait construire r3 et r4."""
    sp = importlib.util.spec_from_file_location("machine_r4", R5.parent/"cube-200-r4/fem/machine.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m
CACHE = os.environ.get("FEM_CACHE")
TAILLES = (50, 100, 200)
ANGLES_A = (-90, -45, 0, 45, 90)
POSES = [(A, C) for A in ANGLES_A for C in (0, 45)]


def node(code):
    return json.loads(subprocess.run(["node", "-e", "const M=require('./model'),PR=require('./params');console.log(JSON.stringify(%s))" % code],
                                     cwd=R5, capture_output=True, text=True, check=True).stdout)


def coins(c):
    return [list(p) for p in itertools.product((-c/2, c/2), repeat=3)]


def repere(c, A, C):
    S = M.solides(R5, A=A, C=C, brut=c)
    return np.array(S["brut témoin"]["R"]).T, np.array(S["brut témoin"]["pos"])


def noeuds_coins(m, c, A, C):
    R, centre = repere(c, A, C)
    return R, {f"p{i}": m.proche(centre+R@np.array(p), 20, "^brut") for i, p in enumerate(coins(c))}, \
        [(centre+R@np.array(p)).tolist() for p in coins(c)]


def calcul(job):
    genre = job[0]
    if genre == "piece":                                             # flexion aux 8 coins : taille, A, C, raideur, maille
        _, c, A, C, km, h = job
        m, fix = M.modele("piece", R5, h, A=A, C=C, brut=c, km=M.KM_REDUCTEUR*km)
        R, pts, pos = noeuds_coins(m, c, A, C)
        cas = [{"f": (pts[k], tuple(100*np.eye(3)[d]))} for k in pts for d in range(3)]
        r = m.statique(fix, cas, pts)
        return dict(noeuds=len(m.X), coins=[dict(pos=pos[i], M=(np.array([r[3*i+d][f"p{i}"] for d in range(3)]).T*10).tolist())
                                             for i in range(8)])
    if genre == "outil":
        _, X, Y, Z, h = job
        for maille in (h, h-1, h+1.5, h-2):                          # ccx refuse un élément dégénéré : on remaille
            try:
                m, fix = M.modele("outil", R5, maille, X=X, Y=Y, Z=Z)
                p = m.proche((X, Y, M.pointe0(str(R5))+Z), 3.1, "^fraise")
                return dict(noeuds=len(m.X), M=M.flexion(m, fix, p).tolist())
            except AssertionError as e:
                if "nonpositive jacobian" not in str(e) or maille == h-2:
                    raise
    if genre == "modes":
        m, fix = (M.modele("outil", R5, 20, X=0, Y=0, Z=0) if job[1] == "outil" else M.modele("piece", R5, 20, A=0, C=0))
        return dict(modes_Hz=[round(f, 1) for f in m.frequences(fix, 4)], masse_kg=round(m.masse(), 1))
    if genre == "poidsv":                                            # r3 / r4, même mesure que r6
        _, rev, A, C = job
        O = ancien(rev); d = R5.parent/("cube-200-"+rev)
        s, mats = O.piece(d, A, C, [], 24)
        m = fem.Modele(s, 24, materiaux=dict(fem.ISO, **mats))
        S = O.solides(d, A=A, C=C)
        R, c = np.array(S["brut témoin"]["R"]).T, np.array(S["brut témoin"]["pos"])
        pts = {f"p{i}": m.proche(c+R@np.array(p), 20, "^brut") for i, p in enumerate(coins(200))}
        u = m.statique(m.noeuds("^semelle A", lambda V: V[:, 2] < .01), ["poids"], pts)[0]
        return [(R.T@np.array(u[f"p{i}"])*1000).tolist() for i in range(8)]
    if genre == "poids":                                             # déplacements aux coins, exprimés dans le repère du brut
        _, c, A, C = job
        m, fix = M.modele("piece", R5, 24, A=A, C=C, brut=c)
        R, pts, _ = noeuds_coins(m, c, A, C)
        u = m.statique(fix, ["poids"], pts)[0]
        return [(R.T@np.array(u[f"p{i}"])*1000).tolist() for i in range(8)]


EMPREINTES = empreintes()


def cache(job):
    cote = "outil" if job[0] == "outil" or (job[0] == "modes" and job[1] == "outil") else "piece"
    prefixe = "" if job[0] == "poidsv" else EMPREINTES[cote]+"_"
    f = CACHE and os.path.join(CACHE, prefixe+"_".join(map(str, job))+".json")
    if f and os.path.exists(f):
        return job, json.load(open(f))
    os.environ["FEM_THREADS"] = "4" if job[0] == "conv" else "1"
    v = calcul(job)
    if f:
        with open(f, "w") as h:
            json.dump(v, h)
    return job, v


def seul(job):
    with Pool(1) as pool:
        return pool.apply(cache, (job,))[1]


def interp(table, axes, q):
    bornes = []
    for g, v in zip(axes, q):
        i = 0 if v <= g[1] else 1
        t = 0.0 if g[i+1] == g[i] else (v-g[i])/(g[i+1]-g[i])
        assert -1e-3 <= t <= 1+1e-3, ("hors grille", v, g)
        t = min(1.0, max(0.0, t))
        bornes.append(((g[i], 1-t), (g[i+1], t)))
    res = np.zeros((3, 3))
    for (x, a), (y, b), (z, c) in itertools.product(*bornes):
        res += a*b*c*table[(x, y, z)]
    return res


def main():
    if CACHE:
        os.makedirs(CACHE, exist_ok=True)
        cf = {c: json.loads(subprocess.run(["node", str(M.ICI/"configs.js"), str(R5), str(c)], capture_output=True, text=True,
                                       check=True).stdout) for c in TAILLES}
    tous = [x for l in cf.values() for x in l]
    axes = []
    for k in "XYZ":
        a, b = min(x[k] for x in tous), max(x[k] for x in tous)
        axes.append([round(a, 2), round((a+b)/2, 2), round(b, 2)])
    M.calibre_radial(), M.calibre_joint()
    jobs = [("piece", c, A, C, 1.0, 30) for c in TAILLES for A, C in POSES]
    jobs += [("outil", X, Y, Z, 20) for X, Y, Z in itertools.product(*[sorted(set(a)) for a in axes])]
    jobs += [("poids", c, A, C) for c in TAILLES for A, C in POSES]
    # sensibilité à la raideur de basculement du réducteur : 270 (nominal), 135 et 60 kN.m/rad
    kms = {"135": .5, "60": 60/270}
    jobs += [("piece", 200, A, C, f, 30) for f in kms.values() for A, C in POSES]
    with Pool(4, maxtasksperchild=4) as pool:
        res = dict(pool.imap_unordered(cache, jobs))
    modes = {c: seul(("modes", c)) for c in ("outil", "piece")}
    conv = dict(outil=[dict(maille=h, noeuds=v["noeuds"], um_par_N=round(M.norme(np.array(v["M"])), 3))
                       for h in (30, 20, 14, 10) for v in [seul(("outil", 0.0, 0.0, 0.0, h))]],
                piece=[dict(maille=h, noeuds=v["noeuds"], um_par_N=round(max(M.norme(np.array(x["M"])) for x in v["coins"]), 3))
                       for h in (30, 20, 14, 10) for v in [seul(("piece", 200, 0, 0, 1.0, h))]])
    jobs2 = [("poidsv", r, A, C) for r in ("r3", "r4") for A, C in POSES]
    with Pool(4, maxtasksperchild=4) as pool:
        pv = dict(pool.imap_unordered(cache, jobs2))
    brut = dict(statut="CALCUL : matrices d'éléments finis brutes, contacts collés", empreintes=EMPREINTES,
                grille_outil=axes, poses=POSES,
                piece={f"{c}_{A}_{C}": res[("piece", c, A, C, 1.0, 30)]["coins"] for c in TAILLES for A, C in POSES},
                piece_sensibilite={f"{n}_{A}_{C}": res[("piece", 200, A, C, f, 30)]["coins"] for n, f in kms.items() for A, C in POSES},
                outil={f"{X}_{Y}_{Z}": res[("outil", X, Y, Z, 20)]["M"] for X, Y, Z in itertools.product(*[sorted(set(a)) for a in axes])},
                poids={f"r6_{c}_{A}_{C}": res[("poids", c, A, C)] for c in TAILLES for A, C in POSES},
                modes=modes, convergence=conv)
    brut["poids"].update({f"{j[1]}_200_{j[2]}_{j[3]}": v for j, v in pv.items()})
    with gzip.open(R5/"resultats/fem.json.gz", "wt") as h:
        json.dump(brut, h)
    print(json.dumps(dict(modes=modes, convergence=conv), ensure_ascii=False))


if __name__ == "__main__":
    main()
