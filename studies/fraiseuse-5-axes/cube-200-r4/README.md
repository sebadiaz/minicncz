# XYZAC cube 200 — révision 4

31-12-2026. **Modèle de conception, non fabricable en l'état, aucune mesure.** r3 : [cube-200-r3](../cube-200-r3/README.md), dessin inchangé (seuls ses contrôles sont durcis).

| Document | Contenu |
|---|---|
| [CRITERES](CRITERES.md), [VALIDATION](VALIDATION.md) | critères fixés avant le dessin, statuts |
| [TRANSMISSIONS](TRANSMISSIONS.md) | réducteurs harmoniques A et C |
| [STRUCTURAL_ANALYSIS](STRUCTURAL_ANALYSIS.md), [ACCURACY_BUDGET](ACCURACY_BUDGET.md) | éléments finis, précision |
| [COLLISIONS](COLLISIONS.md) | volume d'usinage |
| [BOM](BOM.md), [ASSEMBLY](ASSEMBLY.md), [SAFETY](SAFETY.md), [ESSAIS](ESSAIS.md), [BUGS](BUGS.md) | courses, montage, risques, essais, défauts |
| [sources.md](sources.md) | données lues, avec leur statut |

## r3 → r4
| | r3 | r4 |
|---|---|---|
| axes A et C | courroies, RB 8016, 3 tendeurs | réducteurs harmoniques 32-100 en direct, aucune courroie |
| portique | sections alu non standard | tubes acier 120×60×4 ; montants à ±375, banc 880 |
| plateau, palette | Ø300×20, bloc plein | Ø300×15, 4 entretoises, cube vissé par le dessous |
| berceau hors brut | 30,4 kg | 20,1 kg |
| vérin | 525 N | 355 N |
| flèche atteignable, 3+2 / 5 axes | 3,21 / 6,13 µm/N | 2,21 / 2,46 µm/N |

```sh
node test_negatifs.js && node analyse.js && node check_path.js && node check_montage.js
node calc/transmissions.js && node calc/collisions.js && node calc/precision.js
node test.js && node export.js && node check_viewer.js
```
Les éléments finis : voir [STRUCTURAL_ANALYSIS](STRUCTURAL_ANALYSIS.md). [Maquette](maquette.html).

![Vue neutre](vue-neutre.png)
