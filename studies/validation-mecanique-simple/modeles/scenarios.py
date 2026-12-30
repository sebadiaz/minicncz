#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Scenarios mecaniques independants. Chacun reconstruit son modele, ecrit ses lignes, et est juge sur criteres.md (fige avant calcul).
    python3 scenarios.py            tous        python3 scenarios.py SC07 SC16   au choix"""
import csv
import itertools
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import machine as A  # noqa: E402
import modules as M  # noqa: E402
import retenue_z as Z  # noqa: E402
RES = Path(__file__).resolve().parents[1]/"resultats"
TOUS = ("planche", "X", "piece", "Y", "colonne", "Z", "outil")
FORCES = (5, 10, 20)


def ecrit(nom, tete, L):
    with open(RES/nom, "w", newline="") as h:
        csv.writer(h, lineterminator="\n").writerows([tete, *L])


def juge(sc, crit, quoi, V, seuil, unite="um", sens="max", fmt=".1f", note=""):
    """V : {jeu: valeur}. PASS si le jeu souple (et le nominal) tiennent."""
    ok = {j: (v <= seuil if sens == "max" else v >= seuil) for j, v in V.items()}
    v = "PASS" if all(ok.values()) else "FAIL"
    qui = "" if v == "PASS" else "non tenu : "+", ".join(j for j in ok if not ok[j])
    return [sc, crit, quoi, " / ".join(f"{V[j]:{fmt}}" for j in V), " / ".join(V), f"{'<=' if sens == 'max' else '>='} {seuil:g} {unite}", v, "; ".join(x for x in (qui, note) if x)]


def cas(jeu, q, mode="fraisage", groupes=TOUS, a=True, b=True, P=None, **k):
    m = A.machine(q, P or A.parametres(jeu), mode, groupes, **k)
    o, p = A.points(q, mode)
    C, T, u, r = A.souplesse(m, o if a else None, p if b else None)
    s, v = A.pire(C)
    return m, s, v, A.pire(T)[0], u


# ---------------------------------------------------------------- scenarios
def sc02():
    L = []
    for bras, nom in ((0, "sur le chariot"), (92, "au bout d'un bras de 92 mm")):
        D, R = {}, {}
        for jeu in A.JEUX:
            w = t = 0
            for px in (-105, -49, 6):
                def plus(m):
                    m.noeud("bras", (px, 0, 48+bras))
                    for i, j in M.S2:
                        m.rigide(f"X/chariot.boulon{i:+d}{j:+d}", "bras")
                m = A.machine(dict(A.REPOS, px=px), A.parametres(jeu), groupes=("X",), plus=plus)
                C, T, *_ = A.souplesse(m, "bras", None)
                w, t = max(w, A.pire(C)[0]), max(t, A.pire(T)[0])
            D[jeu], R[jeu] = 5e3*w, 5e3*t
        L += [juge("SC02", "R1", f"axe seul, 5 N, {nom}", D, 50), juge("SC02", "R3", f"axe seul, rotation, 5 N, {nom}", R, .5, "mrad", fmt=".2f")]
    return L


def champ(m, u, pieces=None):
    """Contraintes de chaque piece : (von Mises 99,9 %, von Mises maxi, traction entre couches 99,9 %)."""
    R = {}
    for n in pieces or m.corps:
        if n != "planche":
            v, c, _ = m.contrainte_piece(n, u)
            R[n] = (np.percentile(v, 99.9), v.max(), np.percentile(c, 99.9))
    return R


def sc03():
    tab, D, S = [], {}, {}
    for jeu in A.JEUX:
        m = A.machine(dict(A.REPOS, pz=280), A.parametres(jeu))
        u, _ = m.resout(m.W)
        o, p = A.points(A.REPOS, "fraisage")
        d = lambda n: u[6*m.nom[n]:6*m.nom[n]+3, 0]
        D[jeu] = 1e3*np.linalg.norm(d(o)-d(p))
        S[jeu] = champ(m, u[:, 0])
        tab += [["SC03", f"{n} ({jeu})", *[f"{x:.2f}" for x in v]] for n, v in S[jeu].items()]
    n = max(S["nominal"], key=lambda k: S["nominal"][k][0])
    c = max(S["nominal"], key=lambda k: S["nominal"][k][2])
    return [["SC03", "-", "fleche relative piece-outil sous le poids (compensable au reglage)", " / ".join(f"{v:.0f}" for v in D.values()), " / ".join(D), "sans seuil, um", "INFO", ""],
            juge("SC03", "S1", f"poids seul, von Mises, pire piece : {n}", {j: max(x[0] for x in S[j].values()) for j in A.JEUX}, 5, "MPa", fmt=".2f", note=f"maximum local {max(x[1] for j in A.JEUX for x in S[j].values()):.1f} MPa"),
            juge("SC03", "S1", f"poids seul, traction entre couches, pire : {c}", {j: max(x[2] for x in S[j].values()) for j in A.JEUX}, 1.5, "MPa", fmt=".2f")], tab


def sc04():
    D, T = {}, {}
    for jeu in A.JEUX:
        w = 0
        for py in (-10, 20, 51):
            def plus(m):
                m.noeud("tete", (0, A.YC+py-40, 48+229))
                for s in (-1, 1):
                    for z in (100, 133):
                        m.rigide(f"colonne1.z{z}{s:+d}", "tete")
            m = A.machine(dict(A.REPOS, py=py), A.parametres(jeu), groupes=("planche", "Y", "colonne"), plus=plus)
            C, *_ = A.souplesse(m, "tete", None)
            w = max(w, A.pire(C)[0])
        D[jeu] = 5e3*w
    return [juge("SC04", "R1", "bati seul (planche, axe Y, colonne), 5 N en haut de colonne", D, 50)]


def sc0506():
    L = []
    for sc, g, a, b, var, V in (("SC05", ("planche", "X", "piece"), False, True, "bp", (0, 45, 90)), ("SC06", ("outil",), True, False, "bo", (-45, 0, 45))):
        for x in V:
            for mode in (("fraisage",) if sc == "SC05" else ("fraisage", "tournage")):
                D, R = {}, {}
                for jeu in A.JEUX:
                    pp = (-105, -49, 6) if sc == "SC05" else (-90,)
                    r = [cas(jeu, dict(A.REPOS, px=p, **{var: x}), mode, g, a, b) for p in pp]
                    D[jeu], R[jeu] = 5e3*max(i[1] for i in r), 5e3*max(i[3] for i in r)
                nom = f"porte-piece et axe X, {var} = {x}" if sc == "SC05" else f"tete seule ({mode}), {var} = {x}"
                L += [juge(sc, "R1", nom+", 5 N", D, 50), juge(sc, "R3", nom+", rotation", R, .5, "mrad", fmt=".2f")]
    return L


def _grille(t):
    jeu, mode, px, py, pz, bp, bo = t
    m, s, v, th, u = cas(jeu, dict(px=px, py=py, pz=pz, bp=bp, bo=bo), mode)
    C = A.souplesse(m, *A.points(None, mode))[0]
    e = m.energie(u@v)
    tot = sum(e.values())
    return [*t, *[f"{5e3*np.linalg.norm(C[:, i]):.1f}" for i in range(3)], f"{5e3*s:.1f}", f"{1e4*s:.1f}", f"{2e4*s:.1f}", f"{5e3*th:.3f}", " ".join(f"{x:+.2f}" for x in v), f"{m.q1:.1e}"], {k: x/tot for k, x in e.items()}


MODULES = {"X/": "axe X", "Y/": "axe Y", "Z/": "axe Z", "colonne": "colonne", "joint chariot Y": "joints de colonne", "joint entre": "joints de colonne", "planche": "planche", "appui": "planche", "berceau": "berceau",
           "joint berceau": "berceau", "articulation berceau": "articulation piece", "corps_broche": "corps de broche", "broche": "broche et brut", "roulements": "broche et brut", "support_outil": "support d'outil",
           "joint support": "support d'outil", "articulation outil": "articulation outil", "collier": "collier d'outil", "bague_red": "serrage de l'outil", "porte_barreau": "serrage de l'outil", "serrage": "serrage de l'outil", "outil": "outil (acier)", "corps mini": "outil (acier)"}


def sc07(ex):
    T = [(j, mo, *q) for j in A.JEUX for mo in ("fraisage", "tournage") for q in itertools.product((-105, -49, 6), (-10, 20, 51), (178, 229, 280), (0, 45, 90), (-45, 0, 45))]
    T = [t for t in T if t[1] == "fraisage" or t[5] == 0]                # tournage : piece couchee seulement
    # poses ou l'outil touche vraiment la piece, relevees par cad/simple/acces_outil.py
    U = []
    for r in csv.DictReader(open(A.ETUDE.parents[1]/"cad/simple/acces_outil.csv")):
        if r["resultat"] == "libre" and r["serrage"] in ("tournage", "fraisage"):
            U.append(("tournage" if r["operation"] == "tournage" else "fraisage", *[float(r[k]) for k in ("px", "py", "pz", "bp", "bo")]))
    U = sorted(set(U))[::6]
    T += [(j, *u) for j in A.JEUX for u in U]
    R = list(ex.map(_grille, T, chunksize=8))
    n0 = len(T)-len(U)*3
    tete = ["jeu", "mode", "px", "py", "pz", "bp", "bo", "x_5N_um", "y_5N_um", "z_5N_um", "pire_5N_um", "pire_10N_um", "pire_20N_um", "rotation_5N_mrad", "direction_pire", "equilibre", "pose"]
    ecrit("grille.csv", tete, [[*r[0], "extreme" if i < n0 else "utile"] for i, r in enumerate(R)])
    # contributions : poses utiles, jeu nominal et souple, moyenne et maximum
    lab = []
    for jeu in A.JEUX:
        for mode in ("fraisage", "tournage"):
            E = [r[1] for i, r in enumerate(R) if i >= n0 and r[0][0] == jeu and r[0][1] == mode]
            g = {}
            for e in E:
                x = {}
                for k, v in e.items():
                    c = next(MODULES[p] for p in sorted(MODULES, key=len, reverse=True) if k.startswith(p))
                    x[c] = x.get(c, 0)+v
                for c, v in x.items():
                    g.setdefault(c, []).append(v)
            lab += [[jeu, mode, c, f"{100*np.mean(v):.1f}", f"{100*max(v):.1f}"] for c, v in sorted(g.items(), key=lambda i: -np.mean(i[1]))]
    ecrit("contributions.csv", ["jeu", "mode", "module", "part_moyenne_pct", "part_maxi_pct"], lab)
    L = [juge("SC07", "Q1", f"equilibre des {len(R)} calculs", {"tous": 100*max(float(r[0][-1]) for r in R)}, .1, "%", fmt=".1e")]
    for mode in ("fraisage", "tournage"):
        for pose, I in (("poses utiles", range(n0, len(R))), ("extremites des courses", range(n0))):
            S = {j: [r[0] for i in I for r in [R[i]] if r[0][0] == j and r[0][1] == mode] for j in A.JEUX}
            for k, F in enumerate(FORCES):
                V = {j: max(float(r[11-1+k]) for r in S[j]) for j in A.JEUX}
                L += [juge("SC07", "R1", f"{mode}, {pose}, {F} N, pire direction", V, 50, fmt=".0f")]
                if pose == "poses utiles":
                    L += [juge("SC07", "R2", f"{mode}, {pose}, {F} N, pire direction", V, 12.5, fmt=".0f")]
            L += [juge("SC07", "R3", f"{mode}, {pose}, 5 N, rotation", {j: max(float(r[13]) for r in S[j]) for j in A.JEUX}, .5, "mrad", fmt=".2f")]
    return L


def sc07s():
    """Contraintes sous 20 N, pire direction, plus le poids, trois jeux."""
    tab, V, C, loc = [], {}, {}, 0
    for jeu in A.JEUX:
        for mode, q in (("fraisage", dict(px=6, py=-10, pz=280, bp=45, bo=45)), ("tournage", dict(px=-49, py=20, pz=229, bp=0, bo=0)), ("fraisage", dict(px=-105, py=51, pz=178, bp=0, bo=0))):
            m, s, v, th, u = cas(jeu, q, mode)
            w = m.resout(m.W)[0][:, 0]
            for sg in (1, -1):
                for n, x in champ(m, sg*20*u@v+w).items():
                    if sg == 1:
                        tab.append(["SC07", f"{n} ({jeu}, {mode}, bp {q['bp']}, bo {q['bo']})", *[f"{y:.2f}" for y in x]])
                    V[jeu], C[jeu], loc = max(V.get(jeu, 0), x[0]), max(C.get(jeu, 0), x[2]), max(loc, x[1])
    return [juge("SC07", "S2", "20 N et poids, von Mises, pire piece, 3 poses, hors tetes de vis", V, 15, "MPa", fmt=".2f", note=f"centile 99,9 ; maximum local {loc:.1f} MPa ; fluage et defauts d'impression non comptes"),
            juge("SC07", "S2", "20 N et poids, traction entre couches, pire piece", C, 4, "MPa", fmt=".2f")], tab


def sc08():
    """Couple a la molette : filet Tr8x2 (diametre moyen 7 mm), poids, precharge des deux ressorts, frottement des douilles et effort de travail."""
    L, V, W = [], {}, {}
    for jeu, mu, rs in (("raide", .20, 32), ("nominal", .10, 24), ("souple", .05, 16)):
        lam = math.atan(2/(math.pi*7))
        f = math.atan(mu/math.cos(math.radians(15)))
        c = lambda F: F*3.5e-3*math.tan(lam+f)
        fr = .01*60
        V[jeu] = c(4.5*9.81+fr)+2*c(rs)
        W[jeu] = c(20+4.5*9.81+fr)+2*c(rs)
    L.append(juge("SC08", "couple", "molette Z, monter la tete de 4,5 kg", V, .5, "N.m", fmt=".2f", note="0,1 N.m = 5 N au bord de la molette"))
    L.append(juge("SC08", "couple", "molette Z, idem avec 20 N", W, .5, "N.m", fmt=".2f"))
    return L


def jeu_sens(jeu, q, mode, d, axes="XYZ"):
    """Deplacement relatif maximal si chaque douille se decale de +-d dans son jeu, au pire signe (borne haute, systeme lineaire)."""
    m = A.machine(q, A.parametres(jeu), mode)
    o, p = A.points(q, mode)
    tot = np.zeros((3, 0))
    F = []
    for i, (l, N, k, x) in enumerate(m.el):
        if l.endswith("/douilles") and l[0] in axes:
            for c in (1, 2):
                e = np.zeros(6)
                e[c] = d
                f = np.zeros(len(m.K))
                f[m.ddl(N)] += x[0].T@(x[1]*e)
                F.append(f)
    u, _ = m.resout(np.array(F).T)
    r = u[6*m.nom[o]:6*m.nom[o]+3]-u[6*m.nom[p]:6*m.nom[p]+3]
    V = np.linalg.svd(np.eye(3))[2]
    dirs = [np.array(v)/np.linalg.norm(v) for v in itertools.product((-1, 0, 1), repeat=3) if any(v)]+list(V)
    return max(abs(v@r).sum() for v in dirs)


def inversion(jeu, q, mode, F):
    """Une passe : chaque douille se cale dans son jeu du cote ou elle est poussee, poids compris ; ecart entre +F et -F, retour elastique retire."""
    P = A.parametres(jeu)
    m = A.machine(q, P, mode)
    o, p = A.points(q, mode)
    w = m.resout(m.W)[0][:, 0]
    r, garde = 0, []
    for d in np.eye(3):
        x = m.resout(m.force(o, F*d)+m.force(p, -F*d))[0][:, 0]
        f = np.zeros(len(m.K))
        n = c = 0
        for i, (l, N, k, X) in enumerate(m.el):
            if l.endswith("/douilles"):
                a, b = [X[1]*(X[0]@y[m.ddl(N)]) for y in (w+x, w-x)]
                e = np.zeros(6)
                for v, s in ((a, 1), (b, -1)):
                    e[1:3] += s*v[1:3]/max(np.linalg.norm(v[1:3]), 1e-12)
                n, c = n+1, c+(np.linalg.norm(e) < .3)
                f[m.ddl(N)] += X[0].T@(X[1]*e*P["jeu_douille_radial"])
        u = m.resout(f)[0][:, 0]
        r = max(r, np.linalg.norm(u[6*m.nom[o]:6*m.nom[o]+3]-u[6*m.nom[p]:6*m.nom[p]+3]))
        garde.append(c/n)
    return r, min(garde)


def sc09():
    L = []
    for F in (5, 20):
        for mode in ("fraisage", "tournage"):
            R = {j: inversion(j, dict(A.REPOS, pz=247), mode, F) for j in A.JEUX}
            L.append(juge("SC09", "M2", f"inversion de +{F} a -{F} N, poids compris ({mode})", {j: 1e3*r[0] for j, r in R.items()}, 50, note=f"part des douilles calees par le poids : {100*R['nominal'][1]:.0f} % (nominal)"))
    for mode in ("fraisage", "tournage"):
        V = {j: 1e3*jeu_sens(j, dict(A.REPOS, pz=247), mode, A.parametres(j)["jeu_douille_radial"]) for j in A.JEUX}
        L.append(juge("SC09", "M2", f"pire empilement des jeux des 12 douilles ({mode})", V, 50, note="borne haute : tous les jeux s'ajoutent ; le poids en rattrape une partie"))
    # ecrou : le ressort tient le contact tant que l'effort reste sous sa precharge
    L.append(juge("SC09", "M2", "inversion : precharge des 2 ressorts de l'ecrou, a comparer a 20 N", {"raide": 32, "nominal": 24, "souple": 16}, 20, "N", "min", ".0f", "sous 20 N, l'ecrou decolle avec les ressorts faibles : jeu du filet (0,05 a 0,2 mm, hypothese)"))
    return L


def sc10():
    lam = 2/(math.pi*7)*math.cos(math.radians(15))
    return [juge("SC10", "M1", "frottement minimal qui retient la tete sans main ni frein", {"calcul": lam}, .025, "", fmt=".3f", note="la vis se devisse seule si le frottement descend sous cette valeur : filet gras, vibration. X et Y : pas de charge permanente")]


def sc11():
    """Couple de glissement des articulations, par frottement seul, puis avec goupille."""
    L = []
    def tient(n, V):
        return [juge("SC11", "glissement", n, V, 1, "x le couple de 20 N", "min", ".1f")]
    red = {"raide": 1, "nominal": .7, "souple": .3}
    P = {j: A.parametres(j) for j in A.JEUX}
    # outil : M8 (500 N) au rayon 10, deux M5 (300 N) au rayon 40 ; bras 85 mm (barreau)
    L += tient("outil : M8 a 500 N et deux M5 a 300 N, reste apres tassement 100 / 70 / 30 %", {j: P[j]["frottement_plastique"]*red[j]*(500*10+600*40)/(20*85) for j in A.JEUX})
    # piece : par cote M8 au rayon 10, M5 au rayon 24, moins l'effort perdu a plier les joues (SC20) ; bras 100 mm
    perdu = {j: effort_joue(j)[0] for j in A.JEUX}
    L += tient("piece : idem deux cotes, moins l'effort qui plie les joues du berceau", {j: max(0, 2*P[j]["frottement_plastique"]*(max(0, 500*red[j]+300*red[j]-perdu[j]))*14/(20*100)) for j in A.JEUX})
    V = {j: 1e3*d/33*85 for j, d in (("raide", 0.), ("nominal", .1), ("souple", .2))}      # goupille Ø4,9 a 5,0 dans deux trous Ø5,1
    L.append(juge("SC11", "R1", "goupille d'indexage seule : jeu d'angle ramene au bout du barreau", V, 50, note="si les vis glissent, la goupille retient mais avec ce jeu"))
    return L


def effort_joue(jeu):
    """Effort par cote pour fermer 1 mm entre joue du berceau et corps de broche, et contraintes."""
    P = A.parametres(jeu)
    m = A.Modele(P)
    m.piece("berceau", "berceau")
    m.noeud("SOL", (0, 0, 0))
    m.sol.append("SOL")
    for i, j in M.S2:
        m.joint("SOL", f"berceau.boulon{i:+d}{j:+d}", (0, 0, 1), A.A_PATCH, 7.5, "sol")
        m.joint("SOL", f"berceau.joue{i:+d}{j:+d}", (0, 0, 1), P["aire_joue"], 6, "sol")
    m.assemble()
    F = m.force("berceau.petit+1", (0, -1, 0))+m.force("berceau.petit-1", (0, 1, 0))
    u = m.resout(F)[0][:, 0]
    d = -(u[6*m.nom["berceau.petit+1"]+1]-u[6*m.nom["berceau.petit-1"]+1])/2
    F1 = 1/d
    v, c, _ = m.contrainte_piece("berceau", u*F1)
    return F1, np.percentile(v, 99.9), np.percentile(c, 99.9)


VIS = [("4 M4 x 35 des douilles, tete Ø7 sans rondelle, trou 4,4", 4, math.pi/4*(7**2-4.4**2)), ("4 M8 des tirants, ecrou dans son logement (chariot Y)", 8, 146-58), ("4 M8 du berceau, tete Ø13, trou 8,6", 8, math.pi/4*(13**2-8.6**2)),
       ("M8 du pivot de la piece, rondelle Ø16", 8, math.pi/4*(16**2-8.4**2)), ("2 M5 du collier d'outil, tete Ø8,5, trou 5,4", 5, math.pi/4*(8.5**2-5.4**2)), ("6 vis a bois par axe, tete Ø9", 5, math.pi/4*(9**2-5.2**2)),
       ("4 M3 de l'ecrou laiton, bride metal, filets dans le plastique (12 mm)", 3, math.pi*2.6*12*.5)]


def sc20():
    L = []
    R = {j: effort_joue(j) for j in A.JEUX}
    L.append(juge("SC20", "S1", "fermer 1 mm de vide par cote entre berceau et corps de broche : von Mises", {j: r[1] for j, r in R.items()}, 5, "MPa", note="effort par vis M8 : "+" / ".join(f"{r[0]:.0f}" for r in R.values())+" N"))
    L.append(juge("SC20", "S1", "idem, traction entre couches", {j: r[2] for j, r in R.items()}, 1.5, "MPa"))
    for n, d, a in VIS:
        T = {3: .15, 4: .3, 5: .5, 8: .8}[d]                       # hypothese : serrage leger, tournevis ou cle courte
        L.append(juge("SC20", "S1", f"{n} : pression sous la tete, serrage leger de {T:g} N.m", {"calcul": T/(.2*d*1e-3)/a}, 5, "MPa", note=f"5 MPa atteints a {.2*d*1e-3*5*a:.2f} N.m ; pression moyenne, a comparer au seuil de fluage"))
    return L


def _sens(t):
    nom, P, mode = t
    return nom, mode, cas(None, dict(A.REPOS, pz=247, px=-49), mode, P=P)[1]*5e3


def sc121415(ex):
    N = {m: A.parametres("nominal", m) for m in ("PLA", "PETG", "ABS")}
    r, s = A.parametres("raide"), A.parametres("souple")
    T = [("reference", N["PLA"])]
    for k, n in (("E", "module du plastique"), ("ratio", "anisotropie entre couches"), ("k_douille", "raideur des douilles"), ("k_douille_bascule", "alignement des douilles"), ("tige_dans_bout", "tiges pincees / posees"),
                 ("contact_joint", "part de la face qui porte"), ("table", "planche sur table plane / quatre coins"), ("k_6004_radial", "roulements de broche"), ("k_ecrou", "ecrou laiton"), ("k_608_axial", "butee 608")):
        T += [(f"{n}|raide", dict(N["PLA"], **{k: r[k]})), (f"{n}|souple", dict(N["PLA"], **{k: s[k]}))]
    T.append(("articulations serrees au centre seulement|souple", dict(N["PLA"], articulation="petit")))
    T.append(("douilles laches dans la fente (1000 N/mm)|souple", dict(N["PLA"], k_douille=1000.)))
    for mat in ("PETG", "ABS"):
        T.append((f"matiere {mat}", N[mat]))
    for mat in ("PLA", "PETG", "ABS"):
        for j in ("raide", "souple"):
            T.append((f"matiere {mat}, jeu {j}", A.parametres(j, mat)))
    R = list(ex.map(_sens, [(n, P, mo) for n, P in T for mo in ("fraisage", "tournage")]))
    V = {(n, m): v for n, m, v in R}
    ecrit("sensibilite.csv", ["parametre", "mode", "fleche_5N_um", "ecart_reference_pct"], [[n, m, f"{v:.1f}", f"{100*(v/V[('reference', m)]-1):+.1f}"] for (n, m), v in V.items()])
    L = []
    g = lambda n: {"nominal": V[("reference", "fraisage")], "souple": V[(n, "fraisage")]}
    L.append(juge("SC12", "R1", "tiges seulement posees dans leurs bouts, le reste nominal", g("tiges pincees / posees|souple"), 50))
    L.append(juge("SC12", "R1", "joints rugueux : 5 % de la face porte", g("part de la face qui porte|souple"), 50))
    L.append(juge("SC12", "R1", "articulations qui ne portent qu'autour de la vis M8", g("articulations serrees au centre seulement|souple"), 50))
    L.append(juge("SC14", "R1", "douilles laches dans la fente (M4 desserrees)", g("douilles laches dans la fente (1000 N/mm)|souple"), 50))
    for mat in ("PLA", "PETG", "ABS"):
        x = {"raide": V[(f"matiere {mat}, jeu raide", "fraisage")], "nominal": V[("reference" if mat == "PLA" else f"matiere {mat}", "fraisage")], "souple": V[(f"matiere {mat}, jeu souple", "fraisage")]}
        L.append(juge("SC15", "R1", f"machine entiere en {mat}, 5 N", x, 50, fmt=".0f"))
    return L


def joints(m, u, prefixe):
    """Effort normal (traction > 0) de chaque vis d'un joint, bras de levier compris."""
    return [m.effort(u, i)[0] for i, e in enumerate(m.el) if e[0].startswith(prefixe)]


