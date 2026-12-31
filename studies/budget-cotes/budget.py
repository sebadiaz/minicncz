#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Budget d'erreur par cote finie des pieces temoins (docs/11), chaine L10. Aucune valeur n'est mesuree.
Unites : um, demi-largeur, sur la cote ecrite (effet radial x 2 sur un diametre). Angle : um sur 10 mm.
Donnees : couples.csv (un etat par couple), chaine.py (jeux), ../modules/metrologie/modele.py (U).
Controle : liaisons.csv et composants.csv (termes attendus), termes.csv (classes, bornes), matrice.csv (exclusions interdites), exclusions.empreinte.

    budget.py             table ; 0 = table complete (PAS une acceptation), 2 = table incomplete
    budget.py --strict    1 tant qu'une cote n'est pas PASS
    budget.py --detail    chaque terme de chaque cote, avant et apres correction
    budget.py --ecartes   exclusions et leur justification
    budget.py --empreinte  empreinte des exclusions actuelles (a enregistrer APRES relecture)
    budget.py --autotest  defauts injectes"""
import ast
import csv
import hashlib
import math
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent/"modules"/"metrologie")]
import chaine  # noqa: E402
import modele as metro  # noqa: E402
from jeux import pire_cas, quadratique, sur_cote  # noqa: E402

TOL = 50.0
LAITON, ALU = 19e-6, 23e-6                    # /K, hypotheses de nuance
JEU = ("vis", "pvis", "pat", "roul", "rbp", "rbo", "rout", "c", "cbp", "cbo")

# id : (libelle, statut). H = hypothese.
TERMES = {
    "fl": ("fleche sous 5 N", "simulation sur H"), "vis": ("jeu vis-ecrou", "calcul sur H"),
    "pvis": ("jeu axial des paliers de vis", "calcul sur H"),
    "pat": ("jeu des patins, bascule comprise", "calcul sur H"), "roul": ("jeu des paliers de broche piece", "calcul sur H"),
    "rbp": ("jeu des paliers Bp", "calcul sur H"), "rbo": ("jeu des paliers Bo", "calcul sur H"),
    "rout": ("jeu des paliers de broche outil", "calcul sur H"), "c": ("jeu de courroie C", "calcul sur H"),
    "cbp": ("jeu de courroie Bp", "calcul sur H"), "cbo": ("jeu de courroie Bo", "calcul sur H"),
    "rep": ("reprise de contact des liaisons plaquees", "H"), "th_m": ("thermique machine", "ordre de grandeur"),
    "th_p": ("thermique piece", "calcul sur H"), "fr": ("faux-rond de broche outil", "H"),
    "geo": ("geometrie et pivots", "H"), "grav": ("gravite, masses supposees", "calcul sur H"),
    "pas": ("pas de vis et micropas", "H"), "orig": ("origine et repose de l'outil", "H"),
    "r_out": ("rayon de fraise", "H"), "usure": ("usure", "H"), "hpte": ("hauteur de pointe, second ordre", "calcul sur H"),
    "serr": ("deformation de serrage", "H"), "bav": ("bavure et rugosite", "H"), "flu": ("fluage, perte de precharge", "inconnu"),
    "vib": ("vibrations", "inconnu"), "repr": ("reprise en mandrin, radiale", "H"),
    "repr_z": ("reprise, assise axiale", "inconnu"), "foret": ("foret", "inconnu"), "ang": ("indexage de Bp", "inconnu"),
    "rbec": ("rayon de bec", "inconnu"), "mes": ("incertitude de mesure U", "calcul sur H"),
    "passe": ("plus petite passe enlevable", "H"),
}
# Fourchettes du budget L10 (bas, haut), um machine ; centre = moyenne geometrique, simple convention.
L10 = dict(th_m=(20, 100), fr=(10, 50), geo=(20, 50), grav=(17, 17), pas=(5, 50), r_out=(5, 25),
           usure=(2, 10), bav=(2, 10), repr=(50, 100))
# Origine et repose de la cartouche au bec (um, demi-largeur), PARAMETRE lu dans le module tete, sans recopie.
def lire_tpo():
    """Repose de l'outil, lue dans le module tete (aucune recopie)."""
    with open(ICI.parent/"modules"/"tete-porte-outil"/"solutions.csv", newline="") as f:
        return {r["id"]: tuple(float(r["erreur_piece_um_"+k]) for k in ("bas", "central", "haut"))
                for r in csv.DictReader(f) if r["id"] in ("TPO-1", "TPO-5")}


TPO = lire_tpo()
assert len(TPO) == 2, "TPO-1 et TPO-5 attendus dans le module tete"
ORIGINE = dict(non_refaite=tuple(f(x[i] for x in TPO.values()) for i, f in enumerate((min, max, max))),   # enveloppe
               refaite=metro.triplet("MET-3", "long"))              # palpage : incertitude du contact et de l'etalon
