# Monter le premier axe, à la main

Le même module sert pour X, Y et Z. **Un seul à imprimer pour l'instant.** Vérifié sur ordinateur seulement ; jamais monté en vrai.

![vue éclatée](images/eclate.png)

| N° | Pièce | Qté | N° | Pièce | Qté |
|---|---|---|---|---|---|
| 1 | chariot (imprimé), 4 vis M4×35 et écrous M4 | 1 | 11 | rondelle de calage 8×12×1 | 2 |
| 2 | douille LM12UU | 4 | 12 | bout palier (imprimé) | 1 |
| 3 | écrou laiton fixe, 4 vis M3×16 | 1 | 13 | roulement 608 | 1 |
| 4 | petit ressort, un par vis M3×30 | 2 | 14 | vis M3×8 et rondelle large | 2 |
| 5 | écrou laiton mobile, 2 vis M3×30 | 1 | 15 | molette (imprimée), vis M4×12 | 1 |
| 6 | tige lisse Ø12 × 249 (248 à 250) | 2 | | écrou M8, sous le chariot | 4 |
| 7 | vis Tr8x2 × 300, **avance 2 mm** | 1 | 17 | vis à bois 5×50, rondelle M5 si tête fraisée | 6 |
| 8 | bout moteur (imprimé) | 1 | 18 | vis M4×12 | 4 |
| 9 | roulement 608 | 2 | 19 | vis M3×8 et rondelle large | 4 |
| 10 | bague d'arrêt Ø8 | 2 | | | |

## Imprimer
[Vérifier l'imprimante](imprimante.md), puis `piece_de_reglage`, puis `bout_palier`, `molette`, `bout_moteur`, `chariot` : fichiers dans [stl](stl/), déjà dans le bon sens. PLA, 4 parois,
30 %. Environ 680 g si tout était plein. Pas de support, sauf défaut constaté : la fente du chariot est portée par de petits voiles.

## Préparer
- **Tiges Ø12 : les acheter coupées à 249 mm.** Trempées, elles ne se scient pas. Sinon : disque à tronçonner, tige dans un étau, écran facial, rien d'inflammable autour ; ébavurer, tenir les douilles à l'écart.
- Ébavurer. **Scier les voiles de la fente du chariot**, sur ses deux flancs, sinon les douilles ne se serrent pas.
- Repasser au foret **seulement** : Ø4, les 4 trous des M4×35 du chariot ; Ø5, les 6 trous des vis à bois ; Ø8, les 4 trous M8 du chariot. **Aucun autre** : les M4×12 et les M3 font leur filet dans le plastique. Visser lentement, sans forcer.
- Essayer un 608 dans le bout palier **avant** le bout moteur, d'où il est plus dur à ressortir.
- Mesurer les vis à bois : tête ≤ Ø10. Tête fraisée : ajouter une rondelle.

## Monter
Lunettes pour percer et couper. Outils : clés Allen 2,5, 3 et celle des bagues d'arrêt, clé plate de 7, tournevis, perceuse et forets, scie fine, pied à coulisse, colle.

| | |
|---|---|
| **1. Chariot.** 4 douilles jusqu'au fond, une vis M3×8 avec rondelle pour chacune : la rondelle mord sur la douille, **pas sur la tige**. Écrous M4 dessous, M4×35 dessus, sans serrer. Poser aussi 4 écrous M8 dessous, tenus par un ruban adhésif : le banc et la machine en ont besoin, et ils n'entrent plus après l'étape 7. Même chose pour Y et Z. | ![1](images/etape1.png) |
| **2. Écrou fixe**, côté bout moteur : 4 vis M3×16. | ![2](images/etape2.png) |
| **3. Vis, écrou mobile, 2 ressorts.** Passer les 2 M3×30 dans l'écrou mobile, un ressort sur chacune. Visser la vis Tr8 dans l'écrou fixe, puis dans l'écrou mobile, en le tournant par ses deux M3. Arrêter quand sa bride est à **1,5 mm sous la face du chariot**, puis visser les M3 dans le plastique. **Il doit coulisser d'un millimètre sur elles** : ne pas les serrer sur lui. | ![3](images/etape3.png) |
| **4. Tiges**, une par une, dans l'axe des douilles, sans taper : les billes tombent facilement. | ![4](images/etape4.png) |
| **5. Bout moteur.** Un 608 entre par la fenêtre, l'autre par la face côté chariot ; tous deux contre la cloison du milieu. **Hors du bloc**, serrer une bague sur la vis à **41 mm** de son bout, puis une rondelle. Enfiler le bloc sur la vis et les tiges, celles-ci poussées **à fond**. Par la fenêtre : rondelle, seconde bague. La pousser contre le roulement, serrer : la vis tourne mais n'avance ni ne recule. Le trou Ø7 du dessus sert à retoucher la première bague. Bloquer les tiges, 2 M4×12. | ![5](images/etape5.png) |
| **6. Bout palier**, son 608, 2 M3×8 avec rondelle, tiges à fond, 2 M4×12. Molette, 1 M4×12, **à 2 mm du palier**. | ![6](images/etape6.png) |
| **7. Sur la planche.** Amener le chariot près d'un bout, visser ce bout (avant-trous de 3 mm dans la planche) ; l'amener à l'autre, visser l'autre. Il s'aligne tout seul. | ![7](images/etape7.png) |

## Régler
1. Serrer les 4 M4×35 par quarts de tour, en faisant coulisser, jusqu'à supprimer le jeu sans freiner.
2. Vis dure à un bout : desserrer ce bout, y amener le chariot, resserrer.
3. Course : **113 mm**, soit 56 tours. Il n'y a pas de butée : **au premier contact, c'est fini, ne pas forcer**. En usage normal, s'arrêter 4 mm avant. Après un choc, recontrôler les deux bagues.
   Ne jamais mettre une bague Ø8 sur la vis comme butée : elle pousserait sur les roulements.
4. Passer au [banc de contrôle](banc/README.md), une fois validé.

## Remplacer une pièce sans refaire l'ensemble
| Pièce | À ôter |
|---|---|
| molette, 608 du palier | molette, 2 vis M3 |
| vis, écrous, ressorts | molette, bagues d'arrêt et bout moteur ; le palier reste en place |
| douille | bout palier, tiges, sa vis M3 ; écarter la fente avec une lame de 1,5 mm |
| 608 du bout moteur | sortir le bloc. Pousser d'abord celui côté chariot, clé Allen de 3 passée en biais par la fenêtre ; puis l'autre, tige droite Ø10. **Jeter un roulement sorti en force** |
| un bout ou le chariot | seule cette pièce est réimprimée ; tout le reste se remonte |
| tige | bout palier, 2 vis M4 |

Un filet abîmé dans le plastique : vis plus longue si la cote le permet, sinon réimprimer cette pièce seule.
