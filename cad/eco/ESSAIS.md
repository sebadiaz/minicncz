# Essais et risques

## Essais à faire avant d'aller plus loin (aucun réalisé)
| N° | Essai (à la main, sans courant) | Critère proposé | Si échec |
|---|---|---|---|
| 1 | Cotes de 3 pièces imprimées | logements à ±0,2 mm | régler `JEU`, réimprimer |
| 2 | Un chariot Y sur 500 mm de tube, comparateur, 20 N latéral | galet : plus de 3 000 N/mm, jeu < 0,1 mm | revoir le galet avant tout le reste |
| 3 | Bielles de A, à A = 0 : 3 kg à 140 mm du pivot (4,1 N·m) | moins de 0,10 mm à 250 mm (au nominal calculé : 0,09) | yeux métalliques |
| 4 | Serrage de C : 20 N au bord | aucun glissement | plus de vis, plateau en contreplaqué |
| 5 | Essai 3 prolongé 72 h, à 35 °C si possible | dérive < 0,1 mm | inserts métalliques, autre matière |
| 6 | Vis Y : jeu à l'inversion | < 0,2 mm | précharge des deux écrous |
| 7 | Machine montée : 10 N à la pointe en X, Y, Z | < 0,2 mm | renforcer le poste dominant |
| 8 | Stylet : cube témoin 200 mm, cinq faces, A à 45° et 90° | reprise à ±0,5 mm | géométrie à revoir |

## Risques
| Risque | Réduction prévue | Reste |
|---|---|---|
| Le brut bascule quand on débloque A (couple jusqu'à environ 5 N·m avec 3 kg) | masse limitée, une main sur le plateau, brut tenu à la main et calé avant de débloquer | **pas de retenue indépendante dessinée** ; le brut est au-dessus du pivot, donc instable à tout angle |
| Fluage du PETG sous serrage ou charge permanente | aciers traversants, contrôle et resserrage | non quantifié (essai 5) |
| Rupture d'une pièce imprimée (couches) | efforts repris par tiges quand c'est possible | non calculé pièce par pièce |
| Chute du coulant Z | vis M10 peu réversible, vis arrêtée par deux écrous | pas de seconde retenue : **à ajouter avant motorisation** |
| Outil et copeaux (V2) | carter, lunettes, arrêt d'urgence, aspiration | carter non dessiné ; revue qualifiée obligatoire |
| Électricité et redémarrage (V2) | arrêt d'urgence seul **insuffisant** : contacteur sans redémarrage automatique, fusible, protection secteur, coupure réelle de la broche | à concevoir par une personne qualifiée |
| Incendie, poussière de bois | aspiration, jamais sans surveillance | PLA et PETG brûlent |

## Limites des calculs
Formules de poutre et raideurs supposées ; pas d'éléments finis, pas de modes propres, pas de fatigue. Le contrôle géométrique porte sur des poses discrètes et des pièces sans écrous ni têtes de vis.
