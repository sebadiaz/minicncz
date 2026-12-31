# XYZAC cube 200 — révision 2 (référence de travail)

31-12-2026. **Modèle de boîtes, non constructible, non dimensionné.** Révision 1 : [cube-200](../cube-200/README.md), inchangée. Revue de montage : en cours.

## Changements

| Changement | Pourquoi |
|---|---|
| Portique, chariot, coulant et rails Y reculés de 80 mm ; broche inchangée, reliée par deux équerres ; banc allongé à 860 mm | la broche traversait le chariot X et le coulant ([coulant-z](../modules/coulant-z/README.md)) |
| Patins Z à ±50 au lieu de ±30 | flèche du coulant |
| Joues 36 × 140 montées jusqu'à z = +40, traverse 180 × 60, tourillons prolongés | [berceau-ac](../modules/berceau-ac/README.md) ; le tourillon sortait de la joue |
| Disques et étriers, poulie, moteurs A et C, bride du plateau | encombrements qui manquaient |
| `collision()` contrôle en plus la tête contre chariot et portique, la broche contre le coulant, le plateau contre le berceau | défauts non détectés en révision 1 |
| Cylindres centrés sur l'axe A traités comme des solides de révolution | un disque n'a pas de coins qui tournent (règle déjà appliquée au plateau C) |

Courses, pivot, cube, hauteur de fixation et trajectoire de l'outil : inchangés.

## Résultats

`analyse.js` et `check_path.js` sont les fichiers de la révision 1, **octet pour octet** : rotation 3 240 / 3 240, X/Y 81 / 81, approches 605 / 605, coordonné 121 / 121, parcours 855 / 855, tout raccordé. La face serrée reste non accessible.

Restent hors de ces contrôles : les positions où l'outil descend dans le cube ou le berceau (limites logicielles à écrire), câbles, capots, prise du cube par dessous, courroie. La flèche du berceau reste un **FAIL**.

![Vue neutre](vue-neutre.png)

```sh
node analyse.js && node check_path.js && node export.js
```