def sc1314():
    L, V, W = [], {}, {}
    for jeu in A.JEUX:
        P = A.parametres(jeu)
        t = 0
        for q in (dict(A.REPOS, py=-10, pz=280), dict(A.REPOS, py=51, pz=280, bo=45)):
            m, s, v, th, u = cas(jeu, q)
            w = m.resout(m.W)[0][:, 0]
            for d in (*np.eye(3), v):
                for sg in (-20, 20):
                    x = m.resout(m.force("outil.3", sg*d))[0][:, 0]+w
                    t = max(t, max(joints(m, x, "joint chariot Y")), max(joints(m, x, "joint entre")))
        V[jeu] = 100*(1-t/P["precharge_tirant_M8"])
        W[jeu] = t
    L.append(juge("SC13", "A1", "20 N lateraux et poids : precharge restante du tirant le plus soulage", V, 50, "%", "min", ".0f", "traction par tirant "+" / ".join(f"{x:.0f}" for x in W.values())+" N ; precharge 800 / 500 / 150 N"))
    L.append(["SC14", "A1", "precharge au-dessous de laquelle un joint de colonne s'ouvre a moitie", " / ".join(f"{2*x:.0f}" for x in W.values()), " / ".join(W), "N par tirant", "INFO", "a controler au serrage et apres 7 jours"])
    return L


