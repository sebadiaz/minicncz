# Transmissions A et C, retenue Z

31-12-2026. **Calculs sur hypothèses et encombrements de boîtes.** Couples moteur et rendements non lus sur fiche. Rien n'est non plus mesuré ni commandé. Revue de montage (agent) : **FAIL** ; les corrections de géométrie sont intégrées, sans seconde relecture.

## Axe A

Le plateau, l'interface, le moteur C et le berceau pendent sous l'axe : **32 N·m**, indépendants du cube (centré).

| | couple nominal requis (B3, avec 100 N au coin) | réduction avec un NEMA23 de 1,9 N·m |
|---|---:|---:|
| sans équilibrage | 106 N·m | 66 |
| équilibré à 80 % | 54 N·m | 34 |

Retenu : **équilibrage par vérin à gaz à traction + deux étages de courroie HTD 5M 15/90 (36)**, 58 N·m théoriques. Frein à disque à gauche.

Équilibrage : maneton de 80 mm vers le haut à A = 0, vérin direct jusqu'à une patte du banc 250 mm sous l'axe. Force 420 N, longueur 330 mm à A = 0 et 235 mm à 110°, course 95 mm. Couple résiduel de 3,7 N·m au plus (88 % compensé), **avec une force supposée constante** : un vérin réel monte en force et a une tolérance. Aucune référence choisie. Le ressort à boudin d'abord dessiné était impossible (280 mm d'allongement pour 34 mm de longueur libre). Un vérin sous 420 N qui lâche ou qu'on démonte est dangereux : revue de sécurité obligatoire.

## Axe C

Arbre Ø60 dans le palier à rouleaux croisés (qui retient le plateau dans les deux sens), moteur plat NEMA23 décalé, courroie HTD 3M 23/115 (5). 2,5 N·m au plateau pour 1,8 N·m d'accélération : **positionnement seulement**. La coupe (14 N·m) est tenue par la bride : usinage indexé, pas de 5 axes continu.

## Coulant Z

Masse mobile estimée 11 kg. Vis de pas 5 mm supposée réversible : 0,08 N·m suffisent à la laisser descendre. **Frein à manque de courant sur la vis, sous le moteur**, 0,2 N·m au moins. La rupture de la vis ou de l'écrou n'est **pas** couverte : il faudra une seconde retenue.

## Ce qui n'est pas fonctionnel dans le modèle

- Freins A : plaquettes sans actionneur. À μ = 0,35 supposé et rayon 62 mm, tenir 50 N·m demande environ 1,15 kN par plaquette. Bride C : idem, sans actionneur.
- Courroies A : longueurs de catalogue Gates 740-5M et 600-5M (entraxes 231,0 et 157,4 mm), mais **aucun tendeur** ; couple admissible et largeur non dimensionnés.
- Arbre relais : bloc traversé sans roulements ; poulies et manivelle sans moyeu ni arrêt axial.
- Frein Z, moteur et vis : ni accouplement ni paliers de vis.
- Logements du moteur, de la poulie et de la courroie C dans la traverse : admis comme contacts, pas dessinés.

![Entraînements](vue-entrainements.png)

`python3 calcul.py` régénère [couples.json](couples.json). La géométrie est dans [cube-200-r2](../../cube-200-r2/model.js).