SERR = (0.0, 2.5, 5.0)
REP = (2.0, 5.0, 15.0)                        # H, par direction, liaisons plaquees
HPTE_MM = (0.02, 0.05, 0.20)                  # H : ecart de hauteur de l'arete a l'axe C
PASSE = (2.0, 5.0, 20.0)                      # H : epaisseur minimale de copeau, au rayon
VAR_EFFORT = (0.10, 0.20, 0.30)               # H : variation d'effort entre deux passes de meme profondeur
DT, DT_MES = (2, 4.5, 10), (1, 2, 5)          # K, H : echauffement en coupe ; ecart restant a la mesure
TH_UM_K, DERIVE_K = 10.0, (0.2, 0.5, 2.0)     # 20-100 um pour 2-10 K (L10) ; derive entre mesure et passe (H)
DEMI_PAS = (1.0, 2.5, 5.0)                    # H, au plus un demi-pas entier : vis de 2 mm, 200 pas
REGLAGE = (10.0, 20.0, 40.0)                  # H : reste diametral apres degauchissage (0,02 : serrage-tournage.md)
BRAS_ANGLE = 80.0                             # mm : bras pointe-pivot Bo ; convertit une position en inclinaison
# Fleche 5 N, composante normale : sortie_raideur.txt (V1) ; X90, Y90, T45 : modele de comparaison, variante A.
FLECHE = dict(chariot=(31.1, 52.8, 109.5), alesage=(35.9, 57.4, 113.8), dressage=(9.0, 15.2, 31.3),
              Z90=(23.4, 37.1, 74.3), percage=(20.0, 31.4, 59.6), X90=(38, 56, 104), Y90=(47, 69, 128), T45=(47, 70, 133))

CLASSES = dict(R="repetable, compensable", P="partiellement compensable", C="repetable si le jeu est tenu, sinon variable",
               K="reglable si la prise le permet, sinon variable", V="variable", M="apporte par la correction")


def cote(nom, nominal, typ, tol, corr, axe, bp, fl, mesure, alpha=None):
    """typ : diametre/lineaire/angle ; corr : passe, suivante, reglage, aucune ; nominal negatif = borne superieure."""
    return dict(nom=nom, nominal=nominal, typ=typ, tol=tol, corr=corr, axe=axe, bp=bp, fl=fl, mesure=mesure, alpha=alpha)


