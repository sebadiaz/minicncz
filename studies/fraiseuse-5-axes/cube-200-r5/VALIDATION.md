# Validation r5 (généré par `node test.js`, ne pas éditer)

Statuts : **VALIDÉ** (vérifié dans le modèle), **ÉCHEC**, **À CONFIRMER** (passe sur hypothèse), **DONNÉES INSUFFISANTES** (jamais compté comme réussi). Aucune mesure physique.

VALIDÉ : 20 · ÉCHEC : 33 · À CONFIRMER : 19 · DONNÉES INSUFFISANTES : 4

## Géométrie

| Contrôle | Statut | Détail |
|---|---|---|
| axe de basculement sous le plateau | VALIDÉ | 20 mm sous le dessus du plateau (plateau de 15 mm) |
| débattement A conservé à ±110° | VALIDÉ | ±110° |
| rotations A/C libres | VALIDÉ | 3240 / 3240 |
| approches sur cinq faces (brut 200) | VALIDÉ | 605 / 605 |
| parcours des coins (tous libres, au moins 855 poses) | VALIDÉ | 913 / 913 (courses plus longues qu’en r4) |
| mouvements simultanés | VALIDÉ | 121 / 121 |
| aucune pièce flottante | VALIDÉ | tout raccordé |
| montage : interpénétrations, mouvement relatif, patins | VALIDÉ | 38 poses |
| balayage A/C : grille complète, aucune collision | VALIDÉ | 1620 / 1620, 6060 au total |
| jeu tournant / fixe ≥ 1 mm | VALIDÉ | 1 mm : minimum fixé, pas une marge physique |
| huit sommets distincts accessibles (200) | VALIDÉ | 8 / 8 |
| cinq faces, arêtes comprises (200) | VALIDÉ | dessus 81/81, X+ 81/81, X- 81/81, Y+ 81/81, Y- 81/81 |
| brut de 50 mm : rotations, cinq faces, huit sommets | VALIDÉ | rehausse 40 mm ; 245/245, 125/125, 8/8 |
| brut de 100 mm : rotations, cinq faces, huit sommets | VALIDÉ | rehausse 25 mm ; 245/245, 125/125, 8/8 |
| brut de 200 mm : rotations, cinq faces, huit sommets | VALIDÉ | rehausse 0 mm ; 245/245, 125/125, 8/8 |
| un seul signe de A suffit à couvrir les cinq faces | VALIDÉ | A ≤ 0 : 405/405 ; A ≥ 0 : 405/405 |
| symétrie ±A au même point et au même C | ÉCHEC | à +110° le coulant Z, derrière la broche, heurte le brut là où −110° passe (usiner avec C + 180°) |
| face de bridage (dessous) | À CONFIRMER | non usinable : reprise obligatoire |
| changement d’outil à tout angle A | À CONFIRMER | 5.8 mm de dégagement ; porte-outil non défini |

## Transmissions et perte d’énergie

| Contrôle | Statut | Détail |
|---|---|---|
| brut 50 : couple A ≤ 50 %, ressort unique 155 N | ÉCHEC | 21.2 N·m (0.72) |
| brut 50 : couple A ≤ 50 %, ressort réglé pour ce brut (0 N) | À CONFIRMER | 10.4 N·m (0.36) |
| brut 50 : couple C ≤ 50 % | À CONFIRMER | 1.8 N·m (0.05) |
| brut 50 : mouvement perdu A ≤ 40 µm | À CONFIRMER | 38 µm avec 1′ supposé |
| brut 50 : mouvement perdu C ≤ 40 µm | À CONFIRMER | 10 µm avec 1′ supposé |
| brut 100 : couple A ≤ 50 %, ressort unique 155 N | ÉCHEC | 21.2 N·m (0.72) |
| brut 100 : couple A ≤ 50 %, ressort réglé pour ce brut (0 N) | À CONFIRMER | 10.4 N·m (0.35) |
| brut 100 : couple C ≤ 50 % | À CONFIRMER | 3.6 N·m (0.09) |
| brut 100 : mouvement perdu A ≤ 40 µm | ÉCHEC | 51 µm avec 1′ supposé |
| brut 100 : mouvement perdu C ≤ 40 µm | À CONFIRMER | 21 µm avec 1′ supposé |
| brut 200 : couple A ≤ 50 %, ressort unique 155 N | ÉCHEC | 30.3 N·m (1.04) |
| brut 200 : couple A ≤ 50 %, ressort réglé pour ce brut (335 N) | ÉCHEC | 19.8 N·m (0.68) |
| brut 200 : couple C ≤ 50 % | À CONFIRMER | 7.7 N·m (0.2) |
| brut 200 : mouvement perdu A ≤ 40 µm | ÉCHEC | 80 µm avec 1′ supposé |
| brut 200 : mouvement perdu C ≤ 40 µm | ÉCHEC | 41 µm avec 1′ supposé |
| retenue A hors énergie, frein serré | À CONFIRMER | 200 N·m pour 24.4 ; non mesuré |
| retenue A si le frein ou le réducteur cède | ÉCHEC | aucune seconde retenue : le plateau bascule jusqu’en butée |
| butées A capables d’arrêter cette chute | DONNÉES INSUFFISANTES | énergie de choc non calculée, butées non dimensionnées |

## Simulation

