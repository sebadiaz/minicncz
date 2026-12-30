# Vérifier la Tronxy X1 avant d'imprimer

Petite imprimante ancienne : la fiche commerciale annonce 150 × 150 × 150 mm, buse 0,4 mm ([HobbyKing](https://hobbyking.com/en_us/tronxy-x-1-desktop-3d-printer-kit-us-plug.html),
[Aniwaa](https://www.aniwaa.com/product/3d-printers/tronxy-x1-kit/), lus en extrait de recherche). **Le plateau chauffant n'est pas confirmé** : regarder s'il a des fils et une consigne dans le menu.

| # | Contrôle | Bon si | Résultat |
|---|---|---|---|
| 1 | Câbles, prise, ventilateurs, vis ; odeur ou plastique bruni | rien d'abîmé, sinon **ne pas allumer** | |
| 2 | Couper la chauffe, débrancher la sonde seulement si tu sais le faire ; sinon demander | l'imprimante s'arrête sans sonde. Sinon ne jamais la laisser seule | |
| 3 | Plateau chauffant : oui / non, température atteinte | noter | |
| 4 | Courses réelles X, Y, Z sans forcer | ≥ 142 mm (pièce de 140) | |
| 5 | Cube de 20 mm en PLA, 3 côtes au pied à coulisse | 20 ± 0,2 | |
| 6 | Carré de 100 mm, 1 couche : 2 diagonales | écart < 0,3 | |
| 7 | [`piece_de_reglage`](stl/piece_de_reglage.stl), **imprimée debout** comme les vrais logements, avec une bordure : essayer tige Ø12 et douille Ø21 dans les 4 jeux | noter le jeu où elles entrent à la main sans ballotter ; le reporter dans `jeu` | |
| 8 | `bout_palier` (85 g plein) : première vraie pièce | plate, pas décollée ; le **608** y entre à la main | |

**S'arrêter au premier échec** : corriger avant d'imprimer plus grand. Réglage de départ PLA (hypothèse) : 200–210 °C, couche 0,2, 4 parois, 30 %, 40 mm/s.
