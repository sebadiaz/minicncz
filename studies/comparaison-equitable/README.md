# Comparaison équitable des architectures

Date : 2026-12-30, deuxième version, corrigée après [revue indépendante](revue.md) (corrections non relues). [Critères](criteres.md),
[modèle](modele.py), [sortie](sortie.txt) (160 tirages, graines fixes, 7 min), [balayage des tripodes](balayage.txt),
[première version](sortie-v1.txt). **Simulation sur hypothèses, aucune mesure. Architecture : BLOCKED.**

Flèche sous 5 N et jeu en demi-largeur, en µm, pire pose, niveau moyen, sections optimisées à gabarit égal (765 cm³).

| | Principe | PLA plein | Tube alu | Membres et bâti rigides | Jeu, composants courants | Axes / liaisons à jeu | Verdict |
|---|---|---|---|---|---|---|---|
| A | colonne, tête en porte-à-faux (L10) | 73 | 56 | 39 | 297 | 6 / 23 | non départagée |
| B | colonne, berceau d'outil | 134 | 63 | 37 | 282 | 6 / 23 | non départagée |
| C | portique, tête en porte-à-faux | 157 | 71 | 39 | 286 | 6 / 23 | non départagée |
| D | portique, double berceau | 109 | 63 | 37 | 267 | 6 / 23 | non départagée |
| E | double berceau, pivot près du bec | 189 | 64 | 31 | 267 | 6 / 23 | non départagée |
| F | double tripode 55/110, base droite | 521 | 130 | 64 | 848 | 9 / 50 | éliminée |
| H | double tripode 55/110, base inclinée | 380 | 110 | 58 | 902 | 9 / 50 | éliminée |
| J | double tripode 55/80, base inclinée, pivots écartés | 204 | 79 | 45 | 825 | 9 / 50 | non départagée |
| K | double tripode 70/65, base inclinée, pivots écartés | 169 | 70 | 42 | 702 | 9 / 50 | non départagée |

## Lecture
1. **Le double tripode reste ouvert.** Raccourcir les jambes de 110 à 65–80, écarter leurs pivots de 60 et incliner la base d'outil de 30°
   ramène la flèche en tube de 110 à 70–79 µm, au niveau de C (71). Notre rejet précédent venait d'un mauvais dessin, pas du principe.
2. **Il ne bat pourtant personne**, et A le bat nettement en PLA (73 contre 169). Son handicap est le jeu : 2,4 à 2,8 fois celui de A, avec
   neuf axes et 50 liaisons à jeu au lieu de 23. Précharger toutes les vis réduit l'écart sans l'annuler.
3. **A à E ne se départagent pas** dans les deux classes à la fois. En tube, de 56 à 71 µm, l'écart est sous l'incertitude du modèle.
4. **Aucune n'atteint 15 µm**, même à membres et bâti infiniment rigides (31 au mieux). Broches, paliers, vis et serrages communs
   passent donc avant l'architecture : c'est l'objet de la [matrice des modules](../modules/README.md).
5. **Précharge minimale** sous 5 N, sans marge : 22 N au palier avant de broche ; 16 N sur Bo en porte-à-faux, 5 N en berceau ; 8 à 12 N par
   guidage de A à E, 15 à 22 N sur X et Y des tripodes ; 6 à 8 N aux pivots de J et K, contre 18 à 21 pour F et H.

## Ce qui départagerait
Fiche de rotule tenant un demi-cône de 38 à 39° (sinon J et K sont impossibles) ; collisions à jambes courtes ; raideur réelle d'un
assemblage tube et PLA (essai non motorisé, [backlog](../../docs/12-backlog.md)) ; raideurs et jeux des modules retenus.

## Limites
- **En faveur des tripodes** : leur géométrie a été balayée, pas celle de A à E ; plateformes et bases rigides ; pivots de jambe sans jeu
  axial majoré ; K est en bord de grille et sa plateforme de rayon 70 risque de dépasser 140 mm d'impression.
- **En faveur de A à E** : 160 à 250 cm³ de leurs membres (tourillon, axe C et autres) échappent au plafond de gabarit ; en tube, leur matière est
  de 298 à 438 cm³ contre 235 à 239 pour J et K. À l'inverse, le bâti de A (319 cm³ de tube) est quatre fois plus léger que celui de J et K (1 310 à 1 345).
- Raideurs de liaison supposées, pas encore remplacées par celles des modules. Classement A, B, D sensible à celle des assemblages.
- Optimisation des sections (0,6 à 1,8) seulement ; ni treillis, ni nervures. Collisions, modes propres, résistance, fluage, vitesse : **NOT RUN**.
