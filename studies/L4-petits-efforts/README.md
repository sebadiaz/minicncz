# L4 — Efforts en petites passes (première estimation)

Date : 2026-12-29. Cadre : [REQ-10](../../docs/01-exigences.md), petite machine, petits efforts. Géométries : [L3](../L3-double-tripode/README.md).

**Statut : ordres de grandeur sur hypothèses. Aucun effort mesuré, aucune condition de coupe validée ; ces valeurs ne sont pas une procédure d'usinage.**

## Hypothèses
- Modèle de Kienzle, kc = 800 × h^-0,25 N/mm² pour le laiton **et** l'aluminium : valeur prudente choisie, non vérifiée pour des nuances. Un extrait de recherche (table DKI, texte mal reconnu, non lu) indique environ 540 N/mm² pour CuZn39Pb3 : https://live.copper.org/applications/marine/cuni/pdf/DKI-Machining.pdf
- Effort principal seul : ni effort radial ou d'avance, ni usure, ni rayon de bec, ni broutement.
- Le facteur 0,63 de la poussée de perçage n'est pas sourcé. Kienzle est extrapolé à des copeaux de 0,004–0,02 mm, probablement hors domaine : incertitude forte, non quantifiée.

## Résultats ([sortie.txt](sortie.txt))

| Opération (conditions supposées) | Effort |
|---|---|
| Tournage, ap 0,1–0,2 mm, f 0,02–0,05 mm/tr | 4–17 N |
| Tournage, ap 0,2 mm, f 0,1 mm/tr | environ 28 N |
| Méplat, ap 0,2–0,5 mm, fz 0,01 mm, une dent | 5–13 N |
| Perçage Ø2, f 0,01 / 0,02 mm/tr | 20 / 33 N |
| Perçage Ø4 à Ø7, f 0,01 mm/tr (majorant) | 39–69 N |
| Perçage Ø6–8 en une fois, f 0,02 mm/tr | 100–130 N |

**Effort de calcul proposé : 30 N** en tournage et fraisage, avec ap ≤ 0,2 mm, f ≤ 0,05 mm/tr, fz ≤ 0,01 mm (17 N principaux, plus une marge supposée pour les efforts ignorés). Le perçage, axial, dépasse cette valeur et se traite à part.

**Alésages Ø6 et Ø8** : perçages étagés (2, 4, puis 5 pour Ø6 ou 7 pour Ø8), puis alésoir ou barre d'alésage de Ø4–5 environ. Un simple avant-trou Ø2 ne convient pas : la barre d'environ 1,5 mm fléchirait de 65 à 190 µm sous 5 N. Barre Ø4 en acier rapide, porte-à-faux 28 mm : environ 14 µm ; Ø5 : 6 µm. Le perçage radial reste à vérifier, son diamètre n'étant pas coté.

## Pire flèche outil/pièce à β = 30° (µm)

Deux modules seuls, k = 10 N/µm par actionneur, liaisons sans jeu.

| Géométrie (a/Rb/L, mm) | k_t (N/µm) | 10 N | 30 N | 50 N |
|---|---|---|---|---|
| compacte 45/45/90 | 10 | 11 | 32 | 53 |
| compacte 45/45/90 | 1 | 32 | 97 | 161 |
| moyenne 55/55/110 | 10 | 8 | 24 | 39 |
| moyenne 55/55/110 | 1 | 26 | 79 | 132 |

**Budget** : ±0,05 mm sur un diamètre laisse au plus 50 µm d'écart radial en tout, et 25 µm seulement pour un décalage non compensé par rapport au nominal. À 30 N, même avec l'hypothèse haute, la flèche consomme ce budget. Il faudrait des passes de finition plus légères (10 N : 8–11 µm), des passes à vide, et mesurer puis corriger. **La raideur réelle d'une liaison imprimée et de ses rotules reste le point à mesurer.**

## Compacte ou moyenne : non concluant

La compacte : plateformes d'environ 95 mm, tiges de 92 mm en diagonale, singularité vers 65°, courses à β = 30° (glissière X sur la base outil) d'environ X 45, Y 50, actionneurs O 106 et P 35 mm. Le modèle la donne 22 à 36 % plus souple, mais garde k_t et h = 100 mm constants : des tiges plus courtes seraient plus raides en flexion, et une petite machine aurait un h plus court. Le passage d'une broche et d'un mandrin dans une plateforme de rayon 45 mm n'est pas vérifié.

## Revue

Agent `revue-independante`, 2026-12-29 : **FAIL sur la première version** (avant-trou Ø2, conditions de l'effort à 20 N, comparaison des tailles), arithmétique reproduite. Corrections faites ; version corrigée non relue.

## Suite
1. Choisir les broches (diamètre, masse) : elles fixent la plus petite plateforme possible.
2. Éprouvette : une jambe imprimée avec ses deux liaisons, raideur, jeu et fluage mesurés sous 5 à 30 N, sans broche ni moteur en rotation.

Une petite machine à petits efforts garde les risques de rotation et d'éjection : [sécurité](../../docs/05-securite.md) inchangée.

Reproduire : `python3 studies/L4-petits-efforts/efforts.py > studies/L4-petits-efforts/sortie.txt` (numpy).
