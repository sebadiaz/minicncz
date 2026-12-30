# Axe Z : retenue indépendante de la vis et du plastique

**État : dessin et calcul. Rien n'est essayé ni qualifié. La cale de bois reste obligatoire dès que des mains passent sous la tête.**

La vis Tr8x2 n'est pas une sécurité : elle se dévisse seule si le frottement descend sous 0,09 ([calcul](raideur.py)), et elle dépend de deux écrous laiton et d'un bout imprimé.
Les deux bagues Ø12 de la version précédente sont **abandonnées** : elles s'appuyaient sur des tiges tenues par du plastique.

## Retenue dessinée
![retenue Z](images/retenue_z.png)

```
support d'outil (imprimé) → cornière acier → tampon et écrous → barre M8 pendue → plat acier → deux tirants M8 → chariot Y (imprimé)
```
L'acier porte tout **entre** le support d'outil et le chariot Y. Aux deux bouts, c'est encore du plastique : ce n'est donc pas une sécurité complète.

| Pièce | Rôle |
|---|---|
| cornière 30 × 30 × 3, longueur 90 | sur le support d'outil, par les deux vis M8×60 du bas. L'aile horizontale est **sciée pour n'en garder que 20 mm**, à droite. Trous : 2 × Ø9 à 9 et 39 mm du bout gauche, Ø9 à 71 mm (passage de clé), Ø10 dans l'aile |
| barre filetée M8, 300 mm | pend à côté de la tête, traverse la cornière sans la toucher |
| 2 écrous M8 bloqués l'un contre l'autre, rondelle, **tampon caoutchouc** | **la butée**, sous l'aile. Le tampon n'est ni choisi ni dessiné |
| plat **40 × 8**, 210 mm | au-dessus de la molette Z, sur deux tirants allongés à 370 mm ; écrou dessous, **écrou à frein** dessus |

Contrôle visuel : un trait de peinture sur chaque écrou et sa barre.

## S'en servir : la butée ne protège qu'à la hauteur où elle est réglée
1. **Cale de bois sous la tête** avant de monter la perceuse, changer un outil, toucher à la vis ou aux écrous laiton. Toujours.
2. À chaque fois que la tête reste en haut : **remonter les écrous à 1 mm sous l'aile**, les bloquer. Sinon elle tombe de toute la différence, jusqu'à 100 mm, et le plat plie.
3. Tourner la molette par le côté libre : 2 mm seulement la séparent du plat, risque de pincement.

## Ce qu'elle retient, écrous réglés à 1 mm
| Panne | Retenu ? |
|---|---|
| vis, écrou laiton, ressort, molette, bagues d'arrêt | oui, descente de 1 mm |
| bout ou chariot Z cassé, tiges sorties | **non : la tête bascule** et pend de travers |
| support ou collier d'outil cassé | **non : l'outil tombe** |
| colonne ou chariot Y cassé, machine renversée | **non** |
| écrous de butée desserrés ou mal placés | **non, et rien ne le montre** |

## Calcul
Hypothèses : 4,5 kg (prudent : environ 1,4 kg sans la mini-perceuse), acier 235 MPa. Méthode de l'agent sécurité, dans [raideur.py](raideur.py). Mon premier calcul, avec un plat 30 × 5,
oubliait le trou et la flexion des tirants : **il était trop optimiste**.

| Chute | Plat 40 × 8, sans tampon : effort, plat, tirant | Avec tampon de 30 N/mm (hypothèse) |
|---|---|---|
| 1 mm | 305 N, 89 MPa, **215 MPa** (limite du tirant : 240) | 111 N, 32, 79 MPa |
| 3 mm | 491 N, 143, **347 : tirant plié** | 142 N, 41, 100 MPa |
| 10 mm | 857 N, 249, 606 : **tout plie** | 210 N, 61, 148 MPa |

**Le tampon est donc indispensable**, sinon la marge est presque nulle.

## Revue de l'agent sécurité (2026-12-30) : la retenue n'est PAS acceptée
Corrigé dans le dessin : plat, écrous à frein, cotes de la cornière. Corrigé dans le mode d'emploi : réglage, cale, affirmations fausses. **Reste ouvert, bloquant avant tout moteur** :
- tampon à choisir ; **second lien à gauche** (câble acier 2 mm du plat au support) contre le basculement ; **câble de la mini-perceuse** au plat, mou ≤ 5 mm : aucun des trois n'est dessiné ;
- plaque d'acier sous les écrous en haut de la colonne ;
- frein à ressort serré sans courant, **en plus** de cette retenue ;
- essai statique, au moins à l'effort de choc retenu ; valeur à fixer par la personne qualifiée. Les 100 N proposés avant étaient trop faibles.
