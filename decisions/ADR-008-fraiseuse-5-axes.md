# ADR-008 — Revenir à la fraiseuse CNC 5 axes conventionnelle
Date : 2026-12-31. Statut : **cap fixé par le mainteneur (fraiseuse soustractive 5 axes)** ; géométrie candidate, non dimensionnée et non qualifiée.

## Décision
Le mainteneur rejette la maquette face à face et demande explicitement une fraiseuse CNC 5 axes classique : trois axes linéaires X/Y/Z et deux rotations permettant l'accès aux contre-dépouilles. L'architecture à six coordonnées et la fonction tournage sont écartées du périmètre de la nouvelle référence. ADR-007 est conservée comme historique, remplacée par cette décision ; aucune modification des résultats précédents.

Proposition de travail : XYZAC à broche verticale, table X/Y, Z sur tête, portique fixe, berceau A (rotation autour de X) et plateau C (rotation autour de Z local) à deux paliers. Variante classique table/table, pas de double tripode, de poupées face à face ni de centre tour-fraiseuse. La broche tourne pour couper sans que cette rotation compte comme sixième axe. La géométrie et les courses restent des hypothèses à valider.

Progresser de 3+2 indexé vers interpolation simultanée réelle. L'objectif est plusieurs faces et contre-dépouilles en un montage lorsque l'accès est possible, non une promesse de toute forme en une seule passe. Bois/cire, laiton et aluminium selon qualification ; titane non garanti et hors premier prototype. Petits composants à fabriquer sur la Tronxy X1 sans ABS obligatoire, exceptions critiques en matériaux et composants adaptés. Respecter les règles de sécurité, de métrologie et d'approvisionnement ; aucune fabrication risquée, commande ni mise sous tension automatique.

Les travaux et premiers tests de l'architecture sont dans [l'étude XYZAC](../studies/fraiseuse-5-axes/README.md). La maquette est une étude d'encombrement uniquement.
