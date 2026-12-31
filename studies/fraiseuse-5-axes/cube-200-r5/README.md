# XYZAC cube 200 — révision 5, pivot bas

31-12-2026. **Étude de géométrie et de faisabilité, non fabricable en l'état, aucune mesure.** Les révisions [r3](../cube-200-r3/README.md) et [r4](../cube-200-r4/README.md) sont conservées.

L'axe de basculement A passe 20 mm sous le dessus du plateau (5 mm sous le plateau) au lieu du centre du brut.

| Document | Contenu |
|---|---|
| [CINEMATIQUE](CINEMATIQUE.md) | architectures, hauteur, collisions, vues |
| [COUPLES](COUPLES.md) | gravité, rappel, perte d'énergie |
| [STRUCTURE](STRUCTURE.md), [PRECISION](PRECISION.md) | éléments finis, précision |
| [COMPARAISON](COMPARAISON.md) | r5 contre r3 et r4 |
| [BOM](BOM.md), [ASSEMBLY](ASSEMBLY.md), [SAFETY](SAFETY.md), [BUGS](BUGS.md) | écarts, montage, risques, défauts |
| [VALIDATION](VALIDATION.md), [CRITERES](CRITERES.md) | statuts et seuils |

```sh
node analyse.js && node check_path.js && node check_montage.js
node calc/transmissions.js && node calc/collisions.js && node calc/sens_de_a.js && node calc/comparaison.js
FEM_CACHE=/tmp/femcache5 python3 fem/etude.py     # environ 1 h 30 sur 4 cœurs
node calc/precision.js && node test.js && node export.js && node check_viewer.js && node vues.js
```

![Profils](vues/profil.png)
