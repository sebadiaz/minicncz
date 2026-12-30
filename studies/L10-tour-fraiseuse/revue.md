# L10 — Revues indépendantes et suites données

Date : 2026-12-30. Agents `revue-independante`, `verificateur-montage`, `analyste-structures`, `metrologue`,
`securite-machine`. Revues de modèles et de scripts : **aucune n'est une revue qualifiée au sens de C12**.

## Passes
| Passe | Version relue | Verdict |
|---|---|---|
| Structures | première comparaison de raideur | rejetée ; corrigée, [non relue ensuite](raideur.md#revue-indépendante) |
| Métrologie | budget d'erreur | budget non bouclé, C9 FAIL ([budget](budget-erreur.md)) |
| Contradictoire 1 et montage 1 | commit `962d85b` | FAIL et FAIL |
| Contradictoire 2 et montage 2 | commit `f73fa6c` | FAIL et FAIL |

Les corrections faites **après la deuxième passe** ont passé les contrôles automatiques mais **n'ont pas été relues**.

## Corrigé après la première passe
Chariotage jusqu'au bas de la partie finie ; dressage jusqu'au centre ; arête du barreau à hauteur de pointe ;
courroie de broche et câbles Y, Z, broche ajoutés ; guidages contrôlés ; cas T1 et Ø63 exécutés ; broche retenue par
écrou et entretoise ; parois de `table_y` ; collerette de butée du porte-outil ; arrondi du mémo de collision.

## Corrigé après la deuxième passe (non relu)
| Constat | Correction |
|---|---|
| Pose de changement d'outil X=80 / Z=62 impossible (coupleur X dans son écrou, 803 mm³), pourtant déclarée PASS | Pose X=60 / Z=60 ; le trajet complet est contrôlé ; mutation qui refuse l'ancienne pose |
| Entretoise avec 0,6 mm de jeu radial sur le nez | Nez à Ø30 sous l'entretoise (0,1 mm) |
| Écrou de nez sans prise d'outil | Deux plats ; filetage et couple toujours non définis |
| Nomenclature : écrou de nez compté comme écrou Tr8 | Règle corrigée ; part imprimée recalculée |

## Constats ouverts
**Montage et transmission**
- Vis des poulies sous l'arc de courroie (`poulie_bp`, `poulie_bo`, `poulie_bo_moteur`, `poulie_c`, `poulie_broche`, `poulie_775`).
- Aucun tendeur. Longueurs : C 199,3 mm pour 200 ; Bp 270,9 mm, Bo 251,5 mm et broche 179,7 mm : nombres de dents non entiers.
- 6806 : précharge et jeu non maîtrisés (empilement rigide, bagues extérieures libres de 0,2 mm au rayon, sans arrêt propre).
- Frein C : appui d'un seul côté, couple transmis par frottement des faces sous l'écrou, non calculé.
- Mandrin : aucun centrage, 1,8 mm sous les têtes de vis, pose à l'établi seulement.
- `table_y` : 1,57 mm entre l'alésage de vis et les trous d'écrou ; `roulement_c1` dépasse de 1 mm de son lamage.
- Porte-outil et cartouche de broche : pas d'anti-rotation.
- Ordre de montage des 6806 non documenté ni testé : c1 par le haut, entretoise puis c0 par le bas, nez avec mandrin
  par le haut, poulie et écrou par le bas, courroie.

**Contrôles**
- Aucun foret modélisé ; la barre d'alésage plonge dans le plein faute d'avant-trou.
- Sur les segments de travail, tout l'outil est exempté contre le brut.
- Contacts voulus reconnus par préfixe (« barre » couvre « barreau »).
- Mutations absentes pour : axes de vis T8, rayons mobiles, taille d'impression, appui de tête, passage bouché, prise
  de vis, pointe de vis. Retenue axiale en chaîne, parois, poulies et longueurs de courroies non testées.

**Dossier** : nombreuses sources « non cherché » ; nomenclature sans électronique, alimentation ni forets.