EXCITE = {"mini-perceuse, 5000 a 20000 tr/min, 1x": (83, 333), "broche a 300 tr/min, 1x": (5, 5)}


def _modes(t):
    jeu, mode, q = t
    m = A.machine(q, A.parametres(jeu), mode)
    f, V = m.modes(40)
    return jeu, mode, q, f


def sc16(ex):
    Q = [dict(px=x, py=y, pz=z, bp=0, bo=0) for x, y, z in ((-49, 20, 229), (-105, -10, 280), (6, 51, 178), (-105, 51, 280))]
    R = list(ex.map(_modes, [(j, mo, q) for j in A.JEUX for mo in ("fraisage", "tournage") for q in Q]))
    ecrit("modes.csv", ["jeu", "mode", "px", "py", "pz", *[f"f{i+1}_Hz" for i in range(12)]], [[j, mo, q["px"], q["py"], q["pz"], *[f"{x:.1f}" for x in f[:12]]] for j, mo, q, f in R])
    L = []
    for n, (a, b) in EXCITE.items():
        mode = "fraisage" if "perceuse" in n else "tournage"
        V = {j: max(sum((f > .7*a) & (f < 1.4*b)) for jj, mo, q, f in R if jj == j and mo == mode) for j in A.JEUX}
        L.append(juge("SC16", "D1", f"modes dans la plage 0,7 a 1,4 x l'excitation : {n}", V, 0, "mode", fmt=".0f"))
    f1 = {j: min(f[0] for jj, mo, q, f in R if jj == j) for j in A.JEUX}
    L.append(["SC16", "-", "premier mode propre", " / ".join(f"{x:.1f}" for x in f1.values()), " / ".join(f1), "Hz", "INFO", "valeur de 0,7 x ce mode, pour information : "+" / ".join(f"{42*x:.0f}" for x in f1.values())+" tr/min. AUCUNE rotation n'est autorisee"])
    return L


