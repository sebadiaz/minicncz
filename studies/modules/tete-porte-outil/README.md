# Module tête et porte-outil

Date : 2026-12-30. **Calculs sur hypothèses, rien n'est mesuré ; ce n'est pas une procédure de coupe.** Reproduire :
`python3 studies/modules/tete-porte-outil/modele.py`. Tableau complet : [solutions.csv](solutions.csv) ; jeux selon les
[conventions](../../conventions/README.md).

Version corrigée après une revue en FAIL : [défauts et suites](revue.md). La correction n'est **pas encore relue**.

## Modèle commun
Porte-outil rigide sur portées élastiques préchargées, bec à 80 mm sous le pivot Bo. Mêmes entrées pour toutes les
solutions (listes en tête de `modele.py`, jeux de [hypotheses.py](../../conventions/hypotheses.py)), en trois niveaux :
PLA 3,5 / 2,3 / 0,7 GPa, pression permanente 10 / 5 / 3 MPa, frottement PLA 0,40 / 0,25 / 0,15, acier 0,20 / 0,15 / 0,10,
défaut de reprise PLA 5 / 10 / 20 µm, acier 0,5 / 1 / 3 µm (sauf le module du PLA : **hypothèses sans source**).
- **Retenue** : effort au bec, pire direction, au premier glissement, puis au premier décollement, d'**une** portée.
- **Repose** : défaut de reprise, hystérésis de frottement, dispersion ±25 % **indépendante par vis**, jeu. Demi-largeur
  sur l'axe ; pessimiste = somme linéaire. L'angle ajoute 0 à 5 µm en Y à l'arête de la barre Ø4 (35 µm pour L10).
- **Raideur** : portées et parois locales ; flexion de la tête, du nez et de l'outil **exclue**, donc majorant.
- **Fluage** : module de 1,04 GPa après 170 h (extrait secondaire). Reste de précharge : 45 à 50 % au central, 30 à 35 % au
  pessimiste.

## Résultats (central ; pessimiste entre parenthèses)
| Id | Principe | Glissement, N | Décollement, N | Glissement pessimiste après fluage, N (marge à 5 N) | Repose, µm | Raideur, N/µm |
|---|---|---|---|---|---|---|
| TPO-0 | L10 : Ø40, deux M3 | 5 (1,9) | 29 (16) | 0,6 (0,1) | 137 (251) | 1,1 (0,4) |
| TPO-1 | Collier fendu, clavette | 162 (68) | 431 (259) | 23,6 (4,7) | 10,3 (78) | 32 (9,8) |
| TPO-2 | Portées en V, bride | 141 (58) | 289 (173) | 20,1 (4,0) | 24 (111) | 4,7 (1,4) |
| TPO-3 | Trois billes / trois vés | 30 (12) | 163 (94) | 3,8 (0,8) ; 9,8 si 80 % gardés | 9,5 (43) | 2,2 (0,7) |
| TPO-4 | Queue d'aronde | 72 (29) | 123 (74) | 9,8 (1,96) ; 23 si 80 % gardés | 23 (117) | 7,4 (2,3) |
| TPO-5 | Bride, deux goupilles | 258 (114) | 535 (321) | 39,4 (7,9) | 41 (138) | 11 (3,4) |
| TPO-6 | Tête unique, sans changement | 213 (87) | 464 (278) | 30,1 (6,0) | 16 (32), thermique | 9,4 (2,9) |
| TPO-7 | Broche du commerce en collier | 166 (68) | 508 (305) | 23,7 (4,7) | 10,1 (62) | non limitante |

Deux régimes, **mêmes seuils pour tous** (propositions à arbitrer) : marge ≥ 2 à 5 N au pessimiste après fluage, raideur
centrale ≥ 1 N/µm ; et, si l'origine est conservée, repose centrale ≤ 10 µm ([budget L10](../../L10-tour-fraiseuse/budget-erreur.md)).
LIMITE = à ±10 % du seuil. **Aucune solution ne tient 10 µm au pessimiste.**

| Id | Origine refaite à chaque changement | Origine conservée | Statut |
|---|---|---|---|
| TPO-0 | **FAIL : marge 0,1** (0,3 avec rondelles) | FAIL | ECARTEE |
| TPO-1 | PASS | LIMITE (10,3) | CANDIDATE |
| TPO-2 | PASS | FAIL | CANDIDATE |
| TPO-3 | RESERVE : marge 0,8, ou 1,96 avec rondelles | LIMITE (9,5) | CANDIDATE |
| TPO-4 | PASS seulement avec rondelles élastiques | FAIL | CANDIDATE |
| TPO-5 | PASS | FAIL | CANDIDATE |
| TPO-6, TPO-7 | PASS en calcul | FAIL ; LIMITE | BLOCKED |

