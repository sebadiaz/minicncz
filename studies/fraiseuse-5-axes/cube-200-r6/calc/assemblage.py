# SPDX-License-Identifier: GPL-3.0-only
"""Comparaison r3 / r4 / r5 / r6 à CONDITIONS IDENTIQUES (brut de 200) et résultats r6 par brut.
python3 assemblage.py -> ../resultats/structure.json (lit fem.json.gz, anciens.json.gz et les modèles).

Convention unique, appliquée à toutes les révisions :
 - côté pièce et côté outil : éléments finis (contacts collés) ; outil interpolé à la vraie position XYZ ;
 - A et C : souplesse analytique en série ; entraînement = k de la révision ; en 3+2 il reste engagé EN PARALLÈLE
   avec le serrage, dont la raideur tangentielle K_t est la même partout, au rayon dessiné ;
 - pesanteur : vecteur (structure + rotation de A sous le couple restant, entraînement seul) par rapport à A = 0."""
import gzip
import itertools
import json
import math
import subprocess
from pathlib import Path
import numpy as np

R6 = Path(__file__).resolve().parents[1]
REV = lambda r: R6.parent/("cube-200-"+r)
E_ALU, G_ACIER = 70000.0, 80000.0
KT = 5e7/62**2                    # N/mm : hypothèse r3 (5e7 N.mm/rad au rayon 62), conservée pour toutes
serie = lambda *k: 1/sum(1/v for v in k)
support = lambda h, prof, r: 3*E_ALU*(28*prof**3/12)/h**3*r**2
tor = lambda d, di, L: G_ACIER*math.pi*(d**4-di**4)/32/L
EFFORTS = (10, 20, 50, 100)
T3 = json.loads((REV("r3")/"resultats/transmissions.json").read_text())
E5 = next(e for e in T3["elasticite"] if e["EA_N_par_mm_largeur"] == 5000)
K_HD = 3.35e7                     # N.mm/rad, réducteur harmonique : hypothèse r4 (0,5 x K1 CSF-32), non lue en fiche
REVS = dict(
    r3=dict(pivot=330, kd=(E5["A_Nm_rad"]*1000, E5["C_Nm_rad"]*1000), A=(62, support(244, 120, 62), tor(40, 0, 105)), rC=62),
    r4=dict(pivot=330, kd=(K_HD, K_HD), A=(62, support(244, 120, 62), tor(40, 0, 105)), rC=62),
    r5=dict(pivot=250, kd=(K_HD, K_HD), A=(62, support(164, 120, 62), tor(40, 0, 105)), rC=98),
    r6=dict(pivot=250, kd=(K_HD, K_HD), A=(137.2, support(156, 40, 137.2)*26/28, tor(90, 40, 15)), rC=97))      # effort à la hauteur des patins (z = 156)


def axes(rev, mode, kd_fact=1.0, kt_fact=1.0, rayon=None):
    d = REVS[rev]
    kdA, kdC = d["kd"][0]*kd_fact, d["kd"][1]*kd_fact
    if mode == "continu":
        return kdA, kdC
    r, sup, arbre = d["A"]
    if rayon:                                           # pour isoler l'effet du grand disque
        sup, r = sup*(rayon/r)**2, rayon
    bride_A, bride_C = serie(kt_fact*KT*r**2, sup, arbre), kt_fact*KT*d["rC"]**2
    if mode == "indexe_bride_seule":
        return bride_A, bride_C
    return kdA+bride_A, kdC+bride_C


def vis_broche():
    O = dict(vis=6e4, broche=2e4)
    return np.diag([1000/O["vis"]+1000/O["broche"]]*2+[1000/O["vis"]+1000/(5*O["broche"])])


def souplesse_axe(u, r, k):
    v = np.cross(u, r)
    return np.outer(v, v)/k*1000                                          # µm/N


def norme(M):
    return float(max(np.linalg.norm(M[:, d]) for d in range(3)))