COTES = {
    "T1-D25": cote("Ø25", 25, "diametre", TOL, "passe", "X", 0, "chariot", "ext", LAITON),
    "T1-L15": cote("longueur 15", 15, "lineaire", TOL, "passe", "Z", 0, "dressage", "total", LAITON),
    "T1-A6": cote("alésage Ø6", 6, "diametre", TOL, "passe", "X", 0, "alesage", "int", LAITON),
    "T1-ED": cote("épaulement, diamètre", -25, "diametre", None, "passe", "X", 0, "chariot", "ext", LAITON),
    "T1-EL": cote("épaulement, longueur", -15, "lineaire", None, "passe", "Z", 0, "dressage", "long", LAITON),
    "T1-ER": cote("épaulement, rayon de raccord", None, "lineaire", None, "aucune", "X", 0, None, "long", LAITON),
    "T2-D30": cote("Ø30", 30, "diametre", TOL, "passe", "X", 0, "chariot", "ext", ALU),
    "T2-L25": cote("longueur 25", 25, "lineaire", TOL, "passe", "Z", 0, "dressage", "total", ALU),
    "T2-A8": cote("alésage Ø8", 8, "diametre", TOL, "passe", "X", 0, "alesage", "int", ALU),
    "T2-MD": cote("méplats, distance à l'axe", -15, "lineaire", None, "passe", "Z", 90, "Z90", "plat", ALU),
    "T2-ML": cote("méplats, longueur", -25, "lineaire", None, "passe", "X", 90, "X90", "long", ALU),
    "T2-MA": cote("méplats, position angulaire (µm à r = 15)", -15, "lineaire", None, "passe", "Y", 90, "Y90", "plat", ALU),
    "T2-PD": cote("perçage radial, diamètre", None, "diametre", None, "aucune", "Y", 90, None, "int", ALU),
    "T2-PP": cote("perçage radial, position", -25, "lineaire", None, "suivante", "XY", 90, "Y90", "pos", ALU),
    "T2-PZ": cote("perçage radial, profondeur", -15, "lineaire", None, "passe", "Z", 90, "percage", "pos", ALU),
    "T2b-ANG": cote("perçage oblique, angle 45° (µm sur 10 mm)", None, "angle", None, "suivante", "Y", 90, None, "ang", ALU),
    "T2b-PD": cote("perçage oblique, diamètre", None, "diametre", None, "aucune", "Y", 90, None, "int", ALU),
    "T2b-PP": cote("perçage oblique, position", -25, "lineaire", None, "suivante", "XY", 90, "T45", "pos", ALU),
    "T2b-PZ": cote("perçage oblique, profondeur", -25, "lineaire", None, "passe", "Z", 90, "T45", "pos", ALU),
    "G-COAX1": cote("coaxialité, même serrage (diamétrale)", None, "diametre", None, "aucune", "X", 0, None, "coax"),
    "G-COAX2": cote("coaxialité après reprise (diamétrale)", None, "diametre", None, "reglage", "X", 0, None, "coax"),
    "G-PERP": cote("perpendicularité face/axe (sur 30 mm)", None, "lineaire", None, "reglage", "Z", 0, "dressage", "perp"),
}
# cote : (operation, cle de matrice.csv ; longueur de la surface engendree, mm, pour le reste de forme de geo)
OPERATIONS = {
    "T1-D25": ("tournage_diametre", 15),
    "T1-L15": ("longueur_totale", 25),
    "T1-A6": ("tournage_diametre", 15),
    "T1-ED": ("tournage_diametre", 15),
    "T1-EL": ("tournage_longueur", 25),
    "T1-ER": ("raccord", 0),
    "T2-D30": ("tournage_diametre", 25),
    "T2-L25": ("longueur_totale", 30),
    "T2-A8": ("tournage_diametre", 25),
    "T2-MD": ("fraisage", 25),
    "T2-ML": ("fraisage_lateral", 15),
    "T2-MA": ("fraisage_angulaire", 25),
    "T2-PD": ("percage_diametre", 0),
    "T2-PP": ("percage_position", 15),
    "T2-PZ": ("percage_profondeur", 10),
    "T2b-ANG": ("percage_angle", 0),
    "T2b-PD": ("percage_diametre", 0),
    "T2b-PP": ("percage_position", 15),
    "T2b-PZ": ("percage_profondeur", 10),
    "G-COAX1": ("coaxialite", 0),
    "G-COAX2": ("coaxialite_reprise", 0),
    "G-PERP": ("perpendicularite", 0),
}
ATTENDUES = ("T1-D25 T1-L15 T1-A6 T1-ED T1-EL T1-ER T2-D30 T2-L25 T2-A8 T2-MD T2-ML T2-MA T2-PD T2-PP T2-PZ T2b-ANG "
             "T2b-PD T2b-PP T2b-PZ G-COAX1 G-COAX2 G-PERP").split()


for _k, (_o, _l) in OPERATIONS.items():
    COTES[_k].update(operation=_o, longueur=_l)


# ---------------- completude : rien n'est jamais ajoute a la place de l'auteur ----------------
GENERIQUE = re.compile(r"non concern|sans objet|non applicable|pas applicable|hors sujet|\bidem\b|\bn/?a\b|a justifier|"
                       r"à justifier|\btodo\b|opération ou direction", re.I)


def lire(lignes):
    """Lignes du CSV -> {(cote, terme) : ligne} et doublons. Aucun remplissage."""
    couples, doublons = {}, []
    for r in lignes:
        k = (r["cote"], r["terme"])
        if k in couples:
            doublons.append(k)
        couples[k] = r
    return couples, doublons


def lignes_csv(chemin=ICI/"couples.csv"):
    with open(chemin, newline="") as f:
        lignes = list(csv.DictReader(f))
    for n, r in enumerate(lignes, 2):
        if None in r or None in r.values():
            print(f"TABLE INCOMPLETE\n{chemin} ligne {n} : nombre de colonnes incorrect")
            sys.exit(2)
    return lignes


def manquants(couples, cotes, termes):
    return [(c, t) for c in cotes for t in termes if (c, t) not in couples]


def table(nom):
    return lignes_csv(ICI/nom)


MODELES = [ICI.parent/d/"modele.py" for d in ("comparaison-architectures", "comparaison-equitable")]
ROLES = {k: ("guidage", "transmission", "indexage") for k in ("bp", "bo", "c")}


