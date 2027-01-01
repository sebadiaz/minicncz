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


def piece(dossier, A, C, organes=ORGANES, km=KM_REDUCTEUR, brut=200):
    """Solides du côté pièce à l'angle (A, C). Palier gauche : libre en rotation et en translation axiale."""
    S = solides(dossier, A=A, C=C, brut=brut)
    E_A = calibre_radial()*organes["radA"]
    E_J = 1000*km/calibre_joint()
    o = S["roulement A 6008"]
    x = o["pos"]
    mats = dict(rAg=("ortho_cyl", E_A, 1.0, 1.0, 1.0, 1.0, 1.0, 7.85e-9, list(x), [x[0]+1, x[1], x[2]]))
    l = [_s(o, mat="rAg")]
    for nom, cle in (("reducteur A", "jA"), ("reducteur C", "jC")):
        st, so = S[nom+" stator"], S[nom+" sortie"]
        axe = np.array(so["pos"], float)-np.array(st["pos"], float)
        axe /= np.linalg.norm(axe)
        demi = so["demi"][2]                                        # 8 : moitié côté stator = joint, l'autre = bride
        centre_joint = np.array(so["pos"])-axe*demi/2
        bride = np.array(so["pos"])+axe*demi/2
        d = 2*so["demi"][0]
        mats[cle] = joint(E_J, centre_joint, axe)
        l += [fem.cylindre(nom+" joint", list(centre_joint), d, demi, R=so["R"], di=60, mat=cle),
              fem.cylindre(nom+" sortie", list(bride), d, demi, R=so["R"], mat="acier", masse=.85),
              fem.cylindre(nom+" axe", list(centre_joint), 50, demi, R=so["R"], mat="nul"),
              _s(st, mat="acier", masse=2.2)]
    mats["nul"] = (1.0, .3, 1e-12)                                    # centre creux, sans raideur : ferme le maillage
    masses = {"moteur A": 1.3, "moteur C": 1.1}
    motif = (r"^(arbre A|moyeu A|joue|pont berceau|aile|fond|palier A|semelle A|nervure|flasque moteur C|moteur|rehausse|palette|"
             r"brut|plateau C|vis cube|vis palette|disque A|manivelle|maneton)")
    for n, o in S.items():
        if re.search(motif, n) and o["g"] in ("F", "A", "C") and not n.startswith("moteur Y"):
            l.append(_s(o, mat="acier" if re.search(r"^(arbre|moyeu|vis|maneton|rehausse|flasque)", n) else "alu", masse=masses.get(n)))
    return l, mats


# parois des pièces creuses : nom -> (épaisseur, axe local évidé)
EP = json.loads(__import__("os").environ.get("R7_PORTIQUE", "{}")).get("ep")
PORTIQUE = lambda n, ep: (ep, 2) if n.startswith("montant") else (ep, 0) if n.startswith("traverse") else (4 if PARAM["coulant"] == "acier" else 6, 2) if n == "coulant Z" else (None, None)
# moteurs et frein portés par la partie mobile : omis en r4 (constat de la revue)
PARAM = json.loads(__import__("subprocess").run(["node", "-e", "console.log(JSON.stringify(require('./params').GEOM.portique))"], cwd=ICI.parent, capture_output=True, text=True, check=True).stdout)
EPAISSEUR = PARAM["ep"]
REGLAGE = json.loads(__import__("os").environ.get("R7_PORTIQUE", "{}"))
MASSES_OUTIL = {"moteur X": 1.1, "moteur Z sur coulant": 1.3, "frein Z": .2, "support moteur X": None}


@functools.lru_cache(maxsize=None)
def pointe0(dossier):
    """Position de la pointe (mm) à X = Y = Z = 0, lue dans le modèle."""
    o = solides(dossier, X=0, Y=0, Z=0)["fraise"]
    return o["pos"][2]-o["demi"][2]


def fixer_banc(m):
    V = m.X[m.noeuds("^banc")]
    y0, y1 = V[:, 1].min(), V[:, 1].max()
    return m.noeuds("^banc", lambda V: (V[:, 2] < -23.9) & (abs(V[:, 0]) > 320) & ((V[:, 1] < y0+120) | (V[:, 1] > y1-120)))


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
    E = lambda h, a: organes["patin"]*REGLAGE.get("patins", PARAM["patins"])*h/a
    mats = dict(pY=(E(30, 44*42), .3, 4e-9), pX=(E(26, 40*34), .3, 4e-9), pZ=(E(24, 34*34), .3, 4e-9))
    l = []
    for n, o in S.items():
        for axe in "YXZ":
            if n.startswith("patin "+axe):
                l.append(_s(o, mat="p"+axe))
    motif = (r"^(banc|semelle Y|rail|pied portique|jambe portique|patte jambe|montant portique|traverse portique|plaque rails X|chariot X|coulant Z|"
             r"collier broche|equerre broche|broche|nez de broche|fraise|support haut|moteur X|moteur Z|frein Z|support moteur X)")
    for n, o in S.items():
        if re.search(motif, n):
            mat = "acier" if re.search(r"^(rail|nez|fraise|montant|traverse p|jambe)", n) else "alu"
            if (n.startswith("chariot") and PARAM["chariot"] == "acier") or (n == "coulant Z" and PARAM["coulant"] == "acier"):
                mat = "acier"
            p = PORTIQUE(n, EP or EPAISSEUR) if not n.startswith("jambe") else (3, 2)
            l.append(_s(o, mat=mat, paroi=p[0], axe=p[1], masse=MASSES_OUTIL.get(n)))
    return l, mats


def modele(cote, dossier, maille, **kw):
    s, mats = outil(dossier, maille=maille, **kw) if cote == "outil" else piece(dossier, **kw)
    m = fem.Modele(s, maille, materiaux=dict(fem.ISO, **mats))
    return m, fixer_banc(m) if cote == "outil" else m.noeuds("^semelle A", lambda V: V[:, 2] < .01)


def norme(M):
    """µm/N : pire des trois directions d'effort unitaire."""
    return float(max(np.linalg.norm(M[:, d]) for d in range(3)))


def flexion(m, fix, p):
    """Matrice 3x3 (µm/N) au noeud p."""
    r = m.statique(fix, [{"f": (p, tuple(100*np.eye(3)[d]))} for d in range(3)], {"p": p})
    return np.array([x["p"] for x in r]).T*10
