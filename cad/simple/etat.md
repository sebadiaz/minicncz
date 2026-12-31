# État des contrôles

**PASS** : fait, réussi. **FAIL** : fait, échoué. **BLOCKED** : ne peut pas être fait, raison donnée. **NOT RUN** : pas encore fait.
Trois domaines séparés : **un PASS numérique ne vaut ni montage réussi, ni sécurité.**

## 1. Sur ordinateur (2026-12-30)
| Contrôle | État | Réserve |
|---|---|---|
| Pièces fermées, ≤ 140 mm, posées à plat | PASS | pas passé dans un trancheur |
| Aucun objet dans un autre, 6 configurations | PASS | poses de repos |
| Montage de l'axe en ligne droite, accès des clés | PASS | 25 étapes, 100 vis |
| Troisième revue indépendante de l'axe | PASS avec réserves | corrections suivantes non relues |
| Mouvements d'un seul axe ; angles avec X reculé et Z haut | PASS | |
| Changer les deux angles en tournage sans reculer X | **FAIL** | 10 cas sur 36 : interdit, voir la [règle](controles.md) |
| Barreau sur toute la longueur, ER32 et ER40 | PASS | en deux réglages du porte-barreau |
| Perçage d'équerre en bout avec mandrin Ø50 | **FAIL** | hors course |
| Quantités des fiches = dessin | PASS | |
| Pièces T1 et T2 sur vis : tournage de toute la longueur | PASS | centre des faces et alésage exclus |
| [Validation mécanique](../../studies/validation-mecanique-simple/README.md) : liaisons, résistance sous 20 N | PASS par calcul | hypothèses de matière non mesurées |
| Validation mécanique : raideur, inversion de sens, vibrations, serrage dans le plastique | **FAIL** | ±0,05 mm hors d'atteinte ; petites vis à munir de rondelles larges |
| Double retenue de Z : aucun contact sur les mouvements testés | PASS | câble vérifié outil droit seulement |

## 2. Achats et montage physique
| Contrôle | État | Raison |
|---|---|---|
| Références Castorama de l'axe | PASS | fiches lues ; stock et livraison non |
| Références Amazon de l'axe | **BLOCKED** | à ouvrir à la main |
| Petits ressorts | **BLOCKED** | aucune référence trouvée |
| Vis M6 × 80 à filetage partiel, entretoise Ø6, collier inox, vis M8 × 60 | **BLOCKED** | mots-clés seulement, aucune fiche vérifiée |
| Mandrin Ø50 et son axe | **BLOCKED** | [interface non confirmée](mandrin.md) |
| Bruts Ø25 et Ø30 sur arbre à vis, dans la pince ER32 | NOT RUN | **dessiné** ; brut percé d'avance |
| Imprimante, pièce de réglage | NOT RUN | |
| Premier axe imprimé et monté | NOT RUN | |
| Jeu, répétabilité, déplacement, rectitude, équerrage, rigidité | NOT RUN | relecture du [banc](banc/README.md) d'abord |

## 3. Sécurité
| Contrôle | État | Raison |
|---|---|---|
| Retenue Z et guide haut, avis de l'agent sécurité, usage à la main | PASS avec réserves, par calcul | cale obligatoire ; [frottement du guide à régler au montage](axe-z.md) |
| Câble du porte-barreau en tournage | PASS avec réserves, par calcul, outil droit | relu par l'agent ; chute de 2 à 3 cm avant retenue ; le barreau seul reste non retenu |
| Câble de la mini-perceuse | **FAIL** | trop près de sa rupture : [cale de bois sous elle](axe-z.md) |
| Montée et descente libres avec le guide | NOT RUN | à essayer à la main avant tout usage |
| Retenue Z avec moteur | **FAIL** | ni frein, ni essai statique ; cornières D et E à renforcer |
| Z monté à la main | BLOCKED | relecture d'une personne qualifiée |
| Banc de l'axe seul, à la main | BLOCKED | relecture signée d'une personne qualifiée ; aucun défaut de conception bloquant trouvé |
| Retenue de la pièce | **FAIL** pour tourner | axe tenu vers l'avant par une seule bague ; [détail](mandrin.md) |
| Essai statique de la retenue Z | NOT RUN | |
| Moteurs, broche, coupe | BLOCKED | interdits |