def liaisons_du_depot(sources=None, interfaces=None):
    """Liaisons et axes trouves par lecture des modeles d'architecture et de interfaces.py, jamais d'une liste d'ici."""
    trouve = set()
    for texte in sources or [f.read_text() for f in MODELES]:
        for n in ast.walk(ast.parse(texte)):
            if not isinstance(n, ast.Call) or getattr(n.func, "attr", getattr(n.func, "id", "")) not in ("guide", "liaison", "paliers", "ressort"):
                continue
            for a in n.args[:2]:
                if isinstance(a, ast.JoinedStr):
                    a = "".join(x.value if isinstance(x, ast.Constant) else "*" for x in a.values)
                elif isinstance(a, ast.Constant):
                    a = a.value
                if isinstance(a, str) and (":" in a or a.startswith("guidage")):
                    trouve.add(("liaison", a))
    I = interfaces or chaine.I.MODULES
    axes = {k[len("course_"):].upper() for k in I["commun"] if k.startswith("course_")}
    axes |= {k for k, x in I["commun"].items() if isinstance(x.v, tuple) and not k.startswith("course_")}      # angles
    axes |= {k.split("_")[0] for k in I["transmissions"] if k.endswith("_rapport")} | {"broche_outil"}
    return trouve | {("axe:"+a, role) for a in axes for role in ROLES.get(a, ("guidage", "transmission"))}


def termes_des_liaisons(lignes=None, depot=None):
    lignes = table("liaisons.csv") if lignes is None else lignes
    depot = liaisons_du_depot() if depot is None else depot
    la = {(r["source"], r["cle"]): r for r in lignes}
    err = [f"liaison {s} / {k} du depot absente de liaisons.csv" for s, k in sorted(depot-set(la))]
    err += [f"liaison {s} / {k} de liaisons.csv introuvable dans le depot" for s, k in sorted(set(la)-depot)]
    err += [f"liaison {s} / {k} : ni terme ni raison" for (s, k), r in la.items() if not r["termes"] and len(r["raison"]) < 25]
    return {t for r in lignes for t in r["termes"].split()}, err


def termes_attendus():
    """Termes derives des liaisons (depot) et des autres composants ; chaque composant doit exister dans sa source."""
    att, err = termes_des_liaisons()
    for r in table("composants.csv"):
        att |= set(r["termes"].split())
        if r["cle"] not in (ICI.parents[1]/r["source"]).read_text():
            err.append(f"composant {r['composant']} : {r['cle']} introuvable dans {r['source']}")
    return att, err


def empreinte(lignes):
    x = sorted((r["cote"], r["terme"], r["justification"].strip()) for r in lignes if r["etat"] == "exclu")
    return hashlib.sha256(repr(x).encode()).hexdigest()


def lire_empreinte():
    return dict(l.split(" : ", 1) for l in (ICI/"exclusions.empreinte").read_text().splitlines() if " : " in l)


def verifier(lignes, cotes=None, termes=None, val=None, res=None):
    cotes, termes = COTES if cotes is None else cotes, TERMES if termes is None else termes
    val, res = val or valeur, res or residu
    couples, doublons = lire(lignes)
    regles = {r["terme"]: r for r in table("termes.csv")}
    matrice = {r["operation"]: r for r in table("matrice.csv")}
    err = [f"{c}/{t} : écrit deux fois" for c, t in doublons]
    attendus, e = termes_attendus()
    err += e
    for nom, s in (("la table TERMES", set(termes)), ("termes.csv", set(regles)), ("couples.csv", {t for _, t in couples})):
        err += [f"terme {t} attendu (liaisons.csv, composants.csv) mais absent de {nom}" for t in sorted(attendus-s)]
        err += [f"terme {t} de {nom} sans composant d'origine" for t in sorted(s-attendus)]
    if sorted(cotes) != sorted(ATTENDUES):
        err.append("liste des cotes différente de la liste attendue")
    err += [f"{c}/{t} : ni chiffré, ni inconnu, ni exclu" for c, t in manquants(couples, cotes, termes)]
    if empreinte(lignes) != lire_empreinte()["sha256"]:
        err.append("exclusions modifiées depuis l'empreinte enregistrée : à relire, puis enregistrer")
    usage = {}
    for (c, t), r in couples.items():
        if c not in cotes or t not in termes or t not in regles:
            err.append(f"{c}/{t} : cote ou terme sans définition")
            continue
        j, etat, cl = (r["justification"] or "").strip(), r["etat"], r["classe"] or ""
        op = matrice[OPERATIONS[c][0]]
        propres = dict(x.split(":") for x in op["classes_propres"].split())
        if len(j) < 25 or len(j.split()) < 5 or GENERIQUE.search(j):
            err.append(f"{c}/{t} : justification vide ou générique")
        usage.setdefault(j.lower(), set()).add(t)
        if etat not in ("chiffre", "inconnu", "exclu"):
            err.append(f"{c}/{t} : état {etat!r} inconnu")
            continue
        if etat == "exclu":
            if cl:
                err.append(f"{c}/{t} : exclu mais classé")
            if t in op["obligatoires"].split():
                err.append(f"{c}/{t} : exclusion interdite pour {op['operation']}")
            continue
        if cl not in propres.get(t, regles[t]["classes"]).split():
            err.append(f"{c}/{t} : classe {cl!r} non permise")
        if etat == "chiffre":
            err += controler_valeur(c, t, cotes[c], cl, regles[t], val, res)
    err += [f"justification partagée par plusieurs termes ({', '.join(sorted(s))}) : générique"
            for s in usage.values() if len(s) > 1]
    return err+chaine.controler_jeux()