def sc1718():
    L, tab = [], []
    for sc, nom, sans, lat in (("SC17", "vis ou ecrou Z rompu", ("Z/vis",), False), ("SC18", "bout ou chariot Z casse", ("Z/rail",), True)):
        for but in (("droite", "gauche"), ("droite",)):
            R = {}
            for jeu, k in (("raide", 185.), ("nominal", 100.), ("souple", 55.)):
                m = A.machine(dict(A.REPOS, pz=280, py=-10), A.parametres(jeu), sans=sans, retenue=Z.ajoute(k, but, lat, 4.5))
                u = m.resout(m.W)[0][:, 0]
                a = Z.acier(m, u)
                c = champ(m, u, ["support_outil", "colonne1", "colonne0", "Y/chariot", "collier_outil"])
                R[jeu] = (-u[6*m.nom["collier_outil.face"]+2], max(a.values()), max(x[0] for x in c.values()), max(x[2] for x in c.values()))
                if jeu == "nominal":
                    n = 1+math.sqrt(1+2/R[jeu][0])
                    tab += [[sc, f"{p}, {nom}, butees {'+'.join(but)}", *[f"{n*y:.2f}" for y in x]] for p, x in c.items()]
                    tab += [[sc, f"{p[2:]}, {nom}, butees {'+'.join(but)}", f"{n*x:.0f}", "", ""] for p, x in a.items()]
            for h in (1., 2., 3.):                                     # chute libre de h, energie entierement rendue par la chaine, elastique
                n = {j: 1+math.sqrt(1+2*h/r[0]) for j, r in R.items()}
                t = f"{nom}, tete de 4,5 kg, chute de {h:.0f} mm, {'deux butees' if len(but) == 2 else 'butee droite seule (gauche oubliee)'}"
                L += [juge(sc, "T1", t+" : descente", {j: h+n[j]*r[0] for j, r in R.items()}, 5, "mm", fmt=".1f"), juge(sc, "T2", t+" : acier de la chaine", {j: n[j]*r[1] for j, r in R.items()}, 157, "MPa", fmt=".0f"),
                      juge(sc, "T2", t+" : plastique, von Mises", {j: n[j]*r[2] for j, r in R.items()}, 15, "MPa", fmt=".1f"), juge(sc, "T2", t+" : plastique, entre couches", {j: n[j]*r[3] for j, r in R.items()}, 4, "MPa", fmt=".1f")]
    L.append(["SC17", "T1", "ecrous de butee oublies, ou colonne / support d'outil / chariot Y casses", "chute libre", "-", "<= 5 mm", "FAIL", "la chaine passe toute par ces pieces imprimees : aucune seconde voie"])
    return L, tab


