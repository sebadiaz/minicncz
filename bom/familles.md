# Familles d'achat : ce qui décide vraiment

Date : 2026-12-30, lot L7. **Aucun article vérifié, aucun prix lu, rien à acheter.** Tableau : [familles.csv](familles.csv), produit par
`python3 bom/familles.py` (échoue si un article manque ou est en double).

**137 articles, ce n'est pas 137 achats.** Ce sont des *possibilités* : beaucoup s'excluent (trois écrous, six roulements de broche). **93 besoins, ce
n'est pas 93 achats non plus** : 58 sont propres au dessin L10 et peuvent disparaître avec lui ; restent 26 communs, 8 de protection et 1 consommable. À relever
maintenant : **33 articles au plus, dans six familles** ; un seul par famille suffit souvent à trancher. Les 104 autres attendent un choix.

| Rang | Famille | Caractéristique qui décide | Se décide ainsi | Formats aussi acceptables | Preuve manquante |
|---|---|---|---|---|---|
| 1 | Palier croisé alésage 30 (A019) | **code de jeu CC0, S1 ou T1** et sa table en µm, pas « précision P5 » | jeu nul ou négatif : PB10 vit ; sans code ou jeu ordinaire : écarté (30 à 42 µm au central, [lot L3](../studies/modules/nez-broche/README.md)) | RB2508 ou RU42 (A113, A055) si l'arbre et la bride suivent ; paire oblique 7x06 | lettre de classe et table du fabricant ; origine de la pièce |
| 2 | Mandrin (A013) | **cote et tolérance du centrage arrière, entraxe des vis** ; puis faux-rond et vitesse admise | centrage lisible : bride dessinable ; sinon bride réglable et dégauchissage à chaque pièce | 4 mors 80 (faux-rond réglé par l'utilisateur) ; porte-pince ER (très bon faux-rond, mais ER32 s'arrête à 20 et ER40 à 26 : **T2 Ø30 exclue**) | plan coté ; masse ; vitesse maximale ; retenue |
| 3 | Patins MGN12H (A051) | **classe de précharge écrite (Z1 ou équivalent)** | Z1 : jeu nul attendu, à confirmer par essai ; Z0 ou muet : écarté pour X et Y | rail et patins livrés appariés (A048 à A050) ; HGR15 si la masse passe | classe sur la fiche ; patin et rail de même origine |
| 4 | Broche compacte (A007) | **diamètre et longueur du corps, masse, tension** | corps ≤ 52 mm environ et masse ≤ 0,5 kg (hypothèses) : tient dans un collier | porte-pince C12 et moteur 775 (A004, A008) si aucune ne convient | plan ; faux-rond annoncé ; variateur, arrêt sûr |
| 5 | Écrou anti-jeu Tr8 (A027) | **effort du ressort**, au moins 40 N visés, et pas (avance 2, un filet) | effort connu ≥ 40 N : V2 s'achète tout fait ; inconnu : deux écrous simples et ressort choisi (A026, A124) | écrou POM réglable ; vis à billes, si jeu axial écrit | effort ; matière ; pas réel (Tr8x8 est le piège courant) |
| 6 | Instruments (A059 à A067, A119, A137) | **erreur maximale annoncée**, pas la résolution affichée | micromètre ≤ 4 µm, comparateur 0,001 course 1, piges au pas de 0,01 | micromètre 0,01 à vernier si l'erreur est écrite | norme ou certificat ; en posséder déjà, à dire |

Les seuils viennent des études de modules ([matrice](../studies/modules/README.md)) ; corps et masse de broche sont des hypothèses de travail.
Capacité des pinces ER : de mémoire, à lire sur fiche.

## Regroupement par interface standard
Changer d'article ne change pas la machine tant que l'interface tient :

| Interface | Articles interchangeables | Pièces à revoir si on en sort |
|---|---|---|
| alésage 30, extérieur 42 | 6806, 71806 | arbre et logement |
| alésage 30, extérieur 55 | RB3010 (largeur 10), 6006 (largeur 13) | logement et paroi du berceau ; largeur différente |
| rail 12, patin H, vis M3 en 20 × 20 | tout MGN12H | aucune ; un autre rail change les plateaux |
| vis Tr8x2, portée 8 | écrou simple, double, à ressort, POM | logement d'écrou seulement |
| portée 8 × 16 × 5 | 688, butée F8-16 par paire opposée | aucune en rayon ; longueur du palier à revoir |
| courroie GT2 de 6, boucle fermée | toutes longueurs | lumière du moteur |
| queue 12, pinces ER11 | porte-pince, fraises à queue ≤ 7 | collier |

## Règles qui ne changent pas
- Relevé manuel sur Amazon (robots interdits) ; vendu **ou au moins expédié** par Amazon. Castorama en direct, sans tiers.
- Une fiche entre dans une liste d'achat seulement après import, seconde relecture, et revue qualifiée pour les lignes de sécurité.
- Pour les essais sans moteur, le strict nécessaire est dans le [lot L8](../studies/essais-non-motorises/README.md), pas ici.
