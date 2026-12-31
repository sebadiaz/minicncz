# r5 (pivot bas) contre r3 et r4

> **Revue indépendante : FAIL.** La comparaison 3+2 n’est pas à périmètre égal et la pesanteur est sous-estimée : lire [BUGS](BUGS.md) avant d’utiliser ces chiffres.

31-12-2026. Brut de 200. Calculs sur hypothèses ; détails : [comparaison.json](resultats/comparaison.json), [STRUCTURE](STRUCTURE.md), [COUPLES](COUPLES.md).

| | r3 (courroies, pivot au centre) | r4 (réducteurs, pivot au centre) | r5 (réducteurs, pivot bas) |
|---|---:|---:|---:|
| bras maximal sur A | 173 mm | 173 mm | **274 mm** |
| gravité autour de A, sans rappel | 39,8 N·m (berceau pendant) | 27,1 (berceau pendant) | 24,4 (brut au-dessus, **instable**) |
| couple A de service / disponible | 49 % | 53 % | 68 % rappel réglé, 138 % sans |
| souplesse 3+2 / 5 axes (µm/N) | 3,21 / 6,13 | 2,21 / 2,46 | 3,52 / 3,39 |
| mouvement perdu au coin A (µm) | 250 (jeu courroies) | 50 (1′ supposé) | **80** (1′ supposé) |
| masse du berceau hors brut | 30,4 kg | 20,1 kg | 16,6 kg |
| hauteur du centre de gravité machine | 350 mm | 350 mm | 313 mm |
| accélération qui décollerait un appui | 9,4 m/s² | 9,1 m/s² | 10,8 m/s² |
| courses X × Y × Z | 400 × 400 × 300 | 400 × 400 × 300 | 400 × **500 × 350** |
| coût | courroies, peu cher, ≈ 200 € de transmissions | 2 réducteurs, 315,60 USD lus l'unité | comme r4 ; rails, vis et banc plus longs |
| fabrication sans autre CNC | poulies et tendeurs | moins de pièces | joues et colonnes plus courtes, pas d'entretoises |

## Lecture
**Gagné :** berceau plus léger et plus court, bâti plus bas et plus stable, vis de montage accessibles, changement d'outil possible à tout angle, petits bruts nettement plus rigides (1,6 à 2,0 µm/N).

**Perdu, sur le brut de 200 :** rigidité, mouvement perdu et couple, à cause du bras de 274 mm ; équilibre instable ; rappel à régler selon la pièce ; courses plus longues.

Le pivot bas est favorable si l'usage courant est le brut de **50 à 100 mm**. Si le 200 mm doit rester la pièce de référence, la r4 (pivot au centre) est mécaniquement meilleure.
