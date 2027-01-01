# ADR-009 — Cube réel de 200 mm dans le domaine accessible

Date : 2026-12-31. Statut : exigence du mainteneur clarifiée ; solution géométrique candidate, non dimensionnée.

L'objectif ne se limite pas à trois courses de 200 mm. Un brut cubique de 200 × 200 × 200 mm doit pouvoir tourner et être atteint aux extrémités. Vérifier explicitement les cinq faces accessibles, coins/arêtes compris, en conservant la sixième face de serrage comme reprise. La fraiseuse reste soustractive à 5 axes (XYZAC) selon [ADR-008](ADR-008-fraiseuse-5-axes.md) ; pas de retour à la machine tour-fraiseuse à six coordonnées.

Ne pas figer la géométrie des variantes précédentes : la table XY mobile et le grand plateau ne résolvaient pas ce besoin. Étudier un portique XYZ mobile au-dessus d'un berceau AC stationnaire, la bascule passant au centre du cube et une fixation rehaussée pour dégager les coins. Les courses réelles doivent être dérivées des enveloppes balayées, pas du nombre 200. Le premier modèle numérique et les premiers tests sont dans [l'étude cube-200](../studies/fraiseuse-5-axes/cube-200/README.md). Les cotes, masse chargée, rigidité, composants, sécurité et coût ne sont pas validés. Les études comparatives précédentes sont conservées.

## Révision 2 du modèle (31-12-2026)

Le mainteneur a demandé de poursuivre après le signalement des interpénétrations de la broche. Le modèle de travail est désormais [cube-200-r2](../studies/fraiseuse-5-axes/cube-200-r2/README.md) ; la première version est conservée. Exigences inchangées.

## Révision 5 à l’étude : pivot bas (31-12-2026)

Demande du mainteneur : axe A sous le plateau. [cube-200-r5](../studies/fraiseuse-5-axes/cube-200-r5/README.md). Géométrie vérifiée ; sur le brut de 200, rigidité et couple moins bons qu’en r4. Choix r4 / r5 non tranché : il dépend de la taille de pièce courante.

## Révision 6 (01-01-2027)
Pivot bas retenu par le mainteneur. [cube-200-r6](../studies/fraiseuse-5-axes/cube-200-r6/README.md) : défauts de la r5 traités, aucune cible de précision atteinte, non fabricable.

## Révision 4 (31-12-2026)

Modèle de travail : [cube-200-r4](../studies/fraiseuse-5-axes/cube-200-r4/README.md). Courroies remplacées par des réducteurs harmoniques sur A et C ; aucun objectif de précision tenu sous 50 N.

## Révision 3 (31-12-2026)

Modèle de travail : [cube-200-r3](../studies/fraiseuse-5-axes/cube-200-r3/README.md). Le mainteneur demande désormais un usinage **5 axes simultanés** ; les calculs de r3 ne le montrent pas atteignable avec précision avec les courroies.
