# Revue indépendante du bilan de faisabilité structurelle

Date : 2026-12-30. Objet : [bilan](bilan.md), [modele.py](modele.py), [extraire.py](extraire.py),
`souplesses_l10.json`. CalculiX et `tout.sh` non lancés. Aucune mesure. Ne certifie rien.

## Verdict

| Point | Statut |
|---|---|
| Reproduction de L10 par la somme des souplesses | **PASS** (cache contre sortie texte) |
| Calcul des planchers et variantes | **PASS** arithmétique, sous les facteurs posés |
| Bilan tel que rédigé | **FAIL** : constats 1 à 5 à corriger |
| C8 pour L10 | **FAIL en simulation**, confirmé |
| Variantes A à F comme architectures ; précision physique | **NOT RUN** |

## Vérifié

- Poses du cache : pire cas 125,9 / 65,8 / 41,3 µm, comme « L10 C 60/16 + frein indexé » de
  [sortie_raideur.txt](../L10-tour-fraiseuse/sortie_raideur.txt). Dressage, chariotage, alésage, perçage 45° et pire
  des méplats concordent aussi. L'`assert` ne contrôle que le maximum. Les éléments finis ne sont pas revérifiés.
- Somme des contributions projetées, planchers, tableau des variantes, efforts admissibles : conformes à la sortie.
- Unités cohérentes (mm/N × N × 1000 = µm).

## Constats

**1. Bloquant : cache non fiable.** `extraire.py` ne hache que `L8-compacte`, `L9-grande` et `L10-tour-fraiseuse`
(`*.py`). La géométrie vient aussi de `cad/l10/l10.py`, qui importe `cad/grande/` : la modifier ne signale aucun cache
périmé. À ajouter : toute la chaîne d'imports, `extraire.py`, version de CalculiX et de gmsh. Le test de péremption ne
fait qu'afficher un avertissement ; il devrait échouer.

**2. Erreur de regroupement (§1).** « Pièce 34, bâti 19, tête 13 » : le serrage du mandrin (3,1) est compté dans la
tête. Correct : pièce **37**, bâti et guidages 19, tête **10** µm (tête 8,39 + porte-outil 1,51).

**3. Facteurs des variantes arbitraires.** Le §4 le dit (« posés a priori »), ce qui est à conserver. Mais :

- A applique le carré du bras à toute la souplesse (translations comprises) et à sept maillons qui n'ont pas le même
  bras, dont pied de colonne et porte-outil. Sans ces deux-là : 51,8 au lieu de 50,2.
- B (×0,6) est plus optimiste que le seul indice en éléments finis du dépôt, V2 (65,8 vers 63,7 µm ; B donne 60,0).
- C bloque le guidage Y à toutes les poses, or Y est l'axe d'avance des méplats (`operations.py`). Incompatible ; sans
  effet sur le maximum central A à E (alésage), mais à retirer. L10 a déjà un frein de C indexé.
- E (×3) n'a aucun principe mécanique ; le couple-vitesse est BLOCKED.
- Les produits comptent deux fois les mêmes gains (A×B×F : ×0,067 sur table X et montants au central). En gardant
  seulement le meilleur facteur par maillon : A à E **36,2** (au lieu de 31,5), A à F **26,2** (au lieu de 21,4).
- A (bras raccourcis) et B (appuis élargis) se disputent le même volume. Courses, inclinaisons, collisions et limite
  de 140 mm par pièce (C10) non contrôlés pour A, B, D, E, F. La variante X1 de L10 montre qu'un simple élargissement
  peut heurter une poulie.

**4. Conclusions qui dépassent les preuves.**

- « FAIL pour toutes les variantes » : elles ne sont pas simulées. Écrire « 15 µm non atteint sous les facteurs
  posés » et statut NOT RUN.
- « Aucune combinaison étudiée [...] 5 N, impression, 15 µm » dépend des facteurs. Contre-exemple idéalisé : achats et
  interfaces infiniment rigides, pièces imprimées avec A et B centraux : **12,6 µm** sous 5 N. Irréaliste, mais ce
  n'est pas une impossibilité de l'impression.
- « Il faut gagner sur les deux familles » : il y en a trois (imprimées, achats, interfaces).
- « A, levier le plus prometteur » : F fait mieux (45,6 contre 50,2). Écrire « à impression conservée » ; ce rang
  découle des facteurs choisis.
- « Effet mesuré sur le modèle » : écrire « calculé ». Le rang « par poids » compare des leviers d'amplitudes
  différentes (effort ×0,4, matière ×10, serrage ×3) : ce n'est pas une hiérarchie.
- Ligne 8 : « 23 µm en raideurs basses » est la contribution des interfaces, pas l'effet ×3 (125,9 vers 111,0).
- Le §3 lève la matière d'un facteur 10, F seulement de 5 au central : le dire.

**5. Plan : ordre et critères.**

- Les jeux (ligne 3 du plan) peuvent à eux seuls interdire la cible, même à raideur infinie : les traiter juste après
  le budget par cote, avant la composante normale (déjà calculée par `modele.py`).
- « Jeu ≤ 5 µm par axe » : reprend l'allocation L10, dont le budget ne boucle pas. Le critère doit porter sur la somme
  à la pièce, issue de l'étape 1.
- Étape 2 : « loin de 5 N » n'est pas testable. Proposer : effort de finition, borne haute sourcée, comparé à l'effort
  admissible (1,1 N central, 0,6 bas).
- Étape 4 : arrêt à 0,9 alors que le gain annoncé suppose 0,75 ; entre les deux, indécidé. Recalculer avec le ratio du
  croquis et fixer le gain minimal en µm.
- Étape 5 : nommer les trois pièces et la grandeur comparée (flèche à la pire pose). Le module est linéaire : mise à
  l'échelle sans relancer CalculiX.
- Étape 6 : maquette et éprouvette impliquent fabrication et moyens de mesure ; BLOCKED tant que la revue qualifiée
  n'a pas eu lieu. L'étape 7 ne doit pas en dépendre pour une décision papier. « Écart > ×2 » : préciser par raideur.
- Étape 7 : « effort admissible » de quelle configuration ? Ajouter une revue de cinématique et collisions de toute
  variante retenue avant de la créditer d'un gain.

## Tests proposés

1. Cache : modifier un octet de `cad/l10/l10.py` doit faire échouer `modele.py`.
2. Comparer chaque opération et chaque niveau à `sortie_raideur.txt`, pas seulement le maximum.
3. Sensibilité : chaque variante retirée de A à E (central : sans A 44,9 ; B 34,2 ; C 34,6 ; D 34,0 ; E 42,5) et
   mode sans cumul.

## Décisions ouvertes

Portée de ±0,05 et passes de correction ; effort de finition ; exception métal à REQ-04. Ce fichier reste à indexer
dans `docs/index.md`. Les contre-calculs viennent d'un script temporaire qui importe `modele.py`, non versé au dépôt.
