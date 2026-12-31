# Bilan de faisabilité structurelle (L10 figée, non validée)

Modèle : [modele.py](modele.py) (ressorts en série, moins de 1 s), sortie `sortie_modele.txt`. Entrées en cache :
`souplesses_l10.json`, produit par [extraire.py](extraire.py) ; revue : [revue.md](revue.md).
Statuts : [E] exigence, [H] hypothèse, [C] calcul sur hypothèses, [S] source du dépôt. **Aucune mesure.**

**Verdict. C8 (15 µm sous 5 N) : FAIL en simulation pour L10. Pour les variantes : 15 µm non atteint sous les
facteurs posés, et NOT RUN comme architectures (non dessinées, non simulées). Précision physique : NOT RUN.
Résistance, fatigue, fluage, sécurité : non évalués.**

L10 n'a pas conservé ses matrices de souplesse : `extraire.py` **relance CalculiX** (4 min, un fil), sans écrire dans
L1–L10. `modele.py` reproduit L10 pour chaque opération et chaque niveau, norme et normale (écart < 0,06 µm) [C]. Il
**refuse de calculer** si un script, un fichier de CAO ([empreintes.py](empreintes.py)) ou la version de CalculiX ou
de gmsh diffère du cache.

## 1. Maillons à la pire pose (dressage en tournage, effort quasi suivant Y)

Contribution à la flèche en µm, raideurs basses / **moyennes** / hautes [C sur H] ; raideurs de liaison [H], pièces
imprimées par éléments finis en PLA plein isotrope, liaisons parfaites [H].

| Maillon | Bas | Moyen | Haut |
|---|---|---|---|
| Axe C (moteur, courroie 60/16) | 33,0 | **20,2** | 13,9 |
| Table X et montants | 15,4 | **9,9** | 7,0 |
| Tête | 13,1 | **8,4** | 6,1 |
| Broche pièce 6806 | 15,3 | **6,2** | 3,1 |
| Berceau | 6,8 | **4,4** | 3,1 |
| Roulements et blocage Bo | 8,1 | **3,2** | 1,6 |
| Serrage du mandrin | 12,3 | **3,1** | 0,8 |
| Table Y / pied de colonne / guidage Y | 3,8 / 5,3 / 3,6 | **2,4 / 2,1 / 1,8** | 1,7 / 0,5 / 0,9 |
| Porte-outil | 5,0 | **1,5** | 0,5 |
| Autres (tubes, guidages X et Z, chariot Z, Bp) | 4,2 | **2,7** | 2,1 |
| **Total** | 125,9 | **65,8** | 41,3 |

Par côté (bas / moyen / haut) [C] : pièce (C, broche, mandrin, berceau, Bp) 68 / **34** / 21 µm ; outil (tête, Bo,
porte-outil) 26 / **13** / 8 µm ; bâti et guidages 32 / **19** / 12 µm.

**Raideur requise à l'outil : 5 N / 15 µm = 0,33 N/µm** [C] ; L10 : 0,076 N/µm, soit un facteur **4,4**.

**Composante normale à la surface** (celle qui change la cote) : pire 57,4 µm (alésage), chariotage 52,8 µm,
fraisage 37,1 µm [C]. En tournage, la part tangentielle de l'axe C ne modifie presque pas le rayon : C8 en norme est
prudent, mais la composante normale **échoue aussi**. C8 n'est pas modifié ici.

## 2. Planchers (un groupe rendu infiniment rigide ; norme, µm)

| Cas | Bas | Moyen | Haut |
|---|---|---|---|
| Toutes les pièces imprimées rigides | 86 | **41** | 23 |
| Achats idéaux (guides, roulements, tubes, broches, C) | 70 | **35** | 21 |
| Interfaces rigides (pied, mandrin, porte-outil) | 104 | **59** | 40 |
| Imprimées + axe C rigides | 73 | **31** | 17 |
| Imprimées + achats idéaux (restent les interfaces) | 30 | **9** | 2 |
| Achats + interfaces idéaux (restent les imprimées) | 41 | **26** | 19 |

Il y a trois familles (imprimées, achats, interfaces) : en rendre une seule infiniment rigide ne suffit pas [C].

## 3. Hypothèses qui rendent la précision irréalisable

