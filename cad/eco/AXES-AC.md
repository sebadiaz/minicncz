# Axes A et C : comparaison et choix

Les chiffres sont des **ordres de grandeur supposés**, pour les deux axes, hors moteurs. Aucune solution n'a été essayée.

| Solution | Coût | Jeu | Rigidité sous coupe | Tient sans courant | Remarque |
|---|---|---|---|---|---|
| Réducteur harmonique du commerce | 630 $ et plus | très faible | 30 à 70 kN·m/rad (catalogue) | non | écarté : prix |
| Planétaire du commerce | 60 à 200 € | 0,3 à 1° | moyenne | non | jeu rédhibitoire sans blocage |
| Courroie GT2 sur secteur imprimé | 20 à 40 € | faible | très faible : environ 1 kN·m/rad | non | bon pour positionner, pas pour tenir |
| Vis sans fin imprimée | 10 à 30 € | 0,5° et plus | moyenne, fluage | oui en général | usure des filets en plastique |
| Planétaire imprimé | 20 à 50 € | 1° et plus | faible | non | à ne mettre qu'au banc |
| Cycloïdal imprimé, axes et roulements acier | 40 à 80 € | 0,2 à 1° | faible à moyenne | non | le plus prometteur des imprimés, à mesurer |
| **Indexage avec blocage acier indépendant** | 10 à 20 € | pratiquement nul une fois serré | environ 10 kN·m/rad (yeux imprimés) | **oui** | **retenu** ; 3+2 seulement |

## Retenu
Yeux, embouts et têtes ne sont pas dessinés ([défauts](BUGS.md)).

- **A** : deux bielles en tige M10 entre le berceau et la table, longueur réglée par écrous. L'angle se règle avec une équerre numérique ou des cales imprimées, puis on serre.
- **C** : quatre vis M6 traversent le plateau et la platine fixe, tous les 45°. Le roulement central ne sert qu'à centrer.

## Conséquences
- Pas de surface gauche en cinq axes continus. Cinq faces et des perçages inclinés, oui.
- Chaque changement de face est manuel, broche **arrêtée et consignée**.
- Débloquer A libère le brut : une main sur le plateau, **une seule bielle desserrée à la fois** ne suffit pas à le retenir ; voir [essais](ESSAIS.md).

## Motoriser plus tard
Banc d'abord, sans moteur : un réducteur cycloïdal imprimé, bras de 300 mm, masses et comparateur, avec le protocole du [banc réducteur](../../studies/fraiseuse-5-axes/banc-reducteur/PROTOCOLE.md). Relever jeu, raideur, répétabilité après 100 allers-retours, usure et dérive sous charge 24 h. Même s'il réussit, il ne remplace pas le blocage.
