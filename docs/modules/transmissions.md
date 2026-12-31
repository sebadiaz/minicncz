# Module : transmissions

**Fonction** : entraîner C, Bp, Bo, la broche et les axes linéaires ; tenir en position pendant la coupe.
**Interfaces** : poulies sur nez C, tourillon Bp, tête (Bo), arbre de broche ; vis Tr8 des axes X, Y, Z ; puissance et
signaux vers [commande](commande.md).
**Exigences** : courroies du commerce (longueur = nombre entier de dents × 2 mm), tension réglable, vis de poulie
accessibles et hors de la denture.
**Preuves** : enveloppes sans collision (L10) ; courbe couple-vitesse des moteurs : aucune.
**Défauts ouverts** : C 199,3 mm pour 200 ; Bp, Bo et broche à nombre de dents non entier ; aucun tendeur ; vis de
poulies sous la courroie ; C 60/16 proposé ([ADR-003](../../decisions/ADR-003-axe-C.md)) ; couple de C en tournage BLOCKED.
**Tests ciblés** : `rapide transmissions` (longueurs et réglage) ; à créer : couple et raideur de maintien par axe.
