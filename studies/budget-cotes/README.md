# Budget d'erreur par cote (pièces témoins)

Date : 2026-12-30, version corrigée après [revue](revue.md). Chaîne série L10. Entrées : [docs/11](../../docs/11-pieces-temoins.md),
[budget L10](../L10-tour-fraiseuse/budget-erreur.md), [conventions et hypothèses de jeu](../conventions/README.md),
[interfaces](../../cad/modules/interfaces.py). Suite : [exigences progressives](exigences-progressives.md),
[module métrologie](../modules/metrologie/README.md).

```
python3 -B budget.py            # code 0 = table complète, PAS une acceptation ; 2 = contrôle en échec
python3 -B budget.py --strict   # code 1 tant qu'une cote n'est pas PASS (cas actuel)
python3 -B budget.py --detail   # chaque terme avant et après correction ; copie : sortie.txt
python3 -B budget.py --ecartes  # exclusions et justifications
python3 -B budget.py --empreinte ; python3 -B budget.py --autotest
```

**Verdict : aucune cote PASS. Diamètres et longueurs totales : FAIL sans correction ; après correction, FAIL si les jeux restent
libres, BLOCKED s'ils sont tenus (inconnus restants). L10 ne prévoit pas les efforts qui les tiendraient. Précision
physique : NOT RUN.** Tout est calculé ou simulé sur hypothèses. ±0,05 mm porte sur la cote finie écrite (Ø25 = 24,95 à 25,05).

## Contrôles
| Fichier | Rôle | Échec si |
|---|---|---|
| [couples.csv](couples.csv) | 22 cotes × 33 termes : `chiffre`, `inconnu` ou `exclu`, avec raison | ligne absente, raison vide, générique ou commune à deux termes |
| [liaisons.csv](liaisons.csv) | termes de chaque liaison et de chaque axe ; la liste est **extraite** des deux modèles d'architecture et de `interfaces.py` | liaison, courroie ou axe du dépôt sans ligne, sans terme ni raison ; ligne sans source |
| [composants.csv](composants.csv) | autres composants : thermique, outil, pièce, instrument | un terme disparaît, même retiré partout ailleurs ; composant introuvable |
| [matrice.csv](matrice.csv) | termes qu'une opération ne peut pas exclure | exclusion interdite |
| [termes.csv](termes.csv) | classes permises, bornes physiques en µm | terme variable déclaré répétable ; valeur en mm ou en nm |
| `exclusions.empreinte` | empreinte des exclusions | exclusion modifiée sans relecture |

