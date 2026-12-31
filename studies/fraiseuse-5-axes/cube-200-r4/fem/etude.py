# SPDX-License-Identifier: GPL-3.0-only
"""Étude complète r3 / r4 -> ../resultats/structure.json.  python3 etude.py  (environ 25 min sur 4 cœurs).
Souplesse au point de coupe = côté outil (FEM) + côté pièce (FEM) + A et C (analytique) + vis et broche (analytique)."""
import itertools
import json
import math
import os
from multiprocessing import Pool
import numpy as np
os.environ.setdefault("GMSH_NUM_THREADS", "1")
import fem
import machine as M

COINS = [list(p) for p in itertools.product((-100, 100), repeat=3)]
POSES = [(A, C) for A in (-90, -45, 0, 45, 90) for C in (0, 45)]
OUTIL = [(Z, X) for Z in (-150, 0, 150) for X in (0, 200)]
PIVOT = np.array([0, 0, 330.0])
ALU = 70000
SUPPORT_DISQUE = 3*ALU*(28*120**3/12)/(330-86)**3*62**2               # N.mm/rad, plaque qui porte le serrage A
R3TR = json.loads((M.R3/"resultats/transmissions.json").read_text())
E5 = next(e for e in R3TR["elasticite"] if e["EA_N_par_mm_largeur"] == 5000)
serie = lambda a, b: 1/(1/a+1/b)
# raideurs d'axe N.mm/rad. r4 continu : 0,5 x K1 CSF-32 (hypothèse, fiche HHT non lisible).
AXES = dict(r3=dict(indexe=(serie(5e7, SUPPORT_DISQUE), 5e7), continu=(E5["A_Nm_rad"]*1000, E5["C_Nm_rad"]*1000)),
            r4=dict(indexe=(serie(5e7, SUPPORT_DISQUE), 5e7), continu=(3.35e7, 3.35e7)))
VIS_BROCHE = np.diag([1000/M.ORGANES["vis"]+1000/M.ORGANES["broche"], 1000/M.ORGANES["vis"]+1000/M.ORGANES["broche"],
                      1000/M.ORGANES["vis"]+1000/(5*M.ORGANES["broche"])])
DOSSIER = dict(r3=M.R3, r4=M.R4)


def souplesse_axe(u, r, k):
    v = np.cross(u, r)
    return np.outer(v, v)/k*1000                                      # µm/N


def travail(job):
    os.environ["FEM_THREADS"] = "4" if job[0] == "conv" else "1"
    genre, rev = job[0], job[1]
    if genre == "piece":
        return job, M.complet(DOSSIER[rev], [job[2]], COINS, 30)
    if genre == "outil":
        res, _ = M.souplesse("outil", DOSSIER[rev], [None], 20, Z=job[2], X=job[3])
        return job, res[0].tolist()
    if genre == "modes":
        cote = job[2]
        s, mats = M.outil(DOSSIER[rev], 0, 0, 20) if cote == "outil" else M.piece(DOSSIER[rev], 0, 0, [], 20)
        m = fem.Modele(s, 20, materiaux=dict(fem.ISO, **mats))
        fix = (m.noeuds("^banc", lambda V: (V[:, 2] < -23.9) & (abs(V[:, 0]) > 320) & ((V[:, 1] < -260) | (V[:, 1] > 420)))
               if cote == "outil" else m.noeuds("^semelle A", lambda V: V[:, 2] < .01))
        return job, dict(modes_Hz=[round(f, 1) for f in m.frequences(fix, 4)], masse_kg=round(m.masse(), 1))
    if genre == "poids":                                             # déplacement sous pesanteur : pointe ou coins du brut
        cote, A = job[2], job[3]
        if cote == "outil":
            s, mats = M.outil(DOSSIER[rev], 0, 0, 20)
        else:
            s, mats = M.piece(DOSSIER[rev], A, 0, [], 24)
        m = fem.Modele(s, 20 if cote == "outil" else 24, materiaux=dict(fem.ISO, **mats))
        if cote == "outil":
            fix = m.noeuds("^banc", lambda V: (V[:, 2] < -23.9) & (abs(V[:, 0]) > 320) & ((V[:, 1] < -260) | (V[:, 1] > 420)))
            pts = dict(p=m.proche((0, 0, 420), 3.1, "^fraise"))
        else:
            fix = m.noeuds("^semelle A", lambda V: V[:, 2] < .01)
            S = M.solides(DOSSIER[rev], A=A)
            R, c = np.array(S["brut témoin"]["R"]).T, np.array(S["brut témoin"]["pos"])
            pts = {f"p{i}": m.proche(c+R@np.array(p, float), 20, "^brut") for i, p in enumerate(COINS)}
        u = m.statique(fix, ["poids"], pts)[0]
        return job, dict(max_um=round(max(float(np.linalg.norm(v)) for v in u.values())*1000, 1))
    if genre == "km":                                                # sensibilité à la raideur de basculement
        return job, M.complet(DOSSIER[rev], [(0, 0)], COINS, 30, km=M.KM_REDUCTEUR*job[2])
    if genre == "conv":
        cote, h = job[2], job[3]
        res, m = M.souplesse(cote, DOSSIER[rev], [(100, 100, 430)], h)
        return job, dict(maille=h, noeuds=len(m.X), um_par_N=round(M.norme(res[0]), 3))


