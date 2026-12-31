# Transmissions A et C, retenue Z

31-12-2026. **Calculs sur hypothèses et encombrements de boîtes.** Couples moteur et rendements non lus sur fiche. Rien n'est non plus mesuré ni commandé.

## Axe A

Le plateau, l'interface, le moteur C et le berceau pendent sous l'axe : **32 N·m**, indépendants du cube (centré).

| | couple nominal requis (B3, avec 100 N au coin) | réduction avec un NEMA23 de 1,9 N·m |
|---|---:|---:|
| sans équilibrage | 106 N·m | 66 |
| équilibré à 80 % | 54 N·m | 34 |

Retenu : **équilibrage par ressort + deux étages de courroie HTD 5M 15/90 (36)**, 58 N·m théoriques. Frein à disque à gauche.

Équilibrage : maneton de 80 mm vers le haut à A = 0, câble vers une poulie 200 mm sous l'axe, ressort couché sur le banc. Pour compenser en sinus, il doit se comporter comme un ressort de longueur libre nulle : environ 2 N/mm, 563 N à A = 0, 379 N à 110°, course 92 mm. **Ressort, précontrainte, câble, poulie et risque de rupture : non dessinés ni dimensionnés.** Un ressort sous 560 N est un danger en soi : revue de sécurité obligatoire.

## Axe C

Arbre Ø60 dans le palier à rouleaux croisés (qui retient le plateau dans les deux sens), moteur plat NEMA23 décalé, courroie 24/120 (5). 2,5 N·m au plateau pour 1,8 N·m d'accélération : **positionnement seulement**. La coupe (14 N·m) est tenue par la bride : usinage indexé, pas de 5 axes continu.

## Coulant Z

Masse mobile estimée 11 kg. Vis de pas 5 mm supposée réversible : 0,08 N·m suffisent à la laisser descendre. **Frein à manque de courant sur la vis**, 0,2 N·m au moins. La rupture de la vis ou de l'écrou n'est **pas** couverte : il faudra une seconde retenue.

![Entraînements](vue-entrainements.png)

`python3 calcul.py` régénère [couples.json](couples.json). La géométrie est dans [cube-200-r2](../../cube-200-r2/model.js).