L'autotest injecte chaque défaut. Limites : une erreur d'unité est vue à un facteur 1000, pas à un facteur 2 ; matrice, bornes et
couples ont le même auteur. Les liaisons sont lues dans les appels des modèles : une liaison absente des modèles **et** des axes
(accouplement de vis, glissement d'un assemblage) reste invisible. **L'empreinte est posée par l'auteur : aucune relecture indépendante des 306 exclusions n'est
enregistrée.** Le relecteur met à jour la ligne `statut`.

## Règles
- µm, demi-largeur, sur la cote : effet radial × 2 sur un diamètre. Angle : µm sur 10 mm (50 µm = 0,29°).
- Q : racine de la somme des carrés des demi-largeurs, indépendance supposée et non démontrée ; **ce n'est pas un intervalle de
  confiance**. P : somme, pire cas. Valeur centrale sans source : moyenne géométrique, simple convention.
- L'incertitude élargie U (k = 2) entre dans Q et P comme une demi-largeur. Pour une loi rectangulaire la demi-largeur vaut
  1,73 u, et U vaut 2 u : majorant de 15 %.
- FAIL : Q des valeurs **basses** au-delà de ±50, U comptée une fois. PASS : aucun inconnu et P des valeurs hautes ≤ 50 − U haute.
- **Deux tirages après correction** : la cote lue contient l'aléa de la passe A, la pièce finie celui de la passe B. Les termes
  variables et les jeux libres comptent donc deux fois (`passe`, `suivante`, face dressée). Comptés une fois : flèche, thermique et pas,
  dont le résidu est déjà un écart entre les deux passes ; dégauchissage, lu avant la coupe. Majorant pour usure et serrage.

## Classement et effet de la correction

| Classe | Termes | Raison mécanique | Reste après correction |
|---|---|---|---|
| Répétable | gravité, rayon et faux-rond de fraise, hauteur de pointe, origine sur une même pose | outil non démonté | 0 |
| Partielle | géométrie | l'écart moyen se corrige, pas la pente | pente × longueur : 3,8 à 9,4 µm sur 15 mm, 6,3 à 15,6 sur 25 |
| Partielle | flèche | se répète à profondeur égale | variation d'effort de 10, 20, 30 % (H) |
| Partielle | thermique machine ; pièce | dérive lente ; pièce tiède | 10 µm/K × 0,2, 0,5, 2 K (H) ; 1 à 5 K |
| Partielle | pas de vis | petite course | un demi-pas moteur, 5 µm au plus |
| Conditionnelle | 10 jeux | répétable si plaqué toujours du même côté | 0 si tenu, **deux fois tout le jeu** sinon |
| Réglable | reprise en mandrin | 4 mors ou dégauchissage | 10, 20, 40 µm (diamétral, H) |
| Variable | reprise de contact, usure, serrage, bavure, fluage, vibrations, foret, assise de reprise | change d'une passe à l'autre | deux tirages, ou inconnu |
| Apportée | U ; plus petite passe (2, 5, 20 µm au rayon, H) | la correction elle-même | tout |

Un trou percé se corrige sur la **pièce suivante** ; l'outil est alors reposé, et l'origine doit être refaite. Les longueurs 15 et 25
ont une face cachée par l'appui : elles ne se mesurent que pièce démontée, et l'assise de la remise en place reste **inconnue**.

La position d'un perçage se juge dans le plan : chaque terme est pris dans sa pire direction, X ou Y (majorant).

## Résultats (µm, central Q / P ; extrêmes et détail dans [sortie.txt](sortie.txt))

| Cote | Sans correction | Corrigée, jeux tenus | Corrigée, jeux libres | Verdict sans / tenus / libres |
|---|---|---|---|---|
| Ø25, Ø30, Ø épaulement | 426 / 1287 | 36-37 / 126-130 | 548 / 1820 | FAIL / BLOCKED / FAIL |
| Alésages Ø6, Ø8 | 428 / 1294 | 38-39 / 129-133 | 548 / 1822 | FAIL / BLOCKED / FAIL |
| Longueurs 15, 25 | 126 / 410 | 19-20 / 67-69, plus l'assise inconnue | 145 / 521 | FAIL / BLOCKED / FAIL |
| Méplat : distance à l'axe | 134 / 464 | 20 / 71 | 152 / 588 | FAIL / BLOCKED / FAIL |
| Méplat : longueur | 214 / 684 | 21 / 72 | 271 / 922 | FAIL / BLOCKED / FAIL |
| Méplat : position angulaire | 165 / 602 | 23 / 69 | 183 / 740 | FAIL / BLOCKED / FAIL |
| Perçages : position | 232 / 796 | 26 / 77 | 295 / 1164 | FAIL / BLOCKED / FAIL |
| Coaxialité, même serrage (diamétrale) | 79 / 102 | 14 / 24 | 79 / 102 | BLOCKED |
| Coaxialité après reprise (diamétrale) | 106 / 172 | 26 / 51 | 106 / 179 | FAIL / BLOCKED / FAIL |
| Perpendicularité sur 30 mm | 68 / 149 | 14 / 43 | 92 / 254 | BLOCKED |

Le verdict montré suppose ±50 µm ; les cotes sans tolérance fixée restent BLOCKED. Rayon de raccord, diamètres percés et angle :
BLOCKED (bec, foret, indexage inconnus).

1. **Tenir les jeux passe avant tout** : jeux libres, la correction n'apporte rien. Au diamètre, central : **courroie Bo 308**, écrou 150, patins 111,
   courroie Bp 96, broche pièce 78, paliers de vis 56, Bo 37, Bp 10.
2. Jeux tenus, un diamètre laisse surtout : variation de flèche 21 ; dérive, passe minimale et reprise de contact, 10 chacune, la dernière deux fois.
3. Même tenus, le pire cas (126 à 133) dépasse 50 : l'acceptation dépend de l'indépendance des termes, à montrer par essais répétés.

## Efforts de maintien : sans eux, aucun jeu n'est annoncé tenu
Statique, 5 N, sans choc ; calcul `chaine.maintien()`. Aucun n'est mesuré ; à dépasser avec une marge à fixer.

| Jeu | Effort à dépasser |
|---|---|
| Écrou et paliers de vis, X et Y | 9 N permanents (6,2 à 13), 5 N plus le frottement des guidages |
| Idem, Z | même effort, par le poids : 18 N selon le [module guidages](../modules/guidages-transmissions/README.md) |
| Patins X / Y / Z | précharge de 7,6 / 10 / 4,3 N par patin ; le poids ne suffit pas (soulèvement dès 1,1 N, même module) |
| Broche pièce | 21,9 N radiaux à l'avant, 16,9 N à l'arrière ; 5 N axiaux |
| Paliers Bp | 3,2 N radiaux par palier ; 5 N axiaux |
| Paliers Bo | 11,8 N radiaux à l'avant ; 5 N axiaux |
| Courroie Bp | frein ou goupille : 0,88 N·m, dont 0,73 de balourd ; serré après une approche du même côté |
| Courroie Bo | frein ou goupille : 0,61 N·m, dont 0,21 de balourd ; idem |
| Broche outil | 10,7 N radiaux à l'avant ; 5 N axiaux |
| Courroie C | frein 0,075 N·m à r = 15, soit 3,9 N au primitif, serré après une approche du même côté |

Le module guidages garde le jeu résiduel d'un frein ou d'une goupille **inconnu et bloqué** (ses essais T4 et T5) : la colonne « jeux
tenus » le suppose nul. C'est la condition la plus lourde du budget.

## Hypothèses à suivre
- **Courroies de Bp et Bo** : jeu commun de 0,10 mm au rayon mené de 26 mm, lu dans le module guidages. Bo est à 80 mm du bec, donc
  ±154 µm suivant X ; Bp à 25 mm de la face, ±48 µm. Oubliées par les versions précédentes. Jeux libres, Ø25 : 531 µm avec Bo seule, 548 avec Bp.
- **Jeux** : importés de [hypotheses.py](../conventions/hypotheses.py), rien n'est recopié. L'écrou passe de 0,02 à 0,15 mm
  central : c'est la première cause de la hausse des chiffres. Paliers de vis : 688, bille 2,0 mm (H, à sourcer), jeu axial de
  0,056 mm. L'ancien `comparaison-architectures/modele.py` garde ses valeurs : ne plus en tirer de jeu.
- **Origine d'outil** : paramètre `ORIGINE`. Non refaite : 6 / 41 / 138 µm, enveloppe de TPO-1 et TPO-5 lue dans le
  [module tête](../modules/tete-porte-outil/README.md). Refaite : 5 / 12 / 35 µm,
  incertitude de MET-3, principe lui-même BLOCKED. Elle ne compte après correction que si l'outil est reposé.
- **Reprise** : 50 à 100 µm est le faux-rond total. L'excentration en est la moitié, 25 à 50 µm, et la coaxialité diamétrale vaut deux fois
  l'excentration, donc 50 à 100 µm : le terme est cohérent, sans facteur supplémentaire. Le module porte-pièce donne l'excentration.

> **Reste non validé** : valeurs d'entrée, justifications d'exclusion, résidus et indépendance des termes. Cette version corrigée
> n'a pas été relue.

## Limites
Flèches de deux simulations (L10 ; comparaison, variante A, pour les directions latérales du fraisage). 5 N non mesuré. Corps rigides
pour les jeux. Chaîne L10 seulement : une autre architecture ou un module retenu demande ses propres bras.
