# L10 — Nomenclature

Date : 2026-12-30. Liste complète : [l10-nomenclature.csv](l10-nomenclature.csv), **générée depuis la CAO** par
[`cad/l10/nomenclature.py`](../cad/l10/nomenclature.py) (échec si une pièce du modèle n'a pas de ligne).
**Aucune commande n'est autorisée.** Aucune référence n'est admise au sens de [REQ-11](approvisionnement.md) :
aucune fiche n'a été ouverte, « expédié par Amazon » n'est vérifié pour aucune.

## Exceptions à l'impression et justification

| Famille | Pourquoi pas imprimée | Sans source Castorama/Amazon repérée |
|---|---|---|
| Tubes 150×50 et 80×40, platine 120×326×10 | longueur > 140 mm, rectitude, raideur | non cherchés |
| Rails, patins, vis Tr8, écrous | précision de guidage, usure | écrous : cotes supposées |
| Roulements 688, 6805, 6806, 6001 | roulements | 688 et 6805 : non trouvés sur Amazon |
| Moteurs, accouplements, courroies | fonction | moteur NEMA 17 : fiche tierce seulement |
| Écrou de nez et entretoise de roulements | retenue axiale de la broche, serrage métal sur métal | **à usiner** ; écrou sans prise d'outil ni filetage définis |
| Nez de broche Ø30 (acier ou alu) | organe tournant qui retient le mandrin | **non trouvé : sous-traitance** |
| Mandrin 3 mors Ø50 | serrage des témoins | capacité Ø32 non vérifiée |
| Porte-outil de tournage Ø40 (alu), 2 ex. (barreau, barre) | rigidité, serrage de l'outil | **sous-traitance** |
| Poulies GT2 16 et 60 dents de C | dents, usure | alésage 20 non trouvé |
| Bagues d'arrêt de longueurs spéciales | tenue axiale | **à usiner** |
| Visserie, outils de coupe | résistance, fonction | non cherchés |

Les extraits trouvés (mandrin, porte-outil SCLCR 0808, rails MGN12H, 6806-2RS, courroies GT2, accouplements) restent
« extrait, non admis ». Cinq références spécifiques dépendent d'un tourneur (nez, porte-outil, bagues, écrou, entretoise) et la platine d'un
perçage. Part de références spécifiques imprimées : 25 sur 31 (81 %, calcul). En conséquence : **la machine n'est pas fabricable avec la seule Tronxy et des achats en magasin**.

## Impression
Les références en PLA tiennent dans 140 mm (contrôlé par `controle.py` et `export.py`). STL modifiés par L10 :
[`cad/l10/stl/`](../cad/l10/stl/) ; les autres pièces sont inchangées : `cad/grande/stl/` (poulies imprimées sans
moyeu ni dents vérifiées, réserve héritée de L9).