def sc19():
    """Reprend les bornes de cad/simple/raideur.py (chute libre puis cable elastique)."""
    c = 940/3
    return [juge("SC19", "T2", "collier casse : cable du porte-barreau, vis a droite / a gauche", {"droite": 301, "gauche": 345}, c, "N", fmt=".0f", note="rupture 940 N, fiche ; serre-cables non verifies"),
            juge("SC19", "T2", "collier casse : corniere D / montant E sous ce cable", {"D": 211, "E": 185}, 157, "MPa", fmt=".0f"),
            juge("SC19", "T2", "collier casse : cable de la mini-perceuse, mou 3 mm / 10 mm", {"3 mm": 756, "10 mm": 1037}, c, "N", fmt=".0f", note="a 10 mm de mou, AU-DESSUS de sa rupture (940 N) : ce cable n'est PAS une protection"),
            ["SC19", "T2", "porte-barreau fendu ou ses vis desserrees : barreau seul", "aucune retenue", "-", "retenu", "FAIL", "50 g"]]


def finesse():
    """Q2 : souplesse des interfaces et machine entiere sur trois maillages."""
    from geometrie import CACHE
    L, T, pire = [], [], {}
    for p in M.TAILLE:
        r = {n: np.load(CACHE/f"conv_{n}_{p}.npz") for n in M.FINESSE}
        ref = np.diag(r["fin"]["S"])
        for n in ("grossier", "reference"):
            e = 100*abs(np.diag(r[n]["S"])/ref-1)
            T.append([p, n, int(r[n]["noeuds"]), int(r["fin"]["noeuds"]), f"{np.median(e):.1f}", f"{e.max():.1f}"])
            if n == "reference":
                pire[p] = (np.median(e), e.max())
    V = {}
    for n in M.FINESSE:
        for mode in ("fraisage", "tournage"):
            V[n, mode] = cas(None, dict(A.REPOS, pz=247, px=-49), mode, P=dict(A.parametres("nominal"), finesse=n))[1]*5e3
            T.append(["machine entiere, "+mode, n, "", "", f"{V[n, mode]:.2f} um", ""])
    ecrit("convergence.csv", ["piece", "maillage", "noeuds", "noeuds_maillage_fin", "ecart_median_pct", "ecart_maxi_pct"], T)
    p, x = max(pire, key=lambda i: pire[i][0]), max(pire, key=lambda i: pire[i][1])
    return [juge("MAILLAGE", "Q2", f"souplesse des interfaces, ecart median par piece, pire : {p}", {"calcul": pire[p][0]}, 5, "%", note="le critere ne disait pas median ou maximum : les deux sont donnes"),
            juge("MAILLAGE", "Q2", f"souplesse des interfaces, ecart maximal, pire : {x}", {"calcul": pire[x][1]}, 5, "%"),
            juge("MAILLAGE", "Q2", "machine entiere, 5 N, reference contre fin", {m: 100*abs(V["reference", m]/V["fin", m]-1) for m in ("fraisage", "tournage")}, 5, "%", fmt=".2f")]


