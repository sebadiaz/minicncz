# SPDX-License-Identifier: GPL-3.0-only
"""Éléments finis r5 pour les bruts de 50, 100 et 200 mm -> ../resultats/structure.json. Environ 1 h sur 4 cœurs.
FEM_CACHE=/tmp/femcache5 python3 etude.py. r3 et r4 ne sont pas recalculées : on lit leurs résultats archivés."""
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

R5 = M.ICI.parent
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
    if genre == "poids":                                             # déplacements aux coins, exprimés dans le repère du brut
        _, c, A, C = job
        m, fix = M.modele("piece", R5, 24, A=A, C=C, brut=c)
        R, pts, _ = noeuds_coins(m, c, A, C)
        u = m.statique(fix, ["poids"], pts)[0]
        return [(R.T@np.array(u[f"p{i}"])*1000).tolist() for i in range(8)]


def cache(job):
    f = CACHE and os.path.join(CACHE, "_".join(map(str, job))+".json")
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
    g = node("{d:PR.GEOM.d,pivot:M.P.pivotZ,support:M.P.pivotZ-86}")
    pivot = np.array([0, 0, g["pivot"]], float)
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
    # ---- assemblage aux configurations atteignables ----
    table = {(j[1], j[2], j[3]): np.array(res[j]["M"]) for j in res if j[0] == "outil"}
    alu, acier_G = 70000, 80000
    support = 3*alu*(28*120**3/12)/g["support"]**3*62**2                     # plaque qui porte le serrage A
    arbre = acier_G*math.pi*40**4/32/105                                     # torsion de l'arbre gauche entre disque et joue
    serie = lambda *k: 1/sum(1/v for v in k)
    rayon_bride = node("PR.GEOM.plateau/2-2")
    AXES = dict(indexe=(serie(5e7, support, arbre), 5e7*(rayon_bride/148)**2), continu=(3.35e7, 3.35e7))
    O = M.ORGANES
    vb = np.diag([1000/O["vis"]+1000/O["broche"]]*2+[1000/O["vis"]+1000/(5*O["broche"])])

    def axe(u, r, k):
        v = np.cross(u, r)
        return np.outer(v, v)/k*1000

    def evaluer(c, f):
        lignes = []
        pieces = {(A, C): res[("piece", c, A, C, f, 30)]["coins"] for A, C in POSES}
        for x in cf[c]:
            cand = [p for (A, C), l in pieces.items() if A == x["A"] for p in l
                    if np.linalg.norm(np.array(p["pos"])-np.array(x["pos"])) < .5]
            assert cand, ("pièce non calculée", c, x)
            A = math.radians(x["A"])
            r = np.array(x["pos"])-pivot
            uC = (0, -math.sin(A), math.cos(A))
            ligne = dict(x, brasA_m=float(np.linalg.norm(np.cross((1, 0, 0), r)))/1000,
                         brasC_m=float(np.linalg.norm(np.cross(uC, r)))/1000)
            for mode, (kA, kC) in AXES.items():
                T = np.array(cand[0]["M"])+axe((1, 0, 0), r, kA)+axe(uC, r, kC)+interp(table, axes, (x["X"], x["Y"], x["Z"]))+vb
                ligne[mode] = M.norme(T)
            lignes.append(ligne)
        return lignes

    sortie = dict(statut="CALCUL sur HYPOTHÈSES : contacts collés, raideurs d'organes et de réducteur supposées, aucune mesure",
                  methode=dict(sommets="8 par brut ; A par 45°, C par 45° ; outil interpolé à sa vraie position",
                               mailles_mm=dict(piece=30, outil=20), organes=O, axes_Nmm_rad=AXES,
                               basculement_reducteur_Nmm_rad=M.KM_REDUCTEUR, grille_outil=axes),
                  tailles={}, modes_structure=modes, convergence=conv)
    pires_piece = {}
    for c in TAILLES:
        l = evaluer(c, 1.0)
        bloc = dict(configurations=len(l), sommets_couverts=len({tuple(x["sommet"]) for x in l}),
                    brasA_max_m=round(max(x["brasA_m"] for x in l), 3), brasC_max_m=round(max(x["brasC_m"] for x in l), 3))
        for mode in AXES:
            p = max(l, key=lambda x: x[mode])
            bloc[mode] = dict(um_par_N_pire=round(p[mode], 3), um_par_N_median=round(float(np.median([x[mode] for x in l])), 3),
                              pire_cas={k: p[k] for k in ("sommet", "A", "C", "X", "Y", "Z")},
                              deplacement_um={F: round(p[mode]*F) for F in (10, 20, 50, 100)})
        # pesanteur : différence VECTORIELLE des déplacements d'un même coin, par rapport à A = 0 au même C
        U = {(A, C): np.array(res[("poids", c, A, C)]) for A, C in POSES}
        bloc["pesanteur_um"] = dict(ecart_max_a_A0=round(max(float(np.linalg.norm(U[A, C][i]-U[0, C][i])) for A, C in POSES for i in range(8)), 1),
                                    absolue_max_par_A={A: round(max(float(np.linalg.norm(v)) for C in (0, 45) for v in U[A, C]), 1) for A in ANGLES_A})
        sortie["tailles"][str(c)] = bloc
        pires_piece[c] = l
    sens = {"270": {m: sortie["tailles"]["200"][m]["um_par_N_pire"] for m in AXES}}
    for nom, f in kms.items():
        l = evaluer(200, f)
        sens[nom] = {m: round(max(x[m] for x in l), 3) for m in AXES}
    sortie["sensibilite_basculement_reducteur_kNm_rad"] = sens
    (R5/"resultats/configurations.json").write_text(json.dumps({str(c): v for c, v in pires_piece.items()})+"\n")
    (R5/"resultats/structure.json").write_text(json.dumps(sortie, indent=1, ensure_ascii=False)+"\n")
    print(json.dumps(sortie["tailles"], ensure_ascii=False), json.dumps(sens))


if __name__ == "__main__":
    main()