Les leviers n'ont pas la même amplitude ni le même réalisme : l'ordre ci-dessous est **indicatif**, pas une
hiérarchie démontrée. La colonne « ×3 » applique la même amplitude à un seul levier (moyen, norme, µm) [C].

| Hypothèse ou exigence | ×3 | Autre effet calculé (moyen, référence 65,8 µm) | Statut |
|---|---|---|---|
| **5 N** [E, ADR-002] | 22 | linéaire : 2 N donne 26 ; 15 µm exigent ≤ 1,1 N (0,6–1,8) | [C] |
| **±0,05 sans correction** [E indicative] | — | ±25 µm au rayon ; la flèche normale (57 µm) le dépasse seule. C8 = 15 µm n'est pas dérivé | [S] |
| **Jeux, faux-rond, thermique** (hors modèle) | — | courroie C (hors rayon en tournage) 52–260, vis 5–150, thermique 20–100 µm : peuvent dépasser ±50 **même à raideur infinie** | [S, H] |
| **Structure en PLA** [E maquettes, H sous charge] | 49 | ×10 : 43 ; rigide : 41 ; module moitié (remplissage) : 91 ; fluage inconnu | [C] |
| Chaîne en série longue (deux orientations, X/Y/Z) | — | 11 maillons ≥ 1 µm ; aucun au-delà de 31 % (axe C) | [C] |
| Porte-à-faux | — | bras ×0,75 : 52 (variante A) | [C sur H] |
| Guidages, roulements, broche | 58 | | [C] |
| Axe C | 57 | ne pèse pas sur l'alésage, qui devient la pire pose | [C] |
| Serrage par vis sur plastique (interfaces) | 61 | en raideurs basses 126 vers 111 : **très incertain** | [C sur H] |
| Pièces ≤ 140 mm [E] | — | **non modélisé** : joints supposés parfaits, le réel est probablement pire | [H] |

**Combinaisons de leviers atteignant 15 µm (moyen)** [C] : L10 avec effort ≤ 1,1 N ; 2 N + structure ×10 (exception à
REQ-04 ; ×10 ici, ×5 central pour la variante F) + axe C ×10 : 13,6 (bas 30,9 ; haut 7,7) ; 2 N + structure ×10 +
roulements, guides et broches ×3 : 14,1 (bas 28,5 ; haut 8,4).

**L'impossibilité à 5 N avec pièces imprimées n'est pas démontrée.** Cas idéalisé, irréaliste : achats et interfaces
infiniment rigides, imprimées avec les variantes A et B : 15,4 µm (12,6 avec le facteur d'appuis larges ×0,6 de la
première version). Le résultat dépend des facteurs.

## 4. Variantes (Tronxy X1, deux orientations, tour-fraiseuse conservés)

Facteurs **[H] posés a priori**, sauf B (éléments finis V2 de L10). Aucune CAO, course ni collision contrôlée ;
limite de 140 mm non vérifiée. Gains **non cumulés** : chaque maillon prend son meilleur facteur. Flèche en norme,
µm ; défavorable (raideurs basses) / central / favorable (raideurs hautes).

| Variante | Déf. | Central | Fav. | Effort pour 15 µm (central) | Incertitude et réserve |
|---|---|---|---|---|---|
| Référence L10 | 126 | 65,8 | 41 | 1,1 N | |
| A. Bras de levier ×0,75 (souplesse ×0,56), 5 maillons | 114 | 52 | 30 | 1,4 N | haute : Ø30, mandrin, inclinaisons ; carré appliqué aussi aux translations |
| B. Montants et bras de berceau épaissis (V2) | 123 | 64 | 40 | 1,2 N | moyenne (simulé) ; montage non vérifié ; même volume que A |
| C. Blocage mécanique Bp et Bo | 124 | 64 | 40 | 1,2 N | haute : principe non dessiné ; axes constants pendant chaque opération |
| D. Inserts et appuis métalliques (×0,5) | 121 | 63 | 40 | 1,2 N | haute : fluage et serrage inconnus |
| F. Pièces structurales métal (×0,2) | 99 | 46 | 25 | 1,6 N | moyenne ; contraire à REQ-04, justification requise |
| **A à D, impression conservée** | 110 | **48** | 28 | 1,6 N | haute ; B n'ajoute rien à A sans cumul |
| A à D et F | 90 | **38** | 21 | 2,0 N | haute |