| Contrôle | Statut | Détail |
|---|---|---|
| convergence côté outil | VALIDÉ | 1.5 % entre 14 et 10 mm |
| convergence côté piece | VALIDÉ | 1.5 % entre 14 et 10 mm |
| premier mode de structure ≥ 50 Hz | À CONFIRMER | au plus bas 56.2 Hz, contacts collés et A rigide en torsion : la résonance de A (lignes suivantes) est plus basse |
| brut 50 : souplesse aux 8 sommets atteignables | À CONFIRMER | 96 configurations : 3+2 1.574, 5 axes 1.605 µm/N |
| brut 100 : souplesse aux 8 sommets atteignables | À CONFIRMER | 100 configurations : 3+2 1.994, 5 axes 1.999 µm/N |
| brut 200 : souplesse aux 8 sommets atteignables | À CONFIRMER | 112 configurations : 3+2 3.524, 5 axes 3.39 µm/N |
| souplesse 3+2 (brut 200) pas pire que r3 | ÉCHEC | 3.524 µm/N contre 3.206 ; dépend de la raideur supposée du réducteur |
| brut 50 : résonance de A sur la souplesse du réducteur ≥ 50 Hz | À CONFIRMER | 97 Hz (raideur supposée) |
| brut 100 : résonance de A sur la souplesse du réducteur ≥ 50 Hz | À CONFIRMER | 84 Hz (raideur supposée) |
| brut 200 : résonance de A sur la souplesse du réducteur ≥ 50 Hz | ÉCHEC | 37 Hz (raideur supposée) |
| poutre témoin | VALIDÉ | r4/resultats/temoin.json, même solveur |

## Précision au coin (sous 50 N)

| Contrôle | Statut | Détail |
|---|---|---|
| brut 50, 3+2 : jalon 0.1 mm | ÉCHEC | dessiné 144 µm ; amélioré 101 µm |
| brut 50, 3+2 : fonctionnelle 0.05 mm | ÉCHEC | dessiné 144 µm ; amélioré 101 µm |
| brut 50, 3+2 : exploratoire 0.02 mm | ÉCHEC | dessiné 144 µm ; amélioré 101 µm |
| brut 50, 5 axes : jalon 0.1 mm | ÉCHEC | dessiné 156 µm ; amélioré 124 µm |
| brut 50, 5 axes : fonctionnelle 0.05 mm | ÉCHEC | dessiné 156 µm ; amélioré 124 µm |
| brut 50, 5 axes : exploratoire 0.02 mm | ÉCHEC | dessiné 156 µm ; amélioré 124 µm |
| brut 100, 3+2 : jalon 0.1 mm | ÉCHEC | dessiné 169 µm ; amélioré 124 µm |
| brut 100, 3+2 : fonctionnelle 0.05 mm | ÉCHEC | dessiné 169 µm ; amélioré 124 µm |
| brut 100, 3+2 : exploratoire 0.02 mm | ÉCHEC | dessiné 169 µm ; amélioré 124 µm |
| brut 100, 5 axes : jalon 0.1 mm | ÉCHEC | dessiné 187 µm ; amélioré 158 µm |
| brut 100, 5 axes : fonctionnelle 0.05 mm | ÉCHEC | dessiné 187 µm ; amélioré 158 µm |
| brut 100, 5 axes : exploratoire 0.02 mm | ÉCHEC | dessiné 187 µm ; amélioré 158 µm |
| brut 200, 3+2 : jalon 0.1 mm | ÉCHEC | dessiné 278 µm ; amélioré 213 µm |
| brut 200, 3+2 : fonctionnelle 0.05 mm | ÉCHEC | dessiné 278 µm ; amélioré 213 µm |
| brut 200, 3+2 : exploratoire 0.02 mm | ÉCHEC | dessiné 278 µm ; amélioré 213 µm |
| brut 200, 5 axes : jalon 0.1 mm | ÉCHEC | dessiné 303 µm ; amélioré 264 µm |
| brut 200, 5 axes : fonctionnelle 0.05 mm | ÉCHEC | dessiné 303 µm ; amélioré 264 µm |
| brut 200, 5 axes : exploratoire 0.02 mm | ÉCHEC | dessiné 303 µm ; amélioré 264 µm |

## Masse, montage, sécurité

| Contrôle | Statut | Détail |
|---|---|---|
| berceau hors brut ≤ 30.4 kg | VALIDÉ | 16.6 kg |
| vis de palette posables par dessous (vis M6×25, tête comprise 31 mm) | À CONFIRMER | 42 mm libres ; passe à 1.8 mm du stator ; clé non modélisée |
| liaison moteur / réducteur | DONNÉES INSUFFISANTES | alésage 19 mm, arbres moteur 8 mm : adaptateur non dessiné, pont sans passage d’arbre |
| bridage du cube de 200 | À CONFIRMER | 4 vis M8 dans la face de dessous taraudée ; tenue non calculée |
| bridage des bruts de 50 et 100 | DONNÉES INSUFFISANTES | rehausse dessinée, fixation du brut dessus non conçue |
| bride C serrable avec le brut de 200 | ÉCHEC | vis verticale à 2 mm sous le cube : aucune clé ne s’engage (revue) |
| rappel réalisable avec un vérin du commerce | ÉCHEC | course 103 mm pour 150 mm de longueur fermée (revue) |
| retenue Z en cas de rupture de vis | ÉCHEC | aucune seconde retenue |
| câbles, arrêt d’urgence, fins de course, enceinte | DONNÉES INSUFFISANTES | non dessinés |
| mise en mouvement réelle | ÉCHEC | interdite avant revue qualifiée |
