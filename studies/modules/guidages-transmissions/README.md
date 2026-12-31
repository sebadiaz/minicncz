# Module guidages et transmissions

Date : 2026-12-30. Calcul sur hypothèses, **aucune mesure**, aucune source ouverte, aucun prix. Première version jugée FAIL par
la revue indépendante ; [corrections](revue.md) **non relues**.
Fichiers : [geometrie.py](geometrie.py) (fonctions paramétriques), [modele.py](modele.py) (entrées, calculs, défauts
injectés), [solutions.csv](solutions.csv), [sortie.txt](sortie.txt). Conventions : [jeux](../../conventions/README.md).

```
python3 -B geometrie.py ; python3 -B modele.py      # code non nul si défaut interne ; --csv régénère le tableau
```

**Verdict : cohérence interne PASS ; performance BLOCKED** (essais T1 à T5). Aucun guidage ni aucun maintien d'axe incliné
n'est CANDIDATE. Seuils de tri, hypothèses : 5 µm de jeu (allocation du
[budget L10](../../L10-tour-fraiseuse/budget-erreur.md)) et 1 N/µm au point de coupe, en valeur centrale. Jeux, roulements et effort :
[hypothèses communes](../../conventions/hypotheses.py) ; poussée de perçage : fonction du [module tête](../tete-porte-outil/percage.py).
Seuls **5 N** sont admis (ADR-002) ; tout effort supérieur est une **sensibilité**. « Jeu » = demi-largeur au point de coupe.

## Classement (ordre d'étude, pas une sélection)

| Fonction | 1 | 2 | Écarté ou bloqué |
|---|---|---|---|
| Guidages | **G2** MGN12H préchargés, entraxes élargis : jeu INCONNU, 3,2 N/µm. **BLOCKED** (fiche ou T1) | G1, entraxes L10 : 1,5 N/µm, BLOCKED | G0 sans précharge 54 µm ; G4 arbres Ø12 0,04 N/µm ; G5 lardon imprimé 0,29 N/µm ; G3 MGN9 BLOCKED |
| Vis X, Y | **V2** Tr8x2, double écrou 40 N, paire de 688 à 40 N : 2 µm, 2,1 N/µm, CANDIDATE | V4 écrou simple et masse de rappel ; V6 vis à billes et même rappel : 2 µm, à égalité, CANDIDATES | V0 105 µm ; V1 approche unidirectionnelle 77 µm ; V3 Tr8x8 ; V5 à billes sans rappel BLOCKED |
| Vis Z | **V1Z** écrou plaqué par le poids (18 N), CANDIDATE **si une retenue indépendante est ajoutée** | V2, même retenue | V3 |
| Courroies | **T1** boucle fermée, moteur coulissant | T3 secteur R50, courroie ouverte bridée (Bp, Bo) ; T2 galet | T0 dents non entières |
| Maintien Bp, Bo | **B3** goupille conique puis frein : jeu INCONNU, **BLOCKED** (T4, T5) | B1 frein seul : jeu INCONNU, BLOCKED (T4) | B0 moteur seul 154 µm ; B2 goupille cylindrique 52 µm ; B4 vis sans fin 160 µm |

## (a) Guidages : l'entraxe compte moins que la précharge
Le point de coupe est à 182 mm (X) et 192 mm (Y) des patins, pour des entraxes de 48 à 70 mm. Trois axes en série, pire
direction, `J` = 0,010 mm par patin : 109 µm avec L10, 76 µm avec X 90 × 90, Y 90 × 110, Z 90 × 70. Pour tenir 5 µm par
l'entraxe seul, il faudrait `J` ≤ 0,0007 mm : il faut une précharge réelle. **Si** le jeu commun (0,002 / 0,005 / 0,015)
subsiste malgré l'annonce du vendeur, G2 donne 15 / 38 / 114 µm. L'entraxe double la raideur (1,5 → 3,2 N/µm).

