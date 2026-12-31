# L10 — Critères d'acceptation, figés avant les résultats

Date : 2026-12-29, écrits et commités **avant** tout calcul L10. Un critère ne se modifie que par une nouvelle
entrée datée qui dit pourquoi ; jamais pour faire passer une variante. Statuts : PASS, FAIL, BLOCKED (ne peut pas
être jugé ici), NOT RUN.

| ID | Exigence | Critère PASS (à la portée d'une simulation) |
|---|---|---|
| C1 | Serrer Ø25 × 15 et Ø30 × 25 sans trou préalable | Dispositif modélisé, pièce prise sur son diamètre, longueur de prise ≥ 5 mm, accès aux faces à usiner ; faux-rond sourcé ou marqué hypothèse |
| C2 | Porte-outil de tournage distinct de la broche | Modélisé avec son outil ; montage et démontage décrits et vérifiés (accès, retenue) |
| C3 | Six opérations (dressage, chariotage, alésage, méplats, perçage radial, perçage 45°) | Chacune a une pose, un outil, une approche et un retrait sans collision ; changements de serrage comptés |
| C4 | Cinématique complète | C varié ; trajectoires avec approche, retrait et transitions ; pas tel qu'aucun point ne bouge de plus de 1 mm |
| C5 | Jeux | Jeu ≥ 1,0 mm entre corps en mouvement relatif hors coupe et hors guidages ; mesuré, pas seulement « pas d'intersection » |
| C6 | Courses | Courses utiles + 2 mm de marge à chaque extrémité disponibles sur les guidages |
| C7 | Contrôles fiables | Code de sortie non nul en cas de défaut ; au moins un défaut injecté par contrôle est détecté |
| C8 | Flèche sous 5 N | Pire pose des opérations, raideurs « moyennes » : ≤ 15 µm (le reste du budget ±50 µm va au jeu, faux-rond, géométrie, thermique, mesure) |
| C9 | Budget d'erreur complet | Chaque terme chiffré avec statut ; somme quadratique et pire cas publiés |
| C10 | Impression Tronxy X1 | Pièces imprimées ≤ 140 mm ; chaque exception justifiée |
| C11 | Nomenclature | Toutes les références, quantités, mode d'obtention ; source Castorama/Amazon ou « non trouvée » |
| C12 | Sécurité | Revue qualifiée avant fabrication critique ou mise sous tension : **hors de portée de ce dépôt** |

Rappels : 5 N est une hypothèse de dimensionnement ([ADR-002](../../decisions/ADR-002-effort-5N.md)), pas une capacité
mesurée. C8 à 15 µm est une proposition du coordinateur, à confirmer par le métrologue et le mainteneur.

## Entrée du 2026-12-29 (après revue métrologique)
C8 reste **inchangé** et jugé comme écrit. La revue note qu'il n'est pas dérivé : ±0,05 sur un diamètre ne laisse que
±25 µm au rayon. Un budget **par cote** remplacera C8 quand le mainteneur aura précisé la portée de ±0,05 (diamètre,
position, longueur) et si la correction par passes d'essai est admise. Ce changement ne peut que durcir ou détailler.
