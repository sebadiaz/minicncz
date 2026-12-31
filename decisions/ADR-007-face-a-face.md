# ADR-007 — Deux poupées face à face, fraiseuse fixe
**ARCHIVÉE : remplacée le 31-12-2026 par [ADR-008](ADR-008-fraiseuse-5-axes.md), à la demande du mainteneur.**
Date : 2026-12-30. Statut : **direction conceptuelle choisie par le mainteneur**, architecture détaillée non validée.

Le mainteneur a demandé explicitement une broche totalement fixe, la pièce mobile sur tous les axes, puis une machine à plat avec un plateau motorisé en face, permettant aussi le tournage. Il a jugé le dernier dessin « Oui pas mal plus de mouvement ». Le dessin accepté comme orientation de travail ne vaut ni validation ni ordre de fabrication.

- Banc horizontal, deux ensembles face à face. Fraiseuse posée sur le bâti, sans translation ni changement d'orientation.
- Porte-pièce en vis-à-vis : translations X/Y/Z, deux inclinaisons, rotation C (moteur du mandrin solidaire du plateau).
- Tournage : rotation de la pièce par C et barreau immobile sur le bâti. Fraisage : rotation de la fraise et positionnement de la pièce.
- Augmenter effectivement le domaine de mouvement et étudier les mouvements combinés. Courses X/Y/Z de 200 mm, inclinaisons cibles ±90° et C continu à 360° = **objectifs proposés**, à démontrer ; aucun débattement ni précision garantis.
- Pas de cage haute, de portique mobile ni de rangée de postes fixes pour la nouvelle variante de référence. Les dessins précédents et résultats L1–L10, machine simple et grande sont conservés sans modification de leurs verdicts.
- Tronxy X1, petites pièces imprimables (enveloppe provisoire 140 mm), choix de matériau après vérification ; pas d'ABS imposé. Organes tournants ou sollicités critiques et protections qualifiés. Pas d'achat, fabrication critique, mise sous tension ou coupe sans validation qualifiée et accord ; pas de fusion sur main.

Voir [étude face-à-face](../studies/face-a-face/README.md) et [planche conceptuelle](../studies/face-a-face/schema.svg). La présente décision remplace uniquement la direction d'étude de la machine complète, non les garde-fous ni les critères de sécurité.