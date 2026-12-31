# Format commun des études de modules

Un dossier par module : `README.md` (2 pages), `modele.py` (calculs, quelques secondes, code non nul en cas de défaut
interne), `solutions.csv`. Les jeux suivent les [conventions](../conventions/README.md) et importent `jeux.py`.

Colonnes de `solutions.csv` (séparateur virgule, champ inconnu = `INCONNU`, jamais vide ni zéro) :
`module,id,principe,jeu_total_mm_bas,jeu_total_mm_central,jeu_total_mm_haut,erreur_piece_um_bas,erreur_piece_um_central,erreur_piece_um_haut,part_variable,raideur_N_um_bas,raideur_N_um_central,raideur_N_um_haut,encombrement_mm,imprimable,non_imprimable_justifie,composants_standard,besoins_bom,cout_eur,statut_cout,fabrication,remontage,defaut_principal,statut,preuve`

- `statut` : CANDIDATE, ECARTEE (critère et preuve), BLOCKED (donnée manquante nommée). « Retenue » est réservé à la
  décision du coordinateur après revue.
- `cout_eur` : seulement si une fiche a été ouverte ; sinon `INCONNU`.
- `composants_standard` : formats normalisés (6806, MGN12H, GT2 200…), sans affirmer qu'ils sont disponibles.
- Au moins trois principes réellement différents, plus L10 comme référence. Mêmes hypothèses d'entrée pour tous.
- Aucun coefficient de gain posé à la main : tout gain vient d'une longueur, d'une section, d'un module ou d'un effort.
