# Module : métrologie

**Fonction** : définir les références, mesurer, corriger, et juger la précision.
**Interfaces** : faces de référence sur bâti, porte-pièce et tête (aucune définie) ; origine outil et pièce vers commande.
**Exigences** : [±0,05 indicatif](../01-exigences.md), [pièces témoins](../11-pieces-temoins.md), [portes](../04-validation.md).
**Preuves** : [budget d'erreur](../../studies/L10-tour-fraiseuse/budget-erreur.md) non bouclé ; aucune mesure.
**Défauts ouverts** : portée de ±0,05 non précisée (diamètres, longueurs, positions) ; passes d'essai avec correction non
décidées ; flèche calculée 66 µm pour 15 µm.
**Tests ciblés** : `rapide metrologie` (flèche L10 contre le critère) ; à créer : budget par cote.
