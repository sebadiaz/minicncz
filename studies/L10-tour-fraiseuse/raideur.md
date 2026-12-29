# L10 — Raideur sous 5 N : comparaison des solutions

Date : 2026-12-29. Script : [raideur_l10.py](raideur_l10.py) ; sortie : `sortie_raideur.txt`.
**Simulation sur hypothèses, aucune mesure.** 5 N est une hypothèse de dimensionnement, pas une capacité d'usinage.

## Modèle
Souplesses en série : pièces imprimées par éléments finis (CalculiX, PLA plein, isotrope, liaisons parfaites) ;
roulements, vis-freins, guidages, serrages et courroie de C par raideurs **supposées** (bas, moyen, haut). Évalué aux
poses de travail des opérations témoins ; flèche en norme (critère C8) et composante normale à la surface.

## Résultats : pire pose, µm (raideurs basses / moyennes / hautes)

| Variante | Flèche | Juge |
|---|---|---|
| L9 (6001, plateau collé par vis pointeau, C 14/8) | 188 / 98 / 59 | FAIL |
| L9 avec C 60/16 | 131 / 66 / 40 | FAIL |
| L10 (2 × 6806, mandrin, C 14/8) | 183 / 97 / 61 | FAIL |
| L10, C 60/16 | 126 / 66 / 41 | FAIL |
| L10, C 60/16, indexation serrée | 126 / 66 / 41 | FAIL |
| V2 : montants et bras de berceau épaissis | 123 / 64 / 40 | FAIL |
| V3 : barre d'alésage Ø5 (T2 seul) | 126 / 66 / 41 | FAIL |
| V4 = V2 + V3 | 123 / 64 / 40 | FAIL |
| S1 scénario : PLA à module moitié (remplissage réel) | 166 / 91 / 60 | — |
| S2 scénario : pièces imprimées 10 fois plus raides (métal) | 90 / 43 / 25 | — |

**C8 (≤ 15 µm) : FAIL pour toutes les solutions, y compris le scénario tout métal** (arbitraire : il montre
seulement que changer le matériau des pièces ne suffit pas avec ces roulements, serrages et guidages). En composante
normale, la pire valeur de L10 reste 57 µm (alésage, raideurs moyennes).

## Ce que L10 apporte, et n'apporte pas
- La réduction 60/16 est le seul gain net : 97 → 66 µm. L'indexation n'ajoute rien à la pire pose (tournage).
- Le passage à 2 × 6806 et au mandrin **ne réduit pas** la flèche : il est motivé par le serrage des témoins (C1).
- Épaissir des pièces gagne environ 2 µm : ce n'est pas la voie.

## Sensibilité (pire de toutes les poses, L10 indexé, un élément à la fois)
| Élément | Rigide | Souplesse × 3 |
|---|---|---|
| Table X et montants | 56 | 86 |
| Axe C (moteur et courroie) | 57 | 106 |
| Tête | 58 | 84 |
| Broche pièce 6806 | 60 | 78 |
| Berceau | 61 | 75 |
| Roulements et blocage Bo ; serrage du mandrin | 63 | 72–73 |

Référence : 66 µm. Aucun élément seul ne rend plus de 10 µm : **la souplesse est répartie** sur toute la chaîne.

## Variantes écartées ou non retenues
- Tête à collier (61 µm) : **irréalisable**, le collier occupe la poulie Bo.
- Colonne 80 × 80 : **non montable** avec le fourreau et le chariot actuels ; non évaluée.
- Sans axe Bo (tête fixe) : contredit REQ-02 ; non retenue.
- V2 : ni collisions, ni courses, ni montage vérifiés.

## Revue indépendante
`analyste-structures` (2026-12-29) a rejeté la première comparaison : bornes arbitraires, collier impossible, colonne
non montable, courroie C absente, barre en acier au lieu de carbure, composante normale mal calculée. Corrigé dans la
version ci-dessus, **non relue ensuite**. Restent ouverts : convergence de maillage, remplissage et anisotropie réels,
raideur des vis-freins sur PLA (hypothèse forte), flexion du barreau 8 × 8.

## Décisions à prendre (mainteneur)
1. Portée de ±0,05 (diamètre, longueur, position) et admission des passes d'essai avec correction.
2. Effort de finition : la flèche est proportionnelle à l'effort ; 15 µm demanderaient environ 1,1 N avec L10 (calcul).
3. Ou tolérance relâchée pour cette machine (ordre de ±0,15 mm, **non démontré** : voir le [budget](budget-erreur.md)).
4. Ou architecture plus raide, hors contrainte de quasi-totalité imprimée.
