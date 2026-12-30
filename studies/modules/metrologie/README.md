# Module métrologie : mesurer et corriger

Date : 2026-12-30. Calcul : [modele.py](modele.py) ; tableau : [solutions.csv](solutions.csv) ; format :
[FORMAT](../FORMAT.md). **Calculé sur hypothèses, aucun instrument, aucune fiche, aucune mesure.** Budget associé :
[budget par cote](../../budget-cotes/README.md).

```
python3 -B modele.py ; python3 -B modele.py --autotest    # code 1 si solutions.csv ne suit plus le calcul
```

**Verdict : pied à coulisse seul ÉCARTÉ pour accepter ±0,05. MET-1 (cotes) et MET-2 (coaxialité, faces, longueurs entre faces visibles) :
candidats pour corriger ; MET-5 : contrôle final. MET-3 : BLOCKED. Performance réelle : NOT RUN.**

## Incertitude élargie U (k = 2), µm, bas / central / haut
Critère de docs/11 : U ≤ 25 µm, quart de la largeur de ±50. Un tiret : le principe n'accède pas à cette cote.

| Principe | Ø ext. 25-30 | Alésage 6-8 | Longueur visible / totale | Méplat | Position | Coaxialité | Perpendicularité |
|---|---|---|---|---|---|---|---|
| **MET-0** pied à coulisse | 27 / **41** / 71 | 28 / **47** / 95 | 26 / **41** / 71 | 30 / **46** / 80 | - | - | - |
| **MET-1** micromètre, piges ; pièce au mandrin | 4 / 7 / 15 | 6 / 9 / 17 | - ; totale, démontée : 4 / 8 / 17 | 4 / 8 / 16 | - | - | - |
| **MET-2** comparateur fixe et étalon | 6 / 14 / 36 | - | 4 / 8 / 22 ; totale : **INCONNU** | - | - | 3 / 7 / 18 | 3 / 7 / 18 |
| **MET-3** contact électrique et étalon | 10 / 24 / 70 | - | 5 / 12 / 35 | 5 / 12 / 35 | - | - | - |
| **MET-4** broche étalon, comparateur dans la tête | - | - | - | - | 4 / 9 / 25 | 3 / 8 / 20 | - |
| **MET-5** marbre, V, cales, barre sinus | - | - | - | 3 / 8 / 17 | 4 / 9 / 19 | 3 / 8 / 18 | 3 / 7 / 15 |

**Longueurs 15 et 25** : une face est cachée par l'appui. MET-2 lirait la face libre depuis la butée, donc l'assise, jamais mesurée, en plus de la
pièce : U non calculable tant qu'aucune mesure face à face pièce serrée n'est définie. MET-1 mesure pièce démontée ; la correction
demande alors une remise en place, dont l'assise est un inconnu du budget.

Angle à 45° : MET-5 seul, 6 / 12 / 23 µm sur 10 mm (central 0,07°), dominé par le jeu de la pige dans le trou. U est calculée par
u² = Σ(aᵢ/√3)² + Σsᵢ² ; chaque composante est dans `modele.py`.
Dans le budget, U entre comme une demi-largeur (majorant de 15 % pour une loi rectangulaire) ; ce mélange est une convention.