CACHE = os.environ.get("FEM_CACHE")                                  # facultatif : reprendre après interruption


def travail_cache(job):
    f = CACHE and os.path.join(CACHE, "_".join(map(str, job)).replace(" ", "")+".json")
    if f and os.path.exists(f):
        return job, json.load(open(f))
    j, v = travail(job)
    if f:
        with open(f, "w") as h:
            json.dump(v, h)
    return j, v


def main():
    jobs = [("piece", r, p) for r in DOSSIER for p in POSES]+[("outil", r, Z, X) for r in DOSSIER for Z, X in OUTIL]
    jobs += [("modes", r, c) for r in DOSSIER for c in ("outil", "piece")]
    jobs += [("poids", r, "outil", 0) for r in DOSSIER]+[("poids", r, "piece", A) for r in DOSSIER for A in (-90, -45, 0, 45, 90)]
    jobs += [("km", "r4", f) for f in (.5, 2.0)]
    M.calibre_radial()
    if CACHE:
        os.makedirs(CACHE, exist_ok=True)
    with Pool(4, maxtasksperchild=4) as pool:
        res = dict((json.dumps(j), v) for j, v in pool.imap_unordered(travail_cache, jobs))
    # convergence : un calcul à la fois (le maillage de 10 mm demande plusieurs Go)
    for j in [("conv", r, c, h) for r in DOSSIER for c in ("outil", "piece") for h in (30, 20, 14, 10)]:
        with Pool(1) as pool:
            res[json.dumps(j)] = pool.apply(travail_cache, (j,))[1]
    val = lambda *j: res[json.dumps(list(j))] if False else res[json.dumps(j)]
    sortie = dict(statut="CALCUL sur HYPOTHÈSES : contacts collés, raideurs d'organes supposées, aucune mesure", methode=dict(
        maillage_balayage_mm=dict(piece=30, outil=20), elements="tétraèdres à 10 nœuds (C3D10), CalculiX",
        fixations="outil : quatre appuis sous le banc ; pièce : dessous des semelles A collé", organes=M.ORGANES,
        axes_Nmm_rad=AXES, roulement_sortie_reducteur_Nmm_rad=M.KM_REDUCTEUR), revisions={})
    for rev in DOSSIER:
        outils = [(Z, X, np.array(val("outil", rev, Z, X))) for Z, X in OUTIL]
        pieces = [v for p in POSES for v in val("piece", rev, p)]
        bloc = dict(outil_seul_um_par_N=round(max(M.norme(o[2]) for o in outils), 3),
                    piece_seule_um_par_N=round(max(M.norme(np.array(p["M"])) for p in pieces), 3))
        for mode, (kA, kC) in AXES[rev].items():
            pire = None
            for p in pieces:
                A = math.radians(p["A"])
                r = np.array(p["pos"])-PIVOT
                Cw = np.array(p["M"])+souplesse_axe((1, 0, 0), r, kA)+souplesse_axe((0, -math.sin(A), math.cos(A)), r, kC)
                for Z, X, Ct in outils:
                    T = Cw+Ct+VIS_BROCHE
                    n = M.norme(T)
                    if pire is None or n > pire[0]:
                        pire = (n, p["A"], p["C"], p["point"], Z, X)
            bloc[mode] = dict(um_par_N=round(pire[0], 3), pire_cas=dict(A=pire[1], C=pire[2], coin=pire[3], Z=pire[4], X=pire[5]),
                              deplacement_um={F: round(pire[0]*F) for F in (10, 20, 50, 100)})
        bloc["modes_structure"] = {c: val("modes", rev, c) for c in ("outil", "piece")}
        bloc["pesanteur_um"] = dict(outil=val("poids", rev, "outil", 0)["max_um"],
                                    piece_par_A={A: val("poids", rev, "piece", A)["max_um"] for A in (-90, -45, 0, 45, 90)})
        bloc["convergence"] = {c: [val("conv", rev, c, h) for h in (30, 20, 14, 10)] for c in ("outil", "piece")}
        sortie["revisions"][rev] = bloc
    sortie["sensibilite_basculement_reducteur_um_par_N_piece"] = {
        str(f): round(max(M.norme(np.array(v["M"])) for v in val("km", "r4", f)), 3) for f in (.5, 2.0)}
    sortie["sensibilite_basculement_reducteur_um_par_N_piece"]["1.0"] = round(
        max(M.norme(np.array(v["M"])) for v in val("piece", "r4", (0, 0))), 3)
    # modes d'entraînement : f = racine(k/J)/2pi avec l'inertie calculée par calc/transmissions.js
    T4 = json.loads((M.R4/"resultats/transmissions.json").read_text())["masses"]
    sortie["mode_entrainement_Hz"] = {n: round(math.sqrt(3.35e4/T4[f"inertie_{n}_kg_m2"])/(2*math.pi), 1) for n in ("A", "C")}
    (M.R4/"resultats/structure.json").write_text(json.dumps(sortie, indent=1, ensure_ascii=False)+"\n")
    print(json.dumps(sortie["revisions"], ensure_ascii=False))


if __name__ == "__main__":
    main()
