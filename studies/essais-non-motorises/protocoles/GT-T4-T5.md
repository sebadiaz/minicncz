# GT-T4 et GT-T5 : un maintien imprimé tient-il Bp et Bo ?

**NOT RUN. Pour revue qualifiée.** Règles communes, levier, sécurité : [README](../README.md). Fiche : [GT-T4-T5.csv](../fiches/GT-T4-T5.csv).

![schéma](../schemas/GT-T4-T5.svg)

**Question tranchée** : B3 (goupille puis frein), B1 (frein seul, avec re-mesure), ou aucun maintien imprimé. Le frein sert aussi aux angles libres :
GT-T4 juge la **tenue**, GT-T5 la **répétabilité d'orientation**. Ce sont deux verdicts.

**Pièces imprimées** : disque R43 avec trois logements à R38, étrier à deux lames opposées, palier, bras de charge, appui du comparateur, levier.
Achetés : 2 roulements 6806, vis M5, goupille et douilles coniques (**aucune fiche** ; repli : bille Ø10 poussée dans un logement imprimé, à déclarer).

**Charge** : à 80 mm, 24 h. Bo 1,8 N·m = 22,5 N = **2 294 g** ; Bp 2,6 N·m = 32,5 N = **3 313 g** (les marges de 3 sont déjà comprises).
Serrage visé sur R38, frottement 0,15 : 158 N (Bo), 228 N (Bp), soit environ 0,16 et 0,23 N·m sur la vis M5 (coefficient 0,2, hypothèse) :
clé tenue horizontale, masse de **161 g** ou **232 g** à 100 mm.

**Comparateur** : toujours sur un bras de mesure **non chargé**.
- Serrage et goupille : levier ×5 au point à 80 mm, qui voit rotation **et** translation.
- 24 h : le même levier à 400 mm (×25 en tout), qui voit surtout la rotation. À 80 mm sans levier, U serait de 7 µm pour un seuil de 5.
  Avec le bras seul, 1,4 µm : encore trop. Cale de 0,02 mm sous le point à 80, soit 0,5 mm lu.
- Appui du comparateur dans le même PLA et à la même hauteur que le palier (écart ≤ 5 mm) : sinon 1 K suffit à fausser la mesure de plusieurs µm.

**Étapes**
1. Rapport et 10 relectures sans rien toucher. Puis 10 fois : lire frein ouvert, serrer, lire.
2. Goupille : à 0, 45 et 90°, 10 fois : retirer, tourner d'au moins 5°, remettre avec la même masse, lire. Ne pas bouger le support dans une série.
3. Rapport à 400 mm. Dérive à blanc : 24 h, frein serré, **sans charge**.
4. Bo puis Bp, 3 essais chacun, en resserrant : poser la masse, lire à 1, 10, 60, 240, 480 et 1 440 min. Zéro à 1 min ; noter à part l'enfoncement initial.

**Répétitions** : 3 × 24 h : une vraie dérive de 2,5 µm passe plus de 99 fois sur 100, une de 5 µm moins d'une fois sur 100 (dispersion supposée 0,5 µm). Mais 3 succès sur 3 ne prouvent qu'un taux de succès ≥ 37 %.
Goupille : 10 poses ne couvrent 90 % des poses futures qu'avec 26 % de confiance ; d'où 3 séries, chacune jugée au seuil.

**Incertitude calculée** : glissement 0,3 / 0,4 / 0,7 µm (limite 1,25) ; serrage 0,9 / 1,9 / **4,0** et goupille 0,7 / 1,5 / **3,3** (limite 2,5) : à confirmer à blanc.

**Critère** : glissement ≤ 5 µm en 24 h (pire des trois essais) ; décalage au serrage, étendue ≤ 10 µm sur 10 ; goupille ≤ 10 µm sur 10 poses. **Prédiction** : aucune, valeurs INCONNUES.

**Si échec** : goupille seule : B1 et re-mesure. Glissement : garniture ou serrage plus fort, une reprise. Serrage : lames mieux équilibrées. Échec du frein confirmé : maintien métallique ou frein du commerce.

**Risques** : 3,3 kg suspendus 24 h sans surveillance : sangle, bac, zone fermée, enfants et animaux exclus ; pincement disque / étrier ; doigt sous la goupille.
**Arrêt** : glissement visible, fissure de l'étrier, température qui varie de plus de 2 K.

**Ne prouve pas** : tenue chaude, vibrations, ni maintien de sécurité hors énergie.
