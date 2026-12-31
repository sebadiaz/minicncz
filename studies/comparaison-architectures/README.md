# Comparaison d'architectures sur modèle simplifié

> **Remplacée pour la décision** par la [comparaison équitable](../comparaison-equitable/README.md) (2026-12-30) : matériaux, volume et
> jeux y sont identiques. Les chiffres ci-dessous datent d'interfaces depuis corrigées et ne se reproduisent plus à l'identique.

Date : 2026-12-30. Modèle : [modele.py](modele.py) (poutres 3D, ressorts de liaison, boucle d'effort fermée), sortie
[sortie.txt](sortie.txt), critères écrits avant exécution : [criteres.md](criteres.md), interfaces :
[cad/modules/interfaces.py](../../cad/modules/interfaces.py). **Calcul sur hypothèses, aucune mesure, aucune CAO.**
Reproduire : `python3 studies/comparaison-architectures/modele.py` (numpy, environ 10 min, graine fixe). Non relu.

> **[Revue](revue.md) (2026-12-30) : décision BLOCKED confirmée ; exclusion de E, F, G : FAIL.** Aucune variante n'est
> éliminée : avec des tiges en aluminium F et G rejoignent A en flèche, et E revient à 77 µm avec des bras de 24 mm.
> La convention de jeu n'est pas définie (81 µm pour la broche, ou environ 40).

## Décision : BLOCKED
Aucune architecture n'est retenue pour CAO détaillée. A, B, C et D ne se départagent pas (aucune ne gagne 25 % sur
une autre de façon robuste). **P1 (15 µm) et P2 (jeu 15 µm) : FAIL en simulation pour les sept variantes.**
E, F et G sont dominées *avec les sections posées* seulement (voir plus bas). Résistance, modes propres, précision
physique : NOT RUN.

## Résultats (pire pose, µm, 5 N)
| Variante | Flèche bas / moyen / haut | Jeu favorable / central / défavorable | X/A médian (p5–p95) |
|---|---|---|---|
| A. Colonne, tête en porte-à-faux (principe L10) | 148 / **77** / 50 | 85 / 253 / 799 | 1 |
| B. Colonne, berceau d'outil (paliers opposés) | 174 / **94** / 64 | 79 / 231 / 732 | 1,23 (1,13–1,33) |
| C. Portique, tête en porte-à-faux | 171 / **92** / 61 | 73 / 223 / 710 | 1,19 (1,11–1,29) |
| D. Portique, double berceau | 171 / **90** / 61 | 63 / 191 / 613 | 1,17 (1,07–1,27) |
| E. D avec pivot Bo à 25 mm du bec | 324 / **192** / 135 | 63 / 191 / 613 | 2,48 (1,87–3,21) |
| F. Double tripode 55/55/110 | 562 / **326** / 222 | 213 / 704 / 2247 | 4,21 (3,23–5,28) |
| G. Double tripode 70/70/150 | 952 / **571** / 395 | 235 / 762 / 2395 | 7,36 (5,38–9,68) |

Flèche en norme ; le jeu est la somme linéaire pire cas sur la normale, **non ajoutée** à la flèche.

## Chaînes mécaniques et causes de l'erreur relative (moyen)
| | Bâti vers pièce | Bâti vers outil |
|---|---|---|
| Chaîne A | embase, guidage X, montants, paliers Bp et frein, berceau, broche 6806, axe C, mandrin | embase, guidage Y, pied, colonne, guidage Z, chariot, paliers Bo, tête, serrage cartouche, broche, outil |
| Chaîne D | embase, guidages Y puis X, montants, puis idem | embase, deux pieds, deux colonnes, traverse, guidage Z, coulant, berceau d'outil, paliers Bo, corps, cartouche |

- **A, pire pose (77 µm)** : pièce 25, outil 41, bâti 11. Tourillon de tête en porte-à-faux 14, arbre d'outil 10,
  berceau 9, broche 7, montants 6, serrage de cartouche 5. En tournage (74 µm) le maximum reste voisin.
- **Porte-à-faux** : tête à 53,5–86,5 mm de ses paliers (A, C) ; en B et D, le porte-à-faux disparaît mais les bras
  de 72 mm en PLA 36 × 12 fléchissent latéralement (27 µm) : le principe ne gagne que si ces bras sont épais.
- **Pivot près du bec (E)** : les bras passent à 127 mm (134 µm). Le bec ne se rapproche pas du bâti.
- **Jeux, plancher commun** : la broche 2 × 6806 à entraxe 25 mm donne à elle seule environ **81 µm** (jeu radial
  0,01 mm par roulement, non préchargé, hypothèse), puis guidages et vis 20–47 µm par axe, paliers Bo 42 µm (A, C ;
  entraxe 33 mm). Aucune variante ne change la broche : **P2 dépend d'abord de la précharge et de l'entraxe de broche,
  puis de l'anti-jeu des vis**, pas de l'architecture d'ensemble.
- **Interfaces** : raideurs de serrage et de pied posées, sans source. Gravité (qui peut plaquer les jeux),
  précharge, thermique, faux-rond et géométrie non comptés.
