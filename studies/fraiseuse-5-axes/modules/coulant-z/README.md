# Module coulant Z — première passe

31-12-2026. **Calculs et géométrie de boîtes sur hypothèses ; non relu par une revue indépendante ; pas de CAO détaillée.** Aucun critère n'a été écrit avant ce premier essai : les seuils ci-dessous sont indicatifs.

## Deux défauts dans le modèle de référence cube-200

1. **La broche traverse le chariot X** et ses patins dès que la pointe dépasse 430 mm (course 220 à 520 ; repos à 520). 21 paires en interpénétration.
2. **La broche est enfoncée de 34 mm dans le coulant Z** (épaisseurs superposées).

Les tests de [cube-200](../../cube-200/README.md) ne comparent pas ces pièces entre elles : leurs 3 240/3 240, 605/605, 855/855 et 121/121 restent vrais tels quels, mais ne prouvent pas que la tête est montable. Le modèle de référence **n'a pas été modifié**.

## Correction essayée

Portique, chariot X, coulant et rails Y **reculés de 80 mm** ; broche, nez et fraise inchangés, donc même trajectoire d'outil ; deux équerres relient les colliers au coulant. Résultat : aucune interpénétration contrôlée, cinq totaux d'origine conservés ([interne.json](interne.json)). Contrepartie non chiffrée : les rails Y dépassent le banc de 30 mm vers l'arrière, et la broche est 40 mm plus loin de l'axe du coulant.

## Flèche à l'extension maximale (pointe à 220), 50 N

Modèle : deux niveaux de patins et poutre alu ; portique, chariot, équerres et broche infiniment rigides ([calcul.js](calcul.js), [resultats.csv](resultats.csv)).

| Coulant et patins | raideur de patin souple / nominale |
|---|---:|
| 102 × 46 plein, patins à ±30 (concept) | 73 / 47 µm |
| 102 × 46 plein, patins à ±50 | 39 / 29 µm |
| tube 102 × 60 × 6, patins à ±50 | 35 / 26 µm |

Écarter les patins de ±30 à ±50 est le gain le moins cher et reste compatible avec la tête reculée. Au-delà (±75), le support haut du coulant heurte les patins en bas de course. Le chiffre reste au-dessus de 20 µm, **sans compter le portique**.

## Non fait

Retenue hors énergie, vis et entraînement, masse mobile, portique en torsion, fiches de patins, vue éclatée, CAO paramétrique, revue indépendante.

```sh
node interne.js   # interpénétrations et tests d'origine
node calcul.js    # flèches
```
