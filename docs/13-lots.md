# Lots de travail par module

> **En pause** depuis l'[ADR-005](../decisions/ADR-005-machine-simple-abs.md). Rendus : L3, L7, L8. Interrompus : L1, L2, L4, L6. L5 non commencé.

Date : 2026-12-30. Critères écrits **avant** les calculs ; toute modification est datée en bas. Cadre : [ADR-004](../decisions/ADR-004-tolerances-angles-convergence.md),
[conventions](../studies/conventions/README.md), [impression](10-impression-fdm.md). Un lot bloqué n'arrête pas les autres.

| Lot | Objectif | Contrôles | Critère de décision |
|---|---|---|---|
| L1 [berceau](../studies/modules/berceau/README.md) | topologies imprimables à masse, encombrement et efforts égaux | convergence de maillage, console analytique, masse ±2 % | gain ≥ 25 % sur la **pire** direction, conservé pour E et couches défavorables ; montable ; ≤ 140 mm |
| L2 [supports de vis](../studies/modules/supports-vis/README.md) | idem pour les supports de vis X, Y, Z | idem | idem, axe de la vis ; clé accessible |
| L3 [nez de broche](../studies/modules/nez-broche/README.md) | standard, PB1, PB3, PB3T, PB10 : assemblage et coût complet | modèle porte-pièce, jeux d'ajustement | erreur défavorable **et** faisabilité sans tour ; coût inconnu écrit inconnu |
| L4 [orientation](../studies/modules/orientation/README.md) | continu, verrouillage à angle libre, indexage mécanique | précision d'orientation et tenue sous charge **séparées** | ±0,3° ; tenue sous balourd et 5 N ; passage de l'un à l'autre sans changer la structure |
| L5 [budget](../studies/budget-cotes/README.md) | contributions restantes, dépendances, 306 exclusions relues | tirages avec distributions et corrélations explicites | aucun terme oublié ; pas de « probable » sans loi justifiée |
| L6 [architectures](../studies/front-architectures/README.md) | A à E balayées comme J, K ; hybride et repli ; collisions, courses, singularités | même budget de recherche pour toutes | front à cinq critères ; aucune élimination sur la seule flèche |
| L7 [familles d'achat](../bom/familles.md) | six familles, caractéristique décisive, formats acceptés | aucun article non vérifié dans un panier | preuve manquante nommée |
| L8 [essais](../studies/essais-non-motorises/README.md) | cinq essais sans moteur, fiches de mesure, matériel minimal | incertitude de mesure ≤ quart du seuil | dossier complet pour revue qualifiée ; rien n'est lancé |

Ordre : L1 à L5, L7 et L8 en parallèle ; L6 ensuite, avec les résultats de L1 à L4 ; puis révision du budget et revue indépendante.
