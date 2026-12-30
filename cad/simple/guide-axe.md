# Monter le premier axe, à la main

Le même module sert pour X, Y et Z. **Un seul à imprimer pour l'instant.** Vérifié sur ordinateur seulement ; jamais monté en vrai.

![vue éclatée](images/eclate.png)

| N° | Pièce | Qté | N° | Pièce | Qté |
|---|---|---|---|---|---|
| 1 | chariot (imprimé), 4 vis M4×35 et écrous M4 | 1 | 11 | rondelle de calage 8×14×1 | 2 |
| 2 | douille LM12UU | 4 | 12 | bout palier (imprimé) | 1 |
| 3 | écrou laiton fixe, 4 vis M3×16 | 1 | 13 | roulement 608 | 1 |
| 4 | ressort | 1 | 14 | vis M3×8 et rondelle large | 2 |
| 5 | écrou laiton mobile, 2 vis M3×30 | 1 | 15 | molette (imprimée), vis M4×12 | 1 |
| 6 | tige lisse Ø12 × 250 | 2 | | écrou M8, sous le chariot | 4 |
| 7 | vis Tr8x2 × 300, **avance 2 mm** | 1 | 17 | vis à bois 5×50 | 6 |
| 8 | bout moteur (imprimé) | 1 | 18 | vis M4×12 | 4 |
| 9 | roulement 608 | 2 | 19 | vis M3×8 et rondelle large | 4 |
| 10 | bague d'arrêt Ø8 | 2 | | | |

## Imprimer
[Vérifier l'imprimante](imprimante.md), puis `piece_de_reglage`, puis `bout_palier`, `molette`, `bout_moteur`, `chariot` : fichiers dans [stl](stl/), déjà dans le bon sens. PLA, 4 parois,
30 %. Environ 680 g si tout était plein. Pas de support, sauf défaut constaté : la fente du chariot est portée par de petits voiles.

## Préparer
- Ébavurer. **Scier les voiles de la fente du chariot**, sur ses deux flancs, sinon les douilles ne se serrent pas.
- Repasser au foret : passages à 3, 4, 5, 8. Les trous des M4×12 et des M3 sont plus petits **exprès** : la vis y fait son filet. Visser lentement, sans forcer.
- Mesurer les vis à bois : tête ≤ Ø10. Tête fraisée : ajouter une rondelle.

## Monter
Lunettes pour percer et couper. Outils : clés Allen 2,5, 3 et celle des bagues d'arrêt, clé plate de 7, tournevis, perceuse et forets, scie fine, pied à coulisse, colle.

| | |
|---|---|
| **1. Chariot.** 4 douilles jusqu'au fond, une vis M3×8 avec rondelle pour chacune : la rondelle mord sur la douille, **pas sur la tige**. Écrous M4 dessous, M4×35 dessus, sans serrer. Poser aussi 4 écrous M8 dessous, une goutte de colle autour, pas dans le filet : le banc et la machine en ont besoin, et ils n'entrent plus après l'étape 7. Même chose pour Y et Z. | ![1](images/etape1.png) |
| **2. Écrou fixe**, côté bout moteur : 4 vis M3×16. | ![2](images/etape2.png) |
| **3. Ressort, écrou mobile, vis.** Visser la vis Tr8 dans l'écrou fixe, traverser le ressort, visser l'écrou mobile jusqu'à comprimer le ressort à 12 mm, tourner pour aligner ses trous (tous les quarts de tour), poser les 2 M3×30. **Il doit coulisser d'un millimètre sur ces vis** : ne pas les serrer sur lui. | ![3](images/etape3.png) |
| **4. Tiges**, une par une, dans l'axe des douilles, sans taper : les billes tombent facilement. | ![4](images/etape4.png) |
| **5. Bout moteur.** Sur la vis : une bague, puis une rondelle. Un 608 entre par la fenêtre, l'autre par la face côté chariot ; tous deux contre la cloison du milieu. Rondelle et seconde bague par la fenêtre. Enfiler le bloc sur la vis et les tiges. **Le bout de la vis s'arrête à 20 mm de la face extérieure** ; à l'autre bout, 30 mm dépasseront du palier pour la molette. Tourner la bague côté chariot pour voir sa vis par le trou Ø7 du dessus. Pousser les deux bagues l'une vers l'autre, serrer : la vis ne doit ni avancer ni reculer. Bloquer les tiges, 2 M4×12. | ![5](images/etape5.png) |
| **6. Bout palier**, son 608, 2 M3×8 avec rondelle, 2 M4×12. Molette, 1 M4×12. | ![6](images/etape6.png) |
| **7. Sur la planche.** Amener le chariot près d'un bout, visser ce bout (avant-trous de 3 mm dans la planche) ; l'amener à l'autre, visser l'autre. Il s'aligne tout seul. | ![7](images/etape7.png) |

## Régler
1. Serrer les 4 M4×35 par quarts de tour, en faisant coulisser, jusqu'à supprimer le jeu sans freiner.
2. Vis dure à un bout : desserrer ce bout, y amener le chariot, resserrer.
3. Course : **111 mm**. S'arrêter à 4 mm des bouts ; il n'y a pas de butée.
4. Passer au [banc de contrôle](banc/README.md), une fois validé.

## Remplacer une pièce
Tout se démonte à rebours. Molette, bagues, 608 du palier : sans toucher au chariot. Douille : ôter le bout palier, les tiges, la rondelle. Écrous : ôter le bout palier et la vis.