- **Tripodes** : avec des tiges PLA de 20 × 16 mm, la flexion des tiges domine (249 µm sur 326 pour F). L'hypothèse
  k_t = 1 à 10 N/µm de [L3](../L3-double-tripode/README.md) est très au-dessus de 3EI/L³ pour de telles tiges
  (ordre de 0,06 N/µm, calcul) : les chiffres L3 ne sont pas exploitables pour des tiges imprimées pleines.

## Ce que les critères permettent d'écarter, et sa fragilité
Explorations hors critères (pire pose, moyen ; ne départagent rien) :

| Hypothèse changée | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| Référence | 77 | 94 | 92 | 90 | 192 | 326 | 571 |
| Un seul palier axial par axe incliné | 87 | 129 | 96 | 123 | 334 | 326 | 571 |
| Bras du berceau d'outil 24 mm | 77 | 83 | 92 | 74 | 77 | 326 | 571 |
| Tiges de tripode en aluminium | 77 | 94 | 92 | 90 | 192 | 86 | 102 |

- E, F, G dominées au sens des critères (A à D font 25 % de mieux dans 100 % des tirages), mais **ce résultat tombe**
  si l'on épaissit les bras (E) ou change le matériau des tiges (F, G, exception métal à justifier). Ne pas les
  abandonner définitivement ; ne pas les détailler en l'état.
- E a en plus une interférence possible palier Bo / palier Bp dès que le bec descend sous la face (jusqu'à -19 mm).
- Avec bras de 24 mm, D (74) et A (77) restent à 4 % : toujours indiscernables. D a le plus petit jeu (-25 %),
  insuffisant pour P2 et sans avance robuste en flèche.
- Le double tripode reste la priorité d'étude du mainteneur (REQ-02) : ce modèle ne la tranche pas seul.

## Éligibilité et exceptions à l'impression
| Variante | Métal ou non imprimable au-delà des organes communs | Imprimé, à segmenter (140 mm) | E2 |
|---|---|---|---|
| A | colonne tube 80 × 40 (longueur), embase tube 150 × 50 | montants, berceau, chariot, tête | NOT RUN (L10 contrôlée, pas ce modèle) |
| B | idem, colonne plus haute | montants, deux berceaux, coulant | NOT RUN |
| C, D | 2 colonnes, traverse 240 mm, embase en T (longueur, rigidité) | montants, berceau(x), coulant | NOT RUN |
| E | comme D | comme D | interférence probable |
| F, G | portique, 2 niveaux X/Y, 6 guidages, 6 vis, 12 rotules | tiges, plateformes (G : 137 mm) | NOT RUN, singularités non contrôlées |

Communs à justifier : roulements, rails, vis, moteurs, courroies (précision) ; broche, mandrin, outils, cartouches
(rotation, maintien) ; tubes (dimension supérieure à 140 mm et rigidité).

## Limites
- V1, V2 PASS. V3 PASS sur le **total** seulement (A : 76,7 contre 65,8, +17 %) ; la répartition par pièce diffère des
  éléments finis (montants, tête). Poutres minces, plaques et tables supposées rigides, liaisons linéaires.
- **Corrections après une première exécution**, déclarées : guidage Y raccordé à l'embase (erreur de topologie) ; les
  deux paliers Bp et Bo rendus axiaux comme dans le modèle L8/L10 (A passait de 87 à 77, V3 de +32 % à +17 % ; B et D
  de 129 et 123 à 94 et 90). Critères inchangés ; la variante à un seul palier axial est dans le tableau.
- Jeu D2 comparé à 0,1 µm près (bruit numérique entre D et E).
- **Encombrement** : mêmes points de coupe, mais pas le même volume extérieur (hauteur environ 290 mm en A, 360 en B,
  400 en C à E, 450 en F et G ; portique large d'environ 280 mm). La comparaison à encombrement identique n'est pas
  atteinte.
- Poses : X demandé -45 à +49 mm (Bo ±30°), au-delà des ±35 mm envisagés ; interface portée à ±50.
- Tripodes : partage d'angle imposé (jusqu'à 60° côté outil), courses des coulisseaux et singularités non vérifiées ;
  supports de coulisseaux et plateformes supposés rigides (favorable au tripode). Sans les poses d'orientation, F
  reste à 288 µm.
- Effort de 5 N appliqué aussi au perçage, qui le dépasse (L4).

## Prochaines étapes, pour débloquer
| # | Action bornée | Tranche |
|---|---|---|
| 1 | Budget par cote écrit (flèche, jeux) avec mainteneur et métrologue | si 15 µm est la bonne cible |
| 2 | Broche : précharge et entraxe (25 vers 60 mm ou plus) ; principe anti-jeu des vis | P2, commun à toutes |
| 3 | Module tête seul : croquis 2D coté de A et D (bras 24 mm, collisions, 140 mm) | A contre D |
| 4 | Effort de finition sourcé (3 composantes) | échelle de P1 |
| 5 | Revue indépendante du modèle (convention des paliers, sections) | validité |
| 6 | Raideur d'un serrage et d'un bras imprimé : **BLOCKED** jusqu'à revue qualifiée | hypothèses |
