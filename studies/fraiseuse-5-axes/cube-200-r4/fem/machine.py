# SPDX-License-Identifier: GPL-3.0-only
"""Deux chaînes, mêmes solides que model.js : côté outil (banc, portique, coulant, broche) et côté pièce
(paliers A, berceau, cartouche C, plateau, brut). Raideurs d'organes : HYPOTHÈSES de ORGANES."""
import functools
import json
import re
import subprocess
from pathlib import Path
import numpy as np
import fem

ICI = Path(__file__).resolve().parent
R3, R4 = ICI.parents[1]/"cube-200-r3", ICI.parent
# N/mm et N.mm/rad. Aucune fiche : valeurs de la r3 (nominal) pour comparer à périmètre égal.
ORGANES = dict(patin=1.5e5, vis=6e4, broche=2e4, radA=2e5, bascC=6e7)


@functools.lru_cache(maxsize=None)
def _export(dossier, pose):
    return subprocess.run(["node", str(ICI/"solides.js"), dossier, pose], capture_output=True, text=True, check=True).stdout


def solides(dossier, **pose):
    return {o["id"]: o for o in json.loads(_export(str(dossier), json.dumps(pose, sort_keys=True)))}


def _s(o, nom=None, mat="alu", paroi=None, axe=None, masse=None):
    nom = nom or o["id"]
    if o["forme"] == "cyl":
        return fem.cylindre(nom, o["pos"], 2*o["demi"][0], 2*o["demi"][2], R=o["R"], di=o["di"], mat=mat, masse=masse)
    return fem.boite(nom, o["pos"], o["demi"], R=o["R"], mat=mat, paroi=paroi, axe=axe, masse=masse)


def _anneau(o, di, d, nom, mat):
    """Anneau coaxial à o (même centre, même axe, même largeur)."""
    return fem.cylindre(nom, o["pos"], d, 2*o["demi"][2], R=o["R"], di=di, mat=mat)


def calibre_basculement(E=1000.0, maille=5):
    """Raideur en moment (N.mm/rad) de l'anneau équivalent Ø90/106 x 16 pour un module E : FEM, anneaux acier rigides."""
    h = 16
    s = [fem.cylindre("ext", (0, 0, 0), 120, h, di=106, mat="rigide"), fem.cylindre("joint", (0, 0, 0), 106, h, di=90, mat="j"),
         fem.cylindre("int", (0, 0, 0), 90, h, di=80, mat="rigide")]
    m = fem.Modele(s, maille, materiaux=dict(rigide=(2.1e6, .3, 7.8e-9), j=(E, .3, 7.8e-9)), courbure=30)
    fixes = m.noeuds("ext", lambda X: np.hypot(X[:, 0], X[:, 1]) > 59.9)
    ri = m.noeuds("int", lambda X: np.hypot(X[:, 0], X[:, 1]) < 40.1)
    plus, moins = ri[m.X[ri][:, 0] > 28], ri[m.X[ri][:, 0] < -28]
    F = 1000.0
    u = m.statique(fixes, [{"a": (plus, (0, 0, F)), "b": (moins, (0, 0, -F))}], {"p": plus, "m": moins})[0]
    bras = m.X[plus][:, 0].mean()-m.X[moins][:, 0].mean()
    return F*bras/((u["p"][2]-u["m"][2])/bras)


def mat_roulement_A(E, libre):
    if not libre:
        return (E, .3, 7.85e-9)
    return lambda p1, p2: ("ortho_cyl", E, 1.0, 1.0, 1.0, 1.0, 1.0, 7.85e-9, p1, p2)


def joint(E, c, axe):
    """Anneau qui transmet basculement et efforts avec le module E, raide en torsion (la torsion est ajoutée à part)."""
    c, axe = np.array(c, float), np.array(axe, float)
    return ("ortho_cyl", E, E, E, E/2, E/2, E*100, 7.85e-9, list(c), list(c+axe))


