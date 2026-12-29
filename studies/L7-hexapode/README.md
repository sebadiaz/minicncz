# L7 — Machine à deux plateformes à six tiges (simulation d'ensemble)

Date : 2026-12-29. Décision d'entrée : le mainteneur accepte 12 moteurs d'axes.
**Revue indépendante : FAIL** (2026-12-29). **Rien n'est imprimable ni achetable en l'état.**
Statut de tous les chiffres : **simulation ou calcul** sur hypothèses ; aucune mesure.

## Réponse courte
- Les pièces **mobiles** ne se heurtent pas sur les 63 poses testées (jeu tige–chariot 1,1 mm), de 0 à 90°,
  **à profondeur de coupe fixe et un seul azimut**.
- Les pièces **fixes** se traversent : tubes de la cage entre eux et dans les nœuds, nœuds voisins entre eux,
  moteurs d'axes dans les socles. La cage et les nœuds sont à refaire.
- **Raideur insuffisante pour ±0,05 mm** : flèche 0,42 mm sous 30 N (0,33 à 0,61), 0,14 mm sous 10 N,
  0,07 mm sous 5 N. Chapes et chariots en aluminium : 0,056 mm sous 5 N. Jeux non comptés, et la cage
  calculée est celle qui se traverse.

## Constats de revue non corrigés
1. Cage et nœuds : interférences ; tubes impossibles à enfiler dans des douilles borgnes entre nœuds fixes.
2. Moteurs d'axes : pas de logement dans les socles ; vis sans coupleur ni butée axiale.
3. Accès aux vis de semelle gêné par les bras ; une vis moteur tombe dans la paroi du manchon (`noeud_P0bas`).
4. Aucune avance en profondeur simulée : avec 10 mm de recul d'outil, des poses sortent déjà de la course.
   La course verticale demandée (±25) n'est donc pas tenue.
5. Appuis (trois pieds encastrés) et guidage en roulis des chariots favorables ; avec des appuis simples ou un roulis
   dix fois plus souple, la revue trouve environ 25 à 35 % de flèche en plus (sur le modèle précédent).
6. Chape : raideur publiée prise dans une direction que la tige ne charge pas ; face arrière supposée encastrée.
7. Convergence de maillage et trajectoires entre poses : non vérifiées.

Corrigés depuis : contrôle de collision des tubes, nœuds et moteurs ; fente de l'écrou M6 ; lamage de la vis de pivot ;
perçages de l'écrou T8 ; bras de nœud modélisés en PLA au lieu d'acier. Corrections non relues.
La cinématique des tiges a été confirmée par la revue avec un calcul indépendant.

## Géométrie retenue
Rayon de plateforme 57, rayon des glissières 78, tiges 105, demi-écarts angulaires 18° / 48°, colonnes à 126 mm de l'axe,
base relative des modules 30° (chaque plateforme ±30°). Plan des rotules à 115 mm du point de coupe.
Course utile des glissières 134 mm (cotes 80 à 214). Recherche aléatoire puis ajustement manuel pour loger les chapes
(`sortie_geometrie.txt`) ; ce n'est pas un optimum prouvé.
Décalages de pièce simulés : ±15 mm (x), ±10 mm (y). Module outil recentré de 7 mm.

## Assemblage (`collisions.py`)
Inclinaisons γ = 0 à 90° par pas de 15° avec neuf décalages (`sortie_collisions.txt`). Les autres azimuts
s'obtiendraient par rotation de la pièce : **hypothèse non simulée**. Embout côté chariot : 8,0° au plus.
Rotation de la chape sur son pivot : jusqu'à 68°.

## Bâti (`entretoises.py`)
Les deux plateaux hauts prévus au départ se traversaient. La cage de 18 tubes qui les remplace évite les pièces
mobiles, mais **pas elle-même** : la sélection ignorait les contacts entre tubes et avec les nœuds. À refaire.

## Raideur (`machine.py`, `sortie_machine.txt`)
Poutres pour colonnes, tubes, bras et socles ; barres pour les tiges ; chape, chariot et plateforme + tête par
éléments finis (CalculiX, PLA 1,6 / 2,5 / 3,5 GPa). Hypothèses N/µm (moyen) : embout 20, pivot de chape 10, vis 10,
patins 50, broche 10. Sensibilité : vis et support à 2 N/µm → 0,52 mm ; à 0,5 N/µm → 0,92 mm sous 30 N.
Contributions (flèche supprimée si l'élément était rigide) : cage acier et bras 170 µm, chaîne de tige 141,
socles 124, plateformes et têtes 37, vis 26. Les gains ne s'additionnent pas.

## Actionneurs (`efforts_moteurs.py`)
Sous 30 N (sans le poids) : 58 N au plus dans une tige, 0,21 N·m par vis (rendement 0,3 supposé) ; 2,5 µm par micro-pas.

## Non traité
Jeux et précision ; vibrations et broutement ; fluage du PLA, chauffe des moteurs ; poids propre ; fatigue ;
commande à 13 axes (aucune carte conforme à REQ-11 trouvée) ; vitesse de broche côté pièce (un NEMA17 en courroie
ne donne qu'environ 600 tr/min, hypothèse : lent pour tourner) ; capotage, arrêt d'urgence, fins de course ([sécurité](../../docs/05-securite.md)).

## Reproduire
Dépendances : [requirements](../../cad/machine/requirements.txt). La sélection de `entretoises.py` utilise le modèle sans pièces imprimées. `geometrie.py` (≈ 4 min), `entretoises.py` (≈ 9 min, écrit
`entretoises.json`), `../../cad/machine/pieces.py` (écrit `pieces_raideurs.json`), `machine.py`, `collisions.py`,
`efforts_moteurs.py`. Au premier passage, lancer `pieces.py` avant `entretoises.py`, puis de nouveau après.
