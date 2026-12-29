# L6 — Simulation de la jambe et de la machine

Date : 2026-12-29. Demande du mainteneur : simuler avant de demander un essai physique. **Statut : simulation non relue, non confrontée à une mesure.**

## Modèles
- Jambe : éléments finis CalculiX 2.21 (tétraèdres quadratiques), géométrie de la [jambe d'essai](../../cad/jambe-essai/README.md). Écrous serrés supposés collés (**majorant de raideur**) ; jeux, fluage, anisotropie et défauts d'impression non simulés.
- Hypothèses : PLA E = 1,6 / 2,5 / 3,5 GPa (plage d'après des extraits d'études, non lues : https://par.nsf.gov/servlets/purl/10630128 , https://pmc.ncbi.nlm.nih.gov/articles/PMC6981541) ; roulement 608 serré 5 / 20 / 50 N/µm radial ; acier 200 GPa.
- Convergence : jambe V0, maille 3,5 → 2,5 mm : 76,5 → 77,9 µm (2 %). Non vérifiée sur les autres variantes.

## Jambe, flèche sous 30 N ([sortie_fem.txt](sortie_fem.txt))
| Variante, PLA moyen | Latéral | Axial |
|---|---|---|
| V0, dessin livré (rotule M6) | 77 µm (0,39 N/µm) | 7,2 µm |
| V1, tête renforcée | 44 µm | 3,5 µm |
| V2, tête et pied renforcés | 43 µm (0,70 N/µm) | 3,3 µm |
| V3, V2 avec rotule M8 | 44 µm | 3,6 µm |

Le calcul analytique précédent (3 µm) ne comptait ni la queue de la rotule ni le plastique : **il était faux d'un facteur 25**. La contrainte dans le PLA reste faible (environ 2 MPa) : le problème est la raideur, pas la casse. Le serrage des écrous et son fluage ne sont pas simulés.

## Machine ([machine.py](machine.py), [hexa.py](hexa.py))
Pire flèche outil/pièce sous 30 N, deux plateaux, sans bâti, broches ni jeux, actionneur 30 N/µm (hypothèse).

| Conception | 30 N | 10 N (proportionnel) |
|---|---|---|
| Tripodes, jambes V2 | 114 µm | 38 µm |
| Tripodes, nœuds métalliques (borne) | 43 µm | 14 µm |
| **Six tiges par plateau** (k = 9 N/µm par tige) | **37 µm** | **12 µm** |

Avec un actionneur à 5 N/µm : 143 µm (tripodes V2) et 72 µm (six tiges) à 30 N.

## Conclusions
1. **Ne pas imprimer la jambe V0.**
2. Le tripode à jambes simples (3-PRS) travaille en flexion : avec ces pièces, il n'atteint pas 25 µm à 30 N.
3. Six tiges à deux rotules par plateau, en traction-compression, sont environ 3 fois plus raides. Coût : **12 actionneurs** au lieu de 6, donc 13 axes avec C (sans les glissières X/Y, devenues inutiles en principe). La carte de commande devient le point dur. La géométrie (a = 55, Rb = 75, L = 110) est le meilleur de 9 essais, pas un optimum ; débattement des rotules, collisions, courses et singularités **non vérifiés**.
4. Le jeu des rotules et des écrous n'est pas simulé. Il peut dépasser toutes les flèches ci-dessus ; seule la mesure le donnera.

Reproduire : `python3 fem_jambe.py`, `machine.py`, `hexa.py` (CalculiX `ccx`, gmsh, numpy ; environ 10 minutes).
