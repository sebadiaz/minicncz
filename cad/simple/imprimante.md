# Vérifier la Tronxy X1 avant d'imprimer

Petite imprimante ancienne : la fiche commerciale annonce 150 × 150 × 150 mm, buse 0,4 mm ([HobbyKing](https://hobbyking.com/en_us/tronxy-x-1-desktop-3d-printer-kit-us-plug.html),
[Aniwaa](https://www.aniwaa.com/product/3d-printers/tronxy-x1-kit/), lus en extrait de recherche). **Le plateau chauffant n'est pas confirmé** : regarder s'il a des fils et une consigne dans le menu.

| # | Contrôle | Bon si | Résultat |
|---|---|---|---|
| 1 | **Débranchée** : câbles, prise, ventilateurs, vis ; odeur ou plastique bruni | rien d'abîmé, sinon **ne pas allumer** | |
| 2 | **Protection contre la surchauffe**, sans rien démonter : lire la version du logiciel affichée à l'écran ou dans la notice, puis la documentation de **cette** version | protection écrite noir sur blanc pour la buse, et pour le plateau s'il chauffe. **Sinon : BLOQUÉ, ne pas chauffer** | |
| 3 | Plateau chauffant : fils et consigne dans le menu, **regarder seulement** | noter oui / non | |
| 4 | Courses réelles X, Y, Z, **à froid**, sans forcer | ≥ 142 mm (pièce de 140) | |
| 5 | Cube de 20 mm en PLA, 3 côtes au pied à coulisse | 20 ± 0,2 | |
| 6 | Carré de 100 mm, 1 couche : 2 diagonales | écart < 0,3 | |
| 7 | [`piece_de_reglage`](stl/piece_de_reglage.stl), **imprimée debout** comme les vrais logements, avec une bordure : regarder seulement : trous ronds, pas de couche ouverte. L'essai avec tige, douille et roulement vient [plus tard](checklist.md) | propre | |
| 8 | `bout_palier` (85 g plein) : première vraie pièce | plate, pas décollée | |

**Interdit : débrancher, déplacer, court-circuiter ou réchauffer la sonde de température**, pour « tester » ou pour toute autre raison. Une sonde absente ou mal placée peut faire chauffer sans fin.
**Tant que la ligne 2 n'est pas confirmée, aucune mise en chauffe : les lignes 5 à 8 sont bloquées.** Si la protection est absente ou inconnue : faire voir l'imprimante par une personne compétente. Ensuite, ne jamais la laisser seule.

**S'arrêter au premier échec** : corriger avant d'imprimer plus grand. Réglage de départ PLA (hypothèse) : 200–210 °C, couche 0,2, 4 parois, 30 %, 40 mm/s.
