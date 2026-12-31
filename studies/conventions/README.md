# Conventions de jeu et d'erreur

Date : 2026-12-30. S'applique à toute étude postérieure ; code : [jeux.py](jeux.py). Les études L1 à L10 ne sont pas réécrites.

| Terme | Définition | Unité |
|---|---|---|
| **Jeu total** `J` | débattement crête à crête d'une pièce par rapport à l'autre, sans effort ; c'est la valeur des catalogues (jeu radial interne d'un roulement compris) | mm |
| **Demi-largeur** | `J/2` : écart maximal à la position moyenne | µm |
| **Erreur à la pièce** | demi-largeur ramenée au point de coupe par les bras de levier, dans la direction normale à la surface | µm |
| **Erreur sur la cote** | erreur à la pièce × 2 pour un diamètre, × 1 pour une longueur ou une position | µm |
| **Tolérance** ±t | demi-largeur, sur la cote finie | µm |

Deux paliers d'entraxe `L`, point à `a` du plus proche : erreur = `J/2 · (1 + 2a/L)` (pire cas, décalages opposés).

**Radial n'est pas axial.** Un roulement à gorge de jeu radial 0,010 mm a un jeu axial d'environ 0,08 mm (608, conformité
supposée : `axial_depuis_radial`). Déclarer les deux séparément. Une face finie subit le jeu axial, un diamètre le radial.

**Cause de l'écart relevé en revue.** Le modèle de comparaison appliquait `J` = 0,01 mm en ± à chaque roulement et
annonçait 81 µm pour la broche L10 : c'est le débattement **total**. En demi-largeur à la pièce : **38,8 µm**, soit
77,6 µm sur un diamètre (calcul ; `J` est une hypothèse). Les valeurs de jeu de cette étude sont donc à diviser par deux
avant tout rapprochement avec le budget.

## Précharge, compensation, variation
- Une précharge n'est pas un jeu nul : déclarer l'effort de précharge, et l'effort qui la décolle.
- **Répétable** : même valeur, même signe à chaque passe dans les mêmes conditions ; compensable par mesure puis
  correction. **Variable** : change d'une passe à l'autre ; aucune passe de correction ne l'enlève.
- Un jeu plaqué toujours du même côté (effort constant, approche dans un seul sens) devient répétable ; il faut alors
  montrer que l'effort de coupe ne peut pas le décoller. Sinon il est variable.
- Une passe de correction laisse au moins : l'incertitude de mesure, les termes variables et la plus petite passe
  réellement enlevable.

Statuts des chiffres : exigence, hypothèse, calcul, simulation, mesure, source. Un inconnu n'est jamais zéro.

## Valeurs communes
[hypotheses.py](hypotheses.py) porte les jeux, les roulements et l'effort communs. La revue avait trouvé trois études avec
trois jeux d'écrou différents (rapport 7,5) et un roulement de vis erroné (608 au lieu du 688 de la CAO).
