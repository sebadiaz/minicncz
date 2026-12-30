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
| A, grande cornière, 171 | aile horizontale en haut, vers l'avant, **gardée seulement de 131 à 151** | Ø6,5 à 7 et 23, hauteur 19 ; Ø9 à 38 et 132, hauteur 21 (clé) ; Ø9 à 70 et 100, hauteur 16 (vis M8) ; Ø6 à 52 et 118, hauteur 15 (câbles) ; Ø6,5 à 161, hauteurs 8 et 22. Aile : Ø10 à 143, à 18,4 du dos |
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
**Poser dans cet ordre :**
1. A, B, C et D à l'établi, vis M6 légèrement serrées (clé plate). Trous Ø10 bien ébavurés. Fixer A sur le support d'outil.
2. Descendre chaque barre par le haut, à travers D puis A à droite, à travers B à gauche. Enfiler par le bas rondelle, butée, rondelle, 2 écrous.
3. Écrou sous le plat, plat, écrou à frein : **peu serrés**.
4. **Monter et descendre la tête sur toute la course, à la main.** Un jeu doit se voir tout autour de la barre droite, en haut et en bas. Si elle frotte ou accroche le filet : régler, recommencer. **Sinon ne pas utiliser** : une tête accrochée peut tomber d'un coup.
5. Serrer les plats, puis les vis M6 de C et D, barre en place. Traits de peinture.

La molette Z ne sort qu'après avoir ôté le plat droit : cale d'abord.
**Câbles de 2 mm, en boucle (deux brins), 3 serre-câbles chacun, 10 mm de mou au plus :**
- **mini-perceuse** : collier inox 30-45, trou Ø6 à 118 ;
- **porte-barreau de tournage** : la boucle passe autour de la vis M5 du haut, qui devient une **M5 × 35** avec une rondelle M5 sous la tête. Trou Ø6 du même côté que les vis : à 52, ou à 118 si le porte-barreau est retourné.

![câble du porte-barreau](images/cable_barreau.png)

## S'en servir
La retenue ne protège **qu'à la hauteur où elle est réglée**.
1. **Cale de bois sous la tête** avant de changer un outil ou de toucher à la vis. Toujours.
2. Quand la tête change de hauteur pour y rester : ramener les écrous **des deux côtés** à 1 mm sous les butées, les bloquer, vérifier le trait de peinture.
3. Changer un angle de l'outil : décrocher le câble, régler, le remettre avec 10 mm de mou au plus. Celui du porte-barreau doit alors **changer de longueur**, jusqu'à 20 mm.
4. Tourner la molette par l'avant : le plat est à 2 mm au-dessus.

## Ce qu'elle retient, réglée à 1 mm
| Panne | Résultat attendu, par calcul |
|---|---|
| vis, écrou laiton, ressort, molette, bagues | descente de 1 mm, puis 1 à 3 mm d'écrasement du caoutchouc |
| bout ou chariot Z cassé, tiges sorties | tête posée sur deux barres et guidée par la droite : elle penche d'environ 2°, 4 à 6° pendant le choc ; **la barre droite peut rester pliée : la changer après tout choc** |
| collier d'outil cassé | mini-perceuse ou porte-barreau pendu à son câble |
| porte-barreau fendu, ou ses deux vis desserrées | **le barreau seul (50 g) peut tomber** |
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

Aile de cornière : 88 MPa à 1 mm, 131 à 3, 218 à 10. Si l'axe Z casse, la barre droite fléchit aussi : 60 MPa posée, **233 au choc de 1 mm, sans marge**. Câble du porte-barreau (0,17 kg, 10 mm de mou) : 225 N. Câble, perceuse de 1 kg, 10 mm de mou : 394 N ; rupture de la boucle 940 N (48 kg par brin, fiche Castorama) ; **à 30 mm de mou, 674 N : trop près**.

## Avis de l'agent sécurité, trois passes (2026-12-30)
**Aucun défaut de résistance bloquant pour un usage à la main, cale obligatoire. Pas une certification : Z reste bloqué jusqu'à la relecture d'une personne qualifiée.**
Le **guide haut a été relu** : il supprime la bascule d'environ 20°, sans contact sur les poses testées ; cotes de perçage conformes au dessin.
**Non relu par lui** : le câble du porte-barreau.

Reste à faire **avant tout moteur** :
- frein à ressort sur la vis, serré sans courant ;
- essai statique de la retenue, au moins à l'effort de choc calculé, valeur fixée par la personne qualifiée ;
- barre droite en **M10** : la M8 est sans marge au choc de 1 mm (236 MPa pour 240 supposés) ; écrous M6 à frein ;
- support d'outil, colonne et chariot Y restent imprimés ;
- vérifier caoutchouc, serre-câbles, collier inox et masse réelle de la mini-perceuse.