| Axe X, `J` = 0,010, k = 40 N/µm | 40 | 60 (L10) | 90 | 140 |
|---|---|---|---|---|
| Jeu selon la course (µm) | 42 | 28 | 19 | 12 |
| Raideur selon la course (N/µm) | 2,2 | 5,0 | 11 | 27 |
| Rail minimal, course 100 (mm) | 189 | 209 | 239 | 289 |

- Le poids ne remplace pas la précharge : un patin de L10 se soulève à 2,7 N (X) et 1,1 N (Y), sous l'effort de 5 N.
- Sur Y, le centre de gravité (colonne et tête) tombe 31 mm derrière le centre des patins, **hors** de leur demi-entraxe
  de 24 mm. Avec 90 mm d'entraxe centré il revient à l'intérieur ; élargi vers l'arrière seulement, il ressort (52 contre 45).
- **G2 en Y contre la table X : collision 3D NOT RUN.** Calcul sur une seule cote : l'avant du plateau Y passe de y = 90 à 70, la
  table X va jusqu'à 70. Recouvrement de 10 mm à Y = −10 (poses L10) et de 25 mm à Y = −25, sauf si l'un passe sous l'autre.
  Tant que ce n'est pas dessiné, G2 en Y n'est pas démontré montable.
- G4 vaut pour des arbres sur deux appuis ; des arbres supportés sur toute la longueur ne sont pas évalués. G5 suppose les
  quatre contacts aussi souples que le lardon : pessimiste d'un côté, mais le jeu suffit à l'écarter pour la coupe.

## (b) Vis : un effort permanent, pas un écrou « sans jeu »
- Condition : effort permanent > coupe + frottement des guidages. **Cas admis, 5 N : 9 N (6 à 13).** Sensibilités : 27 N (24 à
  31) à 23 N ; perçage laiton Ø3, f 0,01 (23 / 34 / 46 N de poussée) : 27 / 38 / 50 N au frottement central.
- 40 N retenus **pour l'écrou et pour la paire de paliers** : ils tiennent 5 et 23 N, pas le perçage Ø3 défavorable.
- Approche unidirectionnelle : le flanc n'est tenu que par le frottement (4 N, 1,2 à 8) : insuffisant à 5 N, sauf en Z.
- **Un 688 seul n'arrête pas la vis** : 0,003 / 0,010 / 0,030 mm de jeu radial donnent 0,031 / 0,056 / 0,093 mm de jeu
  **axial**. V2 exige une paire préchargée ; V1Z, V4 et V6 plaquent aussi un palier simple. Charge axiale admise du 688 : INCONNUE.
- 40 N ajoutent 0,02 à 0,07 N·m au moteur en Tr8x2 et 0,06 à 0,10 en Tr8x8.
- **Irréversibilité de Tr8x2 non démontrée** : elle suppose un frottement > 0,088, qu'un filet graissé peut ne pas atteindre. La
  retenue de Z ne doit rien au frottement : frein à manque de courant sur la vis (≥ 5,8 N·mm au pas 2, 11,7 au pas 4, avant marge)
  et cale mécanique à l'arrêt. Un contrepoids seul enlèverait le plaquage de V1Z. Choix en revue de sécurité qualifiée.
- V4 et V6 : le rappel de 40 N peut lui-même déplacer l'axe hors tension (toujours avec V6) : retenue et butée à prévoir.
- Inversion : demi-hystérésis = frottement / raideur = 1,9 µm (0,4 à 11). La raideur vient des **supports imprimés** : vis
  à 30, 20 ou 10 mm de la semelle, la chaîne passe de 2,1 à 3,9 puis 6,7 N/µm. C'est le gain le moins cher du module.

## (c) Courroies GT2
**Boucles retenues : C 200, Bp 260, Bo 240, broche 180 mm** (GT2, 6 mm). Boucles et dents : FORMATS SUPPOSÉS, à vérifier. Les poulies L10 de Bp et Bo (81,7 et 25,1 dents) et de la
broche (31,4) n'ont pas un nombre entier de dents : changer la boucle seule ne suffit pas.

