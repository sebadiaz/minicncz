# Validation r4 (généré par `node test.js`, ne pas éditer)

Statuts : **VALIDÉ** (vérifié dans le modèle), **ÉCHEC**, **À CONFIRMER** (passe sur hypothèse), **DONNÉES INSUFFISANTES** (jamais compté comme réussi). Aucune mesure physique.

VALIDÉ : 15 · À CONFIRMER : 12 · ÉCHEC : 19 · DONNÉES INSUFFISANTES : 5

## Géométrie

| Contrôle | Statut | Détail |
|---|---|---|
| rotations A/C libres | VALIDÉ | 3240 / 3240 |
| approches sur cinq faces (chacune 121) | VALIDÉ | 605 / 605 |
| parcours des coins | VALIDÉ | 855 / 855 |
| positions coordonnées | VALIDÉ | 121 / 121 |
| aucune pièce flottante (pose neutre) | VALIDÉ | tout raccordé |
| montage : interpénétrations, mouvement relatif, patins | VALIDÉ | 38 poses |
| balayage A/C : grille complète et aucune collision | VALIDÉ | 1620 / 1620 poses de base, 6060 au total |
| jeu tournant / fixe ≥ 1 mm | VALIDÉ | 1 mm |
| huit sommets distincts accessibles | VALIDÉ | 8 / 8 |
| cinq faces libres entièrement (81 points chacune) | VALIDÉ | dessus 81/81, X+ 81/81, X- 81/81, Y+ 81/81, Y- 81/81 |
| face de bridage (dessous) | À CONFIRMER | non usinable : reprise obligatoire |
| changement d’outil à A = 0 | À CONFIRMER | 140 mm ; porte-outil non défini |
| changement d’outil à tout angle A | ÉCHEC | -14.1 mm : revenir à A = 0 obligatoire |

## Transmissions

| Contrôle | Statut | Détail |
|---|---|---|
| A : capacité momentanée ≥ 2 × couple moteur max | À CONFIRMER | 5.13 (catalogue vendeur) |
| A : couple de service ≤ 50 % du disponible à 10 tr/min | ÉCHEC | 15.5 N·m sur 29.3 (0.53) ; rendement supposé |
| A : mouvement perdu, seuil jalon (40 µm) | ÉCHEC | 50 µm avec 1′ supposé (jeu annoncé seul : 17 µm) |
| A : mouvement perdu, seuil fonctionnelle (20 µm) | ÉCHEC | 50 µm avec 1′ supposé (jeu annoncé seul : 17 µm) |
| A : mouvement perdu, seuil exploratoire (8 µm) | ÉCHEC | 50 µm avec 1′ supposé (jeu annoncé seul : 17 µm) |
| C : capacité momentanée ≥ 2 × couple moteur max | À CONFIRMER | 3.41 (catalogue vendeur) |
| C : couple de service ≤ 50 % du disponible à 10 tr/min | À CONFIRMER | 8.8 N·m sur 39 (0.23) ; rendement supposé |
| C : mouvement perdu, seuil jalon (40 µm) | ÉCHEC | 41 µm avec 1′ supposé (jeu annoncé seul : 14 µm) |
| C : mouvement perdu, seuil fonctionnelle (20 µm) | ÉCHEC | 41 µm avec 1′ supposé (jeu annoncé seul : 14 µm) |
| C : mouvement perdu, seuil exploratoire (8 µm) | ÉCHEC | 41 µm avec 1′ supposé (jeu annoncé seul : 14 µm) |
| raideur et hystérésis du réducteur retenu | DONNÉES INSUFFISANTES | non publiées ; 0,5 × CSF-32 supposé ; à mesurer |
| interfaces : bride, perçages, alésage d’entrée | DONNÉES INSUFFISANTES | plans du réducteur non lus (hôte files. refusé) |

## Simulation