def rot(A, C):
    a, c = math.radians(A), math.radians(C)
    return (np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
            @ np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]))


def interp(table, grille, q):
    bornes = []
    for g, v in zip(grille, q):
        i = 0 if v <= g[1] else 1
        t = 0.0 if g[i+1] == g[i] else (v-g[i])/(g[i+1]-g[i])
        assert -2e-3 <= t <= 1+2e-3, ("hors grille", v, g)
        t = min(1.0, max(0.0, t))
        bornes.append(((g[i], 1-t), (g[i+1], t)))
    res = np.zeros((3, 3))
    for x, y, z in itertools.product(*bornes):
        res += x[1]*y[1]*z[1]*table[(round(x[0], 2), round(y[0], 2), round(z[0], 2))]
    return res


def configs(rev, c):
    script, args = (("../cube-200-r4/fem/configs.js", []) if rev in ("r3", "r4") else ("fem/configs.js", [str(c)]))
    return json.loads(subprocess.run(["node", str(R6/script), str(REV(rev))]+args, capture_output=True, text=True,
                                     check=True).stdout)


def charge():
    with gzip.open(R6/"resultats/fem.json.gz", "rt") as h:
        f = json.load(h)
    actuel = empreintes()
    assert f["empreintes"] == actuel, ("éléments finis PÉRIMÉS : géométrie modifiée depuis le maillage, relancer fem/etude.py", f["empreintes"], actuel)
    with gzip.open(R6/"resultats/anciens.json.gz", "rt") as h:
        vieux = json.load(h)
    couples = json.loads(subprocess.run(["node", str(R6/"calc/couples.js")], capture_output=True, text=True, check=True).stdout)
    f["poids"].update(vieux["r5"]["poids"])
    return f, vieux, couples


def empreintes():
    return json.loads(subprocess.run(["python3", str(R6/"fem/empreinte.py")], capture_output=True, text=True, check=True).stdout)


def table_outil(brut):
    t = {tuple(round(float(v), 2) for v in k.split("_")): np.array(m) for k, m in brut.items()}
    grille = [sorted({k[i] for k in t}) for i in range(3)]
    if len(grille[2]) > 3:                                               # point de convergence à Z = 0 ajouté à la grille r5
        grille[2] = [grille[2][0], grille[2][1], grille[2][-1]] if 0.0 not in grille[2][1:2] else [grille[2][0], grille[2][2], grille[2][-1]]
    grille = [g if len(g) == 3 else [g[0], g[0], g[-1]] for g in grille]
    return t, grille


def pieces_de(f, vieux, rev, c, suffixe=""):
    if rev != "r6":
        return vieux[rev]["piece"]
    src = f["piece_sensibilite"] if suffixe else f["piece"]
    out = []
    for k, l in src.items():
        tete, A, C = k.split("_")
        if tete == (suffixe or str(c)):
            out += [dict(A=int(A), C=int(C), point=i, pos=v["pos"], M=v["M"]) for i, v in enumerate(l)]
    return out


def lignes(donnees, rev, c, mode, suffixe="", **kw):
    f, vieux, couples = donnees
    outil, grille = table_outil(f["outil"] if rev == "r6" else vieux[rev]["outil"])
    pieces = pieces_de(f, vieux, rev, c, suffixe)
    kA, kC = axes(rev, mode, **kw)
    pivot = np.array([0, 0, REVS[rev]["pivot"]], float)
    out = []
    for x in CF[(rev, c)]:
        cand = [p for p in pieces if p["A"] == x["A"] and np.linalg.norm(np.array(p["pos"])-np.array(x["pos"])) < .5]
        assert cand, ("pièce non calculée", rev, c, x)
        A = math.radians(x["A"])
        r = np.array(x["pos"])-pivot
        uC = (0, -math.sin(A), math.cos(A))
        parts = dict(structure_piece=np.array(cand[0]["M"]), axe_A=souplesse_axe((1, 0, 0), r, kA),
                     axe_C=souplesse_axe(uC, r, kC), structure_outil=interp(outil, grille, (x["X"], x["Y"], x["Z"])),
                     vis_broche=vis_broche())
        out.append(dict(x, parts=parts, T=sum(parts.values()), brasA_m=float(np.linalg.norm(np.cross((1, 0, 0), r)))/1000,
                        brasC_m=float(np.linalg.norm(np.cross(uC, r)))/1000, r=r))
    return out