Un axe C plus raide (variante E précédente) est retiré : aucun principe mécanique, couple-vitesse BLOCKED, et C ne se
bloque pas en tournage. Retirer A de l'ensemble A à D coûte 10 µm, C ou D environ 2 µm. **À impression conservée**, A
est le premier levier à vérifier ; F seule fait mieux (46 contre 52). Ce rang découle des facteurs choisis.

## 5. Plan de travail priorisé

| # | Question tranchée | Test le moins cher | Critère d'arrêt |
|---|---|---|---|
| 1 | Quelle cote doit tenir ±0,05, avec ou sans passes corrigées, et quelle part va à la flèche et aux jeux ? | Décision mainteneur + métrologue (papier) | Un budget par cote écrit, avec une allocation chiffrée « flèche » et « jeux » |
| 2 | Les jeux (C, vis, roulements) tiennent-ils dans leur allocation ? | Principe anti-jeu par axe, somme calculée sur la normale à la pièce | Somme ≤ allocation de l'étape 1 ; sinon BLOCKED après 2 principes par axe |
| 3 | Quel effort de finition faut-il admettre ? | Borne haute sourcée (matière, passe, outil), 3 composantes, dans `modele.py` | À comparer à l'effort admissible de L10 (1,1 N central, 0,6 bas), recalculé avec l'allocation de l'étape 1 : au-dessus, L10 ne suffit pas |
| 4 | Les bras de levier peuvent-ils raccourcir ? | Croquis 2D coté (Ø30, mandrin, cartouche, angles), ratio réinjecté dans le modèle | Abandonner A si le gain central < 10 µm (ratio au-delà d'environ 0,82) ou si le croquis montre une collision |
| 5 | Les éléments finis de table X et montants, tête et berceau sont-ils convergés ? | Maillage 6, 4, 3 mm ; flèche à la pire pose ; l'effet du module se déduit par proportion, sans CalculiX | Écart < 10 % entre les deux maillages les plus fins ; sinon changer de méthode après 2 essais |
| 6 | Les raideurs supposées (serrages, PLA imprimé) sont-elles réalistes ? | **BLOCKED jusqu'à revue qualifiée** : éprouvette et maquette non motorisée (proposition) | Pour chaque raideur mesurée : hors d'un facteur 2 de la valeur moyenne, recalibrer |
| 7 | Continuer, relâcher la tolérance, ou changer de matériau ou d'architecture ? | Décision papier et revue indépendante sur 1 à 5 ; n'attend pas 6 | Aucun gain de variante crédité avant revue de cinématique, courses et collisions. Effort retenu à l'étape 3 supérieur à l'admissible de la meilleure configuration ainsi revue : relâcher (±0,15 **non démontré** [S]) ou changer |

Ne pas relancer la campagne de 90 minutes ni reprendre la CAO avant l'étape 7. Aucun achat ni fabrication.

## Limites

Poses des seules opérations témoins, pas tout le volume. Convergence de maillage, anisotropie, remplissage, contacts,
joints et non-linéarités non traités. Effort statique, pire direction. Modes propres non calculés (ordre de grandeur
30–60 Hz [H]).

## Suites de la revue

**Corrigé** : constat 1 (cache : CAO compacte, grande, l10, scripts L8 à L10, modules importés, `extraire.py`,
CalculiX et gmsh ; refus si périmé ; CalculiX relancé une fois pour le reconstruire) ; test 2 (chaque opération et
niveau) ; constat 3 (A sur cinq maillons, B remplacée par le calcul V2, blocage de Y retiré, E retirée, sans cumul) ;
test 3 ; constats 4 et 5 (formulations, plan).

**Non retenu** : constat 2. Le mandrin (3,06 µm) était déjà compté côté pièce (20,19 + 6,15 + 3,06 + 4,38 + 0,17 =
33,95). Les 37 / 10 proposés supposent les roulements Bo (3,21) côté pièce, or Bo incline l'outil. Totaux inchangés,
désormais calculés et imprimés par `modele.py`.

**Non corrigé** : facteurs A, C, D, F toujours arbitraires ; A applique le carré aux translations ; courses,
collisions et 140 mm non contrôlés ; éléments finis non revérifiés ; les jeux restent hors modèle. Cette seconde
version **n'a pas été relue**.
