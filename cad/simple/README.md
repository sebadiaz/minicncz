# Machine simple : imprimer, monter, ajuster

Date : 2026-12-30. Suite à la [décision du mainteneur](../../decisions/ADR-005-machine-simple-abs.md) : un maximum de pièces en ABS, puis du bricolage.
**Dessin et contrôle sur ordinateur seulement. Rien n'a été imprimé ni mesuré.**

![ensemble](ensemble.png)

- **20 pièces imprimées, 12 modèles** (plus la pièce de réglage ; tailles et masses dans [pieces.csv](pieces.csv)), toutes ≤ 140 mm.
- **Le même axe trois fois** : X, Y et Z ont les mêmes bouts, le même chariot et des tiges Ø12.
- **Pièce et outil s'inclinent chacun de leur côté, à la main** : crans tous les 15° (pièce 0 à 90°, outil −45 à 45°), ou angle libre sans goupille.
- **Aucun moteur nécessaire pour commencer** : X et Y se tournent à la molette, Z par son accouplement. Les moteurs s'ajoutent après, aux mêmes trous.
- **Aucune pièce à faire usiner.**

## Commencer
1. **Imprimer `piece_de_reglage`** (environ 60 g pleine). Essayer tiges, roulements et douilles ; reporter le bon jeu dans [simple.scad](simple.scad) (`jeu`, `d_douille`).
2. **Imprimer un seul axe** : 1 bout moteur, 1 bout palier, 1 chariot, 1 molette. Le monter sur une planche. S'il coulisse bien, imprimer les deux autres.
3. Colonne, puis support et collier d'outil. Mesurer le col de ta mini-perceuse et changer `d_col`.
4. Berceau, corps de broche, poulie.

Tout se modifie en tête de `simple.scad`, avec OpenSCAD (gratuit) : changer la cote, F6, exporter. Les STL prêts sont dans [stl](stl/).

## Impression en ABS
- 4 parois, 30 % de remplissage, couche 0,2 à 0,3 : à essayer. Matière : 3,5 kg si tout était plein, plutôt **1,5 à 2 kg** en réalité (estimation, non tranché).
- **L'ABS a besoin d'un plateau à 90–110 °C et d'une enceinte fermée**, sinon les grosses pièces se décollent et se fendent. La Tronxy X1 d'origine n'a, à ma
  connaissance, pas de plateau chauffant : **à vérifier avant d'acheter la bobine**. Sans lui, imprimer en PETG ; mêmes fichiers.
- Retrait de l'ABS, environ 0,7 % (de mémoire) : agrandir de 1,007 dans le trancheur, puis corriger avec la pièce de réglage.
- L'ABS dégage des vapeurs irritantes : pièce aérée, ne pas rester à côté.
- STL déjà dans le bon sens. Supports utiles : `collier_outil`, `corps_broche`, logements du `support_outil`.

## Ajuster après montage
| Défaut | Remède |
|---|---|
| chariot qui a du jeu | serrer les 4 vis M4 des douilles |
| chariot dur | desserrer un bout, faire coulisser, resserrer |
| jeu dans la vis | second écrou et ressort au fond du chariot |
| axes pas d'équerre | cales (papier, clinquant) sous un bout |
| trou trop serré ; trop large | repasser au foret ; ruban ou colle époxy |

## Ce qu'on peut en attendre
Flexion calculée à la main : **0,03 à 0,09 mm sous 5 N** (`raideur.py`), avec des tiges Ø12 ; ce serait 0,1 à 0,4 en Ø8. Avec les jeux, viser **±0,2 mm**
au début. Les ±0,05 mm restent un but pour plus tard, pas une promesse de ce dessin.
Matières visées au début : cire, bois, plastique, puis laiton et aluminium par petites passes.

**Limite importante** : la pince ER32 tient des bruts jusqu'à **Ø20**. Les pièces témoins Ø25 et Ø30 demanderont un mandrin à mors, plus tard.

## Sécurité
- Montage à la main : sans risque particulier, lunettes pour couper et percer.
- **Ne pas faire tourner une broche ni couper avant une relecture par quelqu'un de compétent** et un capot transparent : une pièce en ABS peut casser. Pince, porte-pince et bague
  d'arrêt restent en acier du commerce, jamais imprimés.
- Sans moteur, Z tient par le frottement de la vis : non vérifié. Mettre une cale dessous.

## Contrôles
`python3 controle.py` (1 à 2 min) refait les STL, puis vérifie : maillages fermés, ≤ 140 mm, posés à plat, **aucune collision** dans 10 positions. Il ne vérifie ni la
solidité, ni le passage des clés, ni les câbles. Achats : [achats.csv](achats.csv), sans prix ni référence vérifiés.
