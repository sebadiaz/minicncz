#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Lot L3, nez de broche. Importe le modele du module porte-piece (equilibre des roulements, berceau EF, mors) sans le refaire.
SIMULATION sur HYPOTHESES ; X = extrait de moteur de recherche, page NON ouverte (sources.csv). mm, N, um.
  python3 -B modele.py             calcule, controle, compare les CSV (code 1 si defaut)
  python3 -B modele.py --ecrire    regenere erreurs.csv et empilements.csv
  python3 -B modele.py --defauts   injecte des defauts : chacun doit etre refuse"""
import csv
import importlib.util
import io
import math
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("porte_piece", ICI.parent/"porte-piece/modele.py")
M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)

F = M.EFFORTS[0]                       # 5 N
CAS = ("bas", "central", "haut")
DEMI_TOL = 25.0                        # um au rayon, pour +/-0,05 sur un diametre (ADR-004, provisoire)
# jeu radial total du RB3010, mm : (mini, milieu, maxi) de la classe
CLASSES = {
    "sans jeu -8/0": (-.008, -.004, 0.0),       # X GMT GSRB3010-UU-S1 ; X revendeur RB3010UUCC0
    "ordinaire 0/15": (0.0, .0075, .015),       # X catalogue de fabricant chinois, ligne de Ø primitif 18-30 : PAS celle du RB3010 (41,5)
    "ordinaire 0/24": (0.0, .012, .024),        # X GMT GSRB3010-UU-C1, donne equivalent au RB3010UUC0
    "large 15/35": (.015, .025, .035),          # X meme ligne 18-30 du catalogue chinois
}
ALESAGE = (-.010, 0.0)                 # X GMT (RB3010) ; H pour le 6806, classe normale
ARBRES = {"h6": (-.013, 0.0), "g6": (-.020, -.007), "h5": (-.009, 0.0)}      # ISO 286, Ø18-30 : usuel, norme non relue
CART = dict(D=57.15, L=76.2, trou=10.3, fin=(0.0, .0051, .0076))             # X Sherline ; jeu axial de reglage
CART_Z = ((-62.0, 60.0), (-70.0, 55.0), (-85.0, 45.0))                       # H : palier avant, entraxe (cotes internes inconnues)
M.BILLES["6004"] = dict(dm=31.0, D=6.35, Z=9, b=12.0)                        # X forum : 6004ZZ ; billes H


def ajustement(cl):
    """Jeu total bague / arbre : (mini, milieu, maxi), 0 si serre."""
    a, b = ALESAGE, ARBRES[cl]
    return tuple(max(0.0, x) for x in (a[0]-b[1], sum(a)/2-sum(b)/2, a[1]-b[0]))


def ligne(rlt, berc, arbre, ajust, i):
    t = (rlt, berc, arbre, ajust, F*M.mors(i))
    return (*t, sum(t[:4]), sum(t))


def deux_paliers(cas, i, arbre="h6"):
    z1, z0, d, di, ef = {"PB1": M.SOL["PB1"], "PB3": M.SOL["PB3"]}[cas][1:3]+M.SOL[cas][4:7]
    return ligne(M.broche(cas, i).ecart(F), F*M.berceau(ef, i), F*M.souplesse_arbre(z1, z0, d, di),
                 M.J.demi(ajustement(arbre)[i])*(M.FACE-z1)/(z1-z0), i)


def croise(jeu, i):
    return ligne(M.Croise("RB3010", M.SOL["PB10"][1], jeu).ecart(F), F*M.berceau("RB3010", i), F*M.souplesse_arbre(-61.0, None, 30, 0), 0.0, i)


def cartouche(i, ef):
    z1, L = CART_Z[i]; jr = M.JEU[i]
    cale = M.Rlt("6004", jr).jeu_axial()-CART["fin"][i]                      # reglage par ecrou, corps metal : cote rigide
    b = M.Broche("6004", z1, z1-L, jr, "rigide", cale=cale)
    return ligne(b.ecart(F), ef*M.E_PLA[1]/M.E_PLA[2-i], F*M.souplesse_arbre(z1, z1-L, 20.0, CART["trou"]), 0.0, i), b


def ef_cartouche():
    with open(ICI/"ef_cartouche.csv", encoding="utf-8") as f:
        r = list(csv.DictReader(f))
    v = [float(x["face_um_5N_x"]) for x in r if x["cas"] == "cartouche"]
    assert len(v) == 3 and max(v)/min(v) < 1.03, "EF cartouche non convergee"
    assert abs(float(r[0]["face_um_5N_x"])/M.EF[("RB3010", "bp")]-1) < .01, "temoin EF RB3010 non retrouve"
    return max(v)


# empilement axial : (piece, epaisseur) a partir du dos du mandrin (-50, cote L10) ; H sauf mention
EMPILEMENTS = {
    "PB3T": [("disque avant", 5.0), ("bague de calage Ø30/34 (absente du module)", 1.0), ("6806 avant", 7.0), ("poulie", 17.0),
             ("frein", 15.0), ("epaulements et reste", 8.0), ("6806 arriere", 7.0), ("ressort", 2.0), ("plaque", 4.0), ("tete de vis", 3.3)],
    "PB10T": [("disque avant", 5.0), ("bague de calage Ø30/34", 1.0), ("RB3010", 10.0), ("degagement de la bride", 6.0), ("bague fendue = frein", 15.0),
              ("poulie", 17.0), ("reste, pour garder l'arbre de 57", 8.0), ("plaque de secours", 4.0), ("tete de vis", 3.3)],
    "NB1": [("nez, collerette", 5.0), ("corps", CART["L"]), ("poulie arriere (largeur H)", 15.0)],
}


def fond(nom):
    return -50.0-sum(e for _, e in EMPILEMENTS[nom])


def calcul(jeux=None, arbre="h6"):
    ef, R = ef_cartouche(), {}
    R["PB1"] = [deux_paliers("PB1", i, arbre) for i in range(3)]
    R["PB3"] = [deux_paliers("PB3", i, arbre) for i in range(3)]
    R["PB3T arbre h6"] = R["PB3"]
    R["PB3T arbre g6"] = [deux_paliers("PB3", i, "g6") for i in range(3)]
    for c, j in (jeux or CLASSES).items():
        R["PB10 "+c] = [croise(j[i], i) for i in range(3)]
    R["NB1 cartouche"] = [cartouche(i, ef)[0] for i in range(3)]
    return R


def tables(R):
    a = io.StringIO(); w = csv.writer(a, lineterminator="\n")
    w.writerow("id,cas,roulements_jeu_compris,berceau_EF,arbre,ajustement_bague,mors_H,avant_mors_um,total_um,sous_25um".split(","))
    for n, t in R.items():
        for i, x in enumerate(t):
            w.writerow([n, CAS[i], *(f"{v:.2f}" for v in x[:5]), f"{x[5]:.1f}", f"{x[6]:.1f}", "oui" if x[6] <= DEMI_TOL else "NON"])
    b = io.StringIO(); w = csv.writer(b, lineterminator="\n"); w.writerow(["id", "piece", "epaisseur_mm", "z_bas_mm"])
    for n, t in EMPILEMENTS.items():
        z = -50.0
        for p, e in t:
            z -= e; w.writerow([n, p, f"{e:.1f}", f"{z:.1f}"])
    return {"erreurs.csv": a.getvalue(), "empilements.csv": b.getvalue()}


def zero(f, a, b):
    for _ in range(50):
        m = (a+b)/2; a, b = (m, b) if f(m) < 0 else (a, m)
    return a


def controles(R, sources, pieces):
    ok = []
    c = lambda t, x: (ok.append(bool(x)), print(f"   {'ok ' if x else 'NON'} {t}"))
    with open(ICI.parent/"porte-piece/erreurs_totales.csv", encoding="utf-8") as f:
        ref = {(x["id"], i): float(x["total"]) for x, i in ((x, ("favorable", "central", "defavorable").index(x["cas"])) for x in csv.DictReader(f) if x["effort_N"] == "5")}
    c("PB1 et PB3 : totaux identiques a porte-piece/erreurs_totales.csv (0,06 um)", all(abs(R[n][i][6]-ref[n, i]) < .06 for n in ("PB1", "PB3") for i in range(3)))
    c("PB10 au jeu commun : total identique au module", all(abs(croise(M.JEU[i], i)[6]-ref["PB10", i]) < .06 for i in range(3)))
    c("bas <= central <= haut pour chaque solution", all(t[0][6] <= t[1][6] <= t[2][6] for t in R.values()))
    e = [M.Croise("RB3010", -61.0, j).ecart(F) for j in (-.008, 0.0, .005, .015, .035)]
    c("rouleaux croises : l'ecart croit avec le jeu", e == sorted(e))
    b = cartouche(1, ef_cartouche())[1]; ax = b.axial(.05)
    c(f"cartouche : debattement axial {ax:.2f} um pour la moitie de 5,1 um (10 %)", abs(ax/2.55-1) < .10)
    c("classe sans jeu : jamais de jeu positif", max(CLASSES["sans jeu -8/0"]) <= 0)
    url = {s["id"]: s for s in sources}
    c("sources : adresse, date, statut ; aucune amazon.fr", all(s["url"].startswith("https://") and s["date"] == "2026-12-30" and "amazon." not in s["url"]
                                                              and s["statut"] in ("EXTRAIT", "HOTE_REFUSE") for s in sources))
    c("un prix n'existe qu'avec une source, et reste « extrait » ; sinon INCONNU", all((p["repere_extrait"] == "INCONNU") == (p["source"] == "AUCUNE") and
      all(q in url for q in p["source"].split(";") if q != "AUCUNE") for p in pieces))
    c("cout verifie INCONNU partout (aucune page ouverte)", all(p["cout_verifie_eur"] == "INCONNU" for p in pieces))
    c("chaque exception a l'impression a une raison", all(p["imprimee"] == "oui" or len(p["raison_exception"]) > 8 for p in pieces))
    return all(ok)


def lire(nom):
    with open(ICI/nom, encoding="utf-8") as f:
        r = list(csv.DictReader(f))
    assert r and all(None not in x and all(v not in (None, "") for v in x.values()) for x in r), f"{nom} : champ vide"
    return r


def main():
    R, S, P = calcul(), lire("sources.csv"), lire("pieces.csv")
    print("== Erreur radiale a la face sous 5 N, um : bas / central / haut (a comparer a 25)")
    for n, t in R.items():
        print(f"   {n:22s} avant mors " + " / ".join(f"{x[5]:.1f}" for x in t)+"   TOTAL "+" / ".join(f"{x[6]:.1f}" for x in t))
    f = lambda j, i, k: croise(j, i)[k]
    print("== PB10 : jeu radial maximal admissible")
    print(f"   pour egaler PB3 central avant mors ({R['PB3'][1][5]:.1f}) : {1000*zero(lambda j: f(j, 1, 5)-R['PB3'][1][5], 0, .03):.1f} um")
    print(f"   pour rester sous 25 um au total, autres termes centraux : {1000*zero(lambda j: f(j, 1, 6)-25, 0, .03):.1f} um ; termes hauts : deja {f(0.0, 2, 6):.1f} um a jeu nul")
    b = M.Croise("RB3010", -61.0, .015)
    pl = (b.face(F, [(40.0, -89.0)])-b.face(-F, [(40.0, -89.0)]))/2
    print(f"   jeu 15 um plaque par 40 N de courroie (H) a -89 : {pl:.1f} um dans le plan de la courroie, contre {b.ecart(F):.1f} sans ; moment 5 N {5*86} contre {40*28} N.mm")
    print(f"   axial, jeu 15 / 24 um : +/-{M.Croise('RB3010', -61.0, .015).axial(F):.1f} / {M.Croise('RB3010', -61.0, .024).axial(F):.1f} um a 5 N ; sans jeu {M.Croise('RB3010', -61.0, 0.0).axial(F):.2f}")
    print(f"   vitesse a la graisse : 80000 (X THK) / 41,5 = {80000/41.5:.0f} tr/min, besoin 1300")
    g = 28.03                                                                   # berceau L10 defavorable, porte-piece
    print(f"   si le bridage PLA perd le benefice EF (berceau L10, {g} um) : PB10 sans jeu, haut, avant mors {R['PB10 sans jeu -8/0'][2][0]+g+.04:.1f} contre PB3 {R['PB3'][2][5]:.1f}")
    print("== Ajustement bague interieure / arbre Ø30, jeu total um : mini / milieu / maxi")
    for k in ARBRES:
        print(f"   {k} : " + " / ".join(f"{1000*x:.1f}" for x in ajustement(k)))
    print("== Fond de l'empilement (limite -120, contact CAO vers -130)")
    for n in EMPILEMENTS:
        print(f"   {n:6s} {fond(n):.1f} : {'tient' if fond(n) >= M.FOND-1e-9 else 'DEPASSE de %.1f' % (M.FOND-fond(n))}")
    print("== Bout d'arbre taraude : regle lue en extrait (3,5.M+4) par bout, comparee a la longueur 57 de PB3T")
    for a, z in ((8, 8), (8, 6), (6, 6)):
        q = 3.5*(a+z)+8
        print(f"   M{a} / M{z} : {q:.0f} mm, {'trop long' if q > 57 else 'tient'}{' (limite)' if q == 57 else ''}")
    Fi, d = 8000.0, 30.0                                                         # H : tension d'une M8 a tete fraisee
    mo = 20*(M.FACE+55)+0.8*9.81*25
    print(f"   liaison disque / arbre, M8 a {Fi:.0f} N (H) : decolle a {Fi*d/8/1000:.0f} N.m pour {mo/1000:.1f} N.m (20 N de coupe + mandrin 0,8 kg) ;"
          f" glisse a {M.MU*Fi*d/3/1000:.0f} N.m pour {20*15/1000:.1f} N.m. Statique seulement : ni choc, ni desserrage, ni fatigue")
    print(f"   PB10T : serrage axial de la bague interieure pour ne pas basculer, 4.M/D, marge 3 : {3*4*(20*86+0.8*9.81*36)/32:.0f} N a 20 N de coupe")
    print(f"   perpendicularite 0,03 (X Misumi) sur Ø30 : {0.03/30*(M.FACE+55)*1000:.0f} um a la face ; ne compte qu'a la reprise")
    print(f"== Unite a arbre creux : 200 tr/min (X), besoin 500 a 1300 ; axe rotatif 4:1 ou 6:1 : moteur a {500*4} ... {1300*6} tr/min")
    n = {}
    for p in P:
        n.setdefault(p["solution"], []).append(p)
    print("== Pieces : lignes, exceptions a l'impression, lignes sans aucun repere de prix")
    for k, v in n.items():
        print(f"   {k:7s} {len(v)} lignes, {sum(p['imprimee'] != 'oui' for p in v)} exceptions, {sum(p['repere_extrait'] == 'INCONNU' for p in v)} sans repere ; cout complet INCONNU")
    print("== Controles internes (pas une validation physique)")
    if not controles(R, S, P):
        return 1
    for nom, t in tables(R).items():
        if "--ecrire" in sys.argv:
            (ICI/nom).write_text(t, encoding="utf-8")
        if not (ICI/nom).is_file() or (ICI/nom).read_text(encoding="utf-8") != t:
            print(f"   NON {nom} differe du calcul"); return 1
        print(f"   ok  {nom} identique au calcul")
    return 0


def defauts():
    """Chaque defaut injecte doit faire echouer au moins un controle."""
    import contextlib
    S, P, bon = lire("sources.csv"), lire("pieces.csv"), True

    def essai(nom, R, s, p):
        nonlocal bon
        with contextlib.redirect_stdout(io.StringIO()):
            refuse = not controles(R, s, p)
        bon &= refuse; print(f"   {'ok ' if refuse else 'NON'} refuse : {nom}")
    R = calcul()
    essai("prix sans source", R, S, [dict(P[0], repere_extrait="12 EUR", source="AUCUNE")]+P[1:])
    essai("cout declare verifie sans page ouverte", R, S, [dict(P[0], cout_verifie_eur="100")]+P[1:])
    essai("source amazon", R, [dict(S[0], url="https://www.amazon.fr/x")]+S[1:], P)
    essai("etiquettes bas et haut inversees", {k: t[::-1] for k, t in R.items()}, S, P)
    essai("exception non justifiee", R, S, [dict(P[0], imprimee="non", raison_exception="-")]+P[1:])
    CLASSES["sans jeu -8/0"] = (-.008, -.004, .004)
    essai("classe « sans jeu » avec jeu positif", R, S, P); CLASSES["sans jeu -8/0"] = (-.008, -.004, 0.0)
    ARBRES["h6"] = (-.030, 0.0)
    essai("tolerance h6 fausse", calcul(), S, P); ARBRES["h6"] = (-.013, 0.0)
    return 0 if bon else 1


if __name__ == "__main__":
    sys.exit(defauts() if "--defauts" in sys.argv else main())
