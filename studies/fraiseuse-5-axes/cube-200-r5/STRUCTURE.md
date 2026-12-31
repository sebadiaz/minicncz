# Structure (éléments finis)

> **Revue indépendante : FAIL.** La comparaison 3+2 n’est pas à périmètre égal et la pesanteur est sous-estimée : lire [BUGS](BUGS.md) avant d’utiliser ces chiffres.

31-12-2026. [fem/etude.py](fem/etude.py) → [structure.json](resultats/structure.json). Gmsh + CalculiX, C3D10. **Calculs sur hypothèses, aucune mesure** : contacts vissés collés, patins et vis supposés, raideur du réducteur supposée (0,5 × CSF-32 d'un autre fabricant).

Déplacement outil / pièce aux huit sommets réellement atteignables, pire cas, µm/N :

| | brut 50 | brut 100 | brut 200 | r4, brut 200 | r3, brut 200 |
|---|---:|---:|---:|---:|---:|
| 3+2 | 1,57 | 1,99 | **3,52** | 2,21 | 3,21 |
| 5 axes | 1,61 | 2,00 | **3,39** | 2,46 | 6,13 |
| à 50 N, 3+2 / 5 axes (µm) | 79 / 80 | 100 / 100 | 176 / 169 | 111 / 123 | 160 / 307 |

**Sur le brut de 200, le pivot bas est plus souple que la r4**, et un peu plus que la r3 en 3+2. Cause : le point coupé est à 274 mm de l'axe A au lieu de 173 ; la souplesse d'un axe croît comme le carré de ce bras. Le berceau plus court ne rattrape pas cet effet.

Sensibilité à la raideur de basculement du réducteur (brut 200) : 3,52 / 3,73 / 4,26 µm/N (3+2) à 270 / 135 / 60 kN·m/rad. La r5 en dépend moins que la r4 (2,3 à 3,4).

## Autres résultats
- Modes propres : 56 Hz (outil, moteurs inclus), 75 Hz (pièce). Résonance de A sur le réducteur : 37 Hz avec le brut de 200.
- Pesanteur, écart d'un coin du brut entre A = 0 et A quelconque (vecteurs) : 2,6 / 6,5 / 64 µm pour 50 / 100 / 200.
- Convergence entre 14 et 10 mm : 1,5 % au plus.

## Limites
Banc : semelles des paliers encastrées côté pièce (flexion du banc ignorée) et matière non décidée. Torsion de l'arbre A et serrages ajoutés analytiquement ; la liaison arbre gauche / joue n'est pas dessinée. Rappel élastique non appliqué à la structure. Une seule pose pour la convergence.
