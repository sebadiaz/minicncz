# Module guidages et transmissions

Date : 2026-12-30. Calcul sur hypothèses, **aucune mesure**, aucune revue indépendante, aucune source ouverte, aucun prix.
Fichiers : [geometrie.py](geometrie.py) (fonctions paramétriques), [modele.py](modele.py) (entrées, calculs, défauts
injectés), [solutions.csv](solutions.csv), [sortie.txt](sortie.txt). Conventions : [jeux](../../conventions/README.md).

```
python3 -B geometrie.py ; python3 -B modele.py      # code non nul si défaut interne ; --csv régénère le tableau
```

**Verdict : PASS pour la cohérence interne du modèle ; BLOCKED pour toute performance** (essais T1 à T5). Seuils de tri,
hypothèses : 5 µm de jeu (allocation du [budget L10](../../L10-tour-fraiseuse/budget-erreur.md)) et 1 N/µm au point de
coupe (5 µm sous 5 N), en valeur centrale. Positions des patins : CAO L10 ; masses : volumes CAO × densités supposées.
« Jeu » = demi-largeur au point de coupe ; triplets bas / central / haut.

## Classement

| Fonction | 1 | 2 | Écarté ou bloqué |
|---|---|---|---|
| Guidages | **G2** MGN12H préchargés, entraxes élargis : 0/0/23 µm ; 3,2 N/µm | G1 même rail, entraxes L10 : 1,5 N/µm | G0 sans précharge 44 µm ; G4 arbres Ø12 0,04 N/µm ; G5 lardon imprimé 0,29 N/µm ; **G3 MGN9 BLOCKED** (raideur d'un patin manquante) |
| Vis X, Y | **V2** Tr8x2, double écrou à ressort 40 N, paliers préchargés : 2 µm ; 2,1 N/µm | V4 écrou simple et masse de rappel 4 kg | V0 102 µm ; V1 approche unidirectionnelle seule 77 µm ; V3 Tr8x8 ; **V5 à billes BLOCKED** (jeu de la fiche) |
| Vis Z | **V1Z** écrou simple plaqué par le poids (18 N) | V2 si effort montant > 14 N | V3 et V5 : Z descend hors tension |
| Courroies | **T1** boucle fermée, moteur coulissant | T3 secteur R50 et courroie ouverte bridée (Bp, Bo) ; T2 galet | T0 dents non entières |
| Maintien Bp, Bo | **B3** goupille conique puis frein, angles fixes | B1 frein seul, tout angle, position re-mesurée | B0 moteur seul 154 µm ; B2 goupille cylindrique 33 µm ; B4 vis sans fin 160 µm |

## (a) Guidages : l'entraxe compte moins que la précharge
Le point de coupe est à 182 mm (X) et 192 mm (Y) des patins, pour des entraxes de 48 à 70 mm. Trois axes en série, pire
direction, `J` = 0,010 mm par patin : 109 µm avec L10, 76 µm avec X 90 × 90, Y 90 × 110, Z 90 × 70. Pour tenir 5 µm par
l'entraxe seul, il faudrait `J` ≤ 0,0007 mm : **aucune classe à jeu ne convient, il faut une précharge réelle**. L'entraxe
double la raideur (1,5 → 3,2 N/µm). Le doubler encore est limité par les plateaux (90 + 45 = 135 mm, limite 140).

| Axe X, `J` = 0,010, k = 40 N/µm | 40 | 60 (L10) | 90 | 140 |
|---|---|---|---|---|
| Jeu selon la course (µm) | 42 | 28 | 19 | 12 |
| Raideur selon la course (N/µm) | 2,2 | 5,0 | 11 | 27 |
| Rail minimal, course 100 (mm) | 189 | 209 | 239 | 289 |

- Le poids ne remplace pas la précharge : un patin de L10 se soulève à 2,7 N (X) et 1,1 N (Y), sous l'effort de 5 N.
- Sur Y, le centre de gravité (colonne et tête) tombe 31 mm derrière le centre des patins, **hors** de leur demi-entraxe
  de 24 mm. Avec 90 mm d'entraxe il revient à l'intérieur.
- Sous 74 N (perçage Ø3), un patin X reçoit environ 75 N, soit toute la précharge supposée (0,02 C = 74 N) : limite atteinte.
- G4 vaut pour des arbres sur deux appuis ; des arbres supportés sur toute la longueur ne sont pas évalués. G5 suppose les
  quatre contacts aussi souples que le lardon : pessimiste d'un côté, mais le jeu suffit à l'écarter pour la coupe.

## (b) Vis : un effort permanent, pas un écrou « sans jeu »
- Condition : effort permanent > effort de coupe + frottement des guidages. X, Y : 9 N (6 à 13) sous 5 N ; 27 N (24 à 31)
  sous 23 N ; 78 N sous 74 N. **40 N couvrent le fraisage, pas le perçage Ø3** ; au-delà, le jeu entier réapparaît.
- Approche unidirectionnelle : le flanc n'est tenu que par le frottement (4 N, 1,2 à 8) : insuffisant à 5 N, sauf en Z.
- **Un 608 seul n'arrête pas la vis** : 0,010 mm de jeu radial donne environ 0,084 mm de jeu **axial** (géométrie des
  gorges, conformité supposée). Il faut une paire préchargée. La remarque vaut pour les 6806 de la broche.
