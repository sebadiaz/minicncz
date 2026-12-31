# Critères, écrits avant tout calcul (2026-12-30)

Commit séparé, antérieur aux résultats. **Ce sont des propositions pour juger un dessin, pas des performances exigées par une norme.** Un critère n'est pas modifié après coup ; si l'un se révèle mauvais, c'est écrit dans le rapport.

**PASS** : tenu même avec le jeu de paramètres *souple*. **FAIL** : non tenu avec le jeu *nominal* ou *souple* (on dit lequel). **BLOCKED** : impossible ici, raison donnée. **NOT RUN** : pas fait. Un PASS numérique n'autorise aucun essai.

Trois jeux de paramètres : *raide*, *nominal*, *souple* ([hypothèses](hypotheses.csv)). Efforts de 5, 10 et 20 N = **charges hypothétiques**, jamais mesurées.

## Qualité du calcul
| # | Critère | Seuil |
|---|---|---|
| Q1 | équilibre : somme des réactions = charges, forces et moments | écart ≤ 0,1 % |
| Q2 | maillage : souplesse aux interfaces, deux maillages les plus fins | écart ≤ 5 % |
| Q3 | deux solveurs sur la même pièce | écart ≤ 2 % |
| Q4 | axe complet assemblé par modules contre axe en éléments finis avec contacts | écart ≤ 25 % |
| Q5 | mobilités calculées = mobilités voulues, à chaque état | égalité |

## Machine
| # | Critère | Seuil |
|---|---|---|
| R1 | déplacement relatif pièce-outil, viser ±0,2 mm sur la pièce | ≤ 50 µm |
| R2 | idem, viser ±0,05 mm (pièces T1, T2) | ≤ 12,5 µm |
| R3 | rotation parasite relative pièce-outil | ≤ 0,5 mrad |
| S1 | plastique, contrainte permanente (serrage, poids) | von Mises ≤ 5 MPa ; traction entre couches ≤ 1,5 MPa |
| S2 | plastique, contrainte de travail de courte durée | von Mises ≤ 15 MPa ; traction entre couches ≤ 4 MPa |
| S3 | acier courant | von Mises ≤ 157 MPa (235 / 1,5) |
| A1 | joint serré sous 20 N : reste fermé | précharge restante ≥ 50 % |
| D1 | vibration : aucun mode entre 0,7 et 1,4 fois une fréquence d'excitation de l'opération | aucun |
| M1 | maintien sans frein : frottement minimal nécessaire | ≤ moitié du frottement bas supposé (0,05) |
| M2 | erreur à l'inversion de sens (jeux) | ≤ 50 µm au point outil |
| T1 | retenue du Z : la tête reste portée ; descente | ≤ 5 mm |
| T2 | retenue du Z : chaque maillon | acier : S3 ; plastique : S2 ; câble ≤ rupture / 3 |

## Scénarios prévus
| # | Scénario | Critères |
|---|---|---|
| SC01 | chaque liaison : mobilités, pièces flottantes, appuis surabondants | Q5 |
| SC02 | axe seul, chariot aux deux bouts et au milieu, 3 directions | R1, R3, S2 |
| SC03 | poids propre : flèche et contraintes permanentes | S1 |
| SC04 | bâti : colonne, tirants, planche | R1, A1 |
| SC05 | porte-pièce, inclinaison 0, 45, 90° | R1, R3, S2 |
| SC06 | tête, inclinaison -45, 0, 45° | R1, R3, S2 |
| SC07 | machine entière, extrémités et milieu des courses, 5, 10, 20 N | R1, R2, R3, S2 |
| SC08 | déplacement à la main de chaque axe : effort et couple à la molette | couple ≤ 0,5 N·m |
| SC09 | inversion de sens : jeux des douilles, de l'écrou, des bagues | M2 |
| SC10 | maintien en position sans tenir la molette | M1 |
| SC11 | maintien des inclinaisons, pièce et outil | glissement à 20 N : non |
| SC12 | variation des contacts : tiges pincées ou seulement posées, joints rugueux | R1 |
| SC13 | charge latérale de 20 N hors axe | S2, S3, A1 |
| SC14 | perte de précharge : tirants, douilles, ressort de l'écrou | R1, A1 |
| SC15 | matières et remplissage : PLA, PETG, ABS, sensibilité | R1 |
| SC16 | modes propres et résonance | D1 |
| SC17 | rupture de la vis ou de l'écrou Z | T1, T2 |
| SC18 | rupture du bout Z ou du chariot Z, tiges sorties | T1, T2 |
| SC19 | rupture du collier d'outil : câbles | T2. **Mini-perceuse : FAIL connu d'avance** (756 N pour 940 de rupture) |
| SC20 | serrage des articulations (berceau, collier) : contraintes de montage | S1 |
