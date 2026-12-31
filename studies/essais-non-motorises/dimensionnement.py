#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Avant essai : incertitude attendue, levier necessaire, nombre de repetitions, masses, predictions. CALCUL SUR HYPOTHESES.
    python3 -B dimensionnement.py            code 1 si un controle echoue (defauts injectes compris)
Composantes du comparateur importees de studies/modules/metrologie/modele.py ; numpy et scipy requis."""
import csv
import math
import re
import sys
from pathlib import Path
from scipy import stats
sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
ETUDES = ICI.parent
sys.path.insert(0, str(ETUDES/"modules"/"guidages-transmissions"))
import geometrie as G  # noqa: E402
import importlib.util  # noqa: E402


def module(nom, chemin):
    s = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


MET = module("met_modele", ETUDES/"modules"/"metrologie"/"modele.py")
import analyse as A  # noqa: E402
import hypotheses as H  # noqa: E402
R3 = math.sqrt(3)
C = {n: v for n, v, _ in MET.COMP}           # H communes : comparateur, etalon, repetabilite, support (bas, central, haut)
COMPARATEUR, REPET, SUPPORT = (C[k] for k in ("erreur du comparateur, course 0,1 mm", "repetabilite", "tenue du support"))
PIVOT = (.2, .5, 1.0)                        # H propre a ce lot, um a la touche : appui du levier ; remplacee par l'essai a blanc
RAPPORT = .02                                # H : rapport du levier connu a 2 %
ALPHA_PLA, D_HAUTEUR, D_T = 70e-6, 5.0, (.5, 1.0, 2.0)   # H : dilatation PLA /K ; 5 mm d'ecart de hauteur ; K sur 24 h
EXTRAPOLE = math.sqrt(2*(2.5**2+1.5**2))     # bruit de l'extrapolation 30-50 N vers zero, deux branches


# S seuil um ; var : lectures combinees (variance) ; n moyennes ; A amplification totale ; geo part due au bras ; facteur 0,5 : demi-ecart
CAS = {
    "GT-T2 hysteresis": dict(S=10, var=1.5, n=10, A=5),
    "GT-T2 saut": dict(S=10, var=2, n=1, A=5),
    "GT-T1 retour a zero": dict(S=10, var=1.5, n=10, A=5),
    "GT-T1 +50/-50 N": dict(S=25, var=2, n=10, A=5),
    "GT-T4 decalage au serrage": dict(S=10, var=4, n=1, A=5),
    "GT-T5 goupille": dict(S=10, var=2, n=1, A=5),
    "GT-T4 glissement 24 h": dict(S=5, var=2, n=1, A=25, geo=5, rapport=.06, derive=True),
    "E1 repose": dict(S=20, var=2, n=1, A=5),
    "PP-T1 fleche 5 N": dict(S=5, var=2, n=10, A=5, facteur=.5),
}


def U(c, i, amp=None):
    """U (k = 2), um, au point de la piece ; niveau i ; amp = 1 : comparateur direct, sans levier."""
    a = amp or c["A"]
    f = c.get("facteur", 1.0)
    s = (f*COMPARATEUR[i]/R3/a)**2+(f*SUPPORT[i]/R3/a)**2+c["var"]*(f*REPET[i]/a)**2/c["n"]+(c.get("rapport", RAPPORT)*c["S"]/2)**2
    geo = 1 if amp else c.get("geo", 1)      # bras de 400 lu pour un point a 80 : 5 ; s'ajoute au levier de 5
    if a > geo:
        s += (f*PIVOT[i]/R3/geo)**2
    if c.get("derive"):
        s += (1000*ALPHA_PLA*D_HAUTEUR*D_T[i]/R3/geo)**2
    return 2*math.sqrt(s)


def p_pass(S, u, mu, sigma, n):
    """Probabilite de conclure PASS : moyenne + t95.s/racine(n) + U <= S, pour une vraie valeur mu."""
    return float(stats.nct.cdf(-stats.t.ppf(.95, n-1), n-1, (mu-(S-u))*math.sqrt(n)/sigma))


def n_mini(S, u, mu, sigma, but=.9):
    return next((n for n in range(3, 101) if p_pass(S, u, mu, sigma, n) >= but), None)


def sigma_max(S, u, mu, n, but=.9):
    b, h = 1e-6, S
    for _ in range(60):
        m = (b+h)/2
        b, h = (m, h) if p_pass(S, u, mu, m, n) >= but else (b, m)
    return b


def sigma_etendue(R, n, p):
    """Ecart type d'une loi normale pour que l'etendue de n poses soit <= R avec la probabilite p."""
    return R/float(stats.studentized_range.ppf(p, n, 1e6))


def couverture(n, part=.9):
    """Confiance que l'etendue de n poses contienne au moins `part` des poses futures (loi quelconque)."""
    return 1-n*part**(n-1)+(n-1)*part**n


