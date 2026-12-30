# GT-T1 : les patins reçus sont-ils sans jeu ?

**NOT RUN. Pour revue qualifiée.** Règles communes, levier, sécurité : [README](../README.md). Fiche : [GT-T1.csv](../fiches/GT-T1.csv).

![schéma](../schemas/GT-T1.svg)

**Question tranchée** : ce lot de MGN12H permet-il G2 (et G1) ? Un échec ne laisse aucun guidage étudié.

**Pièces imprimées** : plateau 135 × 135, pied du bras, potence bridée sur les rails, deux poulies, levier.
Achetés : 2 rails d'au moins 200 mm, 4 patins, un tube métallique pour le bras chargé, un plat pour le bras témoin.

**Charge** : ±10, ±30, ±50 N (1 019, 3 058, 5 097 g), par deux fils horizontaux opposés à **182 mm** au-dessus des patins, en travers des rails.

**Comparateur** : levier ×5 à 182 mm sur un **bras témoin non chargé**, fixé au même plateau. La flexion du bras chargé n'entre pas dans la mesure : c'est le « bras déduit » du critère, sans soustraction.
La potence est bridée sur les **rails**, hors de la course des patins : semelle et table sortent de la mesure. Essai à blanc : mêmes fils accrochés à la semelle,
levier sur une cible bridée aux rails.

**Étapes**
1. Visser le rail de référence ; promener le chariot, puis serrer le second. Noter référence et classe des patins, sans les graisser davantage.
2. Rapport du levier (5 cales) ; essai à blanc (5 cycles).
3. Un cycle non noté, puis 10 cycles 0, +10, +30, +50, 0, −10, −30, −50, 0 N ; 30 s par palier.
4. Le coulissement du chariot doit être arrêté par une butée douce, sans effort en travers.

**Répétitions** : 10 cycles ; puissance de 90 % si la dispersion est ≤ 3,9 µm (retour) et ≤ 11 µm (raideur).

**Incertitude calculée** : retour 0,5 / 1,1 / 2,45 µm (limite 2,5) ; écart ±50 N 0,7 / 1,2 / 2,5 µm (limite 6,25).

**Critère** : écart au retour à zéro ≤ 10 µm crête à crête ; raideur ≥ 4 N/µm, soit ≤ 25 µm entre +50 et −50 N. Zone grise : seuil ± W.

**Faiblesse du critère de retour** : sur des rails horizontaux, le poids peut refermer le jeu au repos ; le retour serait alors bon avec des patins lâches.
Le script prolonge donc les droites 30-50 N jusqu'à zéro. Si le jeu ainsi trouvé dépasse 10 µm, il **refuse PASS** (INDÉTERMINÉ). Ce garde-fou ne change pas le seuil.

**Prédiction** : si le jeu commun subsiste, 10 / 25 / 76 µm crête à crête ; 10 µm correspondent à 2 µm de jeu par patin.
Sans jeu, 7 / 11 / 22 µm entre +50 et −50 N.

**Si échec** : contrôler le serrage des rails et refaire une fois ; sinon autre lot ou classe prouvée, puis patins plus près de l'outil (architecture).

**Risques** : 5,1 kg à chaque bout de fil ; basculement de la semelle (9,1 N·m : la brider) ; doigts entre patin et butée ; billes perdues si un patin quitte le rail.
**Arrêt** : rail ou semelle qui bouge, fil hors de sa poulie, bras qui se desserre, bruit de billes.

**Ne prouve pas** : un autre lot, la direction de la course, l'endurance, ni la rectitude.
