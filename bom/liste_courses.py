#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Produit bom/liste-courses.md depuis besoins.csv, achats-*.csv et l10-nomenclature.csv. Ne compte que les
references au statut commercial VERIFIEE. Code 1 si un identifiant est inconnu ou un cout verifie incoherent."""
import collections, csv, sys
from pathlib import Path
D = Path(__file__).parent


def lire(nom):
    with (D/nom).open(newline="") as f:
        return list(csv.DictReader(f))


def euros(x):
    return f"{x:.2f}".replace(".", ",") + " €"


besoins = {b["id"]: b for b in lire("besoins.csv")}
achats = [dict(a, enseigne=e) for e in ("castorama", "amazon") for a in lire(f"achats-{e}.csv")]
erreurs = [f"identifiant inconnu : {a['id_besoin']}" for a in achats if a["id_besoin"] not in besoins]
ok = [a for a in achats if a["statut_commercial"] == "VERIFIEE" and a["id_besoin"] in besoins]
for a in ok:
    if a["cout_total_eur"] and abs(float(a["cout_total_eur"]) - float(a["prix_ttc_eur"])*float(a["nombre_de_lots"])) > 0.011:
        erreurs.append(f"cout incoherent : {a['id_besoin']}")
    if not a["url_directe"] or not a["vendeur"]:
        erreurs.append(f"VERIFIEE sans URL ou vendeur : {a['id_besoin']}")

L = ["# Liste de courses", "",
     "Produite par [liste_courses.py](liste_courses.py) ; ne pas modifier à la main. **Ce n'est pas un bon de commande.**",
     "Sources : [besoins](besoins.csv), [Castorama](achats-castorama.csv) ([contre-vérification](achats-castorama-revue.md)),",
     "[Amazon](achats-amazon.csv). « Vérifiée » = fiche commerciale seulement : aucune compatibilité n'est prouvée par une",
     "qualification physique. Prix TTC relevés le 2026-12-30, **livraison non vérifiée**.", ""]
couverts = {a["id_besoin"] for a in ok}
sans_ligne = [i for i in besoins if not any(a["id_besoin"] == i for a in achats)]
L += [f"Besoins : {len(besoins)}. Avec au moins une référence vérifiée : {len(couverts)}. Sans : {len(besoins)-len(couverts)}.",
      "**Aucune référence n'est entièrement vérifiée en CAO** ; qualification physique : NOT RUN.",
      f"{len(sans_ligne)} besoins n'ont encore été recherchés sur aucune enseigne.",
      "Amazon.fr interdit aux robots de Claude (`robots.txt`) : aucune fiche ouverte, toutes les lignes Amazon sont BLOQUÉES.", ""]
for titre, filtre in (("Communs, indépendants de l'architecture", lambda a: a["attente_architecture"] != "oui"),
                      ("En attente d'architecture (ne pas acheter)", lambda a: a["attente_architecture"] == "oui")):
    lot = [a for a in ok if filtre(a)]
    L += [f"## {titre}", "", "| Besoin | Module | Désignation | Lots | Coût | Portée |", "|---|---|---|---|---|---|"]
    for a in sorted(lot, key=lambda a: (a["module"], a["id_besoin"])):
        b = besoins[a["id_besoin"]]
        cout = euros(float(a["cout_total_eur"])) if a["cout_total_eur"] else "non chiffré"
        L.append(f"| {a['id_besoin']} | {a['module']} | [{a['designation_exacte'].replace('|', '/')}]({a['url_directe']}) | "
                 f"{a['nombre_de_lots'] or '?'} | {cout} | {b['commun_ou_variante']} |")
    par = collections.defaultdict(float)
    for a in lot:
        par[a["module"]] += float(a["cout_total_eur"] or 0)
    L += ["", "| Module | Sous-total vérifié |", "|---|---|"]
    L += [f"| {m} | {euros(v)} |" for m, v in sorted(par.items())]
    L += [f"| **Total** | **{euros(sum(par.values()))}** |", ""]

nom = lire("l10-nomenclature.csv")
L += ["## Pièces à imprimer (modèle L10, non validé : ne pas lancer)", "", "| Pièce | Qté | Encombrement mm |", "|---|---|---|"]
L += [f"| {p['designation']} | {p['quantite']} | {p['encombrement_mm']} |" for p in nom if p["obtention"] == "imprime"]
L += ["", "## Exceptions non résolues (ni imprimables, ni achetables telles quelles)", "",
      "| Besoin | Module | Caractéristiques |", "|---|---|---|"]
L += [f"| {b['id']} | {b['module']} | {b['caracteristiques_exigees'].replace('|', '/')} |"
      for b in besoins.values() if b["statut"] == "A_FAIRE_USINER"]
manque = sorted((b for b in besoins.values() if b["statut"] == "A_RECHERCHER" and b["id"] not in couverts),
                key=lambda b: (b["module"], b["id"]))
L += ["", "## Besoins communs sans référence vérifiée", "", "| Besoin | Module | Fonction |", "|---|---|---|"]
L += [f"| {b['id']} | {b['module']} | {b['fonction']} |" for b in manque]
L += ["", "Les autres besoins sans référence dépendent de l'architecture : voir [besoins.csv](besoins.csv)."]
(D/"liste-courses.md").write_text("\n".join(L)+"\n")
print(f"{len(ok)} lignes verifiees, {len(couverts)} besoins couverts, {len(manque)} communs manquants ; erreurs {erreurs}")
sys.exit(1 if erreurs else 0)
