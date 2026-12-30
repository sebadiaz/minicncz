# Axe Z : retenue indépendante de la vis et du plastique

**État : dessin et calcul. Rien n'est essayé ni qualifié. La cale de bois reste obligatoire dès que des mains passent sous la tête.**

La vis Tr8x2 n'est pas une sécurité : elle se dévisse seule si le frottement descend sous 0,09 ([calcul](raideur.py)), et elle dépend de deux écrous laiton et d'un bout imprimé.
Les deux bagues Ø12 de la version précédente sont **abandonnées** : elles s'appuyaient sur des tiges tenues par du plastique.

## Retenue : deux barres d'acier, une de chaque côté
![vue de droite](images/retenue_z.png)
![vue de gauche](images/retenue_z_gauche.png)

```
support d'outil → cornières → 1 mm → butée caoutchouc → 2 écrous bloqués → barre M10 à droite, M8 à gauche → plat acier → 2 tirants M8 → chariot Y
```
Deux barres au lieu d'une : la tête ne pivote plus autour d'un seul point. Un **guide haut** sur la barre droite l'empêche de piquer du nez. Le câble retient la mini-perceuse si le collier casse.

## Pièces à préparer
Cornières acier 30 × 30 × 3 ; cotes en mm depuis le bout gauche, **hauteur** depuis le bas.

| Pièce | Coupe | Trous |
|---|---|---|
| A, grande cornière, 171 | aile horizontale en haut, vers l'avant, **gardée seulement de 131 à 156** | Ø6,5 à 7 et 23, hauteur 19 ; Ø9 à 38 et 132, hauteur 21 (clé) ; Ø9 à 70 et 100, hauteur 16 (vis M8) ; Ø6,5 à 161, hauteurs 8 et 22. Aile : **Ø12** à 143, à 18,4 du dos |
| B, petite, 30, à gauche, derrière E | aile en bas, vers la colonne | Ø6,5 à 7 et 23, hauteur 19 ; aile : Ø10 à 15, à 13 du dos |
| C, montant, 140, à droite derrière A | debout, aile à droite, vers la colonne | Ø6,5 à 20, hauteurs 8, 22 et 120 ; Ø6,5 à 6, hauteur 120 |
| D, guide haut, 51, devant C | aile en haut, vers l'avant ; **aile verticale coupée de 0 à 12** | Ø6,5 à 27 et 41, hauteur 10 ; aile : **Ø12** à 23, à 18,4 du dos ; **Ø6 à 6, à 23,9 du dos (câble)** |
| E, montant gauche, 140, entre A et B | debout, aile à droite, vers l'avant, **gardée seulement de 110 à 140** | Ø6,5 à 7 et 23, hauteur 19 ; aile : **Ø6 à hauteur 132, à 24 du dos (câble)** |
| plat droit 40 × 8, 195 | sur les tirants arrière gauche et avant droit | **Ø11** à 15, Ø9 à 112 et 179 du bout côté barre, au milieu |
| plat gauche 40 × 8, 171 | par-dessus, sur les deux autres tirants | Ø9 à 15, 89,7 et 155,6 ; le 1er et le 3e à 13,8 d'un bord, celui du milieu à 13,8 de l'**autre** bord |
| 2 plaques 40 × 8, 80 | sur la colonne | Ø9 à 25 et 55, à 10 du bord extérieur côté avant, à 10 côté arrière |
| **barre droite M10**, barre gauche M8 | 325 ; 360 | |
| 4 tirants M8 | 384 | |
| 2 butées de porte Ø30 × 17 en caoutchouc | | droite : repercer à 10,5, rondelles M10 de 30 ; gauche : 8,5, rondelles M8 de 24 |

**Présenter chaque pièce avant de percer** : ces cotes viennent du dessin, pas d'un montage réel. 6 vis M6 × 16 assemblent les cornières, à l'établi. Écrou ordinaire dessous, **écrou à frein** dessus, sur chaque plat.
**Poser dans cet ordre :**
1. A, B, C, D et E à l'établi, vis M6 légèrement serrées (clé plate). Trous des barres bien ébavurés. Fixer A sur le support d'outil.
2. Descendre chaque barre par le haut, à travers D puis A à droite, à travers B à gauche. Enfiler par le bas rondelle, butée, rondelle, 2 écrous ; **à droite 3 écrous M10** : le premier sert d'entretoise, sinon la clé de 17 ne passe pas sous A.
3. Écrou sous le plat, plat, écrou à frein : **peu serrés**.
4. **Monter et descendre la tête sur toute la course, à la main.** Un jeu doit se voir tout autour de la barre droite, en haut et en bas. Si elle frotte ou accroche le filet : régler, recommencer. **Sinon ne pas utiliser** : une tête accrochée peut tomber d'un coup.
5. Serrer les plats, puis les vis M6 de C, D et E, barre en place. Traits de peinture.