def controler_valeur(cid, t, c, cl, regle, val, res):
    """Ordre, bornes physiques (um) et residu plausible. Une valeur en mm sort par le bas, en nm par le haut."""
    try:
        x = val(t, c)
        if not (len(x) == 3 and 0 <= x[0] <= x[1] <= x[2]):
            return [f"{cid}/{t} : triplet non ordonné"]
        if not (float(regle["central_min"]) <= x[1] <= float(regle["central_max"]) and x[2] <= float(regle["haut_max"])):
            return [f"{cid}/{t} : {x[1]:.3g} (haut {x[2]:.3g}) hors bornes physiques, unité à vérifier"]
        if cl == "P":
            y = res(t, c)
            if not (len(y) == 3 and all(0 <= a <= b for a, b in zip(y, x)) and y[1] >= .01*x[1]):
                return [f"{cid}/{t} : résidu {y} incohérent avec {x}"]
    except (KeyError, TypeError, ValueError):
        return [f"{cid}/{t} : chiffré sans valeur calculable"]
    return []


# ---------------- valeurs ----------------
def trois(t):
    b, h = L10[t]
    return b, math.sqrt(b*h), h


def fois(k, x):
    return tuple(k*a for a in x)


def valeur(t, c):
    """(bas, central, haut) en um sur la cote, sans correction (termes M : tels qu'ils arrivent avec elle)."""
    mesure, typ = c["mesure"], c["typ"]
    k = 1.0 if typ == "angle" else sur_cote(1.0, typ)
    if t == "mes":
        return metro.u_budget(mesure)
    if t == "passe":
        return fois(k, PASSE)
    if t == "th_p":
        return tuple(1000*c["alpha"]*abs(c["nominal"])*d for d in DT)
    if t == "hpte":
        r = abs(c["nominal"])/2
        return tuple(2000*(math.hypot(r, d)-r) for d in HPTE_MM)
    if t == "repr":
        return trois(t)                                          # faux-rond total = 2 x excentration = cote diametrale
    if t in JEU:
        if typ == "angle":
            return tuple(chaine.jeu_angle(t, i) for i in range(3))
        if mesure == "perp" and t == "roul":                     # face : jeu axial, plus la bascule sur 30 mm
            return tuple(chaine.jeu_angle(t, i, base=30.0)+chaine.axial(t, i) for i in range(3))
        h = min(15.0, chaine.FACE) if c["bp"] == 90 and c["corr"] == "passe" else chaine.FACE   # meplat a mi-hauteur
        # XY : position dans le plan, chaque terme pris dans sa pire direction (majorant)
        return fois(k, tuple(max(chaine.jeu(t, a, c["bp"], i, h=h) for a in c["axe"]) for i in range(3)))
    if typ == "angle" or (mesure == "perp" and t == "geo"):
        return fois((10.0 if typ == "angle" else 30.0)/BRAS_ANGLE, trois(t))
    if t == "fl":
        return fois(k, FLECHE[c["fl"]])
    if t == "orig":
        return fois(k, ORIGINE["non_refaite"])
    return fois(k, SERR if t == "serr" else REP if t == "rep" else trois(t))


def residu(t, c):
    """Ce qui reste d'un terme P apres correction ; vient d'une grandeur physique, pas d'un gain choisi."""
    k = 1.0 if c["typ"] == "angle" else sur_cote(1.0, c["typ"])
    if t == "fl":
        return tuple(a*b for a, b in zip(valeur(t, c), VAR_EFFORT))
    if t == "th_m":
        return fois(10.0/BRAS_ANGLE if c["typ"] == "angle" else k, fois(TH_UM_K, DERIVE_K))
    if t == "th_p":
        return tuple(1000*c["alpha"]*abs(c["nominal"])*d for d in DT_MES)
    if t == "pas":
        return fois(k, DEMI_PAS)
    if t == "geo":                                               # forme : pente x longueur (diametre : +/- pente x L)
        return tuple(x/BRAS_ANGLE*c["longueur"] for x in trois(t))
    raise KeyError(t)


ZERO = (0.0, 0.0, 0.0)
MAINTIEN = chaine.maintien()


def occurrences(t, c, cl):
    """Apres correction, l'ecart vaut alea(passe B) - alea(passe A mesuree) : deux tirages d'un terme variable.
    fl, th_m, th_p, pas, geo : residu deja defini comme une difference entre les deux passes, une fois.
    Degauchissage (repr) : lu sur etalon avant la coupe, une fois. Majorant pour usure et serrage, en partie communs."""
    lu_sur_piece = c["corr"] in ("passe", "suivante") or c["mesure"] == "perp"
    return 2 if lu_sur_piece and cl in "VC" else 1


