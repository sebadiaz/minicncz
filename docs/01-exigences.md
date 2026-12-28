# Exigences initiales

Les objectifs ci-dessous sont des hypothèses de cadrage révisables, pas des spécifications achetées ou démontrées.

| ID | Besoin | Critère de décision |
|---|---|---|
| REQ-01 | Tournage et fraisage sur un même serrage | Démontrer les deux opérations sur pièce témoin, mesure entre opérations |
| REQ-02 | Mandrin porte-pièce orientable et tête outil orientable | Enveloppe accessible et comparaison avec alternatives |
| REQ-03 | Outils fixes pour tourner, outils tournants pour fraiser | Comparer porte-outil manuel, tourelle, magasin ; changer sans ambiguïté de mode |
| REQ-04 | Fabrication sans CNC préexistante | BOM make/buy/outsourcing ; gabarits imprimables à 150 mm nominal |
| REQ-05 | Aluminium, laiton, bois et plastiques | Choisir matériaux et essais après revue mécanique et sécurité |
| REQ-06 | Précision indicative 0,05 mm sur petites pièces | Budget d'erreur, contrôles dimensionnels répétés ; cible à confirmer |
| REQ-07 | Projet reproductible | CAO native, formats ouverts, nomenclature, scripts, sources |
| REQ-08 | Fonctionnement sûr | Analyse de risques, confinement, arrêt indépendant, contrôle qualifié |
| REQ-09 | Taille des pièces | Hypothèse Ø80 mm pour pièces complexes ; longueur et courses à dériver des pièces témoins |

Pièces témoins : moyeu à épaulement en laiton pour horloge ; moyeu RC avec diamètre, méplats et perçage radial. Une face décentrée et un perçage oblique permettent d'étudier l'intérêt des axes supplémentaires. Grandes plaques de châssis et cadrans : capacités séparées, pas de surdimensionnement automatique du centre de tournage.

Contraintes : peu de plastique pour les pièces finales ; ancienne imprimante Tronxy X1 (volume nominal 150 mm cube, à vérifier sur la machine). Budget non arrêté. Pas de kit complet.