| Axe | Poulies | Boucle | Entraxe exact (L10) | Autres couples |
|---|---|---|---|---|
| C | 60/16 | 200 | 60,368 (60) | 80/16 L220 : 58,41 ; 72/16 L220 : 63,48 |
| Bp | 80/16 | 260 | 79,371 (80) | 60/16 L240 : 80,78 ; 72/16 L250 : 78,98 |
| Bo | 80/16 | 240 | 68,969 (70) | 60/16 L220 : 70,61 ; 80/20 L250 : 72,47 |
| Broche | 44/32 | 180 | 51,859 (52) | 32/24 L160 : 51,94 ; 36/24 L160 : 49,85 |

- Tendeur : lumière de −2,7 à +0,8 mm autour de l'entraxe (boucle ± 0,5 mm, passage d'une joue de 1,5 mm, tension 20 N) ;
  avec une vis de poussée. Prévoir 4 mm.
- Vis de moyeu hors denture : poulie d'au moins 15 mm de large, vis M3 à 12 mm de la face libre. L10 : 10 à 13 mm. **Les
  4,5 mm de plus sur Bo et 5 mm sur Bp sont à loger dans la CAO** (collision NOT RUN).
- 6,5 à 6,8 dents en prise sur la poulie de 16 : juste au-dessus du minimum de 6 retenu (hypothèse).
- La courroie place l'axe, elle ne le tient pas : 0,02 N/µm au bec de Bo, soit plus de 200 µm sous 5 N.

- T3 calculée à l'entraxe de Bo (69 mm) : 40 µm au lieu de 157. Le secteur R50 tourne dans la tranche de la courroie,
  devant le corps moteur ; dégagement contre chariot et table NOT RUN.

## (d) Axes inclinés
- **Rayon limité par le corps du moteur**, lumière reculée et garde de 2 mm : R extérieur ≤ 43 mm sur Bo, 53 mm sur Bp. Les
  R55 et R65 de la première version ne logeaient pas. Autres obstacles : NOT RUN.
- Une minute d'arc vaut 23 µm au bec de Bo (80 mm). La goupille, à R38, doit se répéter à ± 2,4 µm pour ± 5 µm au bec.
- Bp : balourd 0,73 N·m contre 0,15 N·m de coupe. Bo : 0,21 contre 0,40, donc la coupe renverse le jeu : ne pas compter
  sur le poids.
- Frein, marge 3 et µ = 0,15 ([communs](../../conventions/hypotheses.py)), sous 5 N : 159 N de serrage sur Bo (0,61 × 3 = 1,8 N·m), 182 N sur
  Bp (0,88 × 3 = 2,6 N·m). Sensibilités sur Bo : 537 N à 23 N, 766 N à 34 N. Raideur au bec de Bo : 3,5 N/µm (1,1 à 5,3), console d'étrier seule, donc majorant.
- Un frein fige l'erreur, il ne l'annule pas : la position au moment du serrage garde le jeu de courroie (79 à 393 µm sur Bo).
  D'où B3 aux angles usuels ; avec B1, re-mesurer l'outil ou la pièce après chaque serrage.

## (e) Chaîne en série
Souplesse centrale en µm/N, Bp = Bo = 0, solutions G2 + V2 + frein B1 + porte-outil TPO-5, **si** les précharges sont prouvées.

| Maillon | x | y | z |
|---|---|---|---|
| Guidages | 0,32 | 0,24 | 0,12 |
| Vis (supports imprimés compris) | 0,49 | 0,49 | 0,49 |
| Maintien Bp + Bo | 0,31 | 0 | 0 |
| Porte-outil | 0,09 | 0,09 | 0,09 |
| **Total** | **1,20** | **0,81** | **0,70** |
| **Raideur, N/µm** (bas à haut) | **0,83** (0,30 à 1,3) | **1,2** (0,46 à 1,8) | **1,4** (0,51 à 2,1) |
| Flèche à 5 N, µm (haut à bas) | 6,0 (4,0 à 17) | 4,1 (2,7 à 11) | 3,5 (2,4 à 9,8) |

