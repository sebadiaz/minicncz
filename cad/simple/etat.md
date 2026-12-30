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

## 2. Achats et montage physique
| Contrôle | État | Raison |
|---|---|---|
| Références Castorama de l'axe | PASS | fiches lues ; stock et livraison non |
| Références Amazon de l'axe | **BLOCKED** | à ouvrir à la main |
| Petits ressorts | **BLOCKED** | aucune référence trouvée |
| Mandrin Ø50 et son axe | **BLOCKED** | [interface non confirmée](mandrin.md) |
| Bruts Ø25 et Ø30 sur arbre à vis, dans la pince ER32 | NOT RUN | brut percé d'avance ; non dessiné |
| Imprimante, pièce de réglage | NOT RUN | |
| Premier axe imprimé et monté | NOT RUN | |
| Jeu, répétabilité, déplacement, rectitude, équerrage, rigidité | NOT RUN | relecture du [banc](banc/README.md) d'abord |

## 3. Sécurité
| Contrôle | État | Raison |
|---|---|---|
| Revue de la retenue Z par l'agent sécurité | **FAIL** | défauts en partie corrigés ; [trois éléments manquent](axe-z.md) |
| Z monté à la main | BLOCKED | cale de bois obligatoire, corrections à relire |
| Banc de l'axe seul, à la main | BLOCKED | relecture signée d'une personne qualifiée ; aucun défaut de conception bloquant trouvé |
| Retenue de la pièce | **FAIL** pour tourner | axe tenu vers l'avant par une seule bague ; [détail](mandrin.md) |
| Essai statique de la retenue Z | NOT RUN | |
| Moteurs, broche, coupe | BLOCKED | interdits |
