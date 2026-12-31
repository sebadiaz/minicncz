# XYZAC cube 200 — révision 2 (référence de travail)

31-12-2026. **Modèle de boîtes, non constructible, non dimensionné.** Révision 1 : [cube-200](../cube-200/README.md), inchangée. Revue de montage (agent) : **FAIL** sur la première version de cette révision ; les corrections de géométrie sont ci-dessous, sans seconde relecture.

## Changements

| Changement | Pourquoi |
|---|---|
| Portique, chariot, coulant et rails Y reculés de 80 mm ; broche inchangée, reliée par deux équerres ; banc allongé à 860 mm | la broche traversait le chariot X et le coulant ([coulant-z](../modules/coulant-z/README.md)) |
| Patins Z à ±50 au lieu de ±30 | flèche du coulant |
| Joues 36 × 140 montées jusqu'à z = +40, traverse 180 × 60, tourillons prolongés | [berceau-ac](../modules/berceau-ac/README.md) ; le tourillon sortait de la joue |
| Disques et étriers, poulie, moteurs A et C, bride du plateau | encombrements qui manquaient |
| `collision()` contrôle en plus la tête contre chariot et portique, la broche contre le coulant, le plateau contre le berceau | défauts non détectés en révision 1 |
| Paliers A fermés au-dessus du roulement ; arbre A d'une seule pièce ; traverse élargie à 240 ; semelles de palier à l'aplomb | berceau non retenu vers le haut, joint d'arbre dans le roulement, traverse coupée par le palier C |
| Coulant et rail Z prolongés ; chariot X aminci et reculé ; plaque des rails X reculée ; vis Z, moteurs X et Y, étriers, poulie et rails Y repositionnés | patins hors rail au repos, pièces les unes dans les autres |
| Bride du plateau C en recouvrement du bord | elle ne touchait pas le plateau |
| Cylindres centrés sur l'axe A traités comme des solides de révolution | un disque n'a pas de coins qui tournent (règle déjà appliquée au plateau C) |

Courses, pivot, cube, hauteur de fixation et trajectoire de l'outil : inchangés.

## Résultats

`analyse.js` et `check_path.js` sont les fichiers de la révision 1, **octet pour octet** : rotation 3 240 / 3 240, X/Y 81 / 81, approches 605 / 605, coordonné 121 / 121, parcours 855 / 855, tout raccordé. La face serrée reste non accessible.

`check_montage.js`, nouveau : toutes les paires de boîtes à 38 poses extrêmes (contacts admis nommés un à un dans le fichier) et patins sur leurs rails : **PASS** ([montage.json](montage.json)).

## Ouvert : ce modèle n'est pas encore une machine montable

- **Transmissions** A et C dessinées en encombrement ([transmissions](../modules/transmissions/README.md)) : ni tensions de courroie, ni tendeurs, ni portées, ni ressort réel.
- **Vis** : pas de paliers fixe et libre ni d'accouplements.
- **Hors énergie** : frein sur la vis Z en encombrement ; rupture de vis non couverte ; freins A et bride C sans actionneur ; aucune retenue sur X, Y.
- **Assemblage** : aucune vis, insert ou centrage ; ordre de montage NOT RUN ; cube et interface non fixés.
- Logements du palier C et du moteur C dans la traverse : admis comme contacts, **à dessiner**.
- **Impression** : plusieurs pièces dépassent 140 mm (joues 241, paliers 306, traverses) : pièces métalliques ou à fractionner.
- Positions où l'outil descend dans le cube ou le berceau : limites logicielles à écrire. Câbles et capots : NOT RUN.
- Les calculs de flèche des modules portent sur des sections et appuis antérieurs (traverse 180) ; la flèche du berceau reste un **FAIL**.

![Vue neutre](vue-neutre.png)

```sh
node analyse.js && node check_path.js && node check_montage.js && node export.js
```
