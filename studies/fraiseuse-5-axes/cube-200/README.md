# XYZAC — cube réel 200 × 200 × 200 mm

**Avant-projet d'encombrement uniquement, non constructible en l'état.** Le mainteneur a constaté que le cube de 200 mm ne pouvait ni tourner ni être atteint aux extrémités dans la variante grand plateau. Le besoin porte donc sur la **pièce** de 200 mm dans chaque dimension et non seulement sur les courses nominales.

![Cube incliné A=110°, C=45°, outil retiré](vue-rotation.png)
![Coin inférieur de la face latérale](vue-coin-bas.png)

## Géométrie candidate

Fraiseuse soustractive conventionnelle XYZAC à broche verticale, trois translations côté outil, deux rotations côté pièce. Le portique mobile Y a deux appuis sur des guidages latéraux, X déplace le chariot, Z déplace un coulant. Le berceau A à deux paliers est stationnaire sur le banc. La table C est intégrée au berceau et pivote sur son Z local. La rotation de coupe de la fraise n'est pas un sixième axe.

| Paramètre | Hypothèse géométrique |
|---|---:|
| Bâti, hors protections | 820 × 780 mm |
| Hauteur à Z retiré | 1 118 mm, base de −24 mm au moteur à +1 094 mm |
| Courses nominales X / Y / Z | 400 / 400 / 300 mm |
| X / Y / Z, rails | 620 / 680 / 450 mm |
| Plage Z pointe outil | 220 à 520 mm |
| A / C | ±110° / 360° |
| Plateau C | Ø300 mm |
| Centre de bascule A | z = 280 mm ; centre géométrique du cube |
| Écart face supérieure du plateau / dessous du cube | 45 mm (interface de fixation candidate) |

Le pivot passe désormais par le centre du cube au lieu du bas du brut. Un cube centré possède une demi-diagonale de 173,2 mm ; une bascule qui est au niveau de la fixation exige au contraire de loger un porte-à-faux bien plus grand. Le berceau stationnaire évite de translater la masse du cube et de son plateau sur les axes X/Y. La traverse du berceau est reculée sous le plateau ; l'interface de fixation relève le brut de 45 mm au-dessus du plateau pour laisser le nez de broche atteindre les bords inférieurs. La version d'essai à écart de 10 mm butait sur le plateau à 12 des 45 points contrôlés (trois sur chacun des quatre bords bas). Après correction, les 45/45 étaient libres.

La hauteur et le coulant Z sont un compromis, pas un design mécanique validé. Le coulant est un guide mobile qui traverse des paliers fixes du chariot X ; ses rails et vis de longueur indicative restent à détailler. Les moteurs, entraînements, appuis, vis, patins et couplages visibles sont des encombrements, pas des références commerciales. Aucun frein, maintien réel du cube, capot, câblage, précision, stabilité vibratoire, vitesse, rigidité ou résistance n'est qualifié. Un cube massif représente 8 litres de matière : il faut connaître la masse réelle et ses effets sur A/C, la tenue de l'ensemble, les appuis et le bâti avant toute fabrication.

## Preuves géométriques exécutées

| Essai | Résultat dans le modèle | Ce qui est testé |
|---|---:|---|
| Rotation de A/C, outil retiré | 3 240 / 3 240 | A de −110 à +110 par 5°, C de 0 à 355 par 5° |
| Translation X/Y, outil retiré | 81 / 81 | Grille X,Y de −200 à +200 par 50 mm |
| Approches des cinq faces | 605 / 605 | Grille 11 × 11 de chaque face, pas 20 mm, coins et arêtes inclus ; approche verticale échantillonnée |
| Mouvement coordonné XYZAC | 121 / 121 | Garde verticale de 15 mm, sans coupe |
| Démonstration des coins | 855 / 855 | 44 segments, repli + déplacement + changement d'orientation + approche à 1 mm de la surface |
| Face inférieure clamped | ÉCHEC | Interface de fixation, plateau et broche se heurtent : reprise requise |

Les faces sont orientées l'une après l'autre vers la fraise par A et C. En particulier, les cinq faces ne signifient pas six faces accessibles dans un seul serrage. On distingue l'approche à un point de l'enlèvement de matière, et une grille de poses échantillonnées d'une preuve continue. Aucun parcours FAO complet, aucune dureté matière, ni précision de position réelle démontrée.

Les contrôles SAT utilisent des boîtes orientées conservatrices entourant les modèles (cylindres C : orientation de boîte indépendante de leur rotation propre). Les paires de guidage intentionnellement emboîtées et certaines liaisons internes ne sont pas incluses. Les composants omis (mors réels, jeux, carters, câbles et butées) peuvent introduire des collisions supplémentaires. Le contrôle de continuité volumique à 0,25 mm ne démontre ni l'assemblage ni la transmission de charge.

## Suite

1. Confirmer taille maximale de pièce, matière et masse. L'objectif de cube 200 est désormais le cas dimensionnant ; les petits moyeux restent des cas fonctionnels secondaires.
2. Dimensionner le berceau A/C, ses deux paliers, le plateau, la fixation, freins/maintien sous charge et les transmissions. Calcul de charge sous gravité et effort de coupe, précision du pivot, inertie, limites de mouvement. Revue indépendante qualifiée.
3. Vérifier la structure du portique mobile, surtout le coulant Z en extension maximale, précharge rail, jeu vis, rigidité relative outil/pièce, torsion du portique et synchronisation des côtés Y. Comparer à une alternative si trop souple. Ne pas réduire la hauteur ou le dégagement en perdant l'accès aux coins.
4. Redessiner interfaces et protections dans la vraie CAO, simulation de toutes les trajectoires et métrologie ; Tronxy X1 seulement pour les pièces réellement adaptées à la petite FDM, matériaux et composants critiques qualifiés. Aucun achat, fabrication risquée, mise sous tension ou usinage à ce stade.

## Reproduction

[Maquette interactive autonome](maquette.html) et [OpenSCAD par coordonnées](maquette.scad).

```sh
node analyse.js
node check_path.js
node export.js
openscad -o maquette.csg maquette.scad
# Contrôle du lecteur (Canvas natif optionnel)
# npm install @napi-rs/canvas
node check_viewer.js
```

OpenSCAD accepte neutre et incliné (CSG, pas de STL de fabrication). Le lecteur a passé ses contrôles de logique et rendus Canvas natifs ; navigateur complet non testé, le site propriétaire requiert une connexion. Les scripts régénèrent les .csv fournis compressés. Les études antérieures restent historiques/comparatives ; voir [ADR-009](../../../decisions/ADR-009-cube-200.md).
