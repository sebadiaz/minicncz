# Machine compacte à deux berceaux — pièces (2026-12-29)

**Première géométrie, simulée, non validée : ne rien acheter ni imprimer avant revue et vérification des cotes.**
Étude : [L8](../../studies/L8-compacte/README.md).

- `modele.py` : source paramétrique (gmsh/OpenCASCADE), toutes les pièces.
- `export.py` : écrit `stl/` (STL versionnés, STEP régénérables) ; `sortie_export.txt` donne les tailles.
- Dépendances : [requirements](../machine/requirements.txt).

## Imprimées (PLA), 20 pièces, toutes ≤ 140 mm
`table_x`, `montant_avant`, `montant_arriere`, `berceau`, `tourillon_avant`, `cartouche_piece`, `cartouche_outil`,
`table_y`, `chariot_z`, `tete`, `palier_moteur_z`, `support_moteur_x`, `support_moteur_y`, 7 poulies.

## Non imprimées (justification : raideur, précision ou fonction)
| Élément | Qté |
|---|---|
| Tube alu 150×50×3, longueur 291 (embase) ; tube alu 80×40×3, longueur 350 (colonne) | 1 + 1 |
| Platine alu 260×120×10 | 1 |
| Rails MGN12 (250, 150, 230 mm) et patins MGN12H | 6 rails, 12 patins |
| Vis T8 et écrous ; accouplements | 3 |
| NEMA17 ; moteur 775 | 6 + 1 |
| Roulements 6806 ; 6001 ; arbres Ø12 et pinces ER11 | 4 ; 4 ; 2 |
| Courroies GT2, visserie | — |

Cotes, prix et disponibilité (REQ-11) : **non vérifiés**.

## Manque avant fabrication
Visserie et inserts, paliers d'extrémité et butées des vis, tension des courroies, maintien axial des arbres,
fins de course, carter et arrêt d'urgence, jeux d'impression, accès de montage.
