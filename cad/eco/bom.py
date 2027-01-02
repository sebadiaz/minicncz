# SPDX-License-Identifier: GPL-3.0-only
"""Liste de courses et coûts tirés du modèle. Prix : V = fiche Castorama ouverte, E = extrait non vérifié, H = hypothèse.
python3 bom.py  (écrit ACHATS.md)"""
import json
import math
import os
import modele as M

ICI = os.path.dirname(os.path.abspath(__file__))
C = "https://www.castorama.fr/"
URL = {
    "tube": C+"tube-carre-acier-verni-25-x-25-mm-2-m/3232630205358_CAFR.prd",
    "m8": C+"tige-filetee-brillante-zinguee-diametre-8-mm-x-1-m/3663602754442_CAFR.prd",
    "m10": C+"tige-filetee-brillante-zinguee-diametre-10-mm-x-1-m/3663602754459_CAFR.prd",
    "m12": C+"tige-filetee-brillante-zinguee-diametre-12-mm-x-1-m/3663602754466_CAFR.prd",
    "cp": C+"panneau-contreplaque-de-feuillus-81-x-40-5-cm-ep-18-mm-vendu-au-panneau-/3663602840718_CAFR.prd",
    "visserie": C+"500-boulons-tete-hexagonale-avec-ecrous-et-rondelles-assortiment/3663602756385_CAFR.prd",
    "petg": "https://www.amazon.fr/dp/B084S3Q5WW", "608": "https://www.amazon.fr/dp/B0DS9B74W6",
    "6001": "https://www.amazon.fr/dp/B08CRMX2PB", "nema": "https://www.amazon.fr/dp/B07KZL4XCL",
    "alim": "https://www.amazon.fr/dp/B0816LK4H2", "broche": "https://www.amazon.fr/dp/B07VLF63LX",
    "au": "https://www.amazon.fr/dp/B079QY57LN",
}


def debit(longueurs, barre, trait=2):
    """Nombre de barres : les plus longues d'abord, première barre où la coupe tient."""
    barres = []
    for l in sorted(longueurs, reverse=True):
        assert l <= barre
        for b in barres:
            if sum(b)+trait*len(b)+l <= barre:
                b.append(l)
                break
        else:
            barres.append([l])
    return barres


def quantites():
    _, achats = M.construire()
    q = {}
    for a in achats:
        q.setdefault(a["art"], []).append(a["long"])
    return q


def postes():
    q = quantites()
    imp = json.load(open(os.path.join(ICI, "impression.json")))
    tubes = debit([round(x) for x in q["tube 25x25x1,5"]], 2000)
    tiges = {d: debit([round(x) for x in q["tige filetée M%d" % d]], 1000) for d in (8, 10, 12)}
    v1 = [("Tube carré 25×25×1,5, barre 2 m", len(tubes), 21.90, "V", "tube"),
          ("Tige filetée M8, 1 m (axes de galets)", len(tiges[8]), 2.99, "V", "m8"),
          ("Tige filetée M10, 1 m (vis, haubans)", len(tiges[10]), 3.49, "V", "m10"),
          ("Tige filetée M12, 1 m (pivots)", len(tiges[12]), 4.49, "V", "m12"),
          ("Contreplaqué 18 mm, 81 × 40,5 cm", len(q["contreplaqué 18 mm 81 x 40,5"]), 23.90, "V", "cp"),
          ("Assortiment boulons M6/M8/M10, 500 pièces", 1, 40.90, "V", "visserie"),
          ("Visserie M5 longue et vis à bois", 1, 15.00, "H", None),
          ("Roulements 608ZZ, lot de 50 (%d utilisés)" % len(q["roulement 608ZZ"]), 1, 16.99, "E", "608"),
          ("Roulements 6001, lot de 10 (%d utilisés)" % len(q["roulement 6001"]), 1, 11.83, "E", "6001"),
          ("Roulements 6000 pour les vis (%d utilisés)" % len(q["roulement 6000"]), 1, 10.00, "H", None),
          ("PETG, bobine 1 kg (%.1f kg calculés + rebuts)" % imp["kg"], math.ceil(imp["kg"]*1.3), 16.99, "E", "petg")]
    moteur = [("Moteurs NEMA17, lot de 5 (3 utilisés)", 1, 47.00, "E", "nema"), ("Carte GRBL 3 axes et pilotes", 1, 40.00, "H", None),
              ("Alimentation 24 V", 1, 25.98, "E", "alim"), ("Accouplements, fins de course, câbles", 1, 30.00, "H", None),
              ("Arrêt d'urgence en boîtier", 1, 18.29, "E", "au")]
    v2 = [("Broche 500 W avec alimentation et support", 1, 159.99, "E", "broche"), ("Carter transparent et ses fixations", 1, 60.00, "H", None),
          ("Aspiration (raccord sur aspirateur existant)", 1, 20.00, "H", None), ("Écrous antijeu, ressorts", 1, 10.00, "H", None),
          ("Lunettes et protections", 1, 15.00, "H", None), ("PETG pour supports moteurs", 1, 16.99, "E", "petg")]
    v3 = [("Rails linéaires (6 rails, patins)", 1, 180.00, "H", None), ("Vis à billes 1204 et écrous (3)", 1, 110.00, "H", None),
          ("Plats et équerres acier de renfort", 4, 18.90, "V", None), ("Broche plus puissante, à la place (supplément)", 1, 80.00, "H", None),
          ("Carter fermé, capteur de porte, arrêt de sécurité", 1, 90.00, "H", None)]
    return v1, moteur, v2, v3, tubes, tiges


