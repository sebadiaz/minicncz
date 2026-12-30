# Critères de la variante face à face

**Écrits le 30-12-2026, avant tout calcul sur cette géométrie. Seuils proposés, non acceptés par une revue qualifiée.** Un changement ultérieur se note ici avec sa date et sa raison.
États : PASS, FAIL, BLOCKED (donnée manquante), NOT RUN. Un PASS de calcul n'autorise ni fabrication critique ni mise sous tension.

| ID | Sujet | Critère |
|---|---|---|
| K1 | Mobilité | rang 6 du jacobien de la pose de la pièce sur le domaine utile ; singularités listées ; aucune pièce flottante |
| K2 | Courses | X, Y, Z : 200 mm sans interférence à A = B = 0 ; A et B : ±90° sans interférence, module seul |
| K3 | Pivots | distance du croisement A/B au milieu du brut dégagé : 60 mm au plus |
| K4 | Accès | chaque opération de T1, T2, T2-b : approche, coupe et retrait sans interférence, garde 2 mm au moins |
| K5 | Rotation C | 360° continus sans collision ni enroulement de câble |
| F1 | Impression | chaque pièce imprimée : 140 mm au plus, un seul corps |
| S1 | Résistance | 20 N et poids : 15 MPa au plus, 4 MPa entre couches ; acier 157 MPa au plus |
| R1 | Raideur | déplacement relatif outil-pièce sous 5 N : 50 µm au plus (jalon suivant : 12,5 µm) |
| R3 | Rotation parasite | sous 5 N : 0,5 mrad au plus |
| J1 | Jeux | inversion : déplacement libre à l'outil, **pire cas**, 50 µm au plus |
| D1 | Vibrations | aucun mode entre 0,7 et 1,4 fois une excitation prévue |
| G1 | Retenue Z | rupture de vis : descente 5 mm au plus ; câble ou butée : effort au tiers de la rupture au plus |
| E1 | Budget d'erreur | par cote de T1/T2 : ±0,05 mm ; un terme non renseigné = BLOCKED |
| C1 | Composants | référence, cotes et vendeur lus sur une fiche ouverte ; sinon BLOCKED |

Charges de comparaison : 5, 10 et 20 N dans les trois directions, **hypothèses**, pas des efforts de coupe mesurés. Trois jeux de paramètres : raide, nominal, souple ; PASS seulement si le souple tient, sauf mention.
