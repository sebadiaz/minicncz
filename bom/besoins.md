# Besoins (avant toute recherche commerciale)

Date : 2026-12-30. Liste : [besoins.csv](besoins.csv), tirée de [l10-nomenclature.csv](l10-nomenclature.csv) (L10 **non validée**, FAIL)
et des fiches [modules](../docs/modules/README.md). Aucune référence, aucun prix, aucune URL. **Aucune commande autorisée.**

- 121 lignes (3 ajoutées après revue : rondelles, précharge, outillage ; 3 demandées par les modules : B119 poulies,
  B120 repose de la platine d'outil, B121 tige étalon) : 94 EN_ATTENTE_ARCHITECTURE, 21 A_RECHERCHER, 6 A_FAIRE_USINER ; 57 sont absentes de la nomenclature L10.
- `ligne_l10` : numéro de ligne du fichier (en-tête = 1) ; toutes les lignes 2 à 85 sont reprises, les pièces imprimées via la ligne « filament ».
- Dimensions : cotes du modèle L10, au statut **hypothèse**, en mm. Elles expriment un besoin, pas une disponibilité.
- `commun` : besoin indépendant de la variante, mais ses caractéristiques peuvent rester à dimensionner.
- A_RECHERCHER autorise une recherche, pas un achat. A_FAIRE_USINER dépend aussi de l'architecture : aucun plan n'est prêt.
- Sécurité : aucune alternative non qualifiée ; revue qualifiée nécessaire (C12 BLOCKED).

## Points ouverts
- A_FAIRE_USINER contredit REQ-11 et l'absence de CNC : à arbitrer, ou étudier une autre interface.
- Longueurs de vis sans tête issues du modèle, à convertir après contrôle CAO ; courroies Bp, Bo et broche à dents non entières.
- Forets, porte-foret, alimentation et protections ne sont pas dimensionnés.
