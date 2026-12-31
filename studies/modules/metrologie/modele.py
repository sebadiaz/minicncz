#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Incertitude de mesure calculee par principe et par type de cote (um ; angle et perpendicularite : voir TYPES).
u = racine de la somme des carres, U = 2u. Toutes les entrees sont des HYPOTHESES : aucune fiche, aucun etalonnage.
    python3 -B modele.py [--autotest]      code 1 si solutions.csv ne correspond pas au calcul"""
import csv
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1]/"budget-cotes"))
import chaine  # noqa: E402

TOL = 50.0                    # um, exigence finale
QUART = 25.0                  # um, docs/11 : U <= quart de la largeur
TYPES = dict(ext="diametre exterieur 25 a 30", int="alesage 6 a 8", long="longueur entre deux faces visibles", total="longueur totale, une face sur appui", plat="meplat a l'axe",
             pos="position de percage", coax="coaxialite, diametrale", perp="perpendicularite, sur 30 mm",
             ang="angle a 45 deg, um sur 10 mm")
R, N = math.sqrt(3), 1.0      # demi-largeur rectangulaire ; ecart type
ALU = 23e-6


def th(L):                    # ecart de temperature piece/instrument 1, 2, 5 K
    return ("temperature", tuple(1000*ALU*L*d for d in (1, 2, 5)), R)


def corde(D):                 # becs interieurs plats de largeur w dans un alesage D : erreur D - racine(D2 - w2)
    return ("becs plats dans l'alesage", tuple(1000*(D-math.sqrt(D*D-w*w)) for w in (.3, .5, .8)), R)


def fois(k, comp):            # sensibilite k
    return [(n, tuple(k*x for x in val), div) for n, val, div in comp]


PIED = [("erreur maximale du pied", (20, 30, 50), R), ("lecture 0,01", (5, 5, 5), R),
        ("repetabilite, effort, defaut d'Abbe", (5, 10, 20), N), ("zero", (5, 5, 10), R)]
MICRO = [("erreur maximale du micrometre", (2, 4, 8), R), ("lecture", (1, 2, 5), R), ("repetabilite", (1, 2, 4), N),
         ("zero sur etalon", (1, 2, 3), R), ("faces et alignement", (1, 1.5, 3), R)]
PIGES = [("pas entre piges", (5, 5, 10), R), ("diametre de la pige", (1, 2, 4), R), ("appreciation du glissement", (1, 3, 6), N)]
COMP = [("erreur du comparateur, course 0,1 mm", (1, 2, 4), R), ("etalon ou cale", (.5, 1, 3), R),
        ("repetabilite", (1, 2, 4), N), ("tenue du support", (1, 3, 8), R)]
REPRISE = ("reprise de contact des axes", (2, 5, 15), R)      # meme hypothese que le terme rep du budget
PAS = ("pas de vis local, au plus un demi-pas entier", (1, 2.5, 5), R)
ASSISE = ("assise de la face cachee", None, R)              # inconnue : U non calculable
ROT = ("broche tournee a la main, jeu tenu", (1, 3, 10), R)

P = {
    "MET-0": ("pied a coulisse seul", dict(
        ext=PIED+[th(30)], int=PIED+[corde(6), th(8)], long=PIED+[th(15)], total=PIED+[th(25)],
        plat=PIED+fois(.5, PIED)+[th(15)])),
    "MET-1": ("micrometre et piges, piece laissee au mandrin", dict(
        ext=MICRO+[th(30)], int=PIGES+[th(8)], total=MICRO+[("parallelisme des faces", (1, 3, 8), R), th(25)],
        plat=MICRO+fois(.5, MICRO)+[th(15)])),
    "MET-2": ("comparateur sur support fixe et etalon", dict(
        ext=fois(2, COMP+[ROT])+[th(30)], long=COMP+[REPRISE, th(15)], total=COMP+[REPRISE, ASSISE, th(25)], coax=COMP+[ROT], perp=COMP+[ROT])),
    "MET-3": ("contact electrique d'origine et etalon", dict(
        ext=fois(2, [("repetabilite du contact", (2, 5, 15), N), REPRISE, PAS])+[("etalon", (.5, 1, 3), R), th(30)],
        long=[("repetabilite du contact", (2, 5, 15), N), REPRISE, PAS, ("etalon", (.5, 1, 3), R), th(15)],
        plat=[("repetabilite du contact", (2, 5, 15), N), REPRISE, PAS, ("etalon", (.5, 1, 3), R), th(15)])),
    "MET-4": ("broche etalon au mandrin et comparateur dans la tete", dict(
        coax=COMP+[ROT, ("faux-rond de la broche etalon", (1, 3, 8), R)],
        pos=COMP+[REPRISE, PAS, ("faux-rond de la broche etalon", (1, 3, 8), R)])),
    "MET-5": ("piece demontee : marbre, V, cales, comparateur, barre sinus", dict(
        plat=COMP+fois(.5, MICRO)+[("V et marbre", (1, 3, 6), R), th(15)],
        pos=COMP+[("V et marbre", (1, 3, 6), R), ("pige dans le trou", (2, 5, 10), R), th(25)],
        coax=COMP+[("V et marbre", (1, 3, 6), R), ("circularite de l'appui", (1, 3, 8), R)],
        perp=COMP+[("V et marbre", (1, 3, 6), R)],
        ang=fois(.1, COMP)+[("pige inclinee dans 10 mm de trou", (5, 10, 20), R), ("barre sinus de 100 mm", (.5, 1, 2), R)])),
}
# Principe pris par le budget pour chaque type : hypothese de calcul, pas un choix retenu.
POUR_BUDGET = dict(ext="MET-1", int="MET-1", long="MET-2", total="MET-1", plat="MET-1", pos="MET-5", coax="MET-2", perp="MET-2", ang="MET-5")


def U(comp, i):
    """k = 2, composantes independantes ; None si une composante est inconnue (jamais zero)."""
    if not comp:
        raise ValueError("chaine d'incertitude vide")
    if any(val is None for _, val, _ in comp):
        return None
    return 2*math.sqrt(sum((val[i]/d)**2 for _, val, d in comp))


def triplet(pid, typ):
    c = P[pid][1].get(typ)
    if not c:
        return None
    x = tuple(U(c, i) for i in range(3))
    return "INCONNU" if None in x else x


def u_budget(typ):
    return triplet(POUR_BUDGET[typ], typ)


def qualifie(t):
    """Critere docs/11, applique a la valeur haute pour admettre et basse pour ecarter."""
    return "ECARTE" if t[0] > QUART else ("ADMISSIBLE (calcul)" if t[2] <= QUART else "BLOCKED")


def controler_csv(chemin=ICI/"solutions.csv"):
    err, vus = [], set()
    with open(chemin, newline="") as f:
        lignes = list(csv.DictReader(f))
    entete = (ICI.parent/"FORMAT.md").read_text().split("`module,")[1].split("`")[0]
    if not lignes or list(lignes[0]) != ("module,"+entete).split(","):
        return ["colonnes differentes de FORMAT.md"]
    for l in lignes:
        vus.add(l["id"])
        if None in l or any(x is None or not x.strip() for x in l.values()):
            err.append(f"{l['id']} : champ vide ou surnumeraire")
            continue
        if l["id"] not in P:
            continue
        typ = "ext" if "ext" in P[l["id"]][1] else "coax"
        for k, x in zip(("bas", "central", "haut"), triplet(l["id"], typ)):
            if abs(float(l["erreur_piece_um_"+k])-x) > .06:
                err.append(f"{l['id']} : erreur_piece_um_{k} = {l['erreur_piece_um_'+k]}, calcul {x:.1f}")
    return err+[f"{k} absent de solutions.csv" for k in set(P)-vus]


def autotest():
    assert abs(U([("a", (3, 3, 3), 1), ("b", (4, 4, 4), 1)], 0)-10) < 1e-9
    assert abs(corde(6)[1][1]-1000*.25/12) < .1                       # developpement w2/2D
    assert triplet("MET-0", "ext")[0] > QUART                         # meme au mieux, le pied depasse le quart
    assert triplet("MET-0", "int")[1] > triplet("MET-0", "ext")[1]
    assert set(POUR_BUDGET) == set(TYPES) and all(isinstance(u_budget(t), tuple) for t in TYPES)
    assert triplet("MET-2", "total") == "INCONNU"                     # assise inconnue : pas de U
    try:
        U([], 0)
    except ValueError:
        pass
    else:
        raise AssertionError("chaine vide acceptee")
    assert not chaine.controler_jeux()
    print("autotest metrologie : PASS")


def main():
    print("U (k = 2), um, bas / central / haut ; critere U <= 25 ; reste = 50 - U central")
    for pid, (nom, types) in P.items():
        print(f"{pid} {nom}")
        for t, lib in TYPES.items():
            x = triplet(pid, t)
            if isinstance(x, tuple):
                x = f"{x[0]:5.1f} /{x[1]:5.1f} /{x[2]:5.1f}  reste {TOL-x[1]:5.1f}  {qualifie(x)}"
            print(f"   {t:6s}{lib:38s}" + (x or "non applicable"))
    print("Jeu de la broche piece vu par un comparateur a la face, si rien ne le plaque (demi-largeur, radial) : "
          + " / ".join(f"{chaine.jeu('roul', 'X', 0, i):.1f}" for i in range(3)))
    err = controler_csv()
    print("solutions.csv : " + ("conforme au calcul" if not err else "\n".join(err)))
    return 1 if err else 0


if __name__ == "__main__":
    if "--autotest" in sys.argv:
        autotest()
    else:
        sys.exit(main())
