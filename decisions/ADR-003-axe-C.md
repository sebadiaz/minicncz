# ADR-003 — Axe C : le couple tenu ne suffit pas, la raideur décide

Date : 2026-12-29. Statut : **proposé**, à confirmer par le mainteneur. Complète
[ADR-002](ADR-002-effort-5N.md) sans le réécrire.

## Constat
L'ADR-002 concluait que C n'a pas besoin de frein sous 5 N, en comparant le couple de coupe au couple de maintien du
moteur. La raideur n'était pas examinée : moteur seul à travers 14/8, l'axe cède d'environ 61 N·m/rad (hypothèse),
soit une flèche de l'ordre de 74 µm à 30 mm du centre (calcul, [étude L10](../studies/L10-tour-fraiseuse/raideur.md)).

## Proposition
- Réduction 60/16 (courroie GT2 fermée) au lieu de 14/8 : raideur multipliée par 4,6 (calcul, courroie supposée rigide).
- Indexation serrée (vis-frein) pour les opérations à C fixe (méplats, perçages).
- En tournage, C tourne : le frein est inactif et la tenue vitesse-couple du moteur reste **non démontrée** (BLOCKED).

## Limites
Le jeu de courroie et l'élasticité de courroie ne sont pas modélisés ; aucune mesure. Le frein modélisé est une vis
radiale sur l'arbre : son couple et son faux-rond induit ne sont pas vérifiés.
