# Machine à 2 × 6 tiges — pièces (2026-12-29)

**Revue FAIL : ne pas acheter ni imprimer.** Pièces fixes qui se traversent (cage, nœuds, moteurs). Voir [l'étude L7](../../studies/L7-hexapode/README.md) :
la flèche simulée dépasse la cible, et les cotes des composants du commerce ne sont pas vérifiées.

![assemblage](apercu.png)

## Fichiers
- `pieces.py` : source paramétrique (gmsh/OpenCASCADE) ; produit les STL (versionnés) et les STEP (non versionnés).
- `debit.py`, `sortie_debit.txt` : longueurs des tubes, vis et tiges.
- `apercu.py` : image ci-dessus et `assemblage.stl` (non versionné).
- Ordre de génération : `pieces.py`, puis `debit.py` et `apercu.py` (`pieces.py` lit `../../studies/L7-hexapode/entretoises.json`).

## Pièces imprimées (52, 34 références, toutes < 140 mm)
| Référence | Qté | Rôle |
|---|---|---|
| `chariot_0` … `chariot_5` | 2 de chaque | chariot sur 2 patins MGN12H, rotule de tige, écrou T8 |
| `chape` | 12 | liaison pivotante tige–plateforme |
| `plateforme` | 2 | plateau mobile |
| `tete_outil` | 1 | collier du moteur de broche Ø42 (type 775) |
| `tete_piece` | 1 | palier 2 × roulement 6000 et moteur de rotation pièce |
| `noeud_<module><colonne><bas/haut>` | 24 | pied ou tête de colonne et douilles des tubes de cage (P : pièce, O : outil) |

## Pièces non imprimées et justification
| Élément | Justification |
|---|---|
| 12 colonnes tube 30×30×2, longueur 300 ; 18 tubes 20×20×1,5 | raideur (bâti) |
| 12 rails MGN12 et 24 patins | précision et raideur de guidage |
| 12 vis T8 + écrous, 13 moteurs NEMA17, 1 moteur de broche | fonction |
| 12 tiges M6 et 24 embouts à rotule Ø6 | résistance et jeu |
| 2 socles contreplaqué 18 mm (anneaux hexagonaux, rayon 106–146) | raideur, grande dimension |
| 2 roulements 6000, arbre Ø10, visserie | précision, résistance |

Disponibilité, prix et cotes réelles : **non vérifiés** (REQ-11).

## Points à vérifier avant toute impression
- Embout à rotule Ø6 : tête ≤ Ø20 × 9 mm, débattement ≥ 10° (8° nécessaires), entraxe réglable à 105 mm.
- Patin MGN12H : face à 13 mm du plan de pose ; entraxe des trous.
- Jeu minimal simulé tige–chariot : 1,1 mm seulement.
- Les perçages sont modélisés sans compensation d'impression : faire une pièce d'essai de tolérances d'abord.
- Orientation d'impression, supports et inserts : non étudiés.
