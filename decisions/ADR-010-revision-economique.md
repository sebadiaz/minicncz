# ADR-010 : révision économique, indexée et en tube acier (proposé)

Date : 2027-01-02. Statut : **proposé**, à confirmer par le mainteneur après relecture.

## Contexte
Les axes A et C à réducteurs harmoniques coûtent à eux seuls plus de 630 $. Le mainteneur veut une machine fabriquée autant que possible sur la Tronxy X1, sans pièces industrielles coûteuses.

## Décision proposée
[cad/eco](../cad/eco/README.md) devient la voie active : tube carré acier 25, tiges filetées, contreplaqué, pièces imprimées, portique fixe, A et C indexés et bloqués mécaniquement.

## Compromis
- Pas de cinq axes simultané (3+2 manuel) : renoncement par rapport à [ADR-008](ADR-008-fraiseuse-5-axes.md).
- Raideur et précision bien inférieures aux études r4 à r7 ; les objectifs exploratoires 0,10 / 0,05 / 0,02 mm **ne sont pas visés** par cette révision.
- Courses XYZ et plage de A réduites ; le cube géométrique de 200 mm est conservé.

Les études précédentes restent en référence pour les renforts.

## Suite (2027-01-02)
Sur remarque du mainteneur, la structure passe en tasseaux et boulons : [cad/bois](../cad/bois/README.md). Le tube acier 25 est abandonné comme structure ; la cinématique de cad/eco reste la référence.