@functools.lru_cache(maxsize=None)
def calibre_joint(E=1000.0, di=60, d=100, h=8, maille=4):
    """Raideur en moment (N.mm/rad) de l'anneau équivalent entre deux disques quasi rigides (FEM)."""
    s = [fem.cylindre("bas", (0, 0, -h), d, h, mat="rigide"), fem.cylindre("j", (0, 0, 0), d, h, di=di, mat="j"),
         fem.cylindre("haut", (0, 0, h), d, h, mat="rigide")]
    m = fem.Modele(s, maille, materiaux=dict(rigide=(2.1e6, .3, 7.8e-9), j=joint(E, (0, 0, 0), (0, 0, 1))), courbure=24)
    fixes = m.noeuds("bas", lambda X: X[:, 2] < -1.5*h+.01)
    top = m.noeuds("haut", lambda X: X[:, 2] > 1.5*h-.01)
    plus, moins = top[m.X[top][:, 0] > d/4], top[m.X[top][:, 0] < -d/4]
    F = 1000.0
    u = m.statique(fixes, [{"a": (plus, (0, 0, F)), "b": (moins, (0, 0, -F))}], {"p": plus, "m": moins})[0]
    bras = m.X[plus][:, 0].mean()-m.X[moins][:, 0].mean()
    return F*bras/((u["p"][2]-u["m"][2])/bras)


# r4 : raideur en moment du roulement de sortie = 0,5 x CSF-32 (référence de comparaison, pas la pièce choisie)
KM_REDUCTEUR = .5*5.39e8                                            # N.mm/rad


def piece_r4(dossier, A, C, organes, km, E_A):
    S = solides(dossier, A=A, C=C)
    E_A = E_A or calibre_radial()*organes["radA"]
    E_J = 1000*km/calibre_joint()
    o = S["roulement A 6008"]
    x = o["pos"]
    mats = dict(rAg=("ortho_cyl", E_A, 1.0, 1.0, 1.0, 1.0, 1.0, 7.85e-9, list(x), [x[0]+1, x[1], x[2]]))
    l = [_s(o, mat="rAg")]
    for nom, cle, masse_fixe, masse_mobile in (("reducteur A", "jA", 2.2, 1.0), ("reducteur C", "jC", 2.2, 1.0)):
        st, so = S[nom+" stator"], S[nom+" sortie"]
        axe = np.array(so["pos"], float)-np.array(st["pos"], float)
        axe /= np.linalg.norm(axe)
        demi = so["demi"][2]                                        # 8 : moitié côté stator = joint, l'autre = bride
        centre_joint = np.array(so["pos"])-axe*demi/2
        bride = np.array(so["pos"])+axe*demi/2
        d = 2*so["demi"][0]
        mats[cle] = joint(E_J, centre_joint, axe)
        l += [fem.cylindre(nom+" joint", list(centre_joint), d, demi, R=so["R"], di=60, mat=cle),
              fem.cylindre(nom+" sortie", list(bride), d, demi, R=so["R"], mat="acier", masse=masse_mobile*.85),
              fem.cylindre(nom+" axe", list(centre_joint), 50, demi, R=so["R"], mat="nul"),
              _s(st, mat="acier", masse=masse_fixe)]
    mats["nul"] = (1.0, .3, 1e-12)                                    # centre creux, sans raideur : ferme le maillage
    masses = {"moteur A": 1.3, "moteur C": 1.1}
    motif = (r"^(arbre A|joue|pont|aile|fond|palier A|semelle A|nervure|flasque moteur C|moteur|entretoise C|palette|"
             r"brut|plateau C|vis cube|vis palette|disque frein|manivelle|maneton)")
    for n, o in S.items():
        if re.search(motif, n) and o["g"] in ("F", "A", "C") and not n.startswith("moteur Y"):
            l.append(_s(o, mat="acier" if re.search(r"^(arbre|vis|disque|maneton)", n) else "alu", masse=masses.get(n)))
    return l, mats


