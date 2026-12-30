# Budget d'erreur par cote (pièces témoins)

Entrées : [docs/11](../../docs/11-pieces-temoins.md), [budget L10 et revue](../L10-tour-fraiseuse/budget-erreur.md). Calcul : [budget.py](budget.py).

```
python3 -B budget.py            # table, sous-totaux ; code 0 = table complète, pas acceptation ; 2 = terme manquant
python3 -B budget.py --strict   # code 1 tant qu'une cote n'est pas PASS
python3 -B budget.py --ecartes  # termes écartés par cote
python3 -B budget.py --autotest # défauts injectés
```

**Verdict global : FAIL sur le papier pour les diamètres de docs/11 sans passe d'essai ; BLOCKED pour le reste. Précision
physique : NOT RUN.** Aucune mesure n'existe. 5 N est une hypothèse de dimensionnement, 15 µm (C8) une proposition : ni
l'un ni l'autre n'est une performance. C8 n'est ni utilisé ni modifié.

> **Non validé (revue du 2026-12-30)** : voir [la revue](../comparaison-architectures/revue.md). Le contrôle de
> complétude ne peut pas échouer (termes absents remplis automatiquement) ; avec un jeu de roulements de 81 µm les
> verdicts « avec passe : BLOCKED » des diamètres et longueurs deviendraient FAIL.

## Conventions

- µm, demi-largeur, dans l'unité de la cote : un effet radial compte double sur un diamètre.
- Lecture L1 (retenue, stricte) : ±0,05 sur la cote écrite. Lecture L2 : ±0,05 sur la position machine, soit ±0,10 sur un
  diamètre. L2 assouplit L1 : elle n'est montrée que pour poser la question. Longueurs et positions : L1 = L2 = ±50.
- Incertitude élargie de mesure U retirée de la tolérance : 10 µm (cible de la revue) pour juger FAIL, 25 µm (quart de la
  largeur) pour juger PASS. Ce sont des hypothèses, aucun instrument n'est qualifié.
- FAIL : la somme quadratique des valeurs basses dépasse tolérance − 10. PASS : aucun inconnu et pire cas haut ≤
  tolérance − 25. Sinon BLOCKED. La quadratique suppose l'indépendance (non démontrée) ; des termes de signes opposés
  pourraient se compenser. Les valeurs basses sont des hypothèses, pas des minorants prouvés.
- **Positionnement** (justesse) : pas, géométrie, gravité, rayon d'outil, hauteur de pointe. **Répétabilité** : jeux,
  thermique, origine et repose d'outil, reprise, fluage. **Usinage** : flèche, faux-rond, usure, bavure, serrage,
  vibrations, foret. Le code donne les sous-totaux de chaque famille. Le classement est un choix de travail.

## Termes, statuts, correction par passe d'essai mesurée

| Terme (µm, machine) | Statut | Passe d'essai puis correction |
|---|---|---|
| Flèche 5 N : tournage 45-123, fraisage 37-123 | simulation + hypothèses | partielle (effort et usure varient) |
| Flèche axiale ou latérale (longueurs, perçage) | **inconnu** | partielle |
| Jeu vis 5-150 ; courroie C à r = 15 : 26-130 | hypothèse ; calcul sur hypothèse | partielle (approche unidirectionnelle) |
| Jeu des roulements 10-60 | hypothèse | non |
| Thermique machine 20-100 ; pièce α·L·ΔT, 2-10 K | ordre de grandeur ; calcul sur hypothèses | partielle |
| Géométrie 20-50 ; pas et micropas 5-50 | hypothèse | partielle |
| Gravité 17 ; origine outil 10-50 ; rayon d'outil 5-25 ; pointe 0-2 | hypothèse ou calcul | oui |
| Faux-rond broche outil 10-50 ; usure 2-10 ; serrage 0-5 | hypothèse | partielle |
| Bavure, rugosité 2-10 ; reprise en 3 mors 50-100 (diamétral) | hypothèse | non |
| Fluage, vibrations, foret, angle Bp, rayon de bec | **inconnu** | non (angle Bp : partielle) |
| Appui axial à la reprise | **inconnu** | partielle |

Les fourchettes viennent du budget L10 (aucune source externe ajoutée). α = 19 (laiton) et 23·10⁻⁶/K (aluminium) sont
des hypothèses de nuance. Un inconnu n'est jamais compté zéro : il interdit PASS.

« Avec passe » : FAIL seulement si les termes **non** corrigeables suffisent à dépasser ; sinon BLOCKED, car le résidu de
correction est inconnu. Sans aucun crédit aux corrections partielles, le plancher d'un diamètre serait ≥ 110 µm.

## Résultats par cote

