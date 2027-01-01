# Validation r6 (généré par `node test.js`, ne pas éditer)

Statuts : **VALIDÉ** (vérifié dans le modèle), **ÉCHEC**, **À CONFIRMER** (passe sur hypothèse), **DONNÉES INSUFFISANTES** (jamais compté comme réussi). Aucune mesure physique.

VALIDÉ : 26 · ÉCHEC : 25 · À CONFIRMER : 23 · DONNÉES INSUFFISANTES : 3

## Géométrie

| Contrôle | Statut | Détail |
|---|---|---|
| pivot de A sous le plateau | VALIDÉ | 20 mm sous le dessus du plateau |
| butée logicielle de A à ±110° conservée | VALIDÉ | ±110° |
| rotations A/C libres | VALIDÉ | 3240 / 3240 |
| approches cinq faces (brut 200) | VALIDÉ | 605 / 605 |
| parcours des coins | VALIDÉ | 913 / 913 |
| mouvements simultanés | VALIDÉ | 121 / 121 |
| aucune pièce flottante | VALIDÉ | trois bruts |
| montage : interpénétrations, mouvement relatif, patins | VALIDÉ | 38 poses |
| balayage A/C sans collision | VALIDÉ | 6060 poses, raffinement compris |
| jeu tournant / fixe ≥ 1 mm (seuil d’origine) | VALIDÉ | 5 mm |
| objectif r6 : dégagement ≥ 5 mm | VALIDÉ | 5 mm (disque A -1 / patte etrier -1 1), 11988 poses ; modèle en boîtes, pas une marge physique |
| huit sommets distincts (200) | VALIDÉ | 8 / 8 |
| cinq faces, arêtes comprises (200) | VALIDÉ | dessus 81/81, X+ 81/81, X- 81/81, Y+ 81/81, Y- 81/81 |
| brut 50 : rotations, cinq faces, huit sommets | VALIDÉ | 245/245, 125/125, 8/8 |
| brut 100 : rotations, cinq faces, huit sommets | VALIDÉ | 245/245, 125/125, 8/8 |
| brut 200 : rotations, cinq faces, huit sommets | VALIDÉ | 245/245, 125/125, 8/8 |
| un seul signe de A couvre les cinq faces | VALIDÉ | A ≤ 0 : 405/405 ; A ≥ 0 : 405/405 |
| ±110° équivalents au même C (brut 200) | ÉCHEC | points accessibles : −110° 20, +110° 0 |
| face de bridage (dessous) | À CONFIRMER | non usinable : reprise obligatoire |

## Liaisons et serrages

| Contrôle | Statut | Détail |
|---|---|---|
| disque Ø320 libre des supports d’étrier (rayon exact) | VALIDÉ | 2.077 mm |
| pile coaxiale de l’axe C sans recouvrement | VALIDÉ | 5 pièces |
| vis de bride C : couloir de clé libre, brut monté, cinq angles de 3+2, trois bruts | VALIDÉ | 15 essais ; forme de la main non modélisée |
| serrage de A : étrier flottant à vis axiale | À CONFIRMER | colonnettes, ressorts de rappel et vis non détaillés ; effort de 2 kN supposé |
| serrage de C : couple de friction ≥ 2 × couple à 100 N | À CONFIRMER | 30.0 N·m pour 14.1 ; 2 kN radiaux sur le réducteur, non vérifiés |
| moteur / réducteur : adaptateurs 8 vers 19 dessinés | À CONFIRMER | douilles du commerce, référence et longueur d’emmanchement non vérifiées |
| arbre gauche / joue : moyeu et disque boulonnés dessinés | À CONFIRMER | flasque-support Ø40 non référencé ; vis non calculées en fatigue |
| rappel constructible (vérin en compression) | À CONFIRMER | course 73.7 mm, comprimé ≤ 231, étendu ≥ 315 mm ; aucune référence vérifiée |
| bridage du cube de 200 | À CONFIRMER | 4 vis M8 dans la face de dessous taraudée ; contact non mesuré |
| bridage des bruts de 50 et 100 | DONNÉES INSUFFISANTES | rehausse dessinée, fixation du brut dessus non conçue |

## Retenue hors énergie

| Contrôle | Statut | Détail |
|---|---|---|
| brut 50 : frein secours ≥ 2 × couple à retenir | À CONFIRMER | 3.56 N·m à retenir, frein exigé 12 N·m (non référencé) |
| brut 100 : frein secours ≥ 2 × couple à retenir | À CONFIRMER | 1.11 N·m à retenir, frein exigé 12 N·m (non référencé) |
| brut 200 : frein secours ≥ 2 × couple à retenir | À CONFIRMER | 4.91 N·m à retenir, frein exigé 12 N·m (non référencé) |
| brut de 200 sans vérin (oubli ou panne) : le frein secours seul tient | ÉCHEC | 24.5 N·m à tenir, piste de frein 16 N·m |
| vérin : dépose sans danger | À CONFIRMER | vis de détente dessinée (course 40 mm), glissière et détrompeur non conçus ; précharge d’environ 370 N à A = 0 |
| vérin oublié au réglage du brut de 200 | ÉCHEC | brut de 50 : 30.2 N·m, au-delà du frein secours seul ; procédure à faire respecter |
| butées capables d’arrêter une chute | DONNÉES INSUFFISANTES | énergie de choc non calculée |
| retenue Z en cas de rupture de vis | ÉCHEC | aucune seconde retenue |

