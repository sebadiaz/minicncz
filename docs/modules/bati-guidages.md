# Module : bâti et guidages

**Fonction** : porter les axes X, Y, Z et fermer la boucle d'effort entre pièce et outil.
**Interfaces** : vers porte-pièce (supports du berceau, pivot Bp) ; vers tête (chariot Z, pivot Bo, entraxe des pivots
80 mm) ; vers transmissions (vis Tr8, moteurs X, Y, Z) ; vers métrologie (faces de référence : aucune définie).
**Exigences** : courses + 2 mm ; pièces imprimées ≤ 140 mm ; [REQ-06, REQ-11](../01-exigences.md).
**Preuves** : courses et patins dans les rails, en simulation (L10, C6) ; éléments finis en PLA plein idéalisé.
**Défauts ouverts** : souplesse répartie (table X et montants en tête de la [sensibilité](../../studies/L10-tour-fraiseuse/raideur.md)) ;
longueurs réelles de rails, vis et écrous non vérifiées ; 1,57 mm de paroi dans `table_y` ; platine et tubes non imprimés.
**Tests ciblés** : `rapide bati-guidages` (patins dans les rails, pièces PLA ≤ 140 mm ; ne couvre pas les défauts ci-dessus) ; à créer : raideur de la boucle sur modèle simplifié, jeu des guidages.