def reactions():
    """Efforts repris par chaque liaison : poids seul, puis 20 N dans les trois directions. Pas de verdict sauf charge des douilles et decollement de la planche."""
    T, dm, zmin = [], 0, 1e9
    for mode, q in (("fraisage", dict(A.REPOS)), ("fraisage", dict(px=6, py=-10, pz=280, bp=90, bo=0)), ("tournage", dict(A.REPOS, px=-49, pz=247)), ("tournage", dict(px=-105, py=51, pz=178, bp=0, bo=-45))):
        m = A.machine(q, A.parametres("nominal"), mode)
        o, p = A.points(q, mode)
        W = [("poids seul", m.W)]+[(f"poids et {s:+d} N en {a}", m.W+m.force(o, s*np.eye(3)[i])+m.force(p, -s*np.eye(3)[i])) for i, a in enumerate("xyz") for s in (20, -20)]
        for cas_, f in W:
            u, r = m.resout(f)
            R = {}
            for i, (l, N, k, x) in enumerate(m.el):
                if x is None or isinstance(x[0], str) or l.endswith("tenue"):
                    continue
                e = m.effort(u[:, 0], i)
                R.setdefault(l, []).append(e)
            for l, E in R.items():
                E = np.array(E)
                T.append([mode, " ".join(f"{a}={v:g}" for a, v in q.items()), cas_, l, len(E), f"{E[:, 0].min():.1f}", f"{E[:, 0].max():.1f}", f"{np.hypot(E[:, 1], E[:, 2]).max():.1f}", f"{np.linalg.norm(E[:, 3:], axis=1).max():.0f}"])
                if l.endswith("/douilles"):
                    dm = max(dm, np.hypot(E[:, 1], E[:, 2]).max())
            T.append([mode, " ".join(f"{a}={v:g}" for a, v in q.items()), cas_, "TOTAL sur la table (x, y, z)", "", *[f"{v:.2f}" for v in r.reshape(-1, 6, r.shape[1])[0, :3, 0]], ""])
    ecrit("reactions.csv", ["mode", "pose", "charge", "liaison", "nombre", "effort_axial_mini_N", "effort_axial_maxi_N", "effort_transversal_maxi_N", "moment_maxi_N.mm"], T)
    return [["SC07", "-", "douille la plus chargee, 20 N et poids", f"{dm:.0f}", "nominal", "charge dynamique annoncee 412 a 510 N (extraits contradictoires)", "INFO", "les tiges et douilles ne manquent pas de resistance"]]


