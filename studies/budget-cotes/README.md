# Budget d'erreur par cote (pièces témoins)

Date : 2026-12-30. Chaîne série L10. Entrées : [docs/11](../../docs/11-pieces-temoins.md),
[budget L10](../L10-tour-fraiseuse/budget-erreur.md), [conventions de jeu](../conventions/README.md),
[interfaces](../../cad/modules/interfaces.py). Suite : [exigences progressives](exigences-progressives.md),
[module métrologie](../modules/metrologie/README.md).

```
python3 -B budget.py            # code 0 = table complète, PAS une acceptation ; 2 = couple manquant ou injustifié
python3 -B budget.py --strict   # code 1 tant qu'une cote n'est pas PASS (cas actuel)
python3 -B budget.py --detail   # chaque terme avant et après correction ; copie : sortie.txt
python3 -B budget.py --ecartes  # exclusions et justifications
python3 -B budget.py --autotest # défauts injectés
```

**Verdict : aucune cote PASS. Diamètres : FAIL sans correction ; après correction, FAIL si les jeux restent libres,
BLOCKED s'ils sont tenus (fluage et vibrations inconnus). Précision physique : NOT RUN.** Tout est calculé ou simulé sur
hypothèses ; un FAIL l'est donc sous ces hypothèses. ±0,05 mm porte sur la cote finie écrite (Ø25 = 24,95 à 25,05).

## Fichiers et contrôle de complétude
- [couples.csv](couples.csv) : 22 cotes × 31 termes = 682 lignes, chacune `chiffre`, `inconnu` ou `exclu`, avec sa raison.
  Le code ne remplit rien. Échec si une ligne manque, si un terme est ajouté sans ses 22 lignes, si une justification est
  vide, générique, ou commune à deux termes. Autotest : `roul` jamais écrit, puis chaque couple retiré un à un.
- [chaine.py](chaine.py) : jeux par direction, avec `jeux.py` et les bras de `interfaces.py`.
- Limite : le contrôle prouve qu'une raison est écrite, pas qu'elle est juste. Les cotes de même opération partagent la
  même raison. **Les 287 exclusions n'ont pas été relues indépendamment.**

## Règles
- µm, demi-largeur, sur la cote : effet radial × 2 sur un diamètre. Angle : µm sur 10 mm (50 µm = 0,29°).
- Q quadratique (indépendance non démontrée), P pire cas. Valeur centrale sans source : moyenne géométrique, convention.
- FAIL : Q des valeurs **basses** au-delà de ±50, U comptée une fois. PASS : aucun inconnu et P des valeurs hautes ≤ 50 − U haute.
- L'incertitude U vient du module métrologie, par type de cote ; elle remplace les 10 et 25 µm posés auparavant.
- Un inconnu reste bloquant, sauf une constante figée pendant toute la correction (assise axiale, pointe du foret) :
  sa valeur s'élimine sans être connue.

## Classement et effet de la correction

| Classe | Termes | Raison mécanique | Reste après correction |
|---|---|---|---|
| Répétable | géométrie, gravité, origine, rayon de fraise, faux-rond de fraise, hauteur de pointe | même pose, outil non démonté | 0 |
| Partielle | flèche | se répète à profondeur égale | variation d'effort de 10, 20, 30 % (H) |
| Partielle | thermique machine | dérive lente | 10 µm/K × 0,2, 0,5, 2 K entre mesure et passe (H) |
| Partielle | pas de vis ; thermique pièce | petite course ; pièce encore tiède | un demi-pas moteur (5 µm au plus) ; 1 à 5 K |
| Conditionnelle | 8 jeux | répétable si plaqué toujours du même côté | 0 si tenu, **tout le jeu** sinon |
| Réglable | reprise en mandrin | seulement avec 4 mors ou dégauchissage | 10, 20, 40 µm (diamétral, H) |
| Variable | reprise de contact, usure, serrage, bavure, fluage, vibrations, foret | change d'une passe à l'autre | tout |
| Apportée | U ; plus petite passe (2, 5, 20 µm au rayon, H) | la correction elle-même | tout |

Un trou percé ne se corrige pas par une passe : position et angle se corrigent sur la **pièce suivante** (`suivante`),
le diamètre percé et la coaxialité au même serrage ne se corrigent pas (`aucune`).

## Résultats (µm, central Q / P ; extrêmes et détail dans [sortie.txt](sortie.txt))

