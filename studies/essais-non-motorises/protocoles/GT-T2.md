# GT-T2 : l'écrou double à ressort supprime-t-il le jeu ?

**NOT RUN. Pour revue qualifiée.** Règles communes, levier, sécurité : [README](../README.md). Fiche : [GT-T2.csv](../fiches/GT-T2.csv).

![schéma](../schemas/GT-T2.svg)

**Question tranchée** : V2 (deux écrous et ressort 40 N) ou repli V4 (un écrou et une masse de rappel).

**Pièces imprimées** : mors de vis, collier de mesure, logement des deux écrous (le second coulisse sans tourner), étrier, deux poulies Ø 60, levier.
Achetés : une vis Tr8x2, deux écrous, un ressort.

**Charge.** Sens + : masse sous l'étrier. Sens − : deux fils verticaux, la moitié de la masse sur chacun ; noter la somme.
À vide, les plateaux équilibrent les pièces mobiles.

| N | 5 | 10 | 18 | 30 | 36 | 40 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|
| g | 510 | 1 019 | 1 835 | 3 058 | 3 670 | 4 077 | 5 097 | 6 116 |

**Comparateur** : levier ×5 sur la bride de l'écrou **fixe**, support serré **sur la vis**, à moins de 40 mm. Le mors, le portique et la table
sortent ainsi de la mesure ; la vis s'allonge de 0,5 µm sous 60 N (calcul). Essai à blanc : étrier accroché à un collier bloqué sur la vis, sans écrou.

**Étapes**
1. Ressort : le comprimer sur la balance jusqu'à 4,08 kg (40 N), noter la longueur ; monter à cette longueur.
2. Rapport du levier : 5 poses de cale. Essai à blanc : 5 cycles.
3. Écrou simple : +10 puis −10 N, tous les 90°, en 3 positions de la vis (information).
4. Écrou double : un cycle non noté, puis 10 cycles 0, +18, +36, 0, −18, −36, 0 N.
5. Trois montées dans chaque sens, à 3 positions : pas de 5 N, **plus un palier à 36 N**, jusqu'à 60 N. Attendre 30 s à chaque palier.

**Répétitions** : 10 cycles suffisent pour conclure 9 fois sur 10 si la vraie valeur est la moitié du seuil et la dispersion ≤ 3,9 µm.
Le saut attendu (≥ 50 µm) dépasse largement U : 3 montées par sens servent à changer de position, pas à moyenner.

**Incertitude calculée** (bas / central / haut, limite 2,5 µm) : hystérésis 0,5 / 1,1 / 2,45 ; saut 0,7 / 1,5 / **3,3**, à confirmer à blanc.

**Critère** : pas de saut avant 36 N ; hystérésis ≤ 10 µm. *Précisions proposées, à valider* : un saut est un écart de plus de 10 µm entre deux paliers ;
l'hystérésis se lit à charge nulle après ±36 N. Zone grise : 10 ± W.
**Prédiction** : écrou simple 50 à 300 µm ; écrou double, saut au-delà de 40 N moins le frottement.

**Si échec** : vérifier l'effort du ressort, refaire **une fois** ; puis V4 sur le même montage (rappel constant de 4 077 g). V4 échoue aussi : le module reste BLOCKED.

**Risques** : jusqu'à 6,1 kg suspendus ; ressort comprimé (lunettes, ressort enfilé sur la vis, jamais tenu aux doigts) ; pincement entre étrier et mors.
**Arrêt** : fil effiloché, collier ou mors qui glisse, fissure ou craquement, écrou qui tourne, masse qui balance.

**Ne prouve pas** : l'usure, la tenue sous vibration, ni l'irréversibilité de la vis.