PASS = critère de calcul seulement. Origine refaite : l'erreur de repose est remplacée par l'incertitude de palpage,
**inconnue ici**. À 10 et 20 N, les marges sont des sensibilités : TPO-1 2,4 / 1,2 ; TPO-5 3,9 / 2,0.

## Constats
1. **L10 est écartée par sa retenue**, pas par sa repose, puisque l'origine peut être refaite. Ce critère vise le premier
   glissement : le glissement d'ensemble demande 77 N au pessimiste.
2. **TPO-1** : fermer le jeu demande 21 N sur les 1 547 N des vis ; le collier enveloppe donc la cartouche. Réserve : le
   dos de la tête, qui porte le tourillon Bo, est plus rigide que l'anneau du calcul. L'essai E1 tranche.
3. **TPO-3 perd son avantage** : chemin d'effort vis, plateau en flexion sur 28 mm, bille, vé, tête. Deux M4 encadrent chaque
   bille. La pression bille / goupille limite la précharge ; la dispersion des vis fait fléchir le plateau. Des rondelles
   élastiques (≥ 1,6 µm/N) aideraient les deux ; format à trouver.
4. TPO-6 demande X = 94 mm pour ±50 et une autre place pour le 775. TPO-7 : diamètre, masse et faux-rond inconnus.
5. L'outil est souvent le plus souple : barre Ø4 acier 0,34 N/µm (carbure 1,0), fraise Ø6 1,7, barreau 8 × 8 9,3.
6. **Orientation Bo**, jeu central : 19 µm en X et 21 µm en Y (basculement) en porte-à-faux, contre 5 et 9 en paliers opposés.
   S'ajoutent 39 µm de jeu axial en Y sans précharge, dans les deux cas. Le jeu de courroie donne 154 µm sans frein.
7. **Frein Bo : 0,61 N·m à 5 N** (coupe 0,40 et balourd 0,21, masses supposées) ; sensibilité 1,01 et 1,81 à 10 et 20 N.
8. **Hauteur de pointe** : 0,1 mm d'erreur coûte 1,7 µm au rayon à r = 3, mais laisse un téton Ø0,2 au dressage ; 0,3 mm
   coûte 15 µm. Réglage par cales ou vis M3 sous le barreau, visé ≤ 0,05 mm. L10 n'en a pas.

## Encombrement
Le 775 reste en place en tournage (bord à x = 28,3 une fois reculé). Empreintes paramétriques, plan à −25 mm sous Bo :
- **TPO-5** : 54 × 72 mm, vis en (±20, ±27), goupilles en (0, ±30). Garde 1,3 mm au moteur, 1,0 mm à la poulie Bo.
- **TPO-3** : 68 × 75 mm, billes à 180° et ±60°, aucune côté moteur. Garde 4,9 et 1,0 mm.
- **TPO-1** : oreilles à l'avant, 25 mm de garde. **TPO-2** : 1,6 mm.

`modele.py` échoue si une garde passe sous 1 mm, si un voile de matière passe sous 2 mm, ou si l'ancienne empreinte est
acceptée. Le contrôle CAO [garde_cao.py](garde_cao.py) (1 min 40, volumes en pavés, Bo à −30 / 0 / 30°, 15 poses de tournage et
29 de fraisage) ne trouve aucune collision : au plus près 1,0 mm (poulie Bo), 3,0 mm (courroie Bo). **Trajets entre poses,
changement d'outil et vissage : NOT RUN.** Le passage de la cartouche Ø40 n'est vérifié qu'en plan.

## Classement proposé (pas une décision)
1. **TPO-1** : retenue suffisante, meilleure raideur, repose à la limite, loin du moteur, tout imprimable.
2. **TPO-5** : meilleure retenue ; origine à refaire à chaque changement. À égalité avec TPO-1 si elle est toujours refaite.
3. TPO-2, puis TPO-4 avec rondelles, puis TPO-3. Bloquées : TPO-7, TPO-6. Écartée : TPO-0.

**Renversement** : TPO-5 passe devant si E1 montre que le collier n'enveloppe pas la cartouche. TPO-3 remonte si E1 ≤ 10 µm et
E2 donne une marge ≥ 2 après fluage. TPO-6 revient si X gagne 45 mm ; TPO-7 si une fiche fournit les cotes manquantes.

## Perçage et avant-trous
Fonction importable : `effort_percage(D, f, matiere, niveau)` de [percage.py](percage.py) ; au-delà de 5 N elle renvoie
`SENSIBILITE`, jamais un cas admis.