def apres(t, c, cl, tenu):
    """tenu : jeux tenus par poids, precharge ou approche unique (condition NON demontree), et prise reglable."""
    x = valeur(t, c)
    if cl == "C":
        return ZERO if tenu and t in MAINTIEN else x             # pas d'effort de maintien publie : pas de credit
    if cl == "K":
        return REGLAGE if tenu else x
    if t == "orig" and cl == "V":
        return ORIGINE["refaite"]                                # refaite a chaque repose ; ne vaut que si elle l'est
    if c["corr"] == "aucune" or cl in "VM":
        return x
    return ZERO if cl == "R" else residu(t, c)


def evaluer(cid, couples):
    c = COTES[cid]
    res = dict(sans=[], tenu=[], libre=[], inc_sans=[], inc_avec=[])
    for t in TERMES:
        r = couples[cid, t]
        cl = r["classe"]
        if r["etat"] == "inconnu":
            res["inc_sans"].append(t)
            if cl != "R" or c["corr"] == "aucune":               # R : constante inconnue, eliminee par la correction
                res["inc_avec"].append(t)
        elif r["etat"] == "chiffre":
            if cl != "M":
                res["sans"].append((t, valeur(t, c)))
            for _ in range(occurrences(t, c, cl)):
                res["tenu"].append((t, apres(t, c, cl, True)))
                res["libre"].append((t, apres(t, c, cl, False)))
    u = metro.u_budget(c["mesure"])
    for cas in ("sans", "tenu", "libre"):
        # U deja dans la somme si la cote est corrigee : on ne la retire pas deux fois pour prononcer un FAIL
        garde = 0.0 if any(t == "mes" for t, _ in res[cas]) else u[0]
        res["v_"+cas] = juger([x for _, x in res[cas]], res["inc_sans" if cas == "sans" else "inc_avec"], TOL, garde, u[2])
        res["s_"+cas] = sommes([x for _, x in res[cas]])
    return res


def sommes(vals):
    """((Q, P) bas, (Q, P) central, (Q, P) haut)."""
    return tuple((quadratique(v[i] for v in vals), pire_cas(v[i] for v in vals)) for i in range(3))


def juger(vals, inconnus, tol, u_bas, u_haut):
    if not vals:
        return "BLOCKED"
    s = sommes(vals)
    if s[0][0] > tol-u_bas:
        return "FAIL"
    if inconnus or s[2][1] > tol-u_haut:
        return "BLOCKED"
    return "PASS"


# ---------------- sorties ----------------
def main(argv):
    lignes = lignes_csv()
    err = verifier(lignes)
    if err:
        print("TABLE INCOMPLETE", *err, sep="\n")
        return 2
    couples, _ = lire(lignes)
    n = {e: sum(r["etat"] == e for r in lignes) for e in ("chiffre", "inconnu", "exclu")}
    print(f"{len(COTES)} cotes x {len(TERMES)} termes = {len(lignes)} couples ecrits : {n}")
    print("Q quadratique / P pire cas, um, valeurs centrales ; [Q bas - P haut]. Aucune mesure.")
    print("tenus : SI tous les efforts de maintien ci-dessous sont demontres et la prise reglable (NON demontre) ; libres : jeux variables, L10 sans precharge.\n")
    print("| Cote | Correction | Sans correction | Corrigée, jeux tenus | Corrigée, jeux libres | Inconnus restants | Si ±50 : sans / tenus / libres | Verdict |")
    print("|---|---|---|---|---|---|---|---|")
    fmt = lambda s: f"{s[1][0]:.0f} / {s[1][1]:.0f} [{s[0][0]:.0f} - {s[2][1]:.0f}]"
    verdicts = []
    for cid, c in COTES.items():
        r = evaluer(cid, couples)
        if c["tol"] is None:
            ver = "BLOCKED (tolérance à accepter)"
        elif r["v_libre"] == r["v_tenu"]:
            ver = r["v_tenu"]
        else:
            ver = f"{r['v_tenu']} si jeux tenus, sinon {r['v_libre']}"
        verdicts.append(ver)
        print(f"| {cid} {c['nom']} | {c['corr']} | {fmt(r['s_sans'])} | {fmt(r['s_tenu'])} | {fmt(r['s_libre'])} | "
              f"{', '.join(r['inc_avec'])} | {r['v_sans']} / {r['v_tenu']} / {r['v_libre']} | {ver} |")
        if "--detail" in argv:
            te, li = dict(r["tenu"]), dict(r["libre"])
            for t, x in r["sans"]+[(t, None) for t in te if t in ("mes", "passe")]:
                f = lambda y: "-" if y is None else "/".join(f"{a:.1f}" for a in y)
                print(f"      {t:6s}{couples[cid, t]['classe']:3s}{f(x):>20s}  tenus {f(te[t]):>18s}  libres {f(li[t]):>18s}  x{occurrences(t, c, couples[cid, t]['classe'])}")
    print("\nPied a coulisse au lieu du micrometre (corrigee, jeux tenus, central Q / P) :")
    for cid in ("T1-D25", "T1-A6", "T2-D30"):
        vals = [x for t, x in evaluer(cid, couples)["tenu"] if t != "mes"]
        u = metro.triplet("MET-0", COTES[cid]["mesure"])
        s = sommes(vals+[u])
        print(f"  {cid} : {s[1][0]:.0f} / {s[1][1]:.0f} ; limite d'acceptation avec ce pied 50 - {u[1]:.0f} = {50-u[1]:.0f}")
    print("\nEffort de maintien a depasser sous 5 N, bas / central / haut (statique ; aucun n'est mesure) :")
    for t, l in MAINTIEN.items():
        for nom, x, u in l:
            print(f"  {t:5s}{nom} : " + (f"{x[1]:.2f}" if x[0] == x[2] else " / ".join(f"{a:.1f}" for a in x))+f" {u}")
    print("\nOrigine d'outil (um, demi-largeur au bec) : "
          + " ; ".join(f"{k} "+"/".join(f"{a:.0f}" for a in x) for k, x in ORIGINE.items()))
    print(f"Exclusions : {empreinte(lignes)[:16]}..., {lire_empreinte()['statut']}")
    if "--ecartes" in argv:
        for r in lignes:
            if r["etat"] == "exclu":
                print(f"  {r['cote']:8s}{r['terme']:7s}{r['justification']}")
    return 1 if "--strict" in argv and any(x != "PASS" for x in verdicts) else 0