def piece(dossier, A, C, points, maille, organes=ORGANES, k_ref=None, E_RB=None, E_A=None, km=KM_REDUCTEUR):
    """Solides du côté pièce, à l'angle (A, C). Palier gauche : libre en rotation et en translation axiale."""
    if Path(dossier).name != "cube-200-r3":
        return piece_r4(dossier, A, C, organes, km, E_A)
    S = solides(dossier, A=A, C=C)
    E_RB = E_RB or 1000*organes["bascC"]/(k_ref or calibre_basculement())
    E_A = E_A or calibre_radial()*organes["radA"]
    mats = dict(rb=(E_RB, .3, 7.85e-9), rAd=(E_A, .3, 7.85e-9))
    l = []
    for nom, mat in (("roulement A 6008", "rAg"), ("roulement A 7008 paire", "rAd")):
        o = S[nom]
        if mat == "rAg":
            x = o["pos"]
            mats["rAg"] = ("ortho_cyl", E_A, 1.0, 1.0, 1.0, 1.0, 1.0, 7.85e-9, [x[0], x[1], x[2]], [x[0]+1, x[1], x[2]])
        l.append(_s(o, mat=mat))
    rb = S["RB8016 bague int"]
    l += [_anneau(rb, 90, 106, "RB joint", "rb"), _anneau(rb, 80, 90, "RB8016 bague int", "acier"),
          _anneau(rb, 106, 120, "RB8016 bague ext", "acier")]
    motif = (r"^(arbre A|joue|pont|aile|traverse logement|fond|moyeu C|bossage|couvercle C|logement C|bride interne|plateau C|"
             r"interface|palette|brut|semelle A|palier A|reducteur|flasque moteur|platine moteur C|colonnette|bride cube|nervure|support reducteur|tirant|entretoise C)")
    for n, o in S.items():
        if re.search(motif, n) and o["g"] in ("F", "A", "C"):
            mat = "acier" if re.search(r"^(arbre|tirant)", n) else "fonte" if n.startswith("reducteur") else "alu"
            l.append(_s(o, mat=mat, paroi=PAROI.get(str(dossier.name), {}).get(n, (None, None))[0],
                        axe=PAROI.get(str(dossier.name), {}).get(n, (None, None))[1]))
    for n, kg in MASSES.get(str(dossier.name), {}).items():
        if n in S:
            l.append(_s(S[n], masse=kg))
    return l, mats


# parois des pièces creuses : nom -> (épaisseur, axe local évidé)
PAROI = {"cube-200-r3": {"montant portique -1": (6, 2), "montant portique 1": (6, 2), "traverse portique": (8, 0), "coulant Z": (6, 2)},
         "cube-200-r4": {"montant portique -1": (4, 2), "montant portique 1": (4, 2), "traverse portique -1": (4, 0),
                         "traverse portique 1": (4, 0), "coulant Z": (6, 2)}}
# masses rapportées (moteurs...) : nom -> kg
MASSES = {"cube-200-r3": {"moteur C": 1.1}}


@functools.lru_cache(maxsize=None)
def calibre_radial():
    """E par unité de raideur radiale (MPa par N/mm) de l'anneau Ø40/68 x L, L = 22,5 mm moyen."""
    s = [fem.cylindre("j", (0, 0, 0), 68, 22.5, di=40, mat="j")]
    m = fem.Modele(s, 6, materiaux=dict(j=(1000.0, .3, 7.8e-9)), courbure=30)
    ext = m.noeuds(filtre=lambda X: np.hypot(X[:, 0], X[:, 1]) > 33.9)
    inte = m.noeuds(filtre=lambda X: np.hypot(X[:, 0], X[:, 1]) < 20.1)
    u = m.statique(ext, [{"f": (inte, (1000, 0, 0))}], {"i": inte})[0]["i"]
    return 1000.0/(1000/u[0])


def outil(dossier, Z, X, maille, organes=ORGANES, Y=0):
    S = solides(dossier, Z=Z, X=X, Y=Y)
    E = lambda h, a: organes["patin"]*h/a
    mats = dict(pY=(E(30, 44*42), .3, 0.0 or 4e-9), pX=(E(26, 40*34), .3, 4e-9), pZ=(E(24, 34*34), .3, 4e-9))
    l = []
    for n, o in S.items():
        if re.search(r"^patin Y", n):
            l.append(_s(o, mat="pY"))
        elif re.search(r"^patin X", n):
            l.append(_s(o, mat="pX"))
        elif re.search(r"^patin Z", n):
            l.append(_s(o, mat="pZ"))
    motif = (r"^(banc|semelle Y|rail|pied portique|montant portique|traverse portique|plaque rails X|chariot X|coulant Z|"
             r"collier broche|equerre broche|broche|nez de broche|fraise|gousset|renfort|traverse arriere|support haut)")
    for n, o in S.items():
        if re.search(motif, n):
            mat = "acier" if re.search(r"^(rail|nez|fraise)", n) or (dossier.name != "cube-200-r3" and re.search(r"^(montant|traverse p)", n)) else "alu"
            p = PAROI.get(str(dossier.name), {}).get(n, (None, None))
            l.append(_s(o, mat=mat, paroi=p[0], axe=p[1]))
    return l, mats


