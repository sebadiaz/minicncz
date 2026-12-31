# XYZAC cube 200 — révision 3

31-12-2026. **Modèle d'encombrement avec pièces commerciales dans les transmissions et les paliers. Non fabricable en l'état, aucune mesure.** r2 : [cube-200-r2](../cube-200-r2/README.md), inchangée.

| Document | Contenu |
|---|---|
| [VALIDATION](VALIDATION.md) | contrôles à quatre statuts |
| [TRANSMISSIONS](TRANSMISSIONS.md) | courroies, poulies, tendeurs, alternatives |
| [BEARINGS](BEARINGS.md) | cartouche C, paliers A, arbres |
| [STRUCTURAL_ANALYSIS](STRUCTURAL_ANALYSIS.md) | flèche outil / pièce |
| [ACCURACY_BUDGET](ACCURACY_BUDGET.md) | précision atteignable |
| [COLLISIONS](COLLISIONS.md) | volume d'usinage |
| [ASSEMBLY](ASSEMBLY.md), [SAFETY](SAFETY.md), [BUGS](BUGS.md) | montage, risques, défauts |
| [BOM](BOM.md), [SOURCES](SOURCES.md) | références, provenance, coût |

## Changements depuis r2

Pivot A relevé de 280 à 330 mm ; moteur C de 1,9 N·m (6,22:1) sous un plateau sur **THK RB 8016** ; A en 21,5:1 avec poulies Gates réelles et trois tendeurs ; arbre relais sur roulements ; traverse en caisson ; paliers 7008/6008 ; support de frein élargi ; butées A ; coulant aminci et portique reculé de 12 mm.

Une [revue indépendante](revue.md) a conclu **FAIL** ; ses points bloquants sont corrigés, **sans seconde relecture**.

Paramètres partagés : [params.js](params.js) (données constructeur, géométrie, hypothèses). Résultats : `resultats/`.

```sh
node analyse.js && node check_path.js && node check_montage.js
node calc/transmissions.js && node calc/roulements.js && python3 calc/structure.py && node calc/precision.js
node calc/collisions.js          # long
node test.js && node export.js && node check_viewer.js
```

![Vue neutre](vue-neutre.png)