## Pourquoi le pied à coulisse ne suffit pas
Hypothèses centrales : erreur maximale ±30 µm, lecture 0,01 mm, répétabilité 10 µm, zéro ±5 µm.
u = √((30/√3)² + (5/√3)² + 10² + (5/√3)²) = 20,4 µm, donc U = 41 µm, soit 1,6 fois le critère.
- **Accepter** : il ne resterait que 50 − 41 = 9 µm d'écart lisible sur Ø25, et 3 µm sur l'alésage Ø6 (les becs plats de
  0,5 mm y ajoutent jusqu'à 21 µm). Le reste calculé après correction est de 36 à 39 µm, même avec un micromètre.
- **Corriger** : la passe vise la cote lue. Avec ce pied, le reste d'un diamètre passe de 36 à 54 µm (quadratique, central).
- Même les hypothèses basses donnent 27 µm : l'écart au critère est alors mince, une fiche et un étalonnage pourraient
  le discuter, mais la valeur centrale ne passe pas. Il reste utile pour bruts, impressions et contrôles grossiers.

## Choix par fonction (à décider par le coordinateur)
1. **Diamètres, alésages, méplats : MET-1.** Pièce jamais démontée, donc origine conservée et répétables éliminés. Ø25 tombe
   à la limite de deux micromètres : prévoir un étalon de 25.
2. **Épaulement, coaxialité, voile : MET-2.** Zéro sur cale de même cote, course de lecture ≤ 0,1 mm. Le comparateur lit aussi
   le jeu de la broche : jusqu'à ±39 µm s'il n'est pas tenu. Précharger ou charger toujours du même côté.
3. **Réception : MET-5**, instrument différent de celui de la correction : une erreur commune aux deux resterait invisible.
4. MET-4 sépare les défauts de la machine de ceux de la pièce : à faire avant toute coupe, sur maquette.
5. MET-3 donne l'origine de l'outil, jeux compris, mais dans un seul sens d'approche ; un diamètre exige un étalon.
   La pièce touche le bâti par les roulements : isolation à étudier, revue électrique obligatoire.

## Cycle mesure et correction (procédure proposée, coupe soumise aux portes G4 à G6)
1. Ébauche, puis passe A de même profondeur que la future passe finale (la flèche ne se répète qu'à profondeur égale).
2. Arrêt complet et énergies isolées **avant** d'approcher un instrument ; nettoyer, ébavurer, attendre moins de 2 K d'écart.
3. Mesurer 3 fois en 2 sections et 2 azimuts ; contrôler l'étalon avant et après.
4. Corriger la consigne de l'écart moyen ; approche du même côté ; la passe doit dépasser l'épaisseur minimale enlevable.
5. Passe B, nouvelle mesure. Si l'écart change de signe entre deux pièces, le terme est variable : arrêter de corriger.

Noter en colonnes séparées **position affichée** et **mesure physique**, avec pièce, cote, révision, instrument, étalonnage, température,
sens d'approche, effort, unité, opérateur. CSV brut conservé, valeurs aberrantes comprises.

## Essais non motorisés proposés (à valider, NOT RUN)

| ID | Essai | Tranche |
|---|---|---|
| M1 | Même étalon Ø25, 10 lectures, 2 opérateurs, chaque instrument | répétabilité ; confirme ou non le rejet du pied |
| M2 | Broche pièce : 0, +5, 0, −5, 0 N, 3 cycles, radial puis axial, à deux hauteurs | jeu réel, plaqué ou non, bras de levier |
| M3 | Même boucle au bec, puis sur chaque vis | patins et paliers de vis |
| M4 | 10 retours à une position, dans les deux sens ; inversion et dispersion séparées | reprise de contact (H : 5 µm) |
| M5 | Étalon remis au mandrin 10 fois, sans puis avec dégauchissage | reprise (H : 50 à 100, puis 20 µm) |
| M6 | Comparateur laissé 1 h, puis une nuit, sous charge constante, température relevée | fluage et dérive |
| M7 | Pièce posée 10 fois sur la butée : hauteur de la face libre, cale de référence, avant et après serrage | assise de reprise, longueurs 15 et 25 |

## Interfaces à demander à la CAO
Trois références aujourd'hui « non définies » : une face métallique sur l'embase pour le support de comparateur ; face et alésage du nez de
broche pour la pièce ; une touche fixe pour la pointe d'outil. Accès du micromètre autour de la pièce à contrôler. Support imprimé, références
et touches métalliques. Besoins existants : B090 à B096, B098, B100, B102. À créer : tige étalon, solution de
dégauchissage (4 mors).

## Limites
Toutes les composantes sont des ordres de grandeur supposés, à remplacer par fiches et essai M1. Composantes supposées indépendantes. La
circularité de la pièce n'est vue ni par le micromètre ni par les piges. `jeu_total` et `raideur` sont `SANS_OBJET` quand la boucle de la
machine n'est pas dans la mesure. Coûts `INCONNU` : aucune fiche ouverte.
