# Berceau A/C — nomenclature et composants

Mise à jour après autorisation des sites fabricants. **LU** = fiche ouverte et cotes relevées ; les prix sont ceux du fabricant en dollars, **pas une source d'achat** (règle : Castorama direct ou Amazon, à vérifier à la main). Rien n'est commandé. THK liste le RB 8016 mais ses charges exigent un compte ; la page SKF n'affiche ses données que par script ; Gates refuse l'accès automatique.

| Rep. | Qté | Fonction, assemblage | Candidat | Cotes (mm) | Indication | Prix | État |
|---|---:|---|---|---|---|---|---|
| R1 | 1 paire | palier A positionné, dos à dos, serré par écrou | SKF 7008 appariés | 40 × 68 × 15 | [distributeur](https://uk.rs-online.com/web/p/ball-bearings/0461295) | inconnu | NON VÉRIFIÉ |
| R2 | 1 | palier A libre | SKF 6008 : C 17,8 kN, C0 11 kN | 40 × 68 × 15 | catalogue SKF « Rolling bearings » fourni par le mainteneur, p. 278 | inconnu | LU |
| R3 | 1 | palier C à rouleaux croisés, vissé sur la traverse | THK RB8016 | 80 × 120 × 16 | [THK](https://www.thk.com/jp/en/products/cross_roller_ring/cross_roller_ring/rb/rb/) | inconnu | NON VÉRIFIÉ |
| M1 | 1 | moteur C | StepperOnline 23HS16-0884S, 0,6 N·m | 57 × 57 × 42, arbre 6,35 × 20,6, 500 g | [fiche](https://www.omc-stepperonline.com/nema-23-bipolar-1-8deg-0-6nm-85oz-in-0-88a-6-6v-57x57x41mm-4-wires-23hs16-0884s) | 15,28 $ | LU |
| M2 | 1 | moteur A | StepperOnline 23HS30-2804S, 1,9 N·m, 2,8 A | 57 × 57 × 76,5, arbre 8 × 22 | [fiche](https://www.omc-stepperonline.com/nema-23-bipolar-1-9nm-269-06oz-in-2-8a-57x57x76mm-4-wires-8mm-shaft-23hs30-2804s2) | 18,26 $ | LU |
| M3 | 1 | moteur Z avec frein à manque de courant | StepperOnline 23HS22-2804D-B200, 1,26 N·m, frein 2 N·m 24 V | 57 × 57, corps 88, arbre 8 × 21 | [fiche](https://www.omc-stepperonline.com/nema-23-stepper-126nm178ozin-w-brake-friction-torque-20nm283ozin-23hs22-2804d-b200.html) | 50,70 $ | LU |
| T1 | 2 courroies | réduction A, 15/90 deux fois (36), avec équilibrage | Gates PowerGrip HTD 740-5M et 600-5M ; largeurs standard 9, 15, 25 | pas 5 ; entraxes 231,0 et 157,4 | [catalogue Gates 20211, 2020, chez RS](https://docs.rs-online.com/7951/A700000007254824.pdf), p. 200-201 | inconnu | longueurs LUES ; couple admissible et poulies NON LUS |
| T2 | 1 courroie | axe C, poulies 23 et 115 dents (5) | Gates PowerGrip HTD 447-3M | pas 3, 149 dents, entraxe 111,5 | [catalogue Gates 20211, 2020, chez RS](https://docs.rs-online.com/7951/A700000007254824.pdf), p. 198 | inconnu | longueur LUE ; largeur, couple et poulies NON LUS |
| F1 | 2 | frein A, disque Ø160 et étrier | étrier de vélo : tenue durable non démontrée | — | — | — | INCONNU |
| F2 | 1 | bride du plateau C | à concevoir | — | — | — | INCONNU |
| S1 | 2 | joues, caisson 36 × 140 × 8, alu ou acier, vissé | tube du commerce à trouver | longueur 241 | — | — | INCONNU |
| S2 | 1 | traverse, caisson 180 × 60 × 10 | idem | longueur 398 | — | — | INCONNU |
| S3 | 2 | tourillons Ø40 | acier rectifié, portées à usiner par un tiers | — | — | — | INCONNU |
| P1 | — | supports de capteur, carters, gabarits | imprimés sur Tronxy X1 (PLA ou PETG) | ≤ 140 | — | filament | à dessiner |

Couple de courroie, charges, rigidité, jeu et précharge des paliers : **non lus**. Restent à obtenir : charges du RB 8016, précharge et charges d'une paire 40 × 68 (le catalogue général SKF lu ne donne pas de 7008 à contact oblique ; les roulements de précision sont dans un autre catalogue), tables de puissance Gates.
