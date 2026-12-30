# Module tête et porte-outil

Date : 2026-12-30. **Calculs sur hypothèses, rien n'est mesuré ; ce n'est pas une procédure de coupe.** Reproduire :
`python3 studies/modules/tete-porte-outil/modele.py`. Tableau complet : [solutions.csv](solutions.csv) ; jeux selon les
[conventions](../../conventions/README.md).

## Modèle commun
Porte-outil rigide sur portées élastiques préchargées, bec à 80 mm sous le pivot Bo. Mêmes entrées pour toutes les
solutions (listes en tête de `modele.py`), en trois jeux cohérents optimiste / central / pessimiste : PLA 3,5 / 2,3 /
0,7 GPa, pression permanente 10 / 5 / 3 MPa, frottement PLA 0,40 / 0,25 / 0,15, acier 0,20 / 0,15 / 0,10, défaut de
reprise d'une portée PLA 5 / 10 / 20 µm et acier 0,5 / 1 / 3 µm (ces quatre dernières lignes : **hypothèses sans source**).
- **Retenue** : effort au bec, pire direction, au premier glissement d'**une** portée. Prudent : ce n'est pas l'éjection.
- **Repose** : défaut de reprise, hystérésis de frottement, dispersion de vis ±25 %, jeu ; demi-largeur au bec.
- **Raideur** : portées et parois locales seulement ; flexion de la tête, du nez et de l'outil **exclue**, donc majorant.
- **Fluage** : module après 170 h de 1,04 GPa (extrait secondaire) à allongement imposé. Il reste 45 à 50 % de la
  précharge au central, 30 à 35 % au pessimiste.

## Résultats (central ; pessimiste entre parenthèses)
| Id | Principe | Retenue initiale, N | Pessimiste après fluage, N | Marge à 5 / 10 / 20 N | Repose, µm | Raideur, N/µm | Statut |
|---|---|---|---|---|---|---|---|
| TPO-0 | L10 : Ø40, deux M3 | 5 (1,9) | 0,6 | 0,1 / 0,1 / 0,0 | 172 (321) | 1,1 (0,4) | ECARTEE |
| TPO-1 | Collier fendu, clavette | 162 (68) | 24 | 4,7 / 2,4 / 1,2 | 67 (141) | 32 (10) | CANDIDATE |
| TPO-2 | Portées en V, bride | 160 (65) | 22 | 4,5 / 2,2 / 1,1 | 25 (111) | 4,9 (1,5) | CANDIDATE |
| TPO-3 | Trois billes / trois vés | 33 (15) | 5,1 | 1,0 / 0,5 / 0,3 | **2 (12)** | 5,2 (2,0) | CANDIDATE, réserve |
| TPO-4 | Queue d'aronde | 72 (29) | 9,8 | 2,0 / 1,0 / 0,5 | 23 (117) | 7,4 (2,3) | CANDIDATE, réserve |
| TPO-5 | Bride, deux goupilles | **267 (115)** | **40** | 8,0 / 4,0 / 2,0 | 38 (107) | 15 (4,5) | CANDIDATE |
| TPO-6 | Tête unique, sans changement | 210 (85) | 30 | 5,9 / 3,0 / 1,5 | 16 (31), thermique | 12 (3,7) | BLOCKED |
| TPO-7 | Broche du commerce en collier | 166 (68) | 24 | 4,7 / 2,4 / 1,2 | 64 (122) | non limitante | BLOCKED |

Critères proposés (hypothèses à arbitrer) : marge ≥ 2 à 5 N au pessimiste après fluage ; raideur ≥ 1 N/µm ; repose
≤ 10 µm **si l'origine n'est pas refaite** (allocation du [budget L10](../../L10-tour-fraiseuse/budget-erreur.md)).
`part_variable` = 1,0 : l'erreur change à chaque remontage. Refaire l'origine l'enlève, à l'incertitude de palpage près.