La molette Z ne sort qu'après avoir ôté le plat droit : cale d'abord.
**Câbles de 2 mm, en boucle (deux brins), 3 serre-câbles chacun, 5 mm de mou au plus, trous ébavurés. Toujours accrochés AU-DESSUS de ce qu'ils retiennent :**
- **porte-barreau de tournage** : autour de la vis M5 du haut, qui devient une **M5 × 35** avec une rondelle M5. **Un serre-câble collé à la vis** : l'œil doit être plus petit que la rondelle, tirer dessus pour vérifier. Le câble contourne le fût du collier et monte au trou de D si les vis sont à droite, de E si elles sont à gauche ;
- **mini-perceuse** : collier inox 30-45 **le plus bas possible**, puis trou de D. Mou de 3 mm au plus.

![câble du porte-barreau](images/cable_barreau.png)

## S'en servir
La retenue ne protège **qu'à la hauteur où elle est réglée**.
1. **Cale de bois sous la tête** avant de changer un outil ou de toucher à la vis. Toujours.
2. Quand la tête change de hauteur pour y rester : ramener les écrous **des deux côtés** à 1 mm sous les butées, les bloquer, vérifier le trait de peinture.
3. Changer un angle de l'outil : décrocher le câble, régler, le remettre avec 5 mm de mou au plus (3 pour la mini-perceuse). Celui du porte-barreau doit alors **changer de longueur**, jusqu'à 20 mm : à remesurer.
4. Tête basse : regarder le câble avant de bouger X, il peut toucher le nez.
5. À chaque séance : usure des câbles sur les bords, serre-câbles, traits de peinture.
6. Tourner la molette par l'avant : le plat est à 2 mm au-dessus.

## Ce qu'elle retient, réglée à 1 mm
| Panne | Résultat attendu, par calcul |
|---|---|
| vis, écrou laiton, ressort, molette, bagues | descente de 1 mm, puis 1 à 3 mm d'écrasement du caoutchouc |
| bout ou chariot Z cassé, tiges sorties | tête posée sur deux barres et guidée par la droite : elle penche d'environ 2°, 4 à 6° pendant le choc ; après un choc, démonter et vérifier la barre droite ; pliée, la changer |
| collier d'outil cassé, **porte-barreau** | chute de 2 à 3 cm, puis pendu à son câble. Il peut toucher la pièce. Ensuite, remplacer porte-barreau, vis et cornière pliée |
| collier d'outil cassé, **mini-perceuse** | **non garanti** : le câble est trop près de sa rupture. Cale de bois sous elle |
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

Aile de cornière : 88 MPa à 1 mm, 131 à 3, 218 à 10. Si l'axe Z casse, la barre droite M10 fléchit aussi : 31 MPa posée, **119 au choc de 1 mm**, 178 à 3, 295 à 10 : elle plie (240 supposés). L'ancienne M8 : 238 à 1 mm.

Câbles, borne haute, rupture de la boucle 940 N (48 kg par brin, fiche Castorama) :

| Câble | Mou | Chute | Effort | Cornière |
|---|---|---|---|---|
| porte-barreau, vis à droite | 5 mm | 20 mm | 301 N | D : 140 à 211 MPa |
| porte-barreau, vis à gauche | 5 mm | 29 mm | 345 N | E : environ 185 MPa |
| **mini-perceuse** | 3 mm | 10 mm | **756 N** | **D : environ 350, elle plie** |

## Avis de l'agent sécurité, cinq passes (2026-12-30)
**Plus de défaut bloquant trouvé pour la maquette à la main, avec cale sous la tête ET sous l'outil. Pas une certification : Z reste bloqué jusqu'à la relecture d'une personne qualifiée.**
Relus : guide haut, barre M10, câble du porte-barreau. Une première version des câbles, ancrée plus bas que l'outil, a été **refusée** (chute de 13 à 28 cm) et redessinée.
Corrigé après son dernier avis, non relu par lui : montant E décalé de 3 mm (bord du trou trop mince), barre de 325 au lieu de 320.

Reste à faire **avant tout moteur** :
- frein à ressort sur la vis, serré sans courant ;
- essai statique de la retenue, au moins à l'effort de choc calculé, valeur fixée par la personne qualifiée ;
- écrous M6 à frein sur les cornières ; cornières D et E renforcées ;
- mini-perceuse : une vraie retenue, le câble actuel ne suffit pas ;
- support d'outil, colonne et chariot Y restent imprimés ;
- vérifier caoutchouc, serre-câbles, collier inox et masse réelle de la mini-perceuse.