def masse(F):
    return 1000*F/A.G0


def controle_materiel(lignes):
    """Articles connus, prix INCONNU, chaque essai servi."""
    d, bom = [], ETUDES.parent/"bom"
    connus = {l[k] for f, k in (("amazon-a-verifier.csv", "id_article"), ("besoins.csv", "id"))
              for l in csv.DictReader((bom/f).open(newline="", encoding="utf-8"))}
    for l in lignes:
        d += [f"{l['id']} : {x} absent de la BOM" for x in re.findall(r"\b[AB]\d{3}\b", l["reference_bom"]) if x not in connus]
        if l["prix_eur"] != "INCONNU" or not all((v or "").strip() for v in l.values()):
            d.append(f"{l['id']} : prix sans fiche ou champ vide")
        if not set(l["essais"].split(";")) <= set(A.ESSAIS):
            d.append(f"{l['id']} : essai inconnu")
        if l["noyau_T2_T1"] == "oui" and not {"GT-T1", "GT-T2"} & set(l["essais"].split(";")):
            d.append(f"{l['id']} : hors du noyau")
    return d


def main():
    err = []
    print("CALCUL SUR HYPOTHESES. U (k = 2), um ; critere U <= seuil/4")
    print(f"{'grandeur':28}{'S':>4}{'S/4':>6}   direct bas/central/haut     retenu bas/central/haut   x")
    for nom, c in CAS.items():
        d, r = [U(c, i, 1) for i in range(3)], [U(c, i) for i in range(3)]
        print(f"{nom:28}{c['S']:4}{c['S']/4:6.2f}   "+" / ".join(f"{x:5.2f}" for x in d)+"      "+" / ".join(f"{x:5.2f}" for x in r)
              + f"   {c['A']}   haut {'tenu' if r[2] <= c['S']/4 else 'NON TENU : essai a blanc decisif'}")
        if r[1] > c["S"]/4:
            err.append(f"{nom} : U central {r[1]:.2f} > {c['S']/4}")
    if all(U(c, 1, 1) <= c["S"]/4 for c in CAS.values()):       # defaut injecte : le controle doit voir le montage direct
        err.append("le montage direct devrait echouer")
    c = CAS["GT-T4 glissement 24 h"]
    print("glissement, U bas/central/haut : a 80 mm sans levier "+" / ".join(f"{U(c, i, 1):.1f}" for i in range(3))
          + " ; bras de 400 seul "+" / ".join(f"{U({**c, 'A': 5}, i):.1f}" for i in range(3)))

    print("\nMoyennes : vraie valeur S/2, puissance 90 %, risque 5 %")
    for nom, c in CAS.items():
        if c["n"] == 1:
            continue
        S, u = c["S"], U(c, 1)
        t = [n_mini(S, u, S/2, S*k) for k in (.1, .2, .3, .4)]
        print(f"{nom:28}n mini pour s = S/10, S/5, 0,3 S, 0,4 S : {t} ; avec n = 10, s admissible {sigma_max(S, u, S/2, 10):.1f} um ;"
              f" vraie valeur 1,2 S acceptee a tort : {p_pass(S, u, 1.2*S, S/5, 10):.1e}")
        if t[1] is None or t[1] > A.N_CYCLES:
            err.append(f"{nom} : {A.N_CYCLES} cycles insuffisants")
    print("\nEtendues : ecart type de pose accepte / refuse 9 fois sur 10 ; couverture de 90 % des poses futures")
    for nom, S, n in (("GT-T5 goupille", 10, 10), ("GT-T4 decalage au serrage", 10, 10), ("E1 repose", 20, 20)):
        u = U(CAS[nom], 1)
        print(f"{nom:28}n {n} : PASS si s <= {sigma_etendue(S-u, n, .9):.1f} ; FAIL si s >= {sigma_etendue(S+u, n, .1):.1f} um ; confiance {100*couverture(n):.0f} %")
    print(f"   3 series de 10 : etendue commune, confiance {100*couverture(30):.0f} % ; 38 poses pour {100*couverture(38):.0f} %")
    c = CAS["GT-T4 glissement 24 h"]
    m = c["S"]-U(c, 1)
    for mu in (2.5, 5.0):
        print(f"glissement, 3 essais tous <= {m:.1f} um : vraie valeur {mu} um, s 0,5 um -> PASS {stats.norm.cdf((m-mu)/.5)**3:.2g}")
    print(f"   3 succes sur 3 prouvent seulement un taux de succes >= {100*.05**(1/3):.0f} % (confiance 95 %)")

    print("\nMasses (g = 9,81)")
    for F in (5, 10, 18, 20, 22.5, 30, 32.5, 36, 40, 50, 60):
        print(f"   {F:5} N : {masse(F):5.0f} g")
    for k, Mt in (("Bo", 1.8), ("Bp", 2.6)):
        f = Mt/.08
        prevu = {p[5] for p in A.plan("GT-T4-T5") if p[2] == k}
        print(f"   {k} : {Mt} N.m a 80 mm = {f:.1f} N, {masse(f):.0f} g ; serrage du disque R43 (rayon 38) >= {Mt*1000/(H.FREIN['mu']*38*2):.0f} N")
        if prevu != {f}:
            err.append(f"charge du plan {prevu} pour {f} N")

    print("\nPredictions (a comparer APRES mesure)")
    x = G.Chariot(90, 90, (0, 0, 182), (0, 0, 12))
    for J, k, n in zip(H.JEU["patin"], (63, 40, 20), ("bas", "central", "haut")):
        j, raide = 2*x.jeu(J)[1], x.raideur(k)[1]
        cc = j+100/raide
        print(f"   GT-T1 {n:8}: jeu commun {J} mm -> {j:.0f} um crete a crete ; raideur {raide:.1f} N/um ; +50/-50 N {cc:.0f} um, sans jeu {100/raide:.0f} um")
    lim = .01/(2*x.jeu(.001)[1])
    print(f"   GT-T1 : 10 um crete a crete correspondent a {1000*lim:.1f} um de jeu par patin")
    print("   GT-T2 : ecrou simple 50 a 300 um (H commune) ; double ecrou : saut attendu au-dela de 40 N moins frottement")
    print("   PP-T1 : PB1 3 / 6,8 / 35 um (module porte-piece) : FAIL attendu au central ; E1 : etendue centrale 2 x 10,3 = 21 um : zone grise attendue")
    I = math.pi*30**4/64
    print(f"   PP-T1 : flexion propre de l'arbre Ø30 a 84,5 mm sous 5 N : {5*84.5**3/3/210e3/I*1000:.2f} um (comptee dans la fleche, prudent)")
    print(f"   GT-T2 : allongement de la vis Tr8 sur 40 mm sous 60 N : {60*40/(210e3*math.pi*5.5**2/4)*1000:.2f} um")
    e, larg, L = .1, 10.0, 5.0               # lame de clinquant du levier
    print(f"   levier : lame acier 0,1 x 10 x 5 mm, {210e3*larg*e**3/12/L*(.1/20):.2f} N.mm et {210e3*e/2*(.1/20)/L:.0f} MPa pour 0,1 mm a la touche")

    mat = list(csv.DictReader((ICI/"materiel-minimal.csv").open(newline="", encoding="utf-8")))
    err += controle_materiel(mat)
    assert all(controle_materiel([{**mat[0], k: v}]) for k, v in (("prix_eur", "12"), ("reference_bom", "A999"), ("essais", "X")))
    print(f"\nmateriel : {len(mat)} lignes, {sum(l['noyau_T2_T1'] == 'oui' for l in mat)} pour GT-T2 et GT-T1, "
          f"{sum(l['reference_bom'] == 'AUCUNE' for l in mat)} absentes de la BOM")
    if any(abs(stats.t.ppf(.95, i+1)-t) > .001 for i, t in enumerate(A.T95)):
        err.append("table T95 fausse")
    print("\n"+("controles : PASS" if not err else "ECHEC\n"+"\n".join(err)))
    return bool(err)


if __name__ == "__main__":
    sys.exit(main())
