# Exigences initiales (historique)

**Cas dimensionnant précisé :** [ADR-009](../decisions/ADR-009-cube-200.md) : cube brut de 200 mm de côté, rotation et accès aux extrémités de cinq faces. Ne pas confondre avec 200 mm de course sur chaque axe. La face de serrage doit être reprise. Les moyeux T1/T2 restent des cas fonctionnels secondaires.

**Cap actuel, 31-12-2026 :** [ADR-008](../decisions/ADR-008-fraiseuse-5-axes.md). Fraiseuse soustractive cinq axes XYZ + deux rotations, sans exigence de tournage, mandrin sur deux inclinaisons ou tête orientable. Les REQ-01/02/03 historiques sont remplacées par cette décision ; REQ-04 à REQ-10 restent des contraintes/cibles à réévaluer. Cire, bois, puis laiton et aluminium selon qualification. Titane éventuel seulement, aucune capacité supposée.

Les objectifs ci-dessous sont des hypothèses de cadrage révisables, pas des spécifications achetées ou démontrées.

| ID | Besoin | Critère de décision |
|---|---|---|
| REQ-01 | Tournage et fraisage sur un même serrage | Démontrer les deux opérations sur pièce témoin, mesure entre opérations |
| REQ-02 | Mandrin porte-pièce qui tourne **et** s'incline, tête outil inclinable, indépendamment (mainteneur, 2026-12-29 ; principe du plateau cyclique) | Double tripode étudié en priorité, sans exclure d'autres mécanismes de même mobilité |
| REQ-03 | Outils fixes pour tourner, outils tournants pour fraiser | Comparer porte-outil manuel, tourelle, magasin ; changer sans ambiguïté de mode |
| REQ-04 | Fabrication sans CNC préexistante | Quasi-totalité des pièces spécifiques conçues pour petite FDM ; exceptions argumentées, voir [impression FDM](10-impression-fdm.md) |
| REQ-05 | Aluminium, laiton, bois et plastiques | Choisir matériaux et essais après revue mécanique et sécurité |
| REQ-06 | Précision indicative 0,05 mm sur petites pièces | Budget d'erreur, contrôles dimensionnels répétés ; cible à confirmer |
| REQ-07 | Projet reproductible | CAO native, formats ouverts, nomenclature, scripts, sources |
| REQ-08 | Fonctionnement sûr | Analyse de risques, confinement, arrêt indépendant, contrôle qualifié |
| REQ-09 | Taille des pièces | [Pièces témoins](11-pieces-temoins.md) Ø25 × 15 et Ø30 × 25 mm ; Ø80 reste une hypothèse d'extension ; courses à en dériver |
| REQ-10 | Petite machine pour petits efforts (mainteneur, 2026-12-29) : petites passes, pas d'usinage lourd | Effort de dimensionnement **5 N** ([ADR-002](../decisions/ADR-002-effort-5N.md)) ; encombrement à minimiser |
| REQ-11 | Pièces non imprimées achetées chez Castorama (sans vendeur tiers) ou Amazon (tiers admis si expédié par Amazon) (mainteneur, 2026-12-29) | [Approvisionnement](../bom/approvisionnement.md) |

Pièces témoins détaillées : [docs/11](11-pieces-temoins.md). Grandes plaques de châssis et cadrans : capacités séparées, pas de surdimensionnement automatique du centre de tournage.

Contraintes : maximiser les pièces imprimées dans **la CNC**, sans assimiler cet objectif à celui des pièces finales de la voiture RC (moins de plastique). Ancienne imprimante Tronxy X1 (volume nominal 150 mm cube, à vérifier sur la machine). Budget non arrêté. Pas de kit complet ; objectif FDM prioritaire mais aucune dérogation à REQ-08 (sécurité).
