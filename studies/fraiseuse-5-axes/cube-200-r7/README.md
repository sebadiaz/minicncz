# Cube 200 r7 : raidir le côté outil (étude de module)

Suite de la [r6](../cube-200-r6/README.md). Périmètre : portique et coulant seuls. **Criblage par calcul, non relu, aucune mesure ; rien n'est validé ni constructible.** Le berceau, l'axe A, les plans, la BOM et la machine complète restent ceux de la r6.

## Résultats (simulation)

Flexion à la pointe, effort unitaire, maille de 20 mm, deux poses : X = Z = 0 ; X = 141, Z = −80. Convergence connue de ce modèle : environ 3 % ([r6](../cube-200-r6/RESULTATS.md)).

| Variante | µm/N (pose 1 / 2) | 1ᵉʳ mode, Hz | masse, kg |
|---|---|---|---|
| r6 | 0,944 / 1,300 | 56 | 110 |
| patins X écartés à ±95 | 1,065 / 1,494 | 56 | 110 |
| patins Z écartés à ±95 | 0,970 / 1,349 | 56 | 110 |
| jambes de force | 0,914 / 1,279 | 64 | 114 |
| chariot X en acier | 0,889 / 1,207 | 55 | 112 |
| coulant en tube acier ép. 4 | 0,859 / 1,125 | 55 | 112 |
| patins 2 fois plus raides (hypothèse) | 0,858 / 1,158 | 57 | 110 |
| **proposition : jambes + chariot acier + coulant acier** | **0,780 / 1,018** | **61** | 119 |

Gain proposé : 17 à 22 % côté outil seulement. **Ce n'est pas 17 à 22 % sur la machine** : le côté pièce est inchangé et aucune cible de précision de la r6 n'est atteinte pour autant.

Écartés : écarter les patins (allonge les plaques, dégrade) ; grossir les montants (ils comptent pour 4 % ; l'essai 150 × 100 est invalide, mode à 7 Hz, pied non raccordé au maillage).

## Où ça plie (raidir 100 fois un groupe, gain sur la flexion)

Coulant et rails Z 21 %, patins Z 16 %, patins X 14 %, chariot X 11 %, traverses 9 %, montants 4 %, banc 3 %, patins Y et fixation de broche 1 %. Parts non additives ([données](resultats/causes_outil.json), [variantes](resultats/portique.json)).

## Composants (extraits de recherche seulement, aucune page ouverte)

- Frein ≥ 50 N·m, alésage 40–45, Ø ≤ 150 : **aucun trouvé**. La retenue de A sans vérin reste un bloquant.
- Mesure directe sur le disque (boucle fermée) : RLS LM10 + bande MS05, tête vue à 625–789 USD ; précision de 10″ **non démontrée**. Non retenue.
- Équilibrage Z : masse mobile environ 9,2 kg (calcul, masses supposées), soit 90 N. Ressort à force constante Lesjöfors 1036, 100 N (extrait). Il soulagerait la vis et empêcherait la chute tant qu'il reste intact ; **ce n'est pas une sécurité anti-chute**. Ni dessiné ni intégré.

## Reproduire

Depuis `fem/` : `python3 variantes.py` (environ 40 min), `python3 causes.py` (plus de 10 min).

## Non fait

Revue indépendante, contrôle des collisions et du montage de la proposition, plans, fixation des jambes, disponibilité des tubes et plaques d'acier.
