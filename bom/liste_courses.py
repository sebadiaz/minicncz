#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Produit bom/liste-courses.md depuis besoins.csv, classement.csv, achats-*.csv et l10-nomenclature.csv. Ne compte que
les references au statut commercial VERIFIEE. Code 1 si un identifiant est inconnu, un besoin mal classe ou un cout verifie
incoherent, ou si une ligne Amazon VERIFIEE ne repose pas sur une fiche relue et intacte (importer_fiches.py)."""
import collections, csv, sys
from pathlib import Path
from importer_fiches import amazon, asin, controler_fiches
D = Path(__file__).parent


def lire(nom):
    with (D/nom).open(newline="") as f:
        return list(csv.DictReader(f))


def euros(x):
    return f"{x:.2f}".replace(".", ",") + " €"


CLASSES = {"OUTIL_EVENTUELLEMENT_POSSEDE": "Outil à se procurer", "COMMUN_MACHINE": "Composant commun de la machine",
           "PROPRE_ARCHITECTURE": "Propre à une architecture (L10)", "PROTECTION": "Protection", "CONSOMMABLE": "Consommable"}
besoins = {b["id"]: b for b in lire("besoins.csv")}
achats = [dict(a, enseigne=e) for e in ("castorama", "amazon") for a in lire(f"achats-{e}.csv")]
erreurs = [f"identifiant inconnu : {a['id_besoin']}" for a in achats if a["id_besoin"] not in besoins]
lignes_classe = lire("classement.csv")
classe = {c["id_besoin"]: c for c in lignes_classe}
if len(classe) != len(lignes_classe) or set(classe) != set(besoins):
    sys.exit(f"classement.csv : doublon, ou besoins manquants / inconnus {sorted(set(classe) ^ set(besoins))}")
mauvais = [i for i, c in classe.items() if c["classe"] not in CLASSES or c["dans_cout_machine"] not in ("oui", "non") or not c["raison"]]
if mauvais:
    sys.exit(f"classement.csv : lignes invalides {mauvais}")
ok = [a for a in achats if a["statut_commercial"] == "VERIFIEE" and a["id_besoin"] in besoins]
fiches, defauts = controler_fiches(D)
erreurs += [f"fiche Amazon {e}" for e in defauts]


def prouvee(a):
    """Ligne Amazon egale a une fiche relue : meme besoin, produit, prix et vendeur, expedition par Amazon."""
    return any(asin(a["url_directe"]) == asin(f["url"]) and a["id_besoin"] in f["id_besoin"].split() and amazon(a["expediteur"])
               and amazon(f["expediteur"]) and a["vendeur"] == f["vendeur"] and a["prix_ttc_eur"]
               and float(a["prix_ttc_eur"]) == float(f["prix_ttc_eur"]) for f in fiches.values())


sans_preuve = [a for a in ok if a["enseigne"] == "amazon" and not prouvee(a)]
erreurs += [f"ligne Amazon VERIFIEE sans fiche relue valide : {a['id_besoin']}" for a in sans_preuve]
ok = [a for a in ok if a not in sans_preuve]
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
chiffres = {a["id_besoin"] for a in ok if a["cout_total_eur"]}
machine = [i for i, c in classe.items() if c["dans_cout_machine"] == "oui"]
fait = [i for i in machine if i in chiffres]


def somme(k, attente):
    return sum(float(a["cout_total_eur"] or 0) for a in ok
               if classe[a["id_besoin"]]["classe"] == k and (a["attente_architecture"] == "oui") == attente)


def total(dans, attente):
    v = sum(float(a["cout_total_eur"] or 0) for a in ok
            if classe[a["id_besoin"]]["dans_cout_machine"] == dans and (a["attente_architecture"] == "oui") == attente)
    return euros(v) if v else "non chiffré"


L += ["## Coût de la machine", "",
      f"**Coût de la machine : {'INCONNU' if len(fait) < len(machine) else 'composants tous chiffrés, livraison exclue'}.** "
      f"Composants de la machine chiffrés : **{len(fait)} / {len(machine)}** besoins ([classement](classement.csv), "
      "colonne `dans_cout_machine`).", "",
      "L'outillage général, les protections personnelles et les consommables (hors filament) **ne sont jamais le coût de la machine** ;",
      "leurs totaux restent séparés. Le mainteneur ne possède aucun de ces outils (2026-12-30) : ils s'ajoutent au budget du projet.", "",
      "| Total séparé | Hors attente | En attente d'architecture |", "|---|---|---|",
      f"| Hors machine : outillage, protections personnelles, consommables | {total('non', False)} | {total('non', True)} |",
      f"| Composants de la machine (partiel) | {total('oui', False)} | {total('oui', True)} |", ""]
L += ["Le pied à coulisse (B098) sert aux contrôles généraux ; il ne qualifie pas à lui seul une cote à ±0,05 mm.", "",
      "| Classe | Besoins | Dont chiffrés | Sous-total hors attente | Sous-total en attente d'architecture |", "|---|---|---|---|---|"]
for k, nom_classe in CLASSES.items():
    ids = [i for i, c in classe.items() if c["classe"] == k]
    n = sum(i in chiffres for i in ids)
    L.append(f"| {nom_classe} | {len(ids)} | {n} | " + " | ".join(euros(somme(k, x)) if somme(k, x) else "non chiffré" for x in (False, True)) + " |")
L += ["", "Un sous-total ne couvre que les besoins chiffrés de la ligne ; livraison exclue. Protections intégrées à la machine",
      "(arrêt d'urgence, enceinte…) : comptées dans ses composants. Lunettes, bouchons, extincteur : non.",
      "Fiches Amazon à relever à la main : [amazon-a-verifier.csv](amazon-a-verifier.csv), puis [importer_fiches.py](importer_fiches.py).", ""]
for titre, filtre in (("Hors attente d'architecture : outillage, consommables, protections", lambda a: a["attente_architecture"] != "oui"),
                      ("En attente d'architecture (ne pas acheter)", lambda a: a["attente_architecture"] == "oui")):
    lot = [a for a in ok if filtre(a)]
    L += [f"## {titre}", "", "| Besoin | Module | Classe | Désignation | Lots | Coût |", "|---|---|---|---|---|---|"]
    for a in sorted(lot, key=lambda a: (a["module"], a["id_besoin"])):
        b = besoins[a["id_besoin"]]
        cout = euros(float(a["cout_total_eur"])) if a["cout_total_eur"] else "non chiffré"
        L.append(f"| {a['id_besoin']} | {a['module']} | {CLASSES[classe[b['id']]['classe']]} | [{a['designation_exacte'].replace('|', '/')}]({a['url_directe']}) | "
                 f"{a['nombre_de_lots'] or '?'} | {cout} |")
    par = collections.defaultdict(float)
    for a in lot:
        par[a["module"]] += float(a["cout_total_eur"] or 0)
    L += ["", "| Module | Sous-total vérifié |", "|---|---|"]
    L += [f"| {m} | {euros(v)} |" for m, v in sorted(par.items())]
    for nom_total, dans in (("hors machine", "non"), ("composants de la machine", "oui")):
        v = sum(float(a["cout_total_eur"] or 0) for a in lot if classe[a["id_besoin"]]["dans_cout_machine"] == dans)
        L.append(f"| **Total {nom_total}** | **{euros(v) if v else 'non chiffré'}** |")
    L.append("")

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