## Constats
1. **L10 : la position est mal définie avant d'être mal tenue.** Le frottement arrête la cartouche n'importe où dans le
   jeu de 0,3 mm. Le glissement d'ensemble demande bien plus (77 N, 1,5 N·m au pessimiste) que le premier glissement.
   Cette erreur est surtout en Y : elle compte peu en tournage (hauteur de pointe), entièrement pour la position d'un trou.
2. **Aucune portée PLA ne tient 10 µm au central**, sauf TPO-1 à la limite si le collier enveloppe vraiment (10 µm). La
   bride plaquée toujours du même côté descend à 12 µm. Seules les billes passent, et pas au pessimiste (12 µm).
3. **TPO-3 est limitée par la pression bille / goupille**, pas par les vis. Des rondelles élastiques (≥ 0,26 µm/N au
   central, format à trouver) gardant 80 % de la précharge portent la retenue pessimiste à 11,7 N : marge 2,3 à 5 N.
4. TPO-6 demande X = 94 mm pour ±50, et l'outil au repos descend de 22 mm à Bo = 30°. TPO-7 : diamètre, masse et
   faux-rond inconnus. Une broche fixe présente en tournage doit être consignée.
5. L'outil est souvent le plus souple : barre Ø4 acier 0,34 N/µm (carbure 1,0), fraise Ø6 4,2, barreau 8 × 8 9,3.
6. **Orientation Bo** (jeu 10 µm par palier) : porte-à-faux L10 19 µm en X et 21 µm en Y au bec ; paliers opposés 5 et
   9 µm. Sans frein, 0,1 mm de jeu de courroie donne 154 µm. Frein : 0,40 / 0,80 / 1,60 N·m à 5 / 10 / 20 N. Un bec à
   25 mm du pivot divise ces deux derniers par 3,2, mais exige une tête coudée (collision NOT RUN).
7. **Hauteur de pointe** : une erreur de 0,1 mm coûte 1,7 µm au rayon à r = 3, mais laisse un téton Ø0,2 au dressage ; 0,3 mm
   coûte 15 µm. Réglage par cales sous le barreau ou vis M3 (0,5 mm/tour), visé ≤ 0,05 mm. L10 n'en a pas.

## Classement proposé (pas une décision)
1. **TPO-5 en base** : meilleure retenue, tout imprimable, tolérante ; origine refaite à chaque changement.
2. **TPO-3 sur la même platine**, billes et vés à la place des goupilles, si la repose doit éviter la reprise d'origine.
3. TPO-1, puis TPO-2, puis TPO-4. Bloquées : TPO-7, TPO-6. Écartée : TPO-0.

**Renversement** : TPO-3 passe première si E2 donne marge ≥ 2 et E1 ≤ 10 µm. TPO-1 passe devant TPO-5 si le collier
enveloppe la cartouche (E1). TPO-3 perd son avantage si les billes se reposent à plus de 8,7 µm près. TPO-6 revient si X
gagne 45 mm ; TPO-7 si une fiche fournit les cotes manquantes.