def souplesse(cote, dossier, points, maille=20, A=0, C=0, Z=0, X=0, durcit=None, Y=0, **kw):
    """Matrices 3x3 (µm/N) au(x) point(s). cote = "outil" (pointe) ou "piece" (points du brut, repère monde).
    durcit : regex de solides rendus 100 fois plus raides (étude de sensibilité)."""
    if cote == "outil":
        s, mats = outil(dossier, Z, X, maille, Y=Y)
    else:
        s, mats = piece(dossier, A, C, points, maille, **kw)
    mats = dict(fem.ISO, **mats)
    if durcit:
        for p in s:
            if re.search(durcit, p["nom"]):
                m = mats[p["mat"]]
                nom = "dur_"+p["mat"]
                mats[nom] = m if m[0] == "ortho_cyl" else (m[0]*100, m[1], m[2])
                if m[0] == "ortho_cyl":
                    mats[nom] = (m[0],)+tuple(v*100 for v in m[1:7])+m[7:]
                p["mat"] = nom
    m = fem.Modele(s, maille, materiaux=mats)
    if cote == "outil":
        fix = m.noeuds("^banc", lambda V: (V[:, 2] < -23.9) & (abs(V[:, 0]) > 320) & ((V[:, 1] < -260) | (V[:, 1] > 420)))
        pts = [m.proche((X, Y, 420+Z), 3.1, "^fraise")]
    else:
        fix = m.noeuds("^semelle A", lambda V: V[:, 2] < 0.01)
        pts = [m.proche(p, 20, "^brut") for p in points]
    res = []
    for i, p in enumerate(pts):
        r = m.statique(fix, [{"f": (p, tuple(100*np.eye(3)[d]))} for d in range(3)], {"p": p})
        res.append(np.array([x["p"] for x in r]).T*10)        # mm pour 100 N -> µm/N
    return res, m


def complet(dossier, poses, points_locaux, maille, gravite=False, ressort=None, **kw):
    """Côté pièce : pour chaque pose A/C, matrices 3x3 (µm/N) aux points (repère du brut) ; option pesanteur."""
    res = []
    for A, C in poses:
        import math
        ca, sa, cc, sc = math.cos(math.radians(A)), math.sin(math.radians(A)), math.cos(math.radians(C)), math.sin(math.radians(C))
        Rx = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
        Rz = np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
        # model.js : rx et rz donnent les COLONNES ; on lit la rotation réelle sur le brut exporté
        S = solides(dossier, A=A, C=C)
        R = np.array(S["brut témoin"]["R"]).T
        centre = np.array(S["brut témoin"]["pos"])
        s, mats = piece(dossier, A, C, [], maille, **kw)
        m = fem.Modele(s, maille, materiaux=dict(fem.ISO, **mats))
        fix = m.noeuds("^semelle A", lambda V: V[:, 2] < 0.01)
        pts = {f"p{i}": m.proche(centre+R@np.array(p, float), 20, "^brut") for i, p in enumerate(points_locaux)}
        cas = [{"f": (pts[f"p{i}"], tuple(100*np.eye(3)[d]))} for i in range(len(points_locaux)) for d in range(3)]
        r = m.statique(fix, cas, pts)
        for i, p in enumerate(points_locaux):
            M = np.array([r[3*i+d][f"p{i}"] for d in range(3)]).T*10
            res.append(dict(A=A, C=C, point=list(p), pos=(centre+R@np.array(p, float)).tolist(), M=M.tolist()))
    return res


def norme(M):
    """µm/N : pire des trois directions d'effort unitaire."""
    return float(max(np.linalg.norm(M[:, d]) for d in range(3)))