def pesanteur(donnees, rev, c, kd_fact=1.0, cle=None):
    """Écart (µm) dans le repère du brut par rapport à A = 0 au même C : structure + torsion de A."""
    f, vieux, couples = donnees
    z0 = None
    pieces = pieces_de(f, vieux, rev, c)
    pos = {(p["A"], p["C"], p["point"] if isinstance(p["point"], int) else tuple(p["point"])): np.array(p["pos"]) for p in pieces}
    ordre = [tuple(v) for v in itertools.product((-c/2, c/2), repeat=3)]
    kA = REVS[rev]["kd"][0]*kd_fact
    pivot = np.array([0, 0, REVS[rev]["pivot"]], float)
    U = {}
    for A, C in itertools.product((-90, -45, 0, 45, 90), (0, 45)):
        struct = np.array(f["poids"][f"{rev}_{c}_{A}_{C}"])
        theta = couples[cle or rev][str(c)][str(A)]*1000/kA                        # rad
        for i in range(8):
            p = pos.get((A, C, i))
            if p is None:
                p = pos[(A, C, tuple(int(v) for v in ordre[i]))]
            torsion = rot(A, C).T @ (theta*np.cross((1, 0, 0), p-pivot))*1000
            U[A, C, i] = (struct[i], torsion)
    ecart = lambda k: max(float(np.linalg.norm(k(A, C, i)-k(0, C, i))) for A, C, i in U)
    return dict(structure_seule_um=round(ecart(lambda *k: U[k][0]), 1), torsion_A_seule_um=round(ecart(lambda *k: U[k][1]), 1),
                total_um=round(ecart(lambda *k: U[k][0]+U[k][1]), 1),
                couple_A_restant_max_Nm=round(max(abs(v) for v in couples[cle or rev][str(c)].values()), 1))


def resume(l):
    p = max(l, key=lambda x: norme(x["T"]))
    return dict(um_par_N_pire=round(norme(p["T"]), 3), um_par_N_median=round(float(np.median([norme(x["T"]) for x in l])), 3),
                pire_cas={k: p[k] for k in ("sommet", "A", "C", "X", "Y", "Z")},
                deplacement_um={F: round(norme(p["T"])*F) for F in EFFORTS})


def classement(donnees, rev, c, mode, F=50.0):
    """Au pire point : contribution de chaque source (µm à F) et effet d'un doublement de sa raideur."""
    l = lignes(donnees, rev, c, mode)
    p = max(l, key=lambda x: norme(x["T"]))
    d = np.argmax([np.linalg.norm(p["T"][:, k]) for k in range(3)])
    total = p["T"][:, d]*F
    u = total/np.linalg.norm(total)
    parts = {n: round(float(M[:, d] @ u)*F, 1) for n, M in p["parts"].items()}
    gain = {n: round(float(max(norme(x["T"]) for x in l)-max(norme(x["T"]-x["parts"][n]/2) for x in l))*F, 1) for n in p["parts"]}
    return dict(effort_N=F, deplacement_um=round(float(np.linalg.norm(total))), parts_um=parts,
                gain_um_si_raideur_doublee=dict(sorted(gain.items(), key=lambda kv: -kv[1])))


CF = {}


