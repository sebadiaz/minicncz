# Version bois : tasseaux et boulons

Statut : **chariot Y, poutre X et coulant Z dessinés ; non fabriqués, non mesurés**. Remplace le tube et les pièces de structure imprimées de [cad/eco](../eco/README.md), dont la cinématique reste la référence.

![plan](plan.png)

## Pourquoi le bois
Raideur en flexion comparée (E du sapin supposé 10 000 MPa) :

| Poutre | Fois le tube acier 25 × 25 × 1,5 | Prix au mètre |
|---|---:|---:|
| Tube acier | 1 | 10,95 € |
| 1 tasseau 36 × 36 | 0,5 | 5,38 € |
| 2 tasseaux collés, 36 × 72 | 4 | 10,75 € |
| 4 tasseaux, 72 × 72 | 8 | 21,50 € |

Le bois bouge avec l'humidité, flue sous charge et se marque sous un galet.

## Chariot Y
| Pièce | Quantité | Découpe |
|---|---:|---|
| Tasseau sapin contrecollé 36 × 36, 2,40 m (12,90 €, prix donné par le mainteneur) | 1 | rails 2 × 600, joues 2 × 200 |
| Contreplaqué 18, 81 × 40,5 cm (23,90 €) | 1 | base 340 × 600, plateau 300 × 200 |
| Boulons M8 × 80 | 8 | axes des galets |
| Boulons M8 × 70 | 4 | joues |
| Écrous M8 et petites rondelles | 12 | |
| Roulements 608 | 8 | |
| Entretoises : 4 de 17,5 mm, 4 de 34,5 mm | 8 | imprimées, ou écrous empilés |

Les M8 × 100 vus chez Castorama sont trop longs : ils toucheraient la base, et les recouper enlève le filetage.

## Montage
1. Visser les rails par-dessous, entraxe 200, parallèles (mesurer les diagonales).
2. Percer le plateau selon le plan ; percer les joues (gabarit ou perçage en colonne conseillé : le trou doit être d'équerre).
3. **À l'établi**, enfiler les boulons horizontaux dans chaque joue (ils n'entrent plus ensuite), puis visser les joues sous le plateau, puis les galets de côté.

## Essai (à la main)
Rouler sur 400 mm : aucun point dur, jeu latéral sous 0,1 mm au comparateur, déplacement sous 20 N de côté. Puis 200 allers-retours avec 10 kg et mesurer l'empreinte des galets. Si le bois marque, visser un plat d'acier 30 × 4 sur les rails et remonter les galets de 4 mm.

## Manque
Anti-soulèvement, vis et écrou, réglage des galets. `python3 chariot_y.py` contrôle les interférences et la retenue en x et vers le bas ; `python3 xz.py` contrôle en plus l'insertion des boulons, le filetage et la position des trous.

## Poutre X et coulant Z
![poutre et coulant](xz.png)

Flexion des deux poutres sous la pointe : environ 1,3 µm/N, contre 8 avec le tube de 25 (calcul, appuis simples). Les galets, boulons et collages ne sont pas comptés : la machine sera bien plus souple que ce chiffre. Perçages : [percages.md](percages.md).

### Découpes
| Dans | Pièces |
|---|---|
| Tasseau 36 × 36 n° 1 | 4 × 590 : les deux poutres, collées par paires (36 de haut, 72 de profond) |
| Tasseau 36 × 36 n° 2 | 2 × 450 (coulant, collés côte à côte) et 8 liteaux de 180 |
| Tasseau, chute ou n° 3 | 2 tasseaux de joue de 220 |
| Contreplaqué 18 | 2 flasques 240 × 250, 2 joues 89 × 220, 2 flasques de bout 72 × 198 |

### Quincaillerie
| Article | Quantité |
|---|---:|
| Roulements 608 | 24 |
| Boulons M8 × 100 (galets avant et arrière) | 8 |
| Boulons M8 × 80 (galets latéraux du coulant) | 4 |
| Boulons M8 × 70 (joues) | 4 |
| Tige filetée M8 : 4 de 208, 2 de 252, 2 de 180 | 2 barres |
| Écrous M8 | 32, plus ceux des entretoises |
| Entretoises : écrous et rondelles empilés ou bouts de tube ; au contact d'un roulement, rondelle étroite (12 mm) | |
| Colle à bois et vis 4 × 45 | liteaux, coulant, poutres, flasques de bout |

### Ordre de montage
1. Coller les poutres et le coulant sur un marbre ou un panneau plat, serrer, laisser sécher.
2. **Coller et visser les huit liteaux** sur les deux flasques. Percer les liteaux superposés ensemble.
3. À l'établi : galets latéraux du coulant sur la flasque avant, **avant** tout le reste.
4. Galets avant et arrière entre leurs liteaux : niveau bas, tête de boulon **dessous** ; niveau haut, tête **dessus**.
5. Joues : tiges, galets et coulant entre les deux joues ; tiges arrière à travers les tasseaux de joue ; boulonner les tasseaux sur la flasque avant.
6. Une flasque de bout collée sur les poutres (entraxe 144 d'axe en axe), enfiler le chariot, tiges et galets de dessus et de dessous avec la flasque arrière, puis la seconde flasque de bout.

### Réglage du jeu
Les trous des galets avant, arrière et latéraux font 10 mm : pousser le galet au contact, serrer avec de grandes rondelles. Les trous des tiges du coulant font 9 mm, à ovaliser à la lime au besoin. **Efficacité non éprouvée** : le boulon peut glisser.

### Manque
Portique qui porte les poutres, vis et écrous de X et Z, retenue du coulant (**il tombe tant qu'elle n'existe pas**), porte-outil.