## Simulation

| Contrôle | Statut | Détail |
|---|---|---|
| résultats complets et issus du modèle courant | VALIDÉ | empreinte c6d7397a1fed2ea5 |
| precision.json issu du modèle courant | VALIDÉ | c6d7397a1fed2ea5 |
| efforts.json issu du modèle courant | VALIDÉ | c6d7397a1fed2ea5 |
| convergence côté outil | VALIDÉ | 1.2 % entre 14 et 10 mm |
| convergence côté piece | VALIDÉ | 1.1 % entre 14 et 10 mm |
| premier mode de structure (A rigide) ≥ 50 Hz | À CONFIRMER | 56.2 Hz, contacts collés |
| brut 50, 5 axes : résonance de A ≥ 50 Hz | À CONFIRMER | 73 Hz (raideurs supposées) |
| brut 100, 5 axes : résonance de A ≥ 50 Hz | À CONFIRMER | 66 Hz (raideurs supposées) |
| brut 200, 5 axes : résonance de A ≥ 50 Hz | ÉCHEC | 35 Hz (raideurs supposées) |
| brut 50, 3+2 : résonance de A ≥ 50 Hz | À CONFIRMER | 140 Hz (raideurs supposées) |
| brut 100, 3+2 : résonance de A ≥ 50 Hz | À CONFIRMER | 127 Hz (raideurs supposées) |
| brut 200, 3+2 : résonance de A ≥ 50 Hz | À CONFIRMER | 67 Hz (raideurs supposées) |
| brut 200, 3+2 : souplesse pas pire que r3 | À CONFIRMER | 1.751 µm/N contre 3.143 ; même convention |
| brut 200, 3+2 : souplesse pas pire que r4 | À CONFIRMER | 1.751 µm/N contre 1.958 ; même convention |
| brut 200, 3+2 : souplesse pas pire que r5 | À CONFIRMER | 1.751 µm/N contre 2.187 ; même convention |
| brut 200, 5 axes : souplesse pas pire que r3 | À CONFIRMER | 3.387 µm/N contre 6.132 ; même convention |
| brut 200, 5 axes : souplesse pas pire que r4 | ÉCHEC | 3.387 µm/N contre 2.464 ; même convention |
| brut 200, 5 axes : souplesse pas pire que r5 | À CONFIRMER | 3.387 µm/N contre 3.390 ; même convention |
| brut 200 : pesanteur (torsion comprise) inférieure à r5 | À CONFIRMER | 85.7 µm contre 195.2 |
| poutre témoin | VALIDÉ | r4/resultats/temoin.json, même solveur |

## Précision au coin (sous 50 N)

| Contrôle | Statut | Détail |
|---|---|---|
| brut 50, 3+2 : jalon 0.1 mm | ÉCHEC | dessiné 161 µm ; amélioré 119 µm |
| brut 50, 3+2 : fonctionnelle 0.05 mm | ÉCHEC | dessiné 161 µm ; amélioré 119 µm |
| brut 50, 3+2 : exploratoire 0.02 mm | ÉCHEC | dessiné 161 µm ; amélioré 119 µm |
| brut 50, 5 axes : jalon 0.1 mm | ÉCHEC | dessiné 170 µm ; amélioré 128 µm |
| brut 50, 5 axes : fonctionnelle 0.05 mm | ÉCHEC | dessiné 170 µm ; amélioré 128 µm |
| brut 50, 5 axes : exploratoire 0.02 mm | ÉCHEC | dessiné 170 µm ; amélioré 128 µm |
| brut 100, 3+2 : jalon 0.1 mm | ÉCHEC | dessiné 160 µm ; amélioré 129 µm |
| brut 100, 3+2 : fonctionnelle 0.05 mm | ÉCHEC | dessiné 160 µm ; amélioré 129 µm |
| brut 100, 3+2 : exploratoire 0.02 mm | ÉCHEC | dessiné 160 µm ; amélioré 129 µm |
| brut 100, 5 axes : jalon 0.1 mm | ÉCHEC | dessiné 191 µm ; amélioré 160 µm |
| brut 100, 5 axes : fonctionnelle 0.05 mm | ÉCHEC | dessiné 191 µm ; amélioré 160 µm |
| brut 100, 5 axes : exploratoire 0.02 mm | ÉCHEC | dessiné 191 µm ; amélioré 160 µm |
| brut 200, 3+2 : jalon 0.1 mm | ÉCHEC | dessiné 292 µm ; amélioré 206 µm |
| brut 200, 3+2 : fonctionnelle 0.05 mm | ÉCHEC | dessiné 292 µm ; amélioré 206 µm |
| brut 200, 3+2 : exploratoire 0.02 mm | ÉCHEC | dessiné 292 µm ; amélioré 206 µm |
| brut 200, 5 axes : jalon 0.1 mm | ÉCHEC | dessiné 373 µm ; amélioré 288 µm |
| brut 200, 5 axes : fonctionnelle 0.05 mm | ÉCHEC | dessiné 373 µm ; amélioré 288 µm |
| brut 200, 5 axes : exploratoire 0.02 mm | ÉCHEC | dessiné 373 µm ; amélioré 288 µm |

## Sécurité

| Contrôle | Statut | Détail |
|---|---|---|
| câbles, arrêt d’urgence, fins de course, enceinte, protections | DONNÉES INSUFFISANTES | non dessinés |
| mise en mouvement réelle | ÉCHEC | interdite avant revue qualifiée |
