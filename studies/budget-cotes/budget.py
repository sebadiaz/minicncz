#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Budget d'erreur par cote finie des pieces temoins (docs/11), chaine L10. Aucune valeur n'est mesuree.
Unites : um, demi-largeur, sur la cote ecrite (effet radial x 2 sur un diametre). Angle : um sur 10 mm.
Donnees : couples.csv (un etat ecrit par couple cote-terme), chaine.py (jeux), ../modules/metrologie/modele.py (U).

    budget.py             table ; 0 = table complete (PAS une acceptation), 2 = table incomplete
    budget.py --strict    1 tant qu'une cote n'est pas PASS
    budget.py --detail    chaque terme de chaque cote, avant et apres correction
    budget.py --ecartes   exclusions et leur justification
    budget.py --autotest  defauts injectes"""
import csv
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
JEU = ("vis", "pvis", "pat", "roul", "rbp", "rbo", "rout", "c")

# id : (libelle, statut). H = hypothese.
TERMES = {
    "fl": ("fleche sous 5 N", "simulation sur H"), "vis": ("jeu vis-ecrou", "calcul sur H"),
    "pvis": ("jeu axial des paliers de vis", "calcul sur H"),
    "pat": ("jeu des patins, bascule comprise", "calcul sur H"), "roul": ("jeu des paliers de broche piece", "calcul sur H"),
    "rbp": ("jeu des paliers Bp", "calcul sur H"), "rbo": ("jeu des paliers Bo", "calcul sur H"),
    "rout": ("jeu des paliers de broche outil", "calcul sur H"), "c": ("jeu de courroie C", "calcul sur H"),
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
L10 = dict(th_m=(20, 100), fr=(10, 50), geo=(20, 50), grav=(17, 17), pas=(5, 50), orig=(10, 50), r_out=(5, 25),
           usure=(2, 10), bav=(2, 10), repr=(50, 100))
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
    "T1-L15": cote("longueur 15", 15, "lineaire", TOL, "passe", "Z", 0, "dressage", "long", LAITON),
    "T1-A6": cote("alésage Ø6", 6, "diametre", TOL, "passe", "X", 0, "alesage", "int", LAITON),
    "T1-ED": cote("épaulement, diamètre", -25, "diametre", None, "passe", "X", 0, "chariot", "ext", LAITON),
    "T1-EL": cote("épaulement, longueur", -15, "lineaire", None, "passe", "Z", 0, "dressage", "long", LAITON),
    "T1-ER": cote("épaulement, rayon de raccord", None, "lineaire", None, "aucune", "X", 0, None, "long", LAITON),
    "T2-D30": cote("Ø30", 30, "diametre", TOL, "passe", "X", 0, "chariot", "ext", ALU),
    "T2-L25": cote("longueur 25", 25, "lineaire", TOL, "passe", "Z", 0, "dressage", "long", ALU),
    "T2-A8": cote("alésage Ø8", 8, "diametre", TOL, "passe", "X", 0, "alesage", "int", ALU),
    "T2-MD": cote("méplats, distance à l'axe", -15, "lineaire", None, "passe", "Z", 90, "Z90", "plat", ALU),
    "T2-ML": cote("méplats, longueur", -25, "lineaire", None, "passe", "X", 90, "X90", "long", ALU),
    "T2-MA": cote("méplats, position angulaire (µm à r = 15)", -15, "lineaire", None, "passe", "Y", 90, "Y90", "plat", ALU),
    "T2-PD": cote("perçage radial, diamètre", None, "diametre", None, "aucune", "Y", 90, None, "int", ALU),
    "T2-PP": cote("perçage radial, position", -25, "lineaire", None, "suivante", "Y", 90, "Y90", "pos", ALU),
    "T2-PZ": cote("perçage radial, profondeur", -15, "lineaire", None, "passe", "Z", 90, "percage", "pos", ALU),
    "T2b-ANG": cote("perçage oblique, angle 45° (µm sur 10 mm)", None, "angle", None, "suivante", "Y", 90, None, "ang", ALU),
    "T2b-PD": cote("perçage oblique, diamètre", None, "diametre", None, "aucune", "Y", 90, None, "int", ALU),
    "T2b-PP": cote("perçage oblique, position", -25, "lineaire", None, "suivante", "Y", 90, "T45", "pos", ALU),
    "T2b-PZ": cote("perçage oblique, profondeur", -25, "lineaire", None, "passe", "Z", 90, "T45", "pos", ALU),
    "G-COAX1": cote("coaxialité, même serrage (diamétrale)", None, "diametre", None, "aucune", "X", 0, None, "coax"),
    "G-COAX2": cote("coaxialité après reprise (diamétrale)", None, "diametre", None, "reglage", "X", 0, None, "coax"),
    "G-PERP": cote("perpendicularité face/axe (sur 30 mm)", None, "lineaire", None, "reglage", "Z", 0, "dressage", "perp"),
}
ATTENDUES = ("T1-D25 T1-L15 T1-A6 T1-ED T1-EL T1-ER T2-D30 T2-L25 T2-A8 T2-MD T2-ML T2-MA T2-PD T2-PP T2-PZ T2b-ANG "
             "T2b-PD T2b-PP T2b-PZ G-COAX1 G-COAX2 G-PERP").split()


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
        return list(csv.DictReader(f))


def manquants(couples, cotes, termes):
    return [(c, t) for c in cotes for t in termes if (c, t) not in couples]


def verifier(lignes, cotes=None, termes=None):
    cotes, termes = COTES if cotes is None else cotes, TERMES if termes is None else termes
    couples, doublons = lire(lignes)
    err = [f"{c}/{t} : écrit deux fois" for c, t in doublons]
    if sorted(cotes) != sorted(ATTENDUES):
        err.append("liste des cotes différente de la liste attendue")
    err += [f"{c}/{t} : ni chiffré, ni inconnu, ni exclu" for c, t in manquants(couples, cotes, termes)]
    usage = {}
    for (c, t), r in couples.items():
        if c not in cotes or t not in termes:
            err.append(f"{c}/{t} : cote ou terme sans définition")
            continue
        j, etat, cl = (r["justification"] or "").strip(), r["etat"], r["classe"] or ""
        if len(j) < 25 or len(j.split()) < 5 or GENERIQUE.search(j):
            err.append(f"{c}/{t} : justification vide ou générique")
        usage.setdefault(j.lower(), set()).add(t)
        if etat not in ("chiffre", "inconnu", "exclu"):
            err.append(f"{c}/{t} : état {etat!r} inconnu")
        elif etat == "exclu" and cl:
            err.append(f"{c}/{t} : exclu mais classé")
        elif etat != "exclu" and cl not in CLASSES:
            err.append(f"{c}/{t} : classe de répétabilité absente")
        elif etat != "exclu" and (cl == "C") != (t in JEU):
            err.append(f"{c}/{t} : la classe C est celle des jeux, et d'eux seuls")
        elif etat == "chiffre":
            try:
                x = valeur(t, cotes[c])
                assert len(x) == 3 and 0 <= x[0] <= x[1] <= x[2] and x[2] > 0
                if cl == "P":
                    y = residu(t, cotes[c])
                    assert len(y) == 3 and all(0 <= a <= b for a, b in zip(y, x))
            except (KeyError, TypeError, ValueError, AssertionError):
                err.append(f"{c}/{t} : chiffré sans valeur calculable")
    err += [f"justification partagée par plusieurs termes ({', '.join(sorted(s))}) : générique"
            for s in usage.values() if len(s) > 1]
    return err+chaine.controler_jeux()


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
        return trois(t)                                          # deja diametral
    if t in JEU:
        if typ == "angle":
            return tuple(chaine.jeu_angle(t, i) for i in range(3))
        if mesure == "perp" and t == "roul":                     # face : jeu axial, plus la bascule sur 30 mm
            return tuple(chaine.jeu_angle(t, i, base=30.0)+chaine.axial(t, i) for i in range(3))
        h = min(15.0, chaine.FACE) if c["bp"] == 90 and c["corr"] == "passe" else chaine.FACE   # meplat a mi-hauteur
        return fois(k, tuple(chaine.jeu(t, c["axe"], c["bp"], i, h=h) for i in range(3)))
    if typ == "angle" or (mesure == "perp" and t == "geo"):
        return fois((10.0 if typ == "angle" else 30.0)/BRAS_ANGLE, trois(t))
    if t == "fl":
        return fois(k, FLECHE[c["fl"]])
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
    raise KeyError(t)


ZERO = (0.0, 0.0, 0.0)


def apres(t, c, cl, tenu):
    """tenu : jeux tenus par poids, precharge ou approche unique (condition NON demontree), et prise reglable."""
    x = valeur(t, c)
    if cl == "C":
        return ZERO if tenu else x
    if cl == "K":
        return REGLAGE if tenu else x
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
    print("tenus : jeux tenus et prise reglable (conditions NON demontrees) ; libres : jeux variables, L10 sans precharge.\n")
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
                print(f"      {t:6s}{couples[cid, t]['classe']:3s}{f(x):>20s}  tenus {f(te[t]):>18s}  libres {f(li[t]):>18s}")
    print("\nPied a coulisse au lieu du micrometre (corrigee, jeux tenus, central Q / P) :")
    for cid in ("T1-D25", "T1-A6", "T2-D30"):
        vals = [x for t, x in evaluer(cid, couples)["tenu"] if t != "mes"]
        u = metro.triplet("MET-0", COTES[cid]["mesure"])
        s = sommes(vals+[u])
        print(f"  {cid} : {s[1][0]:.0f} / {s[1][1]:.0f} ; limite d'acceptation avec ce pied 50 - {u[1]:.0f} = {50-u[1]:.0f}")
    print("\nEffort minimal qui garde chaque jeu plaque sous 5 N (statique, sans frottement ; a comparer a une mesure) :")
    for nom, x in chaine.seuils():
        print(f"  {nom} : {x:.1f} N ({x/chaine.G:.2f} kg)")
    if "--ecartes" in argv:
        for r in lignes:
            if r["etat"] == "exclu":
                print(f"  {r['cote']:8s}{r['terme']:7s}{r['justification']}")
    return 1 if "--strict" in argv and any(x != "PASS" for x in verdicts) else 0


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
    assert verifier(change("T1-D25", "roul", classe="V"))                    # un jeu porte la condition C
    assert verifier(change("T1-D25", "fr", classe="R"))
    assert verifier(change("T1-D25", "roul", etat="oubli"))
    assert verifier(base+[base[0]])                                          # doublon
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
    chaine.autotest()
    metro.autotest()
    print("autotest budget : PASS")


if __name__ == "__main__":
    if "--autotest" in sys.argv:
        autotest()
    else:
        sys.exit(main(sys.argv[1:]))
