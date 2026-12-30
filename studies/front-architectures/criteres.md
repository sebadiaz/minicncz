# Front des architectures : critères écrits avant calcul

Date : 2026-12-30, avant toute exécution de `front.py`. Toute modification ultérieure est datée en bas.
Reprend sans les modifier le solveur et les poses de la [comparaison équitable](../comparaison-equitable/README.md).
Tout est calcul ou simulation sur hypothèses ; rien n'est mesuré.

## Variantes et budget de recherche
Neuf variantes, **40 géométries évaluées chacune** : la référence publiée, 23 tirées au hasard dans des bornes écrites dans `front.py`
(hypercube latin, même graine), puis 16 autour des trois meilleures faisables. Une géométrie éliminée compte dans les 40.
Le volume utile est calculé pour les six faisables les plus précises de chaque variante ; deux dessins au plus entrent au front : le plus précis et celui
de plus grand volume. Une variante est sur le front si l'un des deux y est.

| | Principe | Axes motorisés | Niveau |
|---|---|---|---|
| A à E | série, inchangées dans leur principe | 6 | 2 |
| J, K | double tripode, petite (rayon 45 à 58) et grande plateforme (58 à 71,5) | 9 | 2 |
| M | **hybride** : pièce dans le berceau Bp en série sur tables X et Y ; outil sur un tripode fixe, qui donne Z et l'inclinaison | 7 | 2 |
| R | **repli** : A dont le module Bo est remplacé par un bras fixe boulonné aux mêmes faces ; Bp indexé à la main | 4 | 1 |

**Pourquoi M dans ce sens.** Le mandrin, sa broche et son moteur sont les organes les plus encombrants ; le berceau les incline déjà de 0 à 90°.
L'outil est léger et n'a besoin que d'une petite inclinaison : c'est là que le tripode sollicite le moins ses rotules. L'axe Z disparaît.

**Évolution de R.** Même colonne, même berceau, mêmes interfaces : (1) outil à 0°, Bp à 0, 45, 90° ; (2) cales de tête ±30°, donc les deux
côtés inclinables, à la main ; (3) moteur et courroie sur Bp ; (4) module Bo de A à la place du bras. R devient alors A.

**Niveau 1** : orientations indexées à la main. **Niveau 2** : orientation motorisée et indépendante de la pièce et de l'outil (REQ-02).
R ne peut donc éliminer aucune variante de niveau 2 : il n'offre pas la même fonction.

## Identique pour toutes
5 N en boucle fermée ; 22 poses T2, T2-b et orientations ; membres droits en tube aluminium (classe HYB), gabarit extérieur des membres
≤ 765 cm³ (réduction homothétique au besoin), matière réelle publiée ; mandrin Ø50, cartouche Ø40, deux moteurs déportés ; mêmes raideurs et
jeux, lus dans `modules.csv` ; courses communes X 100, Y 50, Z 60 mm, centrées sur le besoin.

## Contraintes éliminatoires, dans cet ordre
1. **Pièce imprimée > 140 mm** : plateforme de tripode (10 mm autour des rotules, convention L3), plateaux (entraxe des vis + 8 mm), table X (largeur des montants). Les bases de
   tripode, plus grandes pour toutes les géométries, sont supposées en trois secteurs : exception publiée, joint non modélisé.
2. **Pose inaccessible** : jambe trop courte, ou conditionnement de la jacobienne complète (longueur caractéristique = rayon) > 100.
3. **Rotule hors débattement** : aucune fiche dans le dépôt. Limite de travail **40° de demi-cône** (demandée au backlog, hypothèse) ;
   le front est recalculé à 30 et à 15°.
4. **Collision** entre volumes simples, sur les poses T2, T2-b, T1 et tous les 15° de -30 à 90°. Contact outil-pièce exclu.

## Les cinq critères du front
| Critère | Mesure exacte | Sens |
|---|---|---|
| Précision | flèche de la pire pose, plus jeu résiduel **tenu** en pire cas, µm, niveau central ; jeu **libre** publié et front refait avec lui | bas |
| Coût | nombre d'articles par famille : moteurs, rails, patins, vis, roulements (6806 et petits), rotules, courroies. **Coût en euros : INCONNU** | bas |
| Fabricabilité | nombre de pièces spécifiques : tubes coupés et pièces imprimées, comptées sur le modèle | bas |
| Complexité | axes motorisés **et** liaisons à jeu dans la boucle : les deux doivent être inférieurs ou égaux | bas |
| Volume utile | points d'une grille de 10 mm (x ±40, y ±20, z 0 à 40 depuis le mandrin) atteints sans collision à 0, 45 **et** 90°, en cm³ ; écart ≤ 10 % = égalité | haut |

**Coût, règle sans prix.** X n'est pas plus cher que Y si X n'a plus d'articles dans aucune famille ; un excédent est toléré s'il est couvert,
un pour un, par un article de Y supposé au moins aussi cher : une courroie avec poulies par un moteur, un 6806 par un patin (hypothèses à
confirmer par fiches). Le résultat sans cette tolérance est publié.

## Dominance et robustesse
- X domine Y si X est au moins aussi bon sur les **cinq** critères, strictement meilleur sur un, et de niveau supérieur ou égal.
- 100 tirages : raideurs log-uniformes entre bas et haut, communes à toutes ; jeux tenus de même ; volume pris parmi trois encombrements
  (outil et mandrin à 90, 100, 115 %) ; coût remplacé par des poids relatifs tirés de 1 à 10 par famille (**ni prix, ni euros**).
- **Éliminée** : dominée au nominal et par la même variante dans ≥ 95 % des tirages. **Fragile** : dominée au nominal ou dans ≥ 50 %, sans atteindre 95 %. Sinon **sur le front**.
- Aucun choix n'est fait ici : recommandation seulement ; l'architecture reste BLOCKED tant que la donnée décisive manque.

## Contrôles
Côté pièce de M identique à celui de D (déplacement) ; jambes identiques à celles de J (énergie) ; collision connue détectée (outil enfoncé de 40 mm ;
broche Ø52 traversant la plateforme, étude L5) et absence de fausse alerte ; distance de deux capsules contre formule. Un échec rend un code non nul.

## Modifications datées
**2026-12-30, après le contrôle des neuf dessins de référence, avant tout balayage.** Aucun seuil, critère ou budget changé.
- Deux cotes écrites en dur dans les modèles importés empêchaient toute solution : hauteur du joug du berceau d'outil (B, D, E) et
  largeur et recul du portique (J, K). Elles deviennent libres, dans les mêmes conditions que les autres.
- Pivot Bp cherché 18 mm plus haut pour C, D, E, M, dont la table X est 18 mm plus haute (table Y dessous).
- `dy` (écart des bras et montants) limité à ≤ 0 : au-delà la table X dépasse 140 mm.
