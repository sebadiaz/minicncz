# L9 — Version agrandie de la machine à deux berceaux

Date : 2026-12-29. **Revue indépendante : FAIL. Ne rien acheter ni imprimer.**
La machine n'est ni montable ni bloquable telle que dessinée. **Les flèches ci-dessous, et celles de la vidéo,
ne sont pas valides** (elles supposent un blocage qui ne serre pas). Voir « Constats de la revue L9 ». Chiffres : **simulation** sur hypothèses, aucune mesure.

[Vidéo](machine-grande.mp4) · [pièces](../../cad/grande/README.md) · base : [L8](../L8-compacte/README.md)

## Taille
Pièce **Ø60 × 40 mm** (hypothèse de besoin ; L8 : Ø25 × 15). Courses : X ±73, Y ±10, Z −11 à +44 mm.
Le bâti, la colonne et la tête sont ceux de L8 ; l'axe X et le porte-pièce sont agrandis.

Règle d'usage : l'axe C amène le point à usiner du côté haut, et l'angle entre la normale à la surface et l'outil
reste ≤ 70° (au-delà, le nez de broche touche la pièce).

## Résultats
- `simule.py` : aucune paire de solides ne se pénètre de plus de 1 mm³ sur 464 poses (fraise contre pièce exclue) ;
  les quatre roulements d'inclinaison sortent de leur logement ; la vis X flottait à 1 mm (allongée depuis, contrôle non relancé).
- `raideur_grand.py`, pire pose : 30 N → 0,28 mm (0,18 à 0,51) ; 10 N → 0,093 mm ; 5 N → 0,047 mm (0,030 à 0,084).
  Jeux non comptés.
- `video_grand.py` : aucune interpénétration sur une image sur deux.

## Constats de la revue L9 (non corrigés)
1. La tête ne peut pas être enfilée dans le chariot Z (la portée arrière ne passe pas le collier).
2. Blocage Bo : la fente est fermée par deux anneaux pleins (retrait calculé 0,02 mm pour 0,15 de jeu).
3. Blocage Bp : un pont relie les mors ; serrage au mieux local.
4. La pièce n'est pas tenue : plateau lisse, ni mors ni vis.
5. Vis pointeau des cartouches : trous de passage, sans taraudage ; les cartouches flottent.
6. Deux vis sur quatre des moteurs X et Y ne peuvent pas être posées.
7. Bagues d'arrêt lisses, sans vis de pression.
8. Raideur de broche non révisée malgré le porte-à-faux accru (estimation de la revue : environ 13 µm de plus sous 30 N).
9. Accès aux vis du moteur Bp non démontré ; parois minces aux colliers.

Confirmés par la revue : aucune interférence sur les 464 poses, les quatre roulements sortent, poulie C présente.

## Restent aussi ouverts
Poulies sans dents, courroies sans tension ; vis T8 sans écrous ni paliers ; rails, montants et colonne sans trous de
vis ; courses non garanties hors des poses simulées ; vibrations, chauffe, fluage, commande,
[sécurité](../../docs/05-securite.md).

## Reproduire
`cad/grande/export.py`, puis `simule.py`, `raideur_grand.py`, `video_grand.py machine-grande.mp4`.
