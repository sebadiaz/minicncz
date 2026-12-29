# L9 — Version agrandie de la machine à deux berceaux

Date : 2026-12-29. **Vérification indépendante : FAIL (tenue des axes, transmissions). Ne rien acheter ni imprimer.**
Chiffres : **simulation** sur hypothèses, aucune mesure.

[Vidéo](machine-grande.mp4) · [pièces](../../cad/grande/README.md) · base : [L8](../L8-compacte/README.md)

## Taille
Pièce **Ø60 × 40 mm** (hypothèse de besoin ; L8 : Ø25 × 15). Courses : X ±73, Y ±10, Z −11 à +44 mm.
Règle d'usage : l'axe C amène le point à usiner du côté haut ; angle normale / outil ≤ 70°.

## Révision après la revue FAIL
La tête s'enfile par l'avant (roulements 6806 puis 6805) ; les inclinaisons sont bloquées par des vis-freins M5
radiales ; la pièce est vissée par dessous à un plateau ; vis pointeau taraudées ; accouplements de vis.
Toutes les vis sont dans [visserie.py](../../cad/grande/visserie.py), qui perce aussi les trous.

## Résultats
- `montage.py` : 141 vis, clé droite de 45 mm, accès et prise vérifiés ; 72 solides démontables un à un par
  translation ; aucun solide sans vis ni captivité (ce qui ne veut pas dire « axes tenus »).
  Les freins sont contrôlés outil relevé de 120 mm, à une seule inclinaison.
- `simule.py` : 188 solides (têtes de vis comprises), 464 poses, aucune pénétration > 1 mm³ (coupe exclue).
- `raideur_grand.py` : 30 N → 0,28 mm (0,18 à 0,51) ; 5 N → 0,047 mm (0,030 à 0,085). **Valable seulement si les
  freins tiennent** (non démontré), hors jeux ; trous des vis et porte-à-faux accru de la broche non pris en compte.

## Vérification indépendante : FAIL
Confirmé : les défauts de montage précédents sont corrigés (géométrie nominale) et une gamme de montage sans
impasse existe. Bloquant :
1. **Axe C sans frein** ; le plateau n'est arrêté que par une vis pointeau M3 dans du PLA.
2. **Couple des freins non acquis** : besoin estimé à 30 N environ 2,6 N·m (Bo) et 1,7 N·m (Bp), capacité estimée
   0,6 à 2,6 N·m. [Éprouvette](../../cad/eprouvette-frein/README.md) à mesurer.
3. **Axes linéaires non tenus** : ni écrous T8 ni paliers (le chariot Z tomberait) ; poulies sans dents, sans courroies.

Aussi : filets en PLA sans insert ; bagues de 4 mm trop étroites pour une vis M3.

Contrainte d'usage : toute pièce usinée reçoit dessous deux trous M3 taraudés à ±19 mm ; on la visse au plateau à
l'établi, puis on pose le plateau.

## Reproduire
`montage.py`, `simule.py` (≈ 9 min), `raideur_grand.py`, `video_grand.py machine-grande.mp4`, `cad/grande/export.py`.