def total(l):
    return sum(n*p for _, n, p, _, _ in l)


def main():
    v1, mot, v2, v3, tubes, tiges = postes()
    t1 = total(v1)
    tm = t1+total(mot)
    t2 = tm+total(v2)
    t3 = t2+total(v3)
    out = ["# Liste de courses et coûts (générée par bom.py, ne pas éditer)", "",
           "Relevé du 2027-01-02. **V** : fiche Castorama ouverte (stock non vérifié). **E** : extrait de recherche Amazon, prix et "
           "expéditeur **non vérifiés** : à contrôler à la main, aucune ligne E ne doit entrer dans un panier sans cela. **H** : hypothèse. Hors port. "
           "**Aucun achat sans accord et relecture qualifiée.**", ""]
    for titre, l in (("V1 : maquette à la main", v1), ("Ajout : motorisation XYZ, stylet (pas de broche)", mot), ("Ajout V2 : usinage de matières tendres", v2), ("Ajout V3 : renforts (NON DESSINÉ, ordre de grandeur)", v3)):
        out += ["## "+titre, "", "| Poste | Qté | Prix | Total | Statut |", "|---|---:|---:|---:|---|"]
        for n, q, p, s, u in l:
            out.append("| %s | %d | %.2f | %.2f | %s |" % ("[%s](%s)" % (n, URL[u]) if u else n, q, p, n and q*p, s))
        out += ["| **Total** | | | **%.0f €** | |" % total(l), ""]
    part = lambda ls: 100*sum(n*p for l in ls for _, n, p, s, _ in l if s == "V")/sum(total(l) for l in ls)
    out += ["## Cumul et budgets", "", "| Niveau | Cumul | Dont prix V | Tient dans |", "|---|---:|---:|---|",
            "| V1 maquette | %.0f € | %.0f %% | 500 € |" % (t1, part([v1])),
            "| V1 motorisée, sans broche | %.0f € | %.0f %% | %s |" % (tm, part([v1, mot]), "500 €" if tm <= 500 else "800 €"),
            "| V2 | %.0f € | %.0f %% | 800 € |" % (t2, part([v1, mot, v2])),
            "| V3 | %.0f € | %.0f %% | %s |" % (t3, part([v1, mot, v2, v3]), "1 200 €" if t3 <= 1200 else "au-delà de 1 200 €"), "",
            "**Totaux incomplets** : manquent le port, les écrous et rondelles M12, les yeux et embouts des bielles et des haubans (non dessinés), les supports de moteurs et toute retenue indépendante.", "",
            "Non compris : imprimante, électricité, outils (scie à métaux, perceuse, lime, équerre, comparateur).", "",
            "## Débit (trait de scie 2 mm)", ""]
    out += ["- Tube barre %d : %s" % (i+1, " + ".join(str(x) for x in b)) for i, b in enumerate(tubes)]
    for d, bs in tiges.items():
        out += ["- M%d barre %d : %s" % (d, i+1, " + ".join(str(x) for x in b)) for i, b in enumerate(bs)]
    open(os.path.join(ICI, "ACHATS.md"), "w").write("\n".join(out)+"\n")
    return t1, tm, t2, t3


if __name__ == "__main__":
    print(main())
