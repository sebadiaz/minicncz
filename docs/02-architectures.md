# Architectures à comparer

## A — Référence conventionnelle
X/Y/Z + tête inclinable B + broche pièce C, avec verrouillage et outil fixe pour tourner. Précédents : Mazak INTEGREX, DMG MORI Turn & Mill. Bon comparateur de rigidité, accès et coût.

## B — Cinématique hybride
Porte-pièce à mandrin fixe en orientation, éventuellement axe C indexé ; tripode porte-outil à deux inclinaisons et avance, complété par deux déplacements transversaux. Une broche de tournage n'est pas automatiquement un axe C de fraisage continu.

## C — Hypothèse originale double tripode
Deux mécanismes à trois actionneurs en parallèle, montés face à face sur un bâti commun. Chaque module a nominalement 1 translation et 2 rotations si ses liaisons imposent les contraintes nécessaires. La pièce tourne dans un mandrin indépendant ; outil de coupe rotatif distinct. Ajouter deux glissières orthogonales pour rendre l'accès transversal indépendant. Jusqu'à 9 axes commandés (6 actionneurs + 2 glissières + C), mais pas neuf degrés de liberté relatifs utiles ; les transformations et rangs réels restent à établir.

```text
 Bâti rigide commun
 [glissières] [tripode P] → mandrin / PIÈCE   OUTIL / broche ← [tripode O]
             1T + 2R + C                         1T + 2R
```

La rotation autour de l'axe de la fraise n'est pas en général un axe de positionnement nécessaire ; un outil fixe de tournage impose en revanche une orientation angulaire contrôlée.

## D — Alternative simplifiée
Mandrin fixe, outils de tournage rigides, module de perçage/fraisage axial et radial, C indexé. Permet de comparer les pièces témoins sans développer tout le système.

Résultats préliminaires (limites d'inclinaison, mouvement parasite, accès) : [étude L1](../studies/L1-benchmark-architectures/README.md).

Priorité du mainteneur (2026-12-29) : double tripode, les deux côtés inclinables ([étude L3](../studies/L3-double-tripode/README.md)).

## Décision à produire
Pour chaque architecture : volume accessible **avec outil et bridage**, nombre de liaisons, mobilité et singularités, rigidité directionnelle (efforts transmis aux deux côtés), jeu, calibration, collisions, masse, coûts, fabricabilité sur petite FDM (nombre et quantité de pièces imprimées, exceptions, volume, assemblage), accès aux outils, sûreté. Comparer à partir des mêmes pièces et essais. Les deux tripodes ne sont pas un choix irréversible.
