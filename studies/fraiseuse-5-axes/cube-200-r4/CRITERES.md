# Critères d'acceptation r4 (version 1)

31-12-2026, **écrits avant le dessin**. Valeurs dans [criteres.json](criteres.json), lues par les tests. Référence : [r3](../cube-200-r3/README.md).

- Précision au coin d'un brut de 200 mm sous 50 N, **évaluée séparément** en 3+2 (A freiné, C bridé) et en 5 axes simultanés : jalon 0,10 mm, cible 0,05 mm, exploratoire 0,02 mm.
- Mouvement perdu de chaque transmission (jeu + hystérésis) au coin : au plus 40 % de la cible. Un codeur ne le retire pas.
- Couple : capacité d'au moins 2 fois le couple moteur maximal ; service au plus 50 % du disponible **à la vitesse réelle**.
- Simulation : écart entre les deux derniers maillages < 5 % ; poutre témoin à 3 % de la théorie ; premier mode ≥ 50 Hz (hypothèse).
- Masse du berceau hors brut : pas plus que r3 (30,4 kg) ; souplesse totale : pas plus que r3 (3,67 µm/N indexé).
- Géométrie : tous les compteurs r3 conservés.

Statuts : VALIDÉ, ÉCHEC, À CONFIRMER, DONNÉES INSUFFISANTES. Une donnée supposée ne donne jamais VALIDÉ sur une performance physique.