## Perçage et avant-trous
`F = c · kc · (D/2) · f`, `kc = kc1.1 · h^-mc`, `h = f/2 · sin 59°` ; laiton 780 / 0,28, alu 800 / 0,25 (extraits non
vérifiés). c = 0,43 (formule des sources), 0,63 (L4), 0,86 (doublé pour l'arête centrale) : **coefficients non sourcés**.
Hors domaine sous h ≈ 0,05 mm ; usure, copeau minimal et bourrage ignorés, donc le « haut » n'est pas une borne.

| Poussée en plein, laiton, f 0,01 mm/tr | Ø1 | Ø2 | Ø3 | Ø6 | Ø8 |
|---|---|---|---|---|---|
| bas / central / haut, N | 8 / 11 / 15 | 15 / 23 / 31 | 23 / 34 / 46 | 46 / 68 / 92 | 62 / 91 / 123 |

| Diamètre maximal (bas / central / haut), laiton | 5 N | 10 N | 20 N |
|---|---|---|---|
| f 0,005 mm/tr | 0,5 / 0,7 / 1,1 | 1,1 / 1,5 / 2,1 | 2,1 / 2,9 / 4,3 |
| f 0,01 mm/tr | 0,3 / 0,4 / 0,65 | 0,65 / 0,9 / 1,3 | 1,3 / 1,8 / 2,6 |

Le « Ø1,5 environ à 5 N » de L10 est donc **optimiste** : il suppose environ 0,002 mm/tr, sans doute sous le copeau minimal.

| Solution à 5 N | Calcul | Avis |
|---|---|---|
| Paliers de forets | +0,7 mm par foret : 9 forets pour Ø6, 11 pour Ø8 | à écarter : dérive, accrochage |
| **Interpolation à la fraise** | T1 Ø5,5 fraise Ø4 : ap ≤ 0,18 mm, flèche 1,5 µm. T2 Ø7,5 fraise Ø5 : ap ≤ 0,20 mm, 2,2 µm (fz 0,01) | **proposée**, même serrage, sans changement d'outil |
| Trou radial Ø2,5 à Ø3, fraise Ø2 | profondeur 11 : flèche 7,8 µm | proposée ; fraise longue à trouver |
| Avant-trou hors machine | aucun effort sur la machine | repli ; la barre recentre, mais une opération quitte le serrage |
| Dérogation axiale | Ø6 en plein ≈ 70 N | **non retenue** ; décision du mainteneur ([ADR-002](../../../decisions/ADR-002-effort-5N.md)) |

Limites de l'interpolation : effort tangentiel seul, effort axial en bout de fraise non calculé. Un faux-rond ≥ fz double
le copeau d'une dent : ap ≤ 0,11 mm environ. Noyau central si la fraise est plus petite que la moitié du trou.

**Foret et porte-foret** : utiles au pointage et sous Ø0,5 à 0,7. Prendre la pince de la broche plutôt qu'un porte-foret de
plus. Un porte-foret fixe pour pièce tournante se monterait sur la platine TPO-5 par une pince à queue cylindrique ; sa
coaxialité avec C hérite de la repose. Sortie nécessaire en T2 Ø8 : 25 + 2,4 (pointe) + 1 ≈ 29 mm. Accès **NOT RUN**.

## Essais non motorisés (à faire valider avant exécution)
| Essai | Matériel | Mesure | Critère |
|---|---|---|---|
| E1 repose | platine imprimée, témoin acier à 80 mm sous le pivot, comparateur ≤ 2 µm de résolution | 20 poses, X, Y, Z ; TPO-5, TPO-3, TPO-1 | étendue ≤ 20 µm par axe (±10) |
| E2 retenue et raideur | masses 0,51 / 1,02 / 2,04 kg, fil et renvoi | six directions, flèche puis rémanent | rémanent ≤ 2 µm après 10 N ; flèche ≤ 5 µm à 5 N |
| E3 fluage | E2 refait après 170 h, sans resserrer, température notée | rémanent ; avec et sans rondelles élastiques | mêmes seuils qu'E2 |
| E4 perçage à la main | foret en porte-foret à main guidé verticalement, 0,51 kg **en tout**, pièce bridée | profondeur sur 50 tours, Ø0,5 à 2,5, laiton et alu | Ø admis si avance ≥ 0,005 mm/tr |

E4 : lunettes, foret court ; le foret peut casser. Aucun de ces essais ne valide une coupe motorisée.

## Changements d'interface à proposer
Plan de platine à −25 mm du pivot Bo ; passage Ø40,3 conservé ; empreinte 66 × 66 (goupilles) ou Ø78 (billes, une vers
l'avant : à l'arrière, elle approche la poulie Bo) ; plan à bec 55 mm ; réglage de pointe ; un gabarit d'origine outil.
À vérifier en CAO : passage dans le berceau à Bp = 90° et trajet de changement. **Collision : NOT RUN.**
