# L9 — Version agrandie de la machine à deux berceaux

Date : 2026-12-29. **Dernière vérification indépendante : FAIL, corrections non relues. Ne rien acheter ni imprimer.**
Chiffres : **simulation** sur hypothèses, aucune mesure. Effort de dimensionnement : [5 N](../../decisions/ADR-002-effort-5N.md).

[Vidéo](machine-grande.mp4) · [pièces](../../cad/grande/README.md) · base : [L8](../L8-compacte/README.md)

## Taille
Pièce **Ø60 × 40 mm** (hypothèse de besoin ; L8 : Ø25 × 15). Courses : X ±73, Y ±10, Z −11 à +44 mm.
Règle d'usage : l'axe C amène le point à usiner du côté haut ; angle normale / outil ≤ 70°.

## Révision après la revue FAIL
La tête s'enfile par l'avant (roulements 6806 puis 6805) ; les inclinaisons sont bloquées par des vis-freins M5
radiales ; la pièce est vissée par dessous à un plateau ; vis pointeau taraudées ; accouplements de vis.
Toutes les vis sont dans [visserie.py](../../cad/grande/visserie.py), qui perce aussi les trous.

## Résultats
- `montage.py` : voir [sortie_montage.txt](sortie_montage.txt) (vis : accès, prise, pointe ; démontage par
  translation ; pièces libres ; jeu axial des vis T8, parois des logements, sens de l'écrou Z).
- `simule.py` : voir [sortie_simule.txt](sortie_simule.txt) (interférences, têtes de vis comprises).
- `raideur_grand.py` : à 5 N, 0,047 mm (0,030 à 0,085), freins supposés tenir, jeux non comptés.

## Corrigé depuis les revues
Montage de la tête, blocages, fixation de la pièce, écrous T8, paliers 688 avec couvercle, bagues.

## Restent ouverts
- **Poulies dentées, courroies et leur tension : non dessinées.** La marge des moteurs (ADR-002) les suppose.
- Vis T8 : avance 2 mm à un filet exigée à l'achat (les courantes avancent de 8 mm et le chariot descendrait).
- Bagues à nez de longueurs particulières : à usiner ou remplacer par bague + rondelle.
- Jeu des écrous non traité ; 0,3 mm entre têtes de vis de l'écrou Y et bague à Y = −10.
- Filets dans le PLA sans insert ; couple des freins à mesurer sur l'[éprouvette](../../cad/eprouvette-frein/README.md).
- Vibrations, chauffe, fluage, commande, [sécurité](../../docs/05-securite.md).

Contrainte d'usage : toute pièce usinée reçoit dessous deux trous M3 taraudés à ±19 mm ; on la visse au plateau à
l'établi, puis on pose le plateau.

## Reproduire
`montage.py`, `simule.py` (≈ 9 min), `raideur_grand.py`, `video_grand.py machine-grande.mp4`, `cad/grande/export.py`.
