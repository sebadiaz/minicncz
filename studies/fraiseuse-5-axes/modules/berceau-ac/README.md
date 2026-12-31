# Module berceau A/C chargé (cube de 200)

Avant-projet. **Calculs sur hypothèses, aucune mesure, aucune pièce choisie, non constructible.** Revue indépendante (agent) : **FAIL** le 31-12-2026 ; ses remarques sur le calcul sont intégrées, les points ouverts sont listés en fin de page.

## Résultats calculés

| Cube | Masse | Masse tournante | Couple A sous poids | Couple A avec 100 N au coin |
|---|---:|---:|---:|---:|
| POM | 11 kg | 31 kg | 31 N·m | 50 N·m |
| aluminium | 22 kg | 41 kg | 31 N·m | 50 N·m |
| acier / laiton | 63 / 68 kg | 82 / 87 kg | 31 N·m | 50 N·m |

Le cube est centré sur A : il ne crée pas de couple. Les 31 N·m viennent du plateau, de l'interface, du moteur C et du berceau, tous **sous** l'axe (effet de pendule).

Déplacement du point de coupe dû au module, **en mode indexé (3+2) : freins serrés et plateau bridé**. Le mode 5 axes continu, où la tenue vient des seules transmissions, est **NOT RUN**. Détail dans [corrections.csv](corrections.csv). Le critère se juge sur les raideurs **souples** ; les nominales ne sont qu'une indication de sensibilité, et aucune des deux n'est sourcée.

| Ajouts cumulés (cube alu pour 50 N) | sous 50 N : souple / nominal | poids seul, cube acier : souple / nominal |
|---|---:|---:|
| concept tel quel (traverse 44, joues 28, pleines) | 586 / 113 µm | 2485 / 604 µm |
| + tenue des deux côtés | 557 / 113 | 3004 / 729 |
| + traverse en caisson 180 × 60 × 10 | 553 / 108 | 2985 / 677 |
| + joues en caisson 36 × 140 × 8 | 551 / 98 | 2946 / 642 |
| + bride sur la périphérie du plateau C | 305 / 66 | 2946 / 642 |
| + palier C trois fois plus raide | 152 / 36 | 750 / 203 |
| le tout en acier | 150 / 33 | 707 / 160 |

**B2 (20 µm) et B7 (100 µm) : FAIL**, en alu comme en acier. Même en nominal ils échouent. La tenue des deux côtés ne suffit pas : ce qui manque est surtout la raideur du palier C et du frein, à obtenir d'un fabricant ou à mesurer.

Le couple de 31 N·m dû au pendule se retrouve directement dans la flèche à travers le frein. Aucune correction testée n'agit sur ce couple : un **équilibrage par ressort** est la piste suivante, non dessinée.

Un berceau imprimé en PLA donne 1,7 à 2,2 mm sous le poids : **pièces porteuses en métal**. La Tronxy X1 sert aux supports de capteur, carters et gabarits de perçage.

## Encombrement

`node check_composants.js` rejoue les tests de [cube-200](../../cube-200/README.md) **sans les modifier** (`analyse.js` et `check_path.js` sont exécutés tels quels, avec le modèle augmenté). Avec berceau corrigé (joues remontées à z = +40 pour entourer les tourillons), tourillons prolongés, freins, entraînement par courroie, moteur C et bride : 3 240/3 240, 81/81, 605/605, 121/121, 855/855. Déclaré : les lots d'entraînement retirent l'encombrement provisoire « drive A », et la fonction `pose` du modèle est surchargée en mémoire.

- Des mors latéraux échouent (593/605, fraise contre mors) : le cube se fixe par sa face inférieure.
- Le harnais n'examine pas le plateau C contre le berceau : contrôle ajouté (230 essais, rien).
- Câbles, capots et butées : **NOT RUN**.

| Critère | État |
|---|---|
| B1 charges | chiffré ([bilan.json](bilan.json)) |
| B2 flèche sous 50 N | FAIL |
| B3 couple de maintien, B4 roulements, B5 jeu | BLOCKED : fiches et mesures manquantes |
| B6 encombrements | PASS sans moyen de serrage ; **BLOCKED** tant que la prise du cube par dessous n'est pas dessinée ; câbles et capots NOT RUN |
| B7 flèche sous le poids | FAIL |

Limites : modèle à poutres (pas d'éléments finis volumiques), assemblages vissés supposés infiniment raides, bâti rigide, pas de fréquences propres ni de contraintes, portique et broche hors calcul.

![Vue éclatée](vue-eclatee.png)

## Points de revue encore ouverts

Traverse modélisée pleine de bout en bout et logement du palier C massif (raideurs optimistes) ; cisaillement négligé ; contacts entre pièces du berceau non testés (moteur C dans la traverse) ; moteur A contre paliers non testé. Masses du moteur réduit et des tourillons approchées.

Nomenclature et composants : [composants.md](composants.md).

## Reproduction

```sh
python3 calcul.py            # masses, couples, flèches, corrections (dépend de numpy)
node check_composants.js     # harnais cube-200 avec les encombrements
openscad -o vue-eclatee.png -D ecart=1 berceau.scad
```
