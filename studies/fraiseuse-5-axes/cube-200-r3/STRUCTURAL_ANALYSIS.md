# Flèche outil / pièce

31-12-2026. [calc/structure.py](calc/structure.py) → [resultats/structure.json](resultats/structure.json). Poutres et ressorts, **hypothèses de raideur** en trois jeux, pire position sur X, Z, A, C, point du brut et direction d'effort. Banc, visserie, jeux et vibrations non inclus.

| Déplacement sous l'effort | raideurs souples | nominales | raides |
|---|---:|---:|---:|
| indexé (frein A, bride C), 50 N | 0,49 mm | **0,18 mm** | 0,10 mm |
| 5 axes continu (courroies), 50 N | 0,81 mm | **0,33 mm** | 0,20 mm |
| indexé, 10 N | 98 µm | 37 µm | 19 µm |

Nominal indexé : 3,67 µm/N, dont outil (portique, coulant, broche) 1,32 et pièce (plateau, berceau) 2,42 (les pires cas des deux côtés ne s'additionnent pas exactement).

## Ce qui domine (un organe rendu parfait, indexé nominal)

| Organe parfait | µm/N |
|---|---:|
| référence | 3,67 |
| **basculement du RB 8016** | **2,16** |
| frein A | 3,27 |
| patins | 3,30 |
| vis, broche, paliers A, bride C | 3,62 à 3,67 |

La raideur en basculement du RB 8016 (60 kN·m/rad supposés) est la première donnée à obtenir.

## Traverse du berceau

Le frein est calculé avec son support : plaque 28 × 120 en console, en série avec un étrier supposé à 50 kN·m/rad. La colonne 28 × 40 d’abord dessinée était environ six fois plus souple que l’étrier supposé (revue). La première traverse r3 (pont et ailes, section ouverte) donnait 7,5 µm/N : torsion quasi nulle. Un **fond vissé** ferme le caisson (environ deux fois moins). Il est découpé au droit du moteur C ; la torsion conservée à cet endroit (20 % supposés) demande un calcul par éléments finis.

## Sections supposées

Montants tube alu 60 × 112 × 6, traverse 100 × 150 × 8, coulant 102 × 36 × 6, joues caisson 36 × 140 × 8, supports A 60 × 132 pleins. Les pièces du modèle sont des enveloppes : ces sections restent à dessiner.

## Non calculé

Contraintes et fatigue, fréquences propres et broutement, déformation propre du plateau Ø300, contacts boulonnés, banc. Pas de revue par éléments finis.