def main():
    donnees = charge()
    for rev in REVS:
        for c in ((50, 100, 200) if rev == "r6" else (200,)):
            CF[(rev, c)] = configs(rev, c)
    modes = ("continu", "indexe", "indexe_bride_seule")
    out = dict(statut="CALCUL sur HYPOTHÈSES : contacts collés, raideurs d'organes, de réducteur et de serrage supposées",
               convention=dict(K_t_N_par_mm=round(KT), entrainement_Nmm_rad={r: v["kd"] for r, v in REVS.items()},
                               axes_Nmm_rad={r: {m: [float(f"{k:.3g}") for k in axes(r, m)] for m in modes} for r in REVS}),
               comparaison_brut_200={}, r6_par_brut={})
    for rev in REVS:
        out["comparaison_brut_200"][rev] = dict(**{m: resume(lignes(donnees, rev, 200, m)) for m in modes},
                                                pesanteur=pesanteur(donnees, rev, 200), configurations=len(CF[(rev, 200)]),
                                                sommets_couverts=len({tuple(x["sommet"]) for x in CF[(rev, 200)]}))
    for c in (50, 100, 200):
        l = CF[("r6", c)]
        out["r6_par_brut"][str(c)] = dict(**{m: resume(lignes(donnees, "r6", c, m)) for m in modes},
                                          pesanteur=pesanteur(donnees, "r6", c), configurations=len(l),
                                          sommets_couverts=len({tuple(x["sommet"]) for x in l}))
    out["classement_causes"] = {m: classement(donnees, "r6", 200, m) for m in ("continu", "indexe")}
    s = {}
    for nom, kw in (("reference", {}), ("reducteur_x0.5", dict(kd_fact=.5)), ("reducteur_x2", dict(kd_fact=2.0)),
                    ("serrage_x0.5", dict(kt_fact=.5)), ("serrage_x2", dict(kt_fact=2.0))):
        s[nom] = {m: resume(lignes(donnees, "r6", 200, m, **kw))["um_par_N_pire"] for m in ("continu", "indexe")}
        s[nom]["pesanteur_um"] = pesanteur(donnees, "r6", 200, kd_fact=kw.get("kd_fact", 1.0))["total_um"]
    for nom, suf in (("basculement_reducteur_135", "135"), ("basculement_reducteur_60", "60")):
        s[nom] = {m: resume(lignes(donnees, "r6", 200, m, suffixe=suf))["um_par_N_pire"] for m in ("continu", "indexe")}
    s["serrage_au_rayon_62_de_r4_r5"] = dict({m: resume(lignes(donnees, "r6", 200, m, rayon=62))["um_par_N_pire"] for m in ("continu", "indexe")},
                                            pesanteur_um=pesanteur(donnees, "r6", 200)["total_um"])
    out["r6_200_sans_verin"] = pesanteur(donnees, "r6", 200, cle="r6_sans_verin")
    out["sensibilite_r6_200_um_par_N"] = s
    code = ("const V=require('./verif'),MA=require('./calc/masses'),M=require('./model');console.log(JSON.stringify("
            "{e:V.empreinte(),I:Object.fromEntries([50,100,200].map(c=>[c,MA.berceau(M.home,M.brut(c)).IA]))}))")
    m = json.loads(subprocess.run(["node", "-e", code], cwd=R6, capture_output=True, text=True, check=True).stdout)
    out["empreinte"], out["inertie_A_kg_m2"] = m["e"], m["I"]
    out["empreintes_fem"] = donnees[0]["empreintes"]
    out["modes_structure"] = donnees[0]["modes"]
    out["convergence"] = donnees[0]["convergence"]
    (R6/"resultats/structure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)+"\n")
    for r, v in out["comparaison_brut_200"].items():
        print(r, {m: v[m]["um_par_N_pire"] for m in modes}, v["pesanteur"])
    for c, v in out["r6_par_brut"].items():
        print("r6", c, {m: v[m]["um_par_N_pire"] for m in modes}, v["pesanteur"]["total_um"])
    print(json.dumps(out["classement_causes"], ensure_ascii=False))
    print(json.dumps(s))


if __name__ == "__main__":
    main()
