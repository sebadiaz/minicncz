# L1 — Comparaison préliminaire des architectures A/B/C/D

Date : 2026-12-28. Architectures : [docs/02](../../docs/02-architectures.md). Décision concernée : [ADR-001](../../decisions/ADR-001-architecture.md), **toujours proposée**.

> **Mise à jour 2026-12-29** : le mainteneur a tranché REQ-02 (le porte-pièce tourne et s'incline). A, B et D telles que décrites ne la satisfont plus ; la suite est dans [L3](../L3-double-tripode/README.md). Le texte ci-dessous reste daté du 2026-12-28.

## Verdict

| Portée | Statut |
|---|---|
| Calcul de mobilité et de rang, posture générique, topologies supposées | PASS (calcul seulement) |
| Comparaison qualitative des architectures | Préliminaire, sans critère de réussite |
| Revue de littérature | BLOCKED : aucun article lu en texte intégral |
| Choix d'une architecture | BLOCKED : pièces témoins sans cotes ni efforts |
| Collisions, analyse complète des singularités, volume accessible avec outil, tranchage, sécurité | NOT RUN |

Aucune architecture n'est éliminée ni validée. Une [revue contradictoire](revue.md) a fait corriger ce rapport.

## Ce que l'étude apprend

1. **REQ-02 est ambiguë.** Si « mandrin orientable » veut dire inclinable, seule C y répond. Si l'indexation C suffit, A et B restent candidates. D n'a pas de tête orientable.
2. **Perçage radial en B.** Il demande 90° entre axe outil et axe pièce. Avec la base de tripode coaxiale étudiée et θ ≤ 45°, il faut un renvoi d'angle, une seconde broche radiale ou une base inclinée à 45° (marge nulle). C peut cumuler 45° + 45°, sans marge.
3. **Singularité proche.** La géométrie de référence du 3-PRS (a = 75, Rb = 120, L = 150 mm) rencontre une première singularité de contrainte vers θ = 53,5° : à 45°, la marge n'est que d'environ 8°. Rb = 105 : 57,5° ; Rb = 75 : 65°. La référence Rb = 120 n'est pas à conserver sans étude.
4. **Mouvement parasite** (3-PRS et 3-RPS supposés) : translation a(1 − cos θ)/2, soit 5,0 mm à 30° et 11,0 mm à 45° pour a = 75 mm (calcul).
5. **Courses** (h = 100 mm, pointe tenue en un point, hors usinage, longueur d'outil et bridage) :

| θ max | X / Y / actionneurs sans C, tous azimuts | avec C, azimut ψ = 0 | avec C, azimut ψ = 90° |
|---|---|---|---|
| 30° | 100 / 102 / 75 mm | 45 / 0 / 51 mm | 5 / 50 / 65 mm |
| 45° | 141 / 148 / 116 mm | 60 / 0 / 75 mm | 11 / 71 / 100 mm |

   Indexer la pièce avec C réduit donc fortement les courses. La course d'usinage s'ajoute, surtout en Z, porté par les seuls actionneurs en B.
6. **Rotules** : demi-cône minimal d'environ 31° pour θ ≤ 30° et 48,5° pour θ ≤ 45°, logement orienté au mieux. La compatibilité avec des rotules courantes n'est pas sourcée.
7. **D est la plus simple mais couvre moins** : pas de tête orientable, pas de perçage oblique sans accessoire.

## Accès cinématique aux opérations témoins (un serrage)

Hypothèse : « face décentrée » = usinage hors axe en bout, axe parallèle à la broche. Ni collisions ni bridage.

| Opération | A | B | C | D |
|---|---|---|---|---|
| Tournage, outil fixe | oui | oui | oui | oui |
| Méplats | oui | oui (C indexé) | oui | oui (module radial, ou axial avec interpolation X + C) |
| Perçage radial | oui, si course B ≥ 90° | non sans renvoi d'angle, seconde broche ou base inclinée | 45° + 45°, sans marge | oui (module radial ; sécant à l'axe sans Y) |
| Face décentrée | oui | oui | oui | oui (C + X) |
| Perçage oblique γ | oui, selon course B | si γ ≤ θmax | si γ ≤ θP + θO | non sans accessoire |

Le « 45° + 45° » de C n'est qu'une vérification géométrique : chaque côté est alors à son débattement de rotule maximal et près de la singularité.

## Mobilité (hypothèses : 3-PRS pour B et C, XY pour les glissières)

Grübler-Kutzbach et rang numérique donnent 3 pour le 3-PRS, le 3-RPS et le 3-UPS avec jambe passive P-U, à une posture générique.

| Cas | Actionneurs | Rang utile (position + axe outil) | Redondance |
|---|---|---|---|
| A, B = 30° | 5 | 5 | 0 |
| A, axe outil parallèle à C | 5 | 4 (singulier) | perte de rang (automouvement) |
| B avec C | 6 | 5 | 1 |
| C | 9 | 5 | 4 (3 si le roulis de l'outil compte) |
| D tel que décrit (X, Z, C) | 3 | 3 | 0 |

## Raideur : modèle illustratif, pas un dimensionnement

Pire flèche d'**un** tripode sous F = 100 N. Référence : actionneurs k = 10 N/µm ramenés sur la tige en k/u_z² (contrôlé par `verif_compliance.py`) ; contrainte tangentielle k_t = 10 N/µm ; h = 100 mm ; glissières, bâti, broches et liaisons rigides. Valeurs en µm à θ = 0 / 30 / 45°.

| Hypothèse | Rb = 120 mm | Rb = 75 mm |
|---|---|---|
| Référence | 14 / 24 / 178 | 19 / 26 / 35 |
| k_t = 3 N/µm | 19 / 26 / 249 | 34 / 46 / 61 |
| k_t = 1 N/µm | 34 / 52 / 464 | 79 / 104 / 141 |
| Rotule à 10 N/µm en série sur la tige | 27 / 53 / 373 | 30 / 45 / 69 |
| h = 150 mm | 28 / 57 / 397 | 33 / 45 / 77 |

- **Les valeurs dépendent d'hypothèses sans source.** En 3-PRS la contrainte tangentielle passe par la flexion de la tige : k_t dépend de L et vaut probablement moins que la raideur axiale. L'effet de L n'est donc pas modélisé ; les comparaisons L = 150 / 220 de `sortie_sensibilite.txt` ne concluent rien.
- Le classement entre Rb = 120 et 75 à 0° et 30° **s'inverse** avec k_t = 1.
- Pour Rb = 120, la forte hausse à 45° vient de la singularité voisine : 36, 67, 178, 456 et 1249 µm à 35, 40, 45, 48 et 50°.
- Deux modules en série additionnent leurs compliances ; doubler la valeur d'un module est un majorant. Même sous la référence, deux modules à 30° (environ 48 µm) consomment presque les 50 µm illustratifs de [docs/03](../../docs/03-faisabilite.md). C à 15° + 15° contre B à 30° n'est pas calculé.

## Inventaire et matrice

Estimations de conception **sans CAO**. Comptage : une référence = une pièce spécifique distincte ; actionneur = un axe de positionnement motorisé (moteurs de broche à part) ; liaison = une articulation entre solides hors intérieur des broches ; hypothèse optimiste de réutilisation entre les deux tripodes de C.

| | A | B | C | D |
|---|---|---|---|---|
| Actionneurs | 5 | 6 | 9 | 3 |
| Liaisons | 5 | 12 | 21 | 3 |
| Guidages linéaires | 3 | 5 | 8 | 2 |
| Références / pièces spécifiques | 35/42 | 38/61 | 42/95 | 27/34 |

La part imprimable n'a pas été évaluée pièce par pièce : le taux de 90 % de [docs/10](../../docs/10-impression-fdm.md) n'est **pas calculable** à ce stade.

Scores de [matrice/notes.csv](matrice/notes.csv) (1 à 3 ; plancher 33). Ce sont des jugements anticipés, non justifiés cellule par cellule, y compris pour les collisions non étudiées. La sûreté n'est pas notée : elle n'est pas compensable (E1) et aucune analyse n'existe.

| Pondération | A | B | C | D |
|---|---|---|---|---|
| Égale | 73–79 | 42–70 | 33–52 | 91 |
| FDM ×4, masse et coût ×2 | 69–75 | 46–71 | 33–50 | 94 |
| Rigidité, jeu, calibration ×3 | 71–75 | 39–69 | 33–49 | 94 |
| Accès angulaire ×5, outils ×3 | 78–86 | 39–69 | 33–65 | 75 |

**D obtient le meilleur score mais n'a pas de tête orientable** : elle ne satisfait REQ-02 dans aucune des deux lectures (E3). Les critères liés à la complexité sont corrélés, ce qui la pénalise plusieurs fois. Ces scores ne démontrent pas que C est mauvaise.

## Littérature

Détail et statut de lecture dans [docs/07](../../docs/07-sources.md). Les sites d'éditeurs étaient bloqués : tout résultat d'article vient d'extraits de moteur de recherche et reste à vérifier.

- Les têtes parallèles 1T2R ont des précédents industriels et des modèles publiés ; les 3-PRS et 3-RPS généraux ont un mouvement parasite (cohérent avec notre calcul).
- Rien trouvé sur le montage exact de C, ni de précision mesurée pour une structure de machine-outil FDM. Recherche limitée : ce n'est pas une preuve d'absence.

## Critères éliminatoires proposés (non appliqués)

- E1 : impossible de confiner, arrêter et isoler les énergies (revue qualifiée).
- E2 : pas de tournage et fraisage sur un même serrage (REQ-01).
- E3 : REQ-02 non satisfaite, après clarification.
- E4 : aucun domaine sans collision ni singularité couvrant les pièces témoins.
- E5 : budget d'erreur ou de rigidité impossible à tenir.
- E6 : fonction dépendant d'un organe critique imprimé non qualifié, ou usinage lourd injustifié.

## Données manquantes (à fournir par le mainteneur), par priorité

1. Sens de « mandrin orientable » ; les perçages obliques sont-ils obligatoires ?
2. Cotes, tolérances, matières et opérations des pièces témoins (portée de Ø80 mm).
3. Sur quelle cote porte l'objectif de 0,05 mm ? Un changement manuel d'outil est-il accepté ?
4. Tronxy X1 réelle : volume mesuré, plateau, buse, températures, matières.
5. Budget, encombrement, masse ; composants déjà disponibles.
6. Moyens de mesure ; coulée minérale possible ; sous-traitance acceptable.
7. Lieu d'utilisation et accès à un professionnel pour la sécurité.

## Suite

1. L2 : coter les pièces témoins avec leur bridage.
2. L3 : mêmes pièces sur A/B/C/D, θmax à 20, 30 et 45°, enveloppes avec outil ; balayage a, Rb, L, h avec marge à la singularité (critère à fixer), limites de rotules et courses. D sert de socle, A de référence, B de premier tripode.
3. L4 : rigidité avec k_t(L) et raideur de rotule sourcées, puis jeu ; C à 15° + 15° contre B à 30° ; revue indépendante.

## Reproduire

Python 3.13 et [numpy](cinematique/requirements.txt). Depuis ce dossier :

```sh
for s in verif_compliance mobilite estimations sensibilite robustesse; do python3 cinematique/$s.py > cinematique/sortie_$s.txt; done
python3 matrice/scores.py > matrice/sortie_scores.txt
```

`estimations.py` prend environ deux minutes. Les géométries sont dans `cinematique/tripode.py` (hypothèses), l'inventaire dans [matrice/inventaire.csv](matrice/inventaire.csv).
