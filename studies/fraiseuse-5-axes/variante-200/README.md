# Variante XYZAC : courses 200 mm, petit plateau Ø70

Avant-projet comparatif, non qualifié. La géométrie de référence XYZAC est conservée, mais les trois axes linéaires ont chacun une course nominale de 200 mm (±100).

- Bâti 700 × 520 × 560 mm hors capot. Rails X 450 mm, Y 380 mm, Z 300 mm. Déduits des entraxes des patins, courses et marges géométriques de 13/13/12 mm aux extrémités, pas de composants commerciaux qualifiés.
- L'échantillonnage nominal de 9 000 poses trouve 8 152 sans interférence et 848 avec interférence. 19 tests de logique réussis ; 4 coins XY à Z retiré libres dans ce modèle. 121/121 points coordonnés à garde 15 mm. Aucun de ces chiffres ne mesure un volume d'usinage continu.
- La pièce reste un petit moyeu de 25 ou 30 mm et le plateau Ø70. L'augmentation des courses ne signifie pas un cube usinable de 200 mm. Suite au retour du mainteneur sur les proportions, comparer [la variante grand plateau Ø200](../plateau-200/README.md).

![Vue cotée](vue-neutre.png)

Reproduction : `node analyse.js`, `node export.js`, `openscad -o maquette.csg maquette.scad`, `node check_viewer.js` (Canvas natif optionnel).
Les CSV compressés sont régénérés en clair par analyse.js. Aucun résultat de rigidité, serrage, précision ou sécurité ; pas de fabrication/achat.

[Maquette autonome](maquette.html).
