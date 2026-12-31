# ADR-001 : cinématique de MiniCNCZ
Statut : proposée, non acceptée. Problème : unir tournage et fraisage avec mobilité indépendante de la pièce et de l'outil. Option préférée à étudier : double tripode inspiré du plateau cyclique, glissières et broche pièce indépendante. Alternatives : hybride un seul tripode ; XYZBC conventionnel ; tour avec fraisage indexé. Critères : rigidité, précision, volume, collisions, coût, sécurité, fabrication sans CNC, priorité quasi-totalité des pièces spécifiques imprimables sur petite FDM. Décider après L1–L6. Aucun composant commandé.

Éléments au 2026-12-28 : [étude L1 préliminaire](../studies/L1-benchmark-architectures/README.md), non décisive ; critères éliminatoires E1–E6 proposés, non acceptés. À rouvrir si les pièces témoins ou la plage d'inclinaison changent.

2026-12-29, mainteneur : le porte-pièce doit tourner et s'incliner indépendamment de la tête (REQ-02). Double tripode étudié en priorité, mécanismes de même mobilité non exclus : [étude L3](../studies/L3-double-tripode/README.md). Les architectures A, B et D telles que décrites ne satisfont plus REQ-02 et servent de comparateurs. Statut inchangé : proposée.

2026-12-29, mainteneur : accepte 12 moteurs pour deux plateformes à six tiges. Cette architecture devient l'option étudiée en priorité ([L7](../studies/L7-hexapode/README.md), simulation non mesurée). La raideur simulée ne satisfait pas la tolérance cible, même sous 5 N ; revue indépendante FAIL. Statut inchangé : proposée.

2026-12-29 (suite) : le mainteneur demande une machine simple et petite. Variante à deux berceaux étudiée ([L8](../studies/L8-compacte/README.md)) ; plus raide que L7 en simulation. Statut inchangé : proposée.
