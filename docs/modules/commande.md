# Module : commande

**Fonction** : modes tournage (C en broche) et fraisage (C indexé), axes X, Y, Z, Bp, Bo, C, broche.
**Interfaces** : 12 moteurs et capteurs du modèle précédent à reconfirmer ; repères pièce et outil ; limites de course.
**Exigences** : changement de mode sans ambiguïté, arrêt indépendant du logiciel ([REQ-08](../01-exigences.md)).
**Preuves** : modèle direct/inverse vérifié numériquement (L10) ; études dans [control/](../../control/README.md).
**Défauts ouverts** : électronique, alimentation et câblage absents de la nomenclature ; aucune prise d'origine définie ;
C singulier quand Bo = Bp.
**Tests ciblés** : `rapide commande` (direct/inverse) ; à créer : limites d'axes et interdits de mode, hors ligne.
