# Module : tête et porte-outil

**Fonction** : orienter l'outil (Bo), porter soit la broche de fraisage, soit le porte-outil de tournage.
**Interfaces** : vers bâti (roulements Bo dans le chariot Z) ; vers transmissions (courroies Bo et broche) ; logement
cylindrique Ø40 commun aux deux cartouches ; pointe à 80 mm sous le pivot Bo.
**Exigences** : changement d'outil avec retenue et calage angulaire ; hauteur de pointe réglable ou reproductible ;
perçage et alésage ([REQ-01, REQ-03](../01-exigences.md)).
**Preuves** : montage et pose de changement X = 60, Z = 60 en simulation (L10).
**Défauts ouverts** : aucune anti-rotation, retenue par deux vis du même côté ; aucun foret ni porte-foret ; barre
d'alésage Ø4 sans avant-trou réalisable ; répétabilité de remise en place inconnue.
**Tests ciblés** : `rapide tete` (vis de blocage opposées ou anti-rotation) ; à créer : moment de coupe contre couple de
friction du serrage, encombrement d'un foret.
