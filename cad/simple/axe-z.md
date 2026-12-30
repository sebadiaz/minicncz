# Axe Z : retenue indépendante de la vis et du plastique

**État : dessin et calcul. Rien n'est essayé ni qualifié. La cale de bois reste obligatoire dès que des mains passent sous la tête.**

La vis Tr8x2 n'est pas une sécurité : elle se dévisse seule si le frottement descend sous 0,09 ([calcul](raideur.py)), et elle dépend de deux écrous laiton et d'un bout imprimé.
Les deux bagues Ø12 de la version précédente sont **abandonnées** : elles s'appuyaient sur des tiges tenues par du plastique.

## Retenue : deux barres d'acier, une de chaque côté
![vue de droite](images/retenue_z.png)
![vue de gauche](images/retenue_z_gauche.png)

```
support d'outil → cornières → 1 mm → butée caoutchouc → 2 écrous bloqués → barre M8 → plat acier → 2 tirants M8 → chariot Y
```
Deux barres au lieu d'une : la tête ne pivote plus autour d'un seul point. Un **guide haut** sur la barre droite l'empêche de piquer du nez. Le câble retient la mini-perceuse si le collier casse.

## Pièces à préparer
Cornières acier 30 × 30 × 3 ; cotes en mm depuis le bout gauche, **hauteur** depuis le bas.

| Pièce | Coupe | Trous |
|---|---|---|
| A, grande cornière, 171 | aile horizontale en haut, vers l'avant, **gardée seulement de 131 à 151** | Ø6,5 à 7 et 23, hauteur 19 ; Ø9 à 38 et 132, hauteur 21 (clé) ; Ø9 à 70 et 100, hauteur 16 (vis M8) ; Ø6 à 118, hauteur 15 (câble) ; Ø6,5 à 161, hauteurs 8 et 22. Aile : Ø10 à 143, à 18,4 du dos |
| B, petite, 30, à gauche derrière A | aile en bas, vers la colonne | Ø6,5 à 7 et 23, hauteur 19 ; aile : Ø10 à 15, à 16 du dos |
| C, montant, 140, à droite derrière A | debout, aile à droite, vers la colonne | Ø6,5 à 20, hauteurs 8, 22 et 120 ; Ø6,5 à 6, hauteur 120 |
| D, guide haut, 37, devant C | aile en haut, vers l'avant | Ø6,5 à 13 et 27, hauteur 10 ; aile : Ø10 à 9, à 18,4 du dos |
| plat droit 40 × 8, 195 | sur les tirants arrière gauche et avant droit | Ø9 à 15, 112 et 179 du bout côté barre, au milieu |
| plat gauche 40 × 8, 171 | par-dessus, sur les deux autres tirants | Ø9 à 15, 89,7 et 155,6 ; le 1er et le 3e à 13,8 d'un bord, celui du milieu à 13,8 de l'**autre** bord |
| 2 plaques 40 × 8, 80 | sur la colonne | Ø9 à 25 et 55, à 10 du bord extérieur côté avant, à 10 côté arrière |
| barres M8 | 320 à droite, 360 à gauche | |
| 4 tirants M8 | 384 | |
| 2 butées de porte Ø30 × 17 en caoutchouc | | repercer à 8,5 ; rondelle large de 24 de chaque côté |

**Présenter chaque pièce avant de percer** : ces cotes viennent du dessin, pas d'un montage réel. 6 vis M6 × 16 assemblent les cornières, à l'établi. Écrou ordinaire dessous, **écrou à frein** dessus, sur chaque plat.
La molette Z ne sort qu'après avoir ôté le plat droit : cale d'abord.
Câble de 2 mm en **boucle** (deux brins) : collier inox 30-45 sur la mini-perceuse, trou Ø6 de la cornière, 3 serre-câbles.

## S'en servir
La retenue ne protège **qu'à la hauteur où elle est réglée**.
1. **Cale de bois sous la tête** avant de changer un outil ou de toucher à la vis. Toujours.
2. Quand la tête change de hauteur pour y rester : ramener les écrous **des deux côtés** à 1 mm sous les butées, les bloquer, vérifier le trait de peinture.
3. Changer un angle de l'outil : décrocher le câble, régler, le remettre avec 10 mm de mou au plus.
4. Tourner la molette par l'avant : le plat est à 2 mm au-dessus.

## Ce qu'elle retient, réglée à 1 mm
| Panne | Résultat attendu, par calcul |
|---|---|
| vis, écrou laiton, ressort, molette, bagues | descente de 1 mm, puis 1 à 3 mm d'écrasement du caoutchouc |
| bout ou chariot Z cassé, tiges sorties | tête posée sur deux barres et guidée par la droite : jeu d'environ 1° ; la barre droite peut plier |
| collier d'outil cassé | mini-perceuse pendue au câble. En tournage, le petit porte-barreau n'est pas retenu |
| **support d'outil** cassé entre ses vis | **non garanti** : il porte les cornières |
| **colonne, chariot Y** cassés, machine renversée | **non** |
| écrous de butée oubliés ou desserrés | **non, et rien ne le montre** |

## Calcul ([raideur.py](raideur.py))
Hypothèses : 4,5 kg ; **une seule barre porte tout** ; dureté du caoutchouc inconnue, d'où une fourchette. Acier : 235 MPa ; tirants : 240.

| Chute | Effort | Plat 40 × 8 | Tirant, barre droite | Tirant, barre gauche |
|---|---|---|---|---|
| **1 mm** | 125 à 172 N | 29 à 49 MPa | 122 à 164 MPa | 82 à 112 |
| 3 mm | 169 à 256 N | 39 à 73 | 165 à **243 : limite** | 111 à 167 |
| 10 mm | 262 à 425 N | 61 à 120 | **256 à 401 : plie** | 173 à **278 : plie** |

Aile de cornière : 88 MPa à 1 mm, 131 à 3, 218 à 10. Si l'axe Z casse, la barre droite fléchit aussi : 60 MPa posée, **233 au choc de 1 mm, sans marge**. Câble, perceuse de 1 kg, 10 mm de mou : 394 N ; rupture de la boucle 940 N (48 kg par brin, fiche Castorama) ; **à 30 mm de mou, 674 N : trop près**.

## Avis de l'agent sécurité, deuxième passe (2026-12-30)
**Aucun défaut de résistance bloquant pour un usage à la main, cale obligatoire. Pas une certification : Z reste bloqué jusqu'à la relecture d'une personne qualifiée.**
Corrigé après cette passe, **non relu par lui** : guide haut (la tête pouvait piquer d'environ 20°), cotes de perçage, tirants de gauche sous-estimés, rondelles larges.

Reste à faire **avant tout moteur** :
- frein à ressort sur la vis, serré sans courant ;
- essai statique de la retenue, au moins à l'effort de choc calculé, valeur fixée par la personne qualifiée ;
- retenue du porte-barreau en tournage ; support d'outil, colonne et chariot Y restent imprimés ;
- vérifier caoutchouc, serre-câbles, collier inox et masse réelle de la mini-perceuse.