- 40 N ajoutent 0,03 à 0,07 N·m au moteur en Tr8x2 et 0,07 à 0,10 en Tr8x8.
- Tr8x2 reste irréversible dans la plage de frottement étudiée (marge faible : 0,0008 N·m au plus bas) ; Tr8x8 et la vis à
  billes laissent descendre Z hors tension. À traiter en revue de sécurité, y compris avec Tr8x2.
- Inversion : demi-hystérésis = frottement / raideur = 1,9 µm (0,4 à 11). La raideur vient des **supports imprimés** : vis
  à 30, 20 ou 10 mm de la semelle, la chaîne passe de 2,1 à 3,9 puis 6,7 N/µm. C'est le gain le moins cher du module.

## (c) Courroies GT2
Boucles et nombres de dents : **FORMATS SUPPOSÉS, à vérifier**. Les poulies L10 de Bp et Bo (81,7 et 25,1 dents) et de la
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

## (d) Axes inclinés
- Bo est à 80 mm du bec : une minute d'arc y vaut 23 µm. La goupille doit se répéter à ± 3,75 µm sur R60 pour ± 5 µm.
- Bp : balourd 0,73 N·m contre 0,15 N·m de coupe. Bo : 0,21 contre 0,40, donc la coupe renverse le jeu : ne pas compter
  sur le poids.
- Frein R50 : 88 N de serrage (Bp) et 61 N (Bo) sous 5 N, marge 2, µ = 0,2 ; 613 N pour 74 N sur Bo : perçage exclu de ce frein.
  Raideur au bec 6 N/µm (Bo), console d'étrier seule : garniture et disque non comptés.
- Un frein fige l'erreur, il ne l'annule pas : la position au moment du serrage garde le jeu de courroie (63 à 314 µm sur Bo).
  D'où B3 aux angles usuels ; avec B1, re-mesurer l'outil ou la pièce après chaque serrage.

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
| T4 frein | disque R50, bras de 80 mm ; 1,8 N·m (Bp) et 1,2 N·m (Bo) pendant 24 h ; 10 serrages à vide | glissement ≤ 5 µm au bec ; décalage au serrage ≤ 10 µm d'étendue |
| T5 indexage | 10 remises en place de la goupille par angle | étendue ≤ 10 µm à 80 mm |

## Ce qui renverserait le classement
- T1 : des MGN12H vendus « préchargés » avec 0,003 mm de jeu donnent déjà 23 µm. G2 échoue alors, et il faut rapprocher les
  patins du point de coupe (décision d'architecture) ou choisir un rail de classe prouvée.
- Une fiche MGN9H ≥ 13 N/µm par patin : G3 passe le seuil de 1 N/µm et gagne environ 3 mm de hauteur.
- Une vis à billes préchargée prouvée : V5 passe devant V2 si le perçage Ø3 et plus est exigé ; frein de Z obligatoire.
- T5 raté : B1 avec re-mesure devient la seule solution pour Bp et Bo. T4 raté : aucun maintien imprimé ne reste.
- Boucles 200, 240, 260 ou 180 introuvables : T3 pour Bp et Bo ; le calcul propose d'autres couples pour C et la broche.

## Limites
Patins de raideur égale et pièces supports infiniment rigides pour (a) ; jeux des trois axes cumulés au pire cas ; vis vue
en axial seulement ; rectitude des rails, erreurs de pas, inertie, vibrations, usure et thermique absents ; 1 N/µm n'est pas dérivé
d'un budget bouclé. Les raideurs de palier, d'écrou, de courroie et de moteur sont des hypothèses.
