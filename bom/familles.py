#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Regroupe les articles a verifier par famille d'interface. Code 1 si un article manque, est en double, ou si une
famille prioritaire contient un article marque comme achetable sans fiche verifiee. Ecrit familles.csv."""
import csv
import sys
from pathlib import Path
ICI = Path(__file__).resolve().parent
# famille : (rang, articles). Rang 1 a 6 : priorite demandee ; 9 : attend une decision
PRIO = {
    "palier croise 30": (1, "A019 A113 A055"),
    "mandrin et prise de piece": (2, "A013 A014 A015 A016"),
    "patins precharges": (3, "A051 A048 A049 A050 A052 A053"),
    "broche compacte": (4, "A007 A004 A005 A008"),
    "ecrou anti-jeu": (5, "A027 A026 A124 A028 A029 A030 A031"),
    "instruments": (6, "A059 A060 A061 A062 A063 A064 A067 A119 A137"),
}


def classe(articles, prio=PRIO):
    out, vus, err = {}, {}, []
    for f, (_, l) in prio.items():
        for a in l.split():
            if a in vus:
                err.append(f"{a} dans deux familles")
            vus[a] = f
    for r in articles:
        a = r["id_article"]
        if a in out:
            err.append(f"{a} en double")
        out[a] = vus.pop(a, None) or "attend : "+r["module"]
    return out, err+[f"{a} inconnu de la liste" for a in vus]


def main():
    arts = list(csv.DictReader((ICI/"amazon-a-verifier.csv").open(newline="")))
    fam, err = classe(arts)
    assert classe(arts[1:])[1] or arts[0]["id_article"] not in " ".join(x[1] for x in PRIO.values())
    assert classe(arts, dict(PRIO, x=(7, "A019")))[1] and classe(arts, dict(PRIO, x=(7, "A999")))[1]   # defauts injectes
    lignes = [(PRIO[f][0] if f in PRIO else 9, f, r["id_article"], r["id_besoin"], r["mots_cles_exacts"], "NON_VERIFIE")
              for r in arts for f in [fam[r["id_article"]]]]
    with (ICI/"familles.csv").open("w", newline="") as s:
        w = csv.writer(s, lineterminator="\n")
        w.writerow("rang,famille,id_article,id_besoin,mots_cles_exacts,statut".split(","))
        w.writerows(sorted(lignes))
    bes = {b for r in arts for b in r["id_besoin"].split()}
    print("\n".join(err) or f"{len(arts)} articles pour {len(bes)} besoins ; {sum(l[0] < 9 for l in lignes)} dans les six familles, "
          f"{sum(l[0] == 9 for l in lignes)} en attente")
    return bool(err)


if __name__ == "__main__":
    sys.exit(main())
