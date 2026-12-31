# Module berceau A/C chargé (cube de 200)

Avant-projet. **Calculs sur hypothèses, aucune mesure, aucune pièce choisie, non constructible.** Revue indépendante : en cours.

## Résultats calculés

| Cube | Masse | Masse tournante | Couple A sous poids | Couple A avec 100 N au coin |
|---|---:|---:|---:|---:|
| POM | 11 kg | 31 kg | 31 N·m | 50 N·m |
| aluminium | 22 kg | 41 kg | 31 N·m | 50 N·m |
| acier / laiton | 63 / 68 kg | 82 / 87 kg | 31 N·m | 50 N·m |

Le cube est centré sur A : il ne crée pas de couple. Les 31 N·m viennent du plateau, de l'interface, du moteur C et du berceau, tous **sous** l'axe (effet de pendule).

Déplacement du point de coupe dû au module (pire position, paramètres nominaux, détail dans [corrections.csv](corrections.csv)) :

| Ajouts cumulés | sous 50 N | poids seul, cube alu / acier |
|---|---:|---:|
| concept tel quel | 156 µm | 351 / 863 µm |
| + tenue des deux côtés (frein à gauche) | 155 | 320 / 1001 |
| + traverse en caisson 180 × 60 × 10 | 132 | 218 / 731 |
| + joues en caisson 36 × 140 × 8 | 97 | 182 / 648 |
| + bride sur la périphérie du plateau C | 66 | 182 / 648 |
| + palier C trois fois plus raide | 35 | 123 / 201 |

**B2 (20 µm sous 50 N) et B7 (100 µm sous le poids) : FAIL en nominal**, y compris avec un berceau en acier (32 µm ; 118 / 157 µm). Ils ne passent qu'avec les raideurs « raides », qu'aucune fiche ne justifie encore. Le palier C et la tenue en rotation du plateau dominent : ce sont les deux raideurs à obtenir d'un fabricant ou à mesurer.

Un berceau imprimé en PLA donne 0,6 à 5,7 mm : **pièces porteuses en métal**. La Tronxy X1 sert aux supports de capteur, carters, gabarits de perçage.

## Encombrement

`node check_composants.js` rejoue les tests de [cube-200](../../cube-200/README.md) **sans les modifier** (`analyse.js` et `check_path.js` sont exécutés tels quels, avec le modèle augmenté). Avec berceau corrigé, freins, entraînement par courroie, moteur C et bride : 3 240/3 240, 81/81, 605/605, 121/121, 855/855. Les lots d'entraînement remplacent l'encombrement provisoire « drive A ».

- Des mors latéraux échouent (593/605, fraise contre mors) : le cube se fixe par sa face inférieure.
- Le harnais n'examine pas le plateau C contre le berceau : contrôle ajouté (230 essais, rien).
- Câbles, capots et butées : **NOT RUN**.

| Critère | État |
|---|---|
| B1 charges | chiffré ([bilan.json](bilan.json)) |
| B2 flèche sous 50 N | FAIL (nominal) |
| B3 couple de maintien, B4 roulements, B5 jeu | BLOCKED : fiches et mesures manquantes |
| B6 encombrements | PASS pour les lots ci-dessus, hors câbles et capots |
| B7 flèche sous le poids | FAIL (nominal) |

Limites : modèle à poutres (pas d'éléments finis volumiques), assemblages vissés supposés infiniment raides, bâti rigide, pas de fréquences propres ni de contraintes, portique et broche hors calcul.

![Vue éclatée](vue-eclatee.png)

## Reproduction

```sh
python3 calcul.py            # masses, couples, flèches, corrections
node check_composants.js     # harnais cube-200 avec les encombrements
openscad -o vue-eclatee.png -D ecart=1 berceau.scad
```
