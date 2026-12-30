# PP-T1 : la précharge raidit-elle la broche ?

**NOT RUN. Pour revue qualifiée.** Règles communes, levier, sécurité : [README](../README.md). Fiche : [PP-T1.csv](../fiches/PP-T1.csv).

![schéma](../schemas/PP-T1.svg)

**Question tranchée** : la broche PB1 (deux 6806, entraxe 25, ressort) tient-elle 5 µm sous 5 N ? PB3 attend la décision sur le nez sous-traité.

**Pièces imprimées** : bloc-palier **fendu** (il doit serrer les bagues extérieures : un logement Ø42,3 libre donnerait 1,16 mm à la face), deux poulies, potence, levier.
Achetés : arbre rectifié h6 Ø30 d'au moins 150 mm, 2 roulements 6806, rondelle ondulée pour arbre 30, **2 bagues d'arrêt fendues Ø30 (à ajouter à la BOM)**.
Aucun usinage, aucun mandrin.

**Charge** : ±5 N (**510 g**), puis ±20 N (2 039 g) en information. Deux fils horizontaux opposés, attachés à 84,5 mm du roulement avant. Axe vertical : le poids de l'arbre ne charge pas la mesure en radial.

**Comparateur** : levier ×5 à la hauteur du fil, porté **par le bloc-palier**. Table et semelle sont exclues ; les logements imprimés sont compris. Les bras du berceau réel ne le sont pas.
Essai à blanc : fils accrochés à la semelle, levier sur une cible fixée au bloc-palier.

**Étapes**
1. Montage en O : bagues extérieures contre l'épaulement central ; bague fendue avant ; rondelle, puis bague fendue arrière. Régler l'écrasement à 100 N d'après la fiche ou la balance (10,2 kg), noter la hauteur.
2. Tourner l'arbre à la main dix tours pour placer les billes ; repérer un azimut et ne plus tourner.
3. Rapport du levier ; 5 cycles à blanc.
4. Un cycle non noté, puis 10 cycles 0, +5, 0, −5, 0 N ; enfin 3 cycles à ±20 N.
5. Recommencer sur une copie de la fiche, arbre tourné de 90°.

**Répétitions** : 10 cycles ; puissance de 90 % si la vraie flèche est 2,5 µm et la dispersion ≤ 1,9 µm.

**Incertitude calculée** : 0,24 / 0,55 / 1,24 µm (limite 1,25). Sans levier : 2,3 au central, insuffisant. Le demi-écart +5/−5 N divise l'erreur par deux.

**Critère** : flèche ≤ 5 µm sous 5 N, mesurée depuis le berceau, ici le bloc-palier. Zone grise : 5 ± W.
Le rapport 20 N / 5 N (3,5 à 4,5) reste une information : à 5 µm près du seuil, son incertitude ne permet pas de décider.

**Prédiction** : PB1 3 / **6,8** / 35 µm. **Au central, cet essai échoue.** Un FAIL entre 5 et 10 µm confirmerait le modèle sans condamner la précharge ;
au-delà de 35, le modèle ou le montage est faux. L10 sans ressort : 51.

**Si échec** : refaire une fois sans rondelle, pour lire le gain dû au ressort ; puis étudier PB3 ou PB10. Le seuil ne bouge pas.

**Risques** : rondelle comprimée (100 N) qui peut éjecter une bague : lunettes, ne pas se placer dans l'axe ; masses ; pincement ; bord coupant de l'arbre.
**Arrêt** : bague fendue qui glisse, bloc qui s'ouvre, point dur dans les roulements.

**Ne prouve pas** : la rotation, le roulage de la bague arrière (PP-T7), le fluage, ni la retenue d'une pièce. L'arbre ne doit jamais être entraîné.