Avec le collier TPO-1 au lieu de TPO-5 : 0,87 / 1,3 / 1,6 N/µm. Chaque module passe 1 N/µm, **la chaîne en x ne le passe pas**. Le premier maillon à raidir est la vis, par ses supports.
C'est un majorant de raideur : bâti, plateaux, berceau, corps de tête, broches, paliers de Bp et Bo, mandrin, pièce et outil
(fraise Ø6 : + 0,24 µm/N) sont exclus. L10 sans blocage de Bp et Bo : 74 µm/N en x ; ce n'est pas le cas des
66 µm de L10, qui supposaient des vis-freins.

## Pièces imprimables et montage
Imprimables : plateaux (135 mm), supports de vis, logement du second écrou, grandes poulies, secteurs, disques, étriers,
excentriques. Exceptions : rails, filets, petites poulies de 16 dents, goupilles et douilles (contact ou cisaillement).
Ordre : rail de référence vissé et contrôlé ; second rail laissé libre, chariot promené, puis serré ; vis alignée chariot
près de chaque palier ; ressort comprimé à cote mesurée ; courroie posée moteur rentré ; douilles d'indexage collées sur
gabarit, après réglage de Bp et Bo.

## Essais non motorisés (à faire valider ; rien à commander sans accord)
Comparateur 0,001 mm, masses pesées, corde et renvoi ; trois répétitions, données brutes en CSV ; masses retenues contre la chute.

| Essai | Montage et mesure | Critère |
|---|---|---|
| T1 patins | 2 rails, 4 patins à 90 × 90 ; bras à 182 mm ; 0, +50, 0, −50, 0 N ; second comparateur au pied du bras | écart au retour à zéro ≤ 10 µm crête à crête ; ≥ 4 N/µm, bras déduit |
| T2 écrou | vis verticale bloquée ; écrou chargé par pas de 5 N jusqu'à 60 N, dans les deux sens ; écrou simple, puis double | double : pas de saut avant 36 N, hystérésis ≤ 10 µm ; relever le jeu simple tous les 90° sur 3 positions |
| T3 courroie | grande poulie imprimée bloquée ; bras de 80 mm sur la petite ; ± 0,5 N·m ; entraxe mesuré | jeu ≤ 0,10 mm par engrènement ; `EA` ≥ 5 000 N ; entraxe à ± 0,5 mm du calcul |
| T4 frein | disque R43, bras de 80 mm ; 2,6 N·m (Bp) et 1,8 N·m (Bo) pendant 24 h ; 10 serrages à vide | glissement ≤ 5 µm au bec ; décalage au serrage ≤ 10 µm d'étendue |
| T5 indexage | 10 remises en place de la goupille par angle | étendue ≤ 10 µm à 80 mm |

## Ce qui renverserait le classement
- T1 raté : aucun guidage étudié ne convient ; rapprocher les patins du point de coupe (architecture) ou prouver un rail.
- Table X et plateau Y incompatibles : G1 en Y, ou patins vers l'arrière et centre de gravité à ramener.
- Une fiche MGN9H ≥ 13 N/µm par patin et une précharge prouvée : G3 rejoint G2 et gagne environ 3 mm de hauteur.
- Une vis à billes préchargée prouvée passe devant V2 si l'effort admis dépasse 5 N ; une masse mobile inacceptable écarte V4 et V6.
- T5 raté : B1 avec re-mesure seule. T4 raté : aucun maintien imprimé ne reste.
- Boucles 200, 240, 260 ou 180 introuvables : T3 pour Bp et Bo, autres couples pour C et la broche.

## Limites
Patins de raideur égale et pièces supports infiniment rigides pour (a) ; jeux des trois axes cumulés au pire cas ; vis vue
en axial seulement ; rectitude des rails, erreurs de pas, inertie, vibrations, usure et thermique absents ; 1 N/µm n'est pas dérivé
d'un budget bouclé. Les raideurs de palier, d'écrou, de courroie et de moteur sont des hypothèses.
