# Version bois : tasseaux et boulons

Statut : **premier module dessiné (chariot Y), non fabriqué, non mesuré, non relu**. Remplace le tube et les pièces de structure imprimées de [cad/eco](../eco/README.md), dont la cinématique reste la référence.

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
| [Tasseau sapin contrecollé 36 × 36, 2,40 m](https://www.castorama.fr/) (12,90 €, prix donné par le mainteneur) | 1 | rails 2 × 600, joues 2 × 200 |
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
3. Joues sous le plateau, puis galets de dessus, puis galets de côté.

## Essai (à la main)
Rouler sur 400 mm : aucun point dur, jeu latéral sous 0,1 mm au comparateur, déplacement sous 20 N de côté. Puis 200 allers-retours avec 10 kg et mesurer l'empreinte des galets. Si le bois marque, visser un plat d'acier 30 × 4 sur les rails et remonter les galets de 4 mm.

## Manque
Anti-soulèvement, vis et écrou, réglage des galets. `python3 chariot_y.py` contrôle les interférences et la retenue en x et vers le bas.
