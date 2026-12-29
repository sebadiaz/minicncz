# L7 — Machine à deux plateformes à six tiges (simulation d'ensemble)

Date : 2026-12-29. Décision d'entrée : le mainteneur accepte 12 moteurs d'axes. **Revue indépendante : à faire.**
Statut de tous les chiffres : **simulation ou calcul** sur hypothèses ; aucune mesure.

## Réponse courte
- La géométrie permet 0 à 90° entre axes, sans contact sur les 63 poses testées (jeu minimal 1,1 mm).
- Les pièces sont dessinées : [cad/machine](../../cad/machine/README.md).
- **La raideur ne permet pas la cible ±0,05 mm sous 30 N** : flèche 0,33 mm (0,24 à 0,53 selon hypothèses),
  0,11 mm sous 10 N. Même avec chapes et chariots en aluminium : 0,25 mm sous 30 N, 0,04 mm sous 5 N.
  Jeux, qui s'ajoutent, non comptés.

## Géométrie retenue
Rayon de plateforme 57, rayon des glissières 78, tiges 105, demi-écarts angulaires 18° / 48°, colonnes à 126 mm de l'axe,
base relative des modules 30° (chaque plateforme ±30°). Plan des rotules à 115 mm du point de coupe.
Course utile des glissières 134 mm (cotes 80 à 214). Recherche aléatoire puis ajustement manuel pour loger les chapes
(`sortie_geometrie.txt`) ; ce n'est pas un optimum prouvé.
Décalages de pièce simulés : ±15 mm (x), ±10 mm (y). Module outil recentré de 7 mm.

## Assemblage (`collisions.py`)
Inclinaisons γ = 0 à 90° par pas de 15° avec neuf décalages. Une seule direction d'inclinaison relative (un azimut) :
les autres azimuts de la pièce s'obtiennent par sa rotation, **hypothèse non simulée**. Trajectoires entre poses non vérifiées.
Embout côté chariot : 8,0° au plus. Rotation de la chape sur son pivot : jusqu'à 68°.

## Bâti (`entretoises.py`)
Les deux plateaux hauts prévus au départ se traversaient. Remplacés par une cage de 18 tubes 20×20 reliant des bras
de 45 mm en pied et tête de colonne ; chaque tube retenu ne touche rien sur les 63 poses et fait au moins 35° avec
ses voisins. Sélection gloutonne : pas un optimum. Le module outil n'est porté que par cette cage.

## Raideur (`machine.py`, `sortie_machine.txt`)
Poutres pour colonnes, tubes et socles ; barres pour les tiges ; chape, chariot et plateforme + tête par éléments
finis (CalculiX, PLA 1,6 / 2,5 / 3,5 GPa). Hypothèses N/µm (moyen) : embout 20, pivot de chape 10, vis 10, patins 50, broche 10.
Contributions (flèche supprimée si l'élément était rigide) : chaîne de tige 139 µm, cage acier 106, socles 70,
plateformes et têtes 37, vis 26. Les gains ne s'additionnent pas.

**Optimisme du modèle** : nœuds imprimés de la cage, vis d'assemblage, liaisons aux colonnes et collages
plateforme–tête supposés parfaits. Les nœuds n'ont pas été calculés. La réalité sera plus molle.

## Actionneurs (`efforts_moteurs.py`)
Sous 30 N (sans le poids) : 58 N au plus dans une tige, 0,21 N·m par vis (rendement 0,3 supposé) ; 2,5 µm par micro-pas.

## Non traité
Jeux et précision ; vibrations et broutement ; fluage du PLA, chauffe des moteurs ; poids propre ; fatigue ;
commande à 13 axes (aucune carte conforme à REQ-11 trouvée) ; vitesse de broche côté pièce (un NEMA17 en courroie
ne donne qu'environ 600 tr/min, hypothèse : lent pour tourner) ; capotage, arrêt d'urgence, fins de course ([sécurité](../../docs/05-securite.md)).

## Reproduire
Dépendances : [requirements](../../cad/machine/requirements.txt). `geometrie.py` (≈ 4 min), `entretoises.py` (≈ 9 min, écrit
`entretoises.json`), `../../cad/machine/pieces.py` (écrit `pieces_raideurs.json`), `machine.py`, `collisions.py`,
`efforts_moteurs.py`. Au premier passage, lancer `pieces.py` avant `entretoises.py`, puis de nouveau après.
