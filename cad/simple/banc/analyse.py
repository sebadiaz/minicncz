#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Fiche de controle de l'axe manuel.
    python3 banc/analyse.py banc/fiche.csv    code 0 PASS, 1 FAIL, 3 incomplet (NOT RUN)
    python3 banc/analyse.py --vide            recree une fiche vierge (refuse d'ecraser des lectures)
    python3 banc/analyse.py --autotest        donnees synthetiques, rien n'est ecrit
Lectures en micrometres. Seuils PROPOSES : ils jugent une maquette, pas une precision d'usinage."""
import csv
import statistics as st
import sys
from pathlib import Path
FICHE = Path(__file__).resolve().parent/"fiche.csv"
COL = ["essai", "position_mm", "repetition", "condition", "lecture_um", "remarque"]
SEUIL = dict(jeu=50, jeu_dispersion=50, repetabilite=50, deplacement=50, equerrage=100, rectitude=100, rigidite=60, retour=20)
U = 10          # um, un pas du comparateur 0,01 mm : jamais mieux que cela ; optimiste pour une difference de deux lectures
CHARGES = (0, 500, 1000, 2000, 1000, 500, 0)      # grammes, bras de 100 mm


def plan():
    L = [("jeu", p, r, c) for p in (20, 58, 97) for r in range(1, 6) for c in ("vers+", "vers-")]
    L += [("repetabilite", 58, r, "vers+") for r in range(1, 11)]
    L += [("deplacement", p, k, f"{k-1} tours") for p in (10, 50, 90) for k in range(1, 6)]     # 0 a 4 tours, 2 mm par tour
    L += [("rectitude", p, 1, "regle") for p in range(0, 101, 10)]
    L += [("equerrage", p, r, "equerre") for r in (1, 2) for p in (0, 60)]
    L += [("rigidite", 58, r, f"{k}:{g}g") for r in (1, 2, 3) for k, g in enumerate(CHARGES)]
    return L


def calcule(R):
    v = lambda e, **k: [r["lecture_um"] for r in R if r["essai"] == e and all(str(r[a]) == str(b) for a, b in k.items())]
    pente = lambda x, y: (sum((a-st.mean(x))*(b-st.mean(y)) for a, b in zip(x, y))/sum((a-st.mean(x))**2 for a in x))
    # jamais de moyenne ici : une seule inversion ratee doit se voir. Pire paire (meme position, meme repetition), puis etendue des paires a une position
    paires = {p: [v("jeu", position_mm=p, repetition=r, condition="vers+")[0]-v("jeu", position_mm=p, repetition=r, condition="vers-")[0] for r in range(1, 6)] for p in (20, 58, 97)}
    d = {"jeu": max(abs(e) for L in paires.values() for e in L), "jeu_dispersion": max(max(L)-min(L) for L in paires.values())}
    t = v("repetabilite")
    d["repetabilite"] = max(t)-min(t)
    # ecart entre deplacement lu et 2 mm par tour, depuis le premier point de chaque serie
    d["deplacement"] = max(abs(v("deplacement", position_mm=p, repetition=k)[0]-v("deplacement", position_mm=p, repetition=1)[0]-2000*(k-1)) for p in (10, 50, 90) for k in range(2, 6))
    x = list(range(0, 101, 10))
    y = [v("rectitude", position_mm=p)[0] for p in x]
    a = pente(x, y)
    e = [b-a*c for b, c in zip(y, x)]
    d["rectitude"] = max(e)-min(e)
    # retournement de l'equerre : moitie de la difference = defaut de l'axe, ramene a 100 mm
    p = [v("equerrage", repetition=r, position_mm=60)[0]-v("equerrage", repetition=r, position_mm=0)[0] for r in (1, 2)]
    d["equerrage"] = abs(p[0]-p[1])/2*100/60
    f = [[v("rigidite", repetition=r, condition=f"{k}:{g}g")[0] for k, g in enumerate(CHARGES)] for r in (1, 2, 3)]
    d["rigidite"] = max(abs(s[3]-(s[0]+s[6])/2) for s in f)
    d["retour"] = max(abs(s[6]-s[0]) for s in f)
    return d


def verdict(d):
    pire = 0
    for k, s in SEUIL.items():
        r = "PASS" if d[k]+U <= s else "FAIL" if d[k]-U > s else "INDETERMINE"
        pire = max(pire, r != "PASS")
        print(f"{k:13} {d[k]:6.0f} um, +-{U}   seuil propose {s:4}   {r}")
    return pire


def lire(p):
    R, vide = [], 0
    for r in csv.DictReader(open(p)):
        if not r["lecture_um"].strip():
            vide += 1
            continue
        r["lecture_um"] = float(r["lecture_um"].replace(",", "."))
        R.append(r)
    return R, vide


def synthese(jeu=20, raide=20, pas=5, inversions=None):
    R = []
    for e, p, n, c in plan():
        x = {"jeu": jeu if c == "vers+" else 0, "repetabilite": n % 3*5, "rectitude": 0.4*p, "equerrage": p*(0.5 if n == 1 else 0.1)}.get(e, 0)
        if e == "jeu" and inversions and p == 58:                    # cinq ecarts imposes a une seule position
            x = inversions[n-1] if c == "vers+" else 0
        if e == "deplacement":
            x = 2000*(n-1)+pas*(n-1)
        if e == "rigidite":
            x = raide*int(c.split(":")[1][:-1])/2000
        R.append(dict(essai=e, position_mm=p, repetition=n, condition=c, lecture_um=float(x)))
    return R


def main():
    a = sys.argv[1:] or [str(FICHE)]
    if a[0] == "--autotest":
        d = calcule(synthese())
        assert abs(d["jeu"]-20) < 1e-6 and abs(d["rigidite"]-20) < 1e-6 and d["rectitude"] < 1e-6 and abs(d["equerrage"]-20/60*50*1.2/1) < 1e-6, d
        assert verdict(d) == 0 and verdict(calcule(synthese(jeu=120))) == 1 and verdict(calcule(synthese(raide=200))) == 1 and verdict(calcule(synthese(pas=40))) == 1
        assert abs(d["deplacement"]-20) < 1e-6
        # une inversion a 150 um parmi quatre a zero : la moyenne (30 um) la cachait
        for cas in ([150, 0, 0, 0, 0], [0, 0, -150, 0, 0]):
            d = calcule(synthese(jeu=0, inversions=cas))
            assert d["jeu"] == 150 and d["jeu_dispersion"] == 150 and verdict(d) == 1, d
        d = calcule(synthese(jeu=0, inversions=[35, -35, 35, -35, 0]))     # chaque paire est bonne, la dispersion non
        assert d["jeu"] == 35 and d["jeu_dispersion"] == 70 and verdict(d) == 1, d
        d = calcule(synthese(jeu=0, inversions=[30, 32, 28, 30, 31]))
        assert verdict(d) == 0, d
        print("autotest PASS (donnees synthetiques)")
        return 0
    if a[0] == "--vide":
        if FICHE.exists() and lire(FICHE)[0]:
            sys.exit("la fiche contient des lectures : rien n'est efface")
        with FICHE.open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([COL, *[[*x, "", ""] for x in plan()]])
        return 0
    R, vide = lire(a[0])
    if vide or len(R) != len(plan()):
        print(f"NOT RUN : {len(R)} lectures sur {len(plan())}")
        return 3
    return verdict(calcule(R))


if __name__ == "__main__":
    sys.exit(main())