F = {"MAILLAGE": finesse, "REACTIONS": reactions, "SC02": sc02, "SC03": sc03, "SC04": sc04, "SC05": sc0506, "SC07": sc07, "SC07S": sc07s, "SC08": sc08, "SC09": sc09, "SC10": sc10, "SC11": sc11, "SC12": sc121415, "SC13": sc1314, "SC16": sc16, "SC17": sc1718, "SC19": sc19, "SC20": sc20}


def main():
    voulu = [a for a in sys.argv[1:] if a in F] or list(F)
    f = RES/"scenarios.csv"
    anc = [l for l in csv.reader(open(f))][1:] if f.exists() else []
    g = RES/"contraintes.csv"
    ancc = [l for l in csv.reader(open(g))][1:] if g.exists() else []
    with ProcessPoolExecutor(4) as ex:
        for s in voulu:
            fn = F[s]
            r = fn(ex) if fn in (sc07, sc121415, sc16) else fn()
            L, tab = r if isinstance(r, tuple) else (r, [])
            anc = [l for l in anc if l[8:] != [s]]+[[*l, s] for l in L]
            ancc = [l for l in ancc if l[-1] != s]+[[*l, s] for l in tab]
            for l in L:
                print(*l[:1], l[1], l[2], "|", l[3], "|", l[5], "|", l[6], "|", l[7], flush=True)
            sauve(anc, ancc)
    sauve(anc, ancc)


def sauve(anc, ancc):
    ordre = {k: i for i, k in enumerate(F)}
    ecrit("scenarios.csv", ["scenario", "critere", "grandeur", "valeurs", "jeux", "seuil", "verdict", "remarque", "fonction"], sorted(anc, key=lambda l: (l[0], ordre.get(l[8], 99))))
    ecrit("contraintes.csv", ["scenario", "piece", "von_mises_99.9pct_MPa", "von_mises_maxi_MPa", "traction_entre_couches_99.9pct_MPa", "fonction"], ancc)


if __name__ == "__main__":
    main()