`F = c · kc · (D/2) · f`, `kc = kc1.1 · h^-mc`, `h = f/2 · sin 59°` ; laiton 780 / 0,28, alu 800 / 0,25 (extraits non
vérifiés). c = 0,43 (formule des sources), 0,63 (L4), 0,86 (doublé pour l'arête centrale) : **coefficients non sourcés**.
Hors domaine sous h ≈ 0,05 mm ; usure, copeau minimal et bourrage ignorés, donc le « haut » n'est pas une borne.

| Poussée en plein, laiton, f 0,01 mm/tr | Ø1 | Ø2 | Ø3 | Ø6 | Ø8 |
|---|---|---|---|---|---|
| bas / central / haut, N | 8 / 11 / 15 | 15 / 23 / 31 | 23 / 34 / 46 | 46 / 68 / 92 | 62 / 91 / 123 |

| Diamètre maximal (bas / central / haut), laiton | 5 N | 10 N (sensibilité) | 20 N (sensibilité) |
|---|---|---|---|
| f 0,005 mm/tr | 0,5 / 0,7 / 1,1 | 1,1 / 1,5 / 2,1 | 2,1 / 2,9 / 4,3 |
| f 0,01 mm/tr | 0,3 / 0,4 / 0,65 | 0,65 / 0,9 / 1,3 | 1,3 / 1,8 / 2,6 |

Le « Ø1,5 environ à 5 N » de L10 est donc **optimiste** : il suppose environ 0,002 mm/tr, sans doute sous le copeau minimal.

| Solution à 5 N | Calcul | Avis |
|---|---|---|
| Paliers de forets | +0,7 mm par foret : 9 forets pour Ø6, 11 pour Ø8 | à écarter : dérive, accrochage |
| **Interpolation à la fraise** | T1 Ø5,5 fraise Ø4 : ap ≤ 0,18 mm, flèche 3,7 µm. T2 Ø7,5 fraise Ø5 : ap ≤ 0,20 mm, 5,4 µm (fz 0,01) | **proposée**, même serrage, sans changement d'outil |
| Trou radial Ø2,5 à Ø3, fraise Ø2 | profondeur 11 : flèche **19 µm** | ébauche seulement ; finir à effort réduit ou raccourcir la fraise |
| Avant-trou hors machine | aucun effort sur la machine | repli ; la barre recentre, mais une opération quitte le serrage |
| Dérogation axiale | Ø6 en plein ≈ 70 N | **non retenue** ; décision du mainteneur ([ADR-002](../../../decisions/ADR-002-effort-5N.md)) |

Flèches des fraises avec une âme de 0,8 d (hypothèse). Limites de l'interpolation : effort tangentiel seul, effort axial en
bout de fraise non calculé. Un faux-rond ≥ fz double le copeau d'une dent : ap ≤ 0,11 mm environ. Noyau central si la fraise est plus petite que la moitié du trou.

**Foret et porte-foret** : utiles au pointage et sous Ø0,5 à 0,7. Prendre la pince de la broche plutôt qu'un porte-foret de
plus. Un porte-foret fixe pour pièce tournante se monterait dans la cartouche Ø40 par une pince à queue cylindrique ; sa
coaxialité avec C hérite de la repose. Sortie nécessaire en T2 Ø8 : 25 + 2,4 (pointe) + 1 ≈ 29 mm. Accès **NOT RUN**.

## Essais non motorisés (à faire valider avant exécution)
| Essai | Matériel | Mesure | Critère |
|---|---|---|---|
| E1 repose | platine imprimée, témoin acier à 80 mm sous le pivot, comparateur ≤ 2 µm de résolution | 20 poses, X, Y, Z ; TPO-1 d'abord, puis TPO-5 et TPO-3 ; cale 0,05 autour du collier serré | étendue ≤ 20 µm par axe (±10) |
| E2 retenue et raideur | masses 0,51 / 1,02 / 2,04 kg, fil et renvoi | six directions, flèche puis rémanent | rémanent ≤ 2 µm après 10 N ; flèche ≤ 5 µm à 5 N |
| E3 fluage | E2 refait après 170 h, sans resserrer, température notée | rémanent ; avec et sans rondelles élastiques | mêmes seuils qu'E2 |
| E4 perçage à la main | foret en porte-foret à main guidé verticalement, 0,51 kg **en tout**, pièce bridée | profondeur sur 50 tours, Ø0,5 à 2,5, laiton et alu | Ø admis si avance ≥ 0,005 mm/tr |

E4 : lunettes, foret court ; le foret peut casser. Aucun de ces essais ne valide une coupe motorisée.

## Changements d'interface à proposer
Oreilles de collier à l'avant de la tête (TPO-1) ; empreintes ci-dessus si une platine est retenue ; réglage de pointe ;
gabarit d'origine outil ; couple de frein Bo de 0,61 N·m ; précharge axiale des paliers Bo.
