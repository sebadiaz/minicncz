# Colonne fixe : la pièce se déplace en X et en Y

**Question** : la machine est-elle meilleure si la colonne ne bouge plus ? **Calcul seulement, non relu. Rien n'est imprimé ni mesuré.**

**Réponse : non, pas en raideur.** Elle fléchit environ **deux fois plus** avec le modèle habituel, et encore **20 à 30 % de plus** avec une colonne supposée idéale. Le [dessin de référence](../../cad/simple/README.md) reste conseillé.

![vue](vue.png)

## Ce qui change ([dessin](../../cad/simple/colonne_fixe.scad))
| | Référence | Colonne fixe |
|---|---|---|
| Planche | X et Y côte à côte | Y seul sous la pièce ; la colonne vissée dessus |
| Axe X | sur la planche | sur une table en bois de 36 mm (2 planches de 18, 290 × 110) posée sur le chariot Y |
| Colonne | 2 tronçons sur le chariot Y | **3** tronçons identiques, sur la planche ; tirants M8 de 500 au lieu de 384 |
| Pièces imprimées nouvelles | | **aucune** (un tronçon de plus) |
| Hauteur de la pièce | | + 84 mm |

La position de la pièce par rapport à l'outil est la même. Planche à percer pour noyer les écrous des tirants, et à poser sur des cales ou pieds.

## Vérifié
`controle.py` : aucune interférence nouvelle sur 76 objets, visserie comprise, aux 27 combinaisons début / milieu / fin de X, Y, Z, angles à zéro. Les contacts pièce contre tête aux coins des courses sont **identiques à la référence** (écart 0 mm³) : ils relèvent des limites d'usage, pas de la variante. Non vérifié : inclinaisons, accès aux molettes et aux vis à la main, ordre de montage.

## Flexion sous 5 N, poses utiles, médiane (µm)
Valeurs *raide / nominal / souple*. [Tout](resultats.csv), [script](calc.py).

| Modèle | Opération | Référence | Colonne fixe |
|---|---|---|---|
| Habituel | fraisage | 66 / 139 / 359 | 167 / 276 / 679 |
| Habituel | tournage | 67 / 107 / 270 | 117 / 193 / 471 |
| Colonne idéale | fraisage | 77 / 120 / 329 | 102 / 158 / 387 |
| Colonne idéale | tournage | 63 / 99 / 258 | 77 / 123 / 299 |

Premier mode (fraisage, au repos, nominal) : 18 Hz contre 12 Hz au modèle habituel, mais 21 contre **36 Hz** avec la colonne idéale. **On ne sait donc pas laquelle vibre le moins.**

## Pourquoi
- Deux axes empilés plus une table lèvent la pièce de 84 mm ; la colonne doit monter d'autant, et s'allonge.
- L'axe Y porte la pièce loin au-dessus de ses tiges.
- La colonne est tenue par la planche : son pied et le bois sous les tirants comptent beaucoup.

## Limites
- Le modèle habituel tient la colonne par ses seules vis : il la sait **3 à 5 fois trop souple**, et la variante en souffre plus. La « colonne idéale » (modules ×5, joints pleine face, bois rigide) est une borne favorable. La vérité est probablement entre les deux.
- Hypothèses nouvelles : compression du bois en travers 800 / 400 / 150 MPa ; table traitée comme une poutre, torsion réduite à 30 % ; planche entièrement appuyée.
- Résistance, retenue du Z, jeux à l'inversion et serrages **non recalculés** pour cette variante.

```
openscad cad/simple/colonne_fixe.scad      # py, px : positions ; pz = hauteur de simple.scad moins 8
python3 studies/colonne-fixe/controle.py   # après cad/simple/controle.py, 2 min
OMP_NUM_THREADS=1 python3 studies/colonne-fixe/calc.py
```
