# Variante XYZAC : plateau Ø200 et pièces plus grandes

**Avant-projet comparatif, pas une machine constructible.** La variante précédente agrandissait les courses mais conservait un plateau Ø70 ; le mainteneur a signalé que la pièce paraissait trop petite. Cette géométrie tente de mieux exploiter des courses XYZ de 200 mm sans changer le nombre d'axes.

| Paramètre | Hypothèse |
|---|---:|
| Bâti hors protections | 820 × 620 × 610 mm |
| X / Y / Z | 200 / 200 / 200 mm nominal |
| Rails X / Y / Z | 560 / 440 / 300 mm |
| Plateau C | Ø200 mm |
| Pivot A | z = 220 mm |
| A / C | ±110° / 360° nominaux |
| Pointeur Z | 180 à 380 mm au-dessus du banc |
| Déport horizontal de la broche par rapport au plan du chariot Z | 137 mm |

![Vue avec brut 160 × 160 × 80](vue-neutre.png)

Le berceau, les supports, le plateau, le chariot, les rails, le portique et les fixations sont des enveloppes de composants, pas des plans de montage. L'augmentation du déport de la broche est un **désavantage mécanique important** : moment de flexion, torsion, modes de vibration et erreur au point outil doivent être repris avec sources et mesures. Ne pas traiter le plateau comme un organe tournant imprimable opérationnel. Les contraintes de la Tronxy X1 s'appliquent aux pièces spécifiques et aux maquettes, les composants critiques doivent être justifiés.

## Tests exécutés

- 19 tests unitaires (dont invariance de l'enveloppe d'un plateau circulaire lorsque C tourne, 4 coins XY à Z retiré avec petit brut, accès sur 5 faces du brut 160 × 160 × 80, disque et cube).
- 9 000 poses du grand brut, 2 860 sans interférence détectée, 6 140 avec interférence. La grille comprend des poses de pénétration et des déplacements sans stratégie de repli ; ce n'est pas un pourcentage du volume usinable. Le grand brut a logiquement davantage d'interférences que le petit.
- 121/121 positions coordonnées de la trajectoire fictive avec garde verticale 15 mm au-dessus d'un point, **sans coupe**.
- Brut rectangulaire 160 × 160 × 80 : accès au centre de la face supérieure, à un bord et aux quatre faces radiales en indexant C et en inclinant A. Les approches verticales géométriques échantillonnées passent aux points testés ; les transitions entre orientations, les chemins complets sur les faces, la matière, les outils, la tenue réelle des mors et le serrage ne sont pas prouvés.
- Disque Ø200 × 30 : centre, bord et accès radiaux ponctuels passent dans ce modèle ; aucun bridage réel au bord ou maintien de la matière n'est démontré.
- Cube 200 × 200 × 200 : 7 accès testés hors courses, interférence avec la broche en retrait ; **non accepté** par cette géométrie.

![Cas disque de diamètre 200](vue-disque.png)
![Cube 200 non accessible](vue-cube.png)

Une vraie enveloppe de pièce cubique de 200 mm à inclinaison complète exigerait un berceau et un dégagement plus grands ainsi que des courses Z/XY redéfinies ; ne pas assimiler 200 mm de translation à ce volume. La décision sur le diamètre de table et la pièce maximale appartient au mainteneur.

## Reproduction et contrôle

`node analyse.js`, `node export.js`, `openscad -o maquette.csg maquette.scad`, `node check_viewer.js` (Canvas natif optionnel). Les résultats bruts archivés .csv.gz sont régénérés par analyse.js. L'OpenSCAD est une maquette d'encombrement uniquement. La version interactive conserve les petits et grands bruts ; les positions rouges signalent les intersections de boîtes orientées conservatrices. Pour les volumes cylindriques C, l'orientation de leur boîte collision est indépendante de la rotation autour de leur propre axe, afin de ne pas faire varier artificiellement le diamètre avec C. Les pièces non circulaires conservent leur rotation réelle.

[Maquette autonome](maquette.html).

**Étapes suivantes :** arbitrer la taille maximale utile (disque, bloc, hauteur), réduire le porte-à-faux Z sans bloquer la course ou le berceau, dimensionner les paliers A/C et leurs appuis, puis valider la structure, la tenue des pièces, les contraintes d'imprimante et la sécurité. Rien n'est commandé ni fabriqué.
