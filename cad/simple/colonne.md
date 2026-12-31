# Colonne en deux tronçons : est-ce assez raide ?

Calcul à la main, [raideur.py](raideur.py) : hypothèses, **aucune mesure**. Effort de 5 N à 170 mm de haut.

| | Valeur calculée | Conclusion |
|---|---|---|
| Flexion du plastique | 1 à 4 µm | pas le point faible |
| Les deux joints (dessous et milieu), si 5 à 30 % seulement de la face porte | 1 à 6 µm | acceptable **tant que les tirants serrent** |
| Décollement d'un joint, 200 N par tirant | à 78 N au bec | marge ×15 sur 5 N |
| Pression locale à 1000 N par tirant | 14 MPa | trop pour du PLA durable : **ne pas dépasser 500 N, environ 0,8 N·m** |
| Machine entière (ancien calcul, **remplacé**) | 0,03 à 0,11 mm sous 5 N, sans les jeux | trop optimiste : 0,07 à 0,16 mm dans la [validation mécanique](../../studies/validation-mecanique-simple/README.md) |
| Premier mode de vibration (ancien calcul ; **10 à 22 Hz** dans la validation) | 16 à 44 Hz | bas : une broche peut l'exciter en montant en vitesse |

**Le vrai risque est la perte de serrage** : le plastique se tasse, le joint s'ouvre, et la machine devient molle. Donc :
- 4 tirants M8 continus du chariot au sommet, serrés en croix, rondelles, resserrés après 24 h puis 7 jours ;
- faces d'appui poncées sur une vitre, sans bavure ; repérer les tronçons ;
- contrôle : une feuille de papier ne doit entrer nulle part dans le joint ;
- si le banc montre un joint mou : plaque d'acier de 3 mm sous les écrous, ou goujons Ø5 entre tronçons (ils centrent, les tirants ne le font pas).

Vibrations : à mesurer en tapant la colonne et en enregistrant le son (non fait). Aucune vitesse de broche n'est autorisée par ce calcul.
**±0,2 mm est un souhait, pas une précision démontrée** : jeux, équerrage et fluage n'y sont pas comptés.
