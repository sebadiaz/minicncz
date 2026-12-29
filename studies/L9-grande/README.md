# L9 — Version agrandie de la machine à deux berceaux

Date : 2026-12-29. **Non relue. Ne rien acheter ni imprimer.** Chiffres : **simulation** sur hypothèses, aucune mesure.

[Vidéo](machine-grande.mp4) · [pièces](../../cad/grande/README.md) · base : [L8](../L8-compacte/README.md)

## Taille
Pièce **Ø60 × 40 mm** (hypothèse de besoin ; L8 : Ø25 × 15). Courses : X ±73, Y ±10, Z −11 à +44 mm.
Le bâti, la colonne et la tête sont ceux de L8 ; l'axe X et le porte-pièce sont agrandis.

Règle d'usage : l'axe C amène le point à usiner du côté haut, et l'angle entre la normale à la surface et l'outil
reste ≤ 70° (au-delà, le nez de broche touche la pièce).

## Résultats
- `simule.py` : aucune paire de solides ne se pénètre de plus de 1 mm³ sur 464 poses (fraise contre pièce exclue) ;
  les quatre roulements d'inclinaison sortent de leur logement ; aucun solide ne flotte à plus de 0,6 mm.
- `raideur_grand.py`, pire pose : 30 N → 0,28 mm (0,18 à 0,51) ; 10 N → 0,093 mm ; 5 N → 0,047 mm (0,030 à 0,084).
  Jeux non comptés.
- `video_grand.py` : aucune interpénétration sur une image sur deux.

## Constats de la revue L8 traités ici (corrections non relues)
Roulements montables ; blocage des inclinaisons par collier fendu intégré (montant arrière, chariot Z) ; poulie du
moteur C ; tourillon avant vissé depuis l'intérieur ; bagues d'arrêt des arbres ; vis pointeau des cartouches ;
plateau porte-pièce ; trous des moteurs X, Y, Z ; sélection des faces des éléments finis.

## Restent ouverts
- Poulies sans dents ni moyeu serré, courroies sans tension : transmission **non dessinée**.
- Vis T8 sans écrous, paliers d'extrémité ni butées ; patins, rails, montants et colonne sans trous de vis.
- Couple de blocage non calculé avec des données : collier M4 supposé suffisant.
- Courses non garanties hors des poses simulées : butées et limites logicielles à prévoir.
- Vibrations, chauffe, fluage, précision géométrique, commande, [sécurité](../../docs/05-securite.md).

## Reproduire
`cad/grande/export.py`, puis `simule.py`, `raideur_grand.py`, `video_grand.py machine-grande.mp4`.