Q = quadratique, P = pire cas (basse à haute, µm, termes chiffrés seulement). Jeux de termes : **T** tournage (vis,
roulements, géométrie, gravité, pas, origine, usure, pointe, thermique, serrage, bavure, fluage, vibrations) ; **F**
fraisage (T sans pointe, plus rayon d'outil et faux-rond).

| Cote | Tolérance | Termes | Q | P | Verdict sans / avec passe |
|---|---|---|---|---|---|
| T1 Ø25 | ±50 | T, flèche | 116-487 | 273-1259 | FAIL / BLOCKED |
| T1 alésage Ø6 | ±50 | T, flèche | 116-487 | 272-1255 | FAIL / BLOCKED (avant-trou et barre non démontrés) |
| T2 Ø30 | ±50 | T, flèche | 116-487 | 273-1261 | FAIL / BLOCKED |
| T2 alésage Ø8 | ±50 | T, flèche | 116-487 | 272-1256 | FAIL / BLOCKED (idem Ø6) |
| T1 longueur 15 | ±50 | T, flèche axiale ?, reprise axiale ? | 37-210 | 92-507 | BLOCKED / BLOCKED |
| T2 longueur 25 | ±50 | idem | 37-210 | 92-510 | BLOCKED / BLOCKED |
| T1 épaulement Ø, longueur, rayon | **non fixée** | comme Ø et longueur ; rayon : bec ?, usure | | | BLOCKED |
| T2 méplats : distance, longueur, angle | **non fixée** | F, flèche ; C pour l'angle | 38-253 | 106-707 | BLOCKED |
| T2 perçage radial : Ø, position, profondeur | **non fixée** | foret ?, flèche ? ; position : F, C | 14-253 | 24-707 | BLOCKED (FAIL à 5 N au-delà d'environ Ø1,5, [source](../L10-tour-fraiseuse/serrage-tournage.md)) |
| T2-b 45° : angle | **non fixée** (degrés) | angle Bp ?, foret ?, fluage ?, vibrations ? | non calculable | non calculable | BLOCKED |
| T2-b : Ø, position, profondeur | **non fixée** | comme radial, plus angle Bp ? | 14-253 | 24-707 | BLOCKED |
| Coaxialité (même serrage ; reprise), perpendicularité | **non fixée** | roulements, thermique, flèche ou géométrie, reprise | 30-354 | 52-696 | BLOCKED |

Si ±0,05 s'appliquait aux cotes non fixées (hypothèse, pas un verdict) : sans passe, FAIL pour le diamètre
d'épaulement, la distance et l'angle des méplats, les positions de perçage et les deux coaxialités ; avec passe, FAIL L1
pour la seule coaxialité après reprise (plancher 55 µm > 40). L2 : mêmes FAIL sans passe ; la coaxialité après reprise
devient BLOCKED avec passe. Le détail est imprimé par le code.

Les diamètres échouent même en L2 sans passe (plancher 116 > 90), et la flèche basse seule (90 µm au diamètre) dépasse
L1. Les longueurs : quadratique basse 37 < 40 mais pire cas bas 92 > 50 ; leur sort dépend de l'indépendance et des
inconnus.

## Métrologie à prévoir (proposition, NOT RUN)

Le plan de la [revue L10](../L10-tour-fraiseuse/budget-erreur.md) reste la base. À figer avant tout essai autorisé :
10 répétitions par axe, 5 positions, deux sens d'approche (réversion séparée de la dispersion) ; 10 reposes de l'outil ;
faux-rond relevé broche et pièce serrée, séparément ; 3 pièces par témoin, chaque cote mesurée 3 fois en 2 sections et 2
azimuts ; étalon ou cale témoin avant et après, à température relevée. CSV brut : pièce, cote, révision, instrument,
étalonnage, température, réglage, sens, consigne, position affichée **et** mesure physique (colonnes distinctes), unité.
Les pièces corrigées par passe d'essai et les pièces jugées doivent être distinctes.

## Pièces témoins horlogère et RC

docs/11 a déjà T1 (horlogerie) et T2 (RC) : aucune pièce n'est ajoutée ici.

## Questions au mainteneur

1. ±0,05 s'applique-t-il à la cote écrite (Ø25 = 24,95 à 25,05, lecture L1) ou à la position de l'outil (diamètre ±0,10) ?
2. Quelles cotes sont fonctionnelles, et quelle tolérance pour épaulement, méplats, perçages, angle, coaxialité et
   perpendicularité ? Il manque aussi leurs nominaux (liste de docs/11).
3. La correction par passes d'essai mesurées, pièce par pièce, est-elle admise (instrument requis) ?

## Limites

Fourchettes non mesurées et non relues indépendamment ; flèche issue de poses témoins en simulation L10 ; termes appliqués
à parts égales à plusieurs directions sans projection géométrique (conservatif ou non selon la cote) ; aucune extrapolation
à une machine physique ; aucune conclusion de sécurité.