| Cote | Sans correction | Corrigée, jeux tenus | Corrigée, jeux libres | Verdict sans / tenus / libres |
|---|---|---|---|---|
| Ø25, Ø30, Ø épaulement | 232 / 739 | 32 / 88 | 166 / 422 | FAIL / BLOCKED / FAIL |
| Alésages Ø6, Ø8 | 237 / 747 | 33 / 90 | 166 / 424 | FAIL / BLOCKED / FAIL |
| Longueurs 15, 25 | 95 / 309 | 14 / 41 | 70 / 185 | FAIL / BLOCKED / BLOCKED |
| Méplat : distance à l'axe | 106 / 363 | 16 / 45 | 77 / 221 | FAIL / BLOCKED / BLOCKED |
| Méplat : longueur | 123 / 429 | 18 / 50 | 87 / 239 | FAIL / BLOCKED / BLOCKED |
| Méplat : position angulaire | 146 / 530 | 19 / 47 | 110 / 329 | FAIL / BLOCKED / FAIL |
| Perçages : position (pièce suivante) | 147 / 521 | 18 / 39 | 111 / 326 | FAIL / BLOCKED / FAIL |
| Coaxialité, même serrage (diamétrale) | 79 / 102 | 14 / 24 | 79 / 102 | BLOCKED |
| Coaxialité après reprise (diamétrale) | 106 / 172 | 26 / 51 | 106 / 179 | FAIL / BLOCKED / FAIL |
| Perpendicularité sur 30 mm | 61 / 120 | 11 / 26 | 58 / 103 | BLOCKED |

Longueurs, sans correction : FAIL de justesse (Q bas 50,1 pour une limite de 46,4). Les cotes sans tolérance
fixée restent BLOCKED ; le verdict montré suppose ±50 µm. Rayon de raccord, diamètres percés et angle : BLOCKED (bec, foret, indexage inconnus).

1. **Tenir les jeux passe avant tout.** Sans cela, la correction ne sauve pas les diamètres. Au diamètre, central : patins
   111, paliers axiaux de vis 79, broche pièce 78, Bo 37, vis 20.
2. Jeux tenus, un diamètre laisse surtout : variation de flèche 21, puis reprise de contact, dérive et passe minimale (10 chacun).
3. Même tenus, le pire cas central d'un diamètre (88) dépasse 50 : l'acceptation dépend de l'indépendance des termes.

**Conditions à démontrer** (statique, 5 N, sans frottement ; `chaine.py`) : charge radiale ≥ 21,9 N sur le palier avant de
la broche pièce, 16,9 N à l'arrière ; 11,8 N sur Bo ; 10,7 N sur la broche outil ; ensemble Z > 0,51 kg. Pour les patins, il
faudrait 3,1 kg centrés en X et 4,1 kg en Y ; le [module guidages](../modules/guidages-transmissions/README.md) calcule un
soulèvement dès 2,7 et 1,1 N : le poids ne suffit pas, il faut une précharge. En fraisage l'effort alterne ; l'approche
unidirectionnelle seule ne suffit pas.

## Jeux : mêmes hypothèses que la comparaison, écarts expliqués
`JEUX` (jeu total) est égal à celui de [modele.py](../comparaison-architectures/modele.py) ; toute divergence sans raison
fait échouer le contrôle. Quatre différences de traitement :
- **Demi-largeur ici, jeu total en ± là-bas** : diviser par deux ses résultats. Broche pièce : 38,8 µm, pas 81.
- **Jeu axial** tiré du jeu radial (`axial_depuis_radial`, billes 3,969 et 4,762 mm, H) pour les faces et le sens des axes :
  39,5 µm au lieu de 5 pour un 6806. L'ancien modèle prend le jeu radial.
- **Paliers de vis (608)** : terme `pvis`, absent de l'ancien modèle et oublié dans la première version de ce budget.
- Rotules : tripodes seulement, exclues.

Hors axial et `pvis`, la somme suivant X vaut 128 µm ici contre 122 (243/2) dans l'ancien modèle : cohérent à 5 %. L'ancien
terme « courroie » 26-130 µm devient 20-98 : même jeu supposé, mais rayon de poulie 19,1 mm des interfaces.

## Points de la revue
| Constat | Suite |
|---|---|
| Complétude vide | corrigé, autotests ci-dessus |
| Jeux incompatibles, « non corrigeable » non justifié | corrigé : convention unique, classe conditionnelle, deux colonnes |
| `geo` absent de l'angle à 45° | ajouté : 20 à 50 µm au bras de 80 mm, soit 2,5 à 6,3 µm sur 10 mm |
| `th_p` absent des méplats et positions | ajouté, borné par la taille de la pièce : 3,5 à 5,8 µm au plus |
| Hauteur de pointe doublée | second ordre : 0,2 µm sur Ø25 et 0,8 µm sur Ø6 pour 0,05 mm ; 13 µm sur Ø6 pour 0,20 mm |
| Flèche axiale « inconnue » | elle était publiée : `sortie_raideur.txt`, 9 / 15 / 31 µm |
| Lecture L2 | retirée (décision du mainteneur) |

> **Reste non validé** : valeurs d'entrée, justifications d'exclusion, hypothèses de résidu et indépendance des termes.
> Aucune revue indépendante de cette version.

## Limites
Flèches de deux simulations différentes (L10 ; comparaison, variante A, pour les directions latérales du fraisage). Effort
de 5 N, non mesuré. Corps rigides pour les jeux. Épaulement : les écarts communs aux deux faces ne sont pas déduits
(majorant). Chaîne L10 seulement : une autre architecture demande ses propres bras.
