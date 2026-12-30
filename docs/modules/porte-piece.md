# Module : porte-pièce (berceau, broche C, mandrin)

**Fonction** : serrer Ø25 × 15 et Ø30 × 25 sans trou préalable, tourner (tournage) ou indexer (C), incliner (Bp).
**Interfaces** : vers bâti (tourillons Bp, axe Y) ; vers transmissions (poulie C sur le nez Ø20, courroie Bp) ; vers
tête (volume balayé : mandrin Ø50 ou Ø63).
**Exigences** : prise ≥ 5 mm ; rotation de C ; tenue de la pièce et du mandrin ; pas d'éjection ([sécurité](securite.md)).
**Preuves** : serrage et trajectoires en simulation (L10, C1, C4) ; aucune fiche de mandrin.
**Défauts ouverts** : mandrin sans centrage, 1,8 mm sous les têtes de vis ; précharge et jeu des 6806 non maîtrisés ;
frein C d'un seul côté, couple non calculé ; écrou de nez sans filetage ni couple définis ; capacité et faux-rond inconnus.
**Tests ciblés** : `rapide porte-piece` (matière sous têtes, jeu de l'entretoise) ; à créer : rigidité de la broche,
empilement axial avec tolérances d'impression.