def regle_p(lignes, t):
    return any(r["terme"] == t and r["classe"] == "P" and r["etat"] == "chiffre" for r in lignes)


def autotest():
    """Chaque defaut injecte doit etre detecte ; les donnees livrees doivent passer."""
    base = lignes_csv()
    assert not verifier(base), verifier(base)[:3]
    manque = lambda lignes, c, t: any(e.startswith(f"{c}/{t} : ni chiffré") for e in verifier(lignes))
    # 1. terme omis A LA DEFINITION : la ligne n'a jamais existe, pour une cote puis pour toutes
    assert manque([r for r in base if (r["cote"], r["terme"]) != ("T1-D25", "roul")], "T1-D25", "roul")
    sans_roul = [r for r in base if r["terme"] != "roul"]
    assert sum("/roul : ni chiffré" in e for e in verifier(sans_roul)) == len(COTES)
    # chaque couple, un par un : aucun ne peut disparaitre en silence
    couples, _ = lire(base)
    for k in couples:
        assert manquants({q: r for q, r in couples.items() if q != k}, COTES, TERMES) == [k]
    # 2. terme nouveau dans la table, cote retiree ou ajoutee
    assert sum("/nouveau : ni chiffré" in e for e in verifier(base, termes=dict(TERMES, nouveau=("x", "H")))) == len(COTES)
    assert verifier(base, cotes={k: x for k, x in COTES.items() if k != "T1-D25"})
    # 3. justification vide, generique, ou partagee entre deux termes
    def change(c, t, **kw):
        return [dict(r, **kw) if (r["cote"], r["terme"]) == (c, t) else r for r in base]
    for j in ("", "   ", "sans objet", "opération ou direction non concernée par ce terme", "voir plus haut",
              couples["T1-D25", "fr"]["justification"]):
        assert verifier(change("T1-D25", "c", justification=j)), j
    # 4. etats et classes
    assert verifier(change("T1-D25", "flu", etat="chiffre"))                 # inconnu declare chiffre sans valeur
    assert verifier(change("T1-D25", "roul", classe=""))
    assert verifier(change("T1-D25", "fr", classe="R"))
    assert verifier(change("T1-D25", "roul", etat="oubli"))
    assert verifier(base+[base[0]])                                          # doublon
    trouve = lambda err, *mots: any(all(m in e for m in mots) for e in err)
    # B3a. terme retire A LA FOIS de TERMES et du CSV, pour chaque terme
    for t in TERMES:
        assert trouve(verifier([r for r in base if r["terme"] != t], termes={k: x for k, x in TERMES.items() if k != t}),
                      f"terme {t} attendu", "TERMES"), t
    # une liaison, une courroie ou un axe absent echoue ; une liaison ou un axe ajoute au depot aussi
    liens = table("liaisons.csv")
    for r in liens:
        assert trouve(termes_des_liaisons([x for x in liens if x is not r])[1], r["source"], r["cle"], "absente"), r
    sans_bo = [dict(r, termes=" ".join(t for t in r["termes"].split() if t != "cbo")) for r in liens]
    assert trouve(termes_des_liaisons(sans_bo)[1], "axe:bo", "ni terme ni raison")
    textes = [f.read_text() for f in MODELES]
    plus = liaisons_du_depot(textes+['m.liaison("outil:renvoi nouveau", p, a, b)'])
    assert trouve(termes_des_liaisons(depot=plus)[1], "renvoi nouveau", "absente")
    I = chaine.I
    axe = dict(I.MODULES, commun=dict(I.COMMUN, course_w=I.P((0.0, 1.0), "H")))
    assert trouve(termes_des_liaisons(depot=liaisons_du_depot(interfaces=axe))[1], "axe:W", "transmission")
    # B3b. exclusion mensongere, bien redigee : la matrice et l'empreinte la refusent separement
    faux = change("T1-D25", "roul", etat="exclu", classe="", justification="le jeu de la broche pièce ne change pas le diamètre obtenu en tournage")
    assert trouve(verifier(faux), "T1-D25/roul", "exclusion interdite") and trouve(verifier(faux), "empreinte")
    assert trouve(verifier(change("T1-D25", "c", justification="une autre raison assez longue, jamais relue par personne")), "empreinte")
    # B3c. termes variables ou partiels reclasses repetables
    for t in ("fl", "usure", "vib", "flu"):
        assert trouve(verifier(change("T1-D25", t, classe="R")), f"T1-D25/{t}", "non permise"), t
    assert trouve(verifier(change("T1-L15", "repr_z", classe="R")), "non permise")
    assert trouve(verifier(change("T1-D25", "geo", classe="R")), "non permise")
    # B3d. unites fausses, terme par terme : mm au lieu de um, puis nm
    for t in {r["terme"] for r in base if r["etat"] == "chiffre"}:
        for k in (.001, 1000):
            assert trouve(verifier(base, val=lambda u, c: fois(k if u == t else 1, valeur(u, c))), f"/{t} :", "hors bornes"), (t, k)
        if regle_p(base, t):
            assert trouve(verifier(base, res=lambda u, c: fois(.001 if u == t else 1, residu(u, c))), f"/{t} :", "résidu"), t
    # 5. jugement : un inconnu n'est jamais un zero
    assert juger([(0, 0, 1)], ["flu"], 50, 0, 10) == "BLOCKED"
    assert juger([(1, 2, 3)], [], 50, 0, 10) == "PASS" and juger([(60, 60, 60)], [], 50, 0, 10) == "FAIL"
    assert juger([], [], 50, 0, 10) == "BLOCKED"
    assert "flu" in evaluer("T1-D25", couples)["inc_avec"]
    # 6. valeurs recalculees a la main
    d = COTES["T1-D25"]
    assert abs(valeur("roul", d)[1]-77.6) < 1e-6                             # convention de jeu, sur le diametre
    assert valeur("roul", COTES["T1-L15"])[1] > chaine.axial("roul", 1) > 39 # une face prend le jeu axial
    assert abs(valeur("roul", COTES["G-PERP"])[1]-chaine.axial("roul", 1)-12) < 1e-6
    assert abs(valeur("hpte", d)[1]-1000*.05**2/12.5) < 1e-3                 # dh2/R sur le diametre
    assert abs(valeur("th_p", COTES["T2-D30"])[2]-6.9) < 1e-6                # 23e-6 x 30 mm x 10 K
    assert apres("roul", d, "C", True) == ZERO and apres("roul", d, "C", False) == valeur("roul", d)
    # 7. deux tirages apres correction ; conicite ; pas de credit sans effort de maintien publie
    n = [t for t, _ in evaluer("T1-D25", couples)["tenu"]]
    assert n.count("rep") == n.count("usure") == 2 and n.count("fl") == n.count("mes") == 1
    assert [t for t, _ in evaluer("G-COAX1", couples)["tenu"]].count("rep") == 1
    assert abs(residu("geo", d)[1]-math.sqrt(1000)/80*15) < 1e-6
    assert "repr_z" in evaluer("T1-L15", couples)["inc_avec"]
    garde = MAINTIEN.pop("c")
    assert apres("c", COTES["T2-MA"], "C", True) == valeur("c", COTES["T2-MA"])
    MAINTIEN["c"] = garde
    chaine.autotest()
    metro.autotest()
    print("autotest budget : PASS")


if __name__ == "__main__":
    if "--autotest" in sys.argv:
        autotest()
    elif "--empreinte" in sys.argv:
        print(empreinte(lignes_csv()))
    else:
        sys.exit(main(sys.argv[1:]))
