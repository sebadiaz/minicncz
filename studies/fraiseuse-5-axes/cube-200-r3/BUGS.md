# Défauts connus

31-12-2026.

## Trouvés et corrigés pendant r3

| Défaut | Correction |
|---|---|
| r2 : courroie A de sortie (15 mm, 15 dents) sous le couple moteur ; rapport réel 36:1 et non 16:1 | nouvelles poulies et courroies |
| r2 : arbre relais Ø12 sans roulements | Ø20 sur deux 6004 |
| r2 : moteur C 0,6 N·m, 2,5 N·m au plateau | 1,9 N·m, 10,9 N·m, pivot relevé de 50 mm |
| r2 : palier C en volume plein, moteur dans la traverse | cartouche RB 8016, traverse fabriquée |
| r3 : butées dans le disque, colonnettes dans la joue, graisseur dans la jupe, patte de carter dans le portique, vis dans les poulies | repositionnés (détectés par les contrôles) |
| r3 : roulements du relais à 10 mm d'entraxe | 22,5 mm |
| r3 : traverse ouverte, flèche doublée ; frein calculé du mauvais côté | fond vissé ; calcul corrigé |
| r3 : poulie 26 dents incompatible avec un arbre Ø20 | bout d'arbre Ø16 |

| r1 à r3 : coulant Z traversant patins et écrou, contacts « admis » | coulant aminci (36 mm), portique reculé de 12 mm, contrôle des pièces en mouvement relatif ajouté à `check_montage.js` |
| r3 : support de frein souple, butée touchant le disque | plaque 28 × 120, jeu de 1 mm |
| r3 : jeu de courroie compté serré, puis oublié avec codeurs | budget de précision refait |

r1 et r2 gardent l'interpénétration du coulant : leurs résultats portent sur une tête non montable.

## Ouverts

1. Couple C insuffisant en 5 axes (81 % du disponible) ; courroie A2 sous le facteur de service supposé (1,8 pour 2).
10. Changement d’outil possible seulement à A = 0 : plateau basculé plus haut que la pointe.
11. Vérin à 1 mm de la manivelle en x : un vérin réel de 525 N sera probablement plus gros.
12. Dans le calcul de flèche, les supports de palier tournent avec A (effet jugé négligeable en revue).
2. Précision : aucun objectif tenu avec le dessin actuel (flexion, jeu de courroie 0,25 mm en continu, vis).
3. Frein A, bride C, vérin : sans référence ni actionneur.
4. Raideur du RB 8016 inconnue, premier poste de flèche.
5. Vis X, Y, Z sans paliers, accouplements ni références ; rails et patins génériques.
6. Câble du moteur C sans passage ; capteurs absents.
7. Carter à 3 mm du montant de portique droit (x = 317 pour 320), à 3 mm du bout d’arbre.
8. Contrôle de collision par enveloppes : les cylindres sont traités en boîtes (prudent) ; les contacts admis sont listés un à un dans `check_montage.js`.
9. La maquette ne dessine pas les lumières, les vis d'assemblage ni les clavettes.
