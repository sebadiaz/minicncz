# Comparaison équitable des architectures

> **EN RECALCUL** (2026-12-30) : après [revue](revue.md), la conclusion « tripodes dominés » ci-dessous est **retirée**. Chiffres de la première
> version ([sortie-v1.txt](sortie-v1.txt)).

Date : 2026-12-30. [Critères](criteres.md) commités avant le modèle, [modèle](modele.py), [sortie](sortie.txt) (160 tirages, graines
fixes). **Simulation sur hypothèses, aucune mesure. Architecture : BLOCKED.**

Flèche sous 5 N et jeu en demi-largeur, en µm, pire pose, niveau moyen, sections optimisées à volume égal (765 cm³).

| | Principe | PLA plein | Tube alu | Membres et bâti rigides | Jeu, composants courants | Axes / liaisons à jeu |
|---|---|---|---|---|---|---|
| A | colonne, tête en porte-à-faux (L10) | 73 | 68 | 53 | 297 | 6 / 23 |
| B | colonne, berceau d'outil | 134 | 63 | 37 | 282 | 6 / 23 |
| C | portique, tête en porte-à-faux | 157 | 83 | 52 | 286 | 6 / 23 |
| D | portique, double berceau | 109 | 63 | 37 | 267 | 6 / 23 |
| E | double berceau, pivot près du bec | 189 | 64 | 31 | 267 | 6 / 23 |
| F | double tripode 55/110 | 290 | 116 | 65 | 850 | 9 / 50 |
| G | double tripode 70/150 | 665 | 163 | 75 | 804 | 9 / 50 |
| H | double tripode 55/110, base d'outil inclinée | 210 | 106 | 60 | 903 | 9 / 50 |
| I | double tripode 70/150, base d'outil inclinée | 468 | 145 | 69 | 857 | 9 / 50 |

La colonne « rigides » est une borne favorable, hors décision : il n'y reste que la souplesse des liaisons et des outils.

## Lecture
1. **Aucune variante n'atteint 15 µm**, même avec des membres et un bâti infiniment rigides (31 µm au mieux). Le verrou
   est dans les composants communs : broches, paliers, vis, serrages. Choisir une architecture maintenant ne le lève pas.
2. **A à E ne se départagent pas.** En tube aluminium, B, D et E sont à 8 % de A : bien moins que l'erreur du modèle. En
   PLA, A est devant, mais le plafond de volume est le sien. Berceau d'outil (B, D, E) : à garder ouvert.
3. **Double tripode.** À matériaux égaux l'écart tombe de ×4 (376 contre 74, PLA, sections d'origine) à **×1,5 à 1,7**
   (tube alu, dessin 55/110). Le critère écrit d'avance classe néanmoins F, G, H et I comme dominés dans les deux classes.
   Ce résultat vaut pour **ces** géométries et **ces** composants ; ce n'est pas un abandon de l'idée :
   - le jeu, trois fois plus grand, vient surtout de six vis de plus ; il disparaît si toutes les vis sont préchargées ;
   - à membres et bâti rigides, H (60) rejoint A (53) : le retard vient du bâti haut, des pivots et des rotules ;
   - la base d'outil inclinée gagne environ 10 % et ramène chaque inclinaison à ±30° ;
   - il reste 9 axes au lieu de 6, et des rotules devant balayer un demi-cône de 37 à 39°. Le débattement des embouts
     courants est à relever sur fiche ; s'il est inférieur, ces dessins sont impossibles.
4. **Précharge minimale** sous 5 N, sans marge : 22 N au palier avant de broche, 16 N sur Bo en porte-à-faux (5 N en
   berceau), 9 à 12 N par patin ou vis, 20 à 25 N sur les pivots de tripode.

## Ce qui rouvrirait le double tripode
Portique abaissé, pivots de jambe et rotules environ trois fois plus raides, vis préchargées, rotules à grand débattement
prouvées sur fiche. Il faut alors flèche/A ≤ 1 en tube alu avec le même modèle.

## Limites
- Tourillon de tête de A et C : resté en PLA dans la classe tube, et hors du plafond de volume. Cela pénalise A et C en
  classe tube (13 µm) et les favorise au volume ; sans effet sur la position des tripodes.
- Raideurs des liaisons : hypothèses communes, à remplacer par les valeurs revues des [modules](../modules/README.md).
- Pivots de jambes : jeu radial compté dans toutes les directions, favorable aux tripodes.
- Encombrements non identiques : les tripodes ont un portique plus haut (coûte sa flèche). Volume utile commun imposé.
- Optimisation limitée aux sections (0,6 à 1,8) ; ni treillis, ni nervures, ni forme libre. Collisions, modes propres,
  résistance, fluage, vitesse : **NOT RUN**.