| Contrôle | Statut | Détail |
|---|---|---|
| convergence r4 côté outil | VALIDÉ | 1.1 % entre 14 et 10 mm |
| convergence r4 côté piece | VALIDÉ | 1.0 % entre 14 et 10 mm |
| poutre témoin contre théorie | VALIDÉ | 1.6 % au plus |
| souplesse aux configurations atteignables r3 (8 sommets couverts) | À CONFIRMER | 144 configurations : 3+2 3.206 µm/N, 5 axes 6.132 µm/N (pires positions combinées : 4.133 et 7.078) |
| souplesse aux configurations atteignables r4 (8 sommets couverts) | À CONFIRMER | 136 configurations : 3+2 2.214 µm/N, 5 axes 2.464 µm/N (pires positions combinées : 3.156 et 3.309) |
| premier mode de structure ≥ 50 Hz | ÉCHEC | au plus bas 49.5 Hz ; liaisons collées et masses de moteurs omises (optimiste : 49,99 Hz avec elles, revue) |
| premier mode avec la souplesse des réducteurs (5 axes) | ÉCHEC | A 33.3 Hz, C 66.7 Hz : résonance basse sur les axes rotatifs |

## Précision au coin

| Contrôle | Statut | Détail |
|---|---|---|
| 3+2 : jalon 0.1 mm sous 50 N | ÉCHEC | dessiné 209 µm ; amélioré 144 µm ; effort max dessiné 0.7 N, amélioré 30.2 N |
| 5 axes : jalon 0.1 mm sous 50 N | ÉCHEC | dessiné 240 µm ; amélioré 194 µm ; effort max dessiné 0 N, amélioré 11.8 N |
| 3+2 : fonctionnelle 0.05 mm sous 50 N | ÉCHEC | dessiné 209 µm ; amélioré 144 µm ; effort max dessiné 0 N, amélioré 7.6 N |
| 5 axes : fonctionnelle 0.05 mm sous 50 N | ÉCHEC | dessiné 240 µm ; amélioré 194 µm ; effort max dessiné 0 N, amélioré 0 N |
| 3+2 : exploratoire 0.02 mm sous 50 N | ÉCHEC | dessiné 209 µm ; amélioré 144 µm ; effort max dessiné 0 N, amélioré 0 N |
| 5 axes : exploratoire 0.02 mm sous 50 N | ÉCHEC | dessiné 240 µm ; amélioré 194 µm ; effort max dessiné 0 N, amélioré 0 N |
| titane | ÉCHEC | aucun effort de coupe établi ; précision non tenue |

## Masse et rigidité

| Contrôle | Statut | Détail |
|---|---|---|
| berceau hors brut ≤ 30.4 kg | VALIDÉ | 20.1 kg |
| souplesse 3+2 pas pire que r3 (même méthode) | À CONFIRMER | 2.214 µm/N contre 3.206 (r3 par éléments finis) ; dépend de la raideur supposée du réducteur : 3,40 à 60 kN·m/rad (revue) |
| souplesse 3+2 ≤ 3.67 µm/N (seuil r3 à poutres) | À CONFIRMER | 3.156 µm/N en pires positions combinées, comme le seuil r3 |

## Montage et sécurité

| Contrôle | Statut | Détail |
|---|---|---|
| vis de palette posables | ÉCHEC | posées par dessous : 42 mm libres pour au moins 48 mm à traverser (revue) |
| liaison moteur / réducteur | DONNÉES INSUFFISANTES | alésage 19 mm, arbres moteur 8 mm : adaptateur non dessiné ; pont sans passage d’arbre |
| bridage du cube modélisé | À CONFIRMER | 4 vis M8 dans la face de dessous ; taraudage du brut requis, tenue non calculée |
| course Z complète sans contact | VALIDÉ | patins sur rails aux deux bouts |
| accès de serrage de chaque vis | DONNÉES INSUFFISANTES | non contrôlé automatiquement ; brides des réducteurs non cotées |
| retenue A hors énergie | À CONFIRMER | frein moteur à travers le réducteur : 200 N·m pour 27.1 ; non mesuré |
| retenue Z hors énergie | À CONFIRMER | frein moteur sur la vis ; aucune retenue en cas de rupture de vis |
| retenue Z en cas de rupture de vis | ÉCHEC | aucune seconde retenue |
| câbles (moteur C tournant avec A), arrêt d’urgence, fins de course, enceinte | DONNÉES INSUFFISANTES | non dessinés |
