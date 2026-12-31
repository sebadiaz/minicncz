# Validation (généré par `node test.js`, ne pas éditer)

Statuts : **VALIDÉ** (vérifié dans le modèle), **ÉCHEC**, **À CONFIRMER** (passe sur hypothèse ou source non relue), **DONNÉES INSUFFISANTES** (jamais compté comme réussi). Aucune mesure physique.

VALIDÉ : 21 · ÉCHEC : 9 · À CONFIRMER : 11 · DONNÉES INSUFFISANTES : 10

## Géométrie (modèle d’encombrement)

| Contrôle | Statut | Détail |
|---|---|---|
| rotation A/C outil retiré | VALIDÉ | 3240 / 3240 |
| X/Y outil retiré | VALIDÉ | 81 / 81 |
| approches sur cinq faces | VALIDÉ | 605 / 605 |
| parcours des coins | VALIDÉ | 855 / 855 |
| positions coordonnées | VALIDÉ | 121 / 121 |
| aucune pièce flottante (pose neutre) | VALIDÉ | tout raccordé |
| montage : interpénétrations et patins, tendeurs aux deux bouts | VALIDÉ | 68 poses |
| pile coaxiale C sans interpénétration (rayon, z) | VALIDÉ | 11 pièces |
| courroie A1 : longueur catalogue à l’entraxe dessiné | VALIDÉ | E = 154.23 mm, L = 600 |
| courroie A2 : longueur catalogue à l’entraxe dessiné | VALIDÉ | E = 242.79 mm, L = 850 |
| courroie C : longueur catalogue à l’entraxe dessiné | VALIDÉ | E = 127.31 mm, L = 625 |
| entraxes du dessin conformes aux courroies | VALIDÉ | A1, A2, C |
| tournant / fixe : jeu minimal strictement positif (≥ 0,5 mm) | VALIDÉ | 1 mm : disque frein A -1 / colonne butee A -1 |

## Volume d’usinage

| Contrôle | Statut | Détail |
|---|---|---|
| balayage A/C raffiné : aucune collision | VALIDÉ | 6060 poses, distance mini 1 mm (disque frein A -1 / colonne butee A -1) |
| huit sommets du cube accessibles | VALIDÉ | 8 / 8 |
| face dessus (arêtes comprises) | VALIDÉ | 81 / 81 |
| face dessous (arêtes comprises) | À CONFIRMER | 0 / 81 : face de bridage, reprise obligatoire |
| face X+ (arêtes comprises) | VALIDÉ | 81 / 81 |
| face X- (arêtes comprises) | VALIDÉ | 81 / 81 |
| face Y+ (arêtes comprises) | VALIDÉ | 81 / 81 |
| face Y- (arêtes comprises) | VALIDÉ | 81 / 81 |
| dégagement de changement d’outil à A = 0, Z en haut | À CONFIRMER | 140 mm ; besoin réel (porte-outil) non défini |
| changement d’outil à n’importe quel angle A | ÉCHEC | -15.8 mm : le plateau basculé dépasse la pointe ; revenir à A = 0 obligatoire |
| câbles, flexibles, aspiration, enceinte | DONNÉES INSUFFISANTES | non modélisés |

## Transmissions

| Contrôle | Statut | Détail |
|---|---|---|
| courroie A1 : capacité au couple moteur maximal | À CONFIRMER | capacité / couple moteur maximal = 2.71, exigé 2 (facteur de service supposé ; table HTD appliquée au GT3) |
| courroie A2 : capacité au couple moteur maximal | ÉCHEC | capacité / couple moteur maximal = 1.8, exigé 2 (facteur de service supposé ; table HTD appliquée au GT3) |
| courroie C : capacité au couple moteur maximal | À CONFIRMER | capacité / couple moteur maximal = 2.28, exigé 2 (facteur de service supposé ; table HTD appliquée au GT3) |
| A : couple de service ≤ 50 % du disponible | À CONFIRMER | 16.8 N·m pour 34.6 N·m |
| C : couple de service en 5 axes ≤ 50 % du disponible | ÉCHEC | 8.8 N·m pour 10.9 N·m |
| C : coupe indexée tenue par la bride | DONNÉES INSUFFISANTES | 14.1 N·m à tenir ; bride sans actionneur |
| A : frein | DONNÉES INSUFFISANTES | disque et plaquettes sans actionneur ni fail-safe |
| A : maintien à la coupure (équilibrage 525 N) | DONNÉES INSUFFISANTES | résiduel 4.7 N·m calculé ; aucun vérin choisi ; réversibilité non mesurée |
| tendeurs : course ±6 mm sans collision | VALIDÉ | allongement et jeu de montage requis par Gates : non lus |
| alésages catalogue des poulies compatibles des arbres | À CONFIRMER | 26T sur Ø16 (9,5 à 17,46), 18T sur moteur Ø8 (6,35 à 9,5), 112T douille 2012 sur Ø40, 90T douille 1610 sur Ø20 |
| liaison arbre-moyeu (clavette, douille) : couple | DONNÉES INSUFFISANTES | non dimensionnée ni dessinée en détail |

## Roulements et arbres

| Contrôle | Statut | Détail |
|---|---|---|
| RB 8016 : sécurité statique ≥ 3 | À CONFIRMER | fs = 21.9, M = 70.4 N·m ; formule et épaulements (88/110 ou 91/111) à confirmer |
| 7008 (paire) et 6008 : sécurité statique ≥ 3 | À CONFIRMER | fs = 24.3 et 12.7 |
| 6004 de l’arbre relais : sécurité statique ≥ 3 | À CONFIRMER | fs = 4.4 |
| ajustements, précharge, rigidité des roulements | DONNÉES INSUFFISANTES | aucune valeur constructeur de rigidité lue |

## Précision au coin du brut

| Contrôle | Statut | Détail |
|---|---|---|
| 0.1 mm avec le dessin actuel | ÉCHEC | effort max par la seule flexion nominale : 27.2 N indexé, 14.9 N en continu ; jeux et pas : voir précision |
| 0.05 mm avec le dessin actuel | ÉCHEC | effort max par la seule flexion nominale : 13.6 N indexé, 7.5 N en continu ; jeux et pas : voir précision |
| 0.02 mm avec le dessin actuel | ÉCHEC | effort max par la seule flexion nominale : 5.4 N indexé, 3 N en continu ; jeux et pas : voir précision |
| 0.01 mm avec le dessin actuel | ÉCHEC | effort max par la seule flexion nominale : 2.7 N indexé, 1.5 N en continu ; jeux et pas : voir précision |
| titane | ÉCHEC | aucun effort de coupe établi ; la flexion dépasse 0,1 mm au-delà de 27.2 N |
| vibrations, fréquences propres, broutement | DONNÉES INSUFFISANTES | non calculés |

## Sécurité

| Contrôle | Statut | Détail |
|---|---|---|
| arrêt d’urgence et coupure de puissance | DONNÉES INSUFFISANTES | non dessinés |
| fins de course et prises d’origine X, Y, Z, C | DONNÉES INSUFFISANTES | non dessinés |
| butées mécaniques A | À CONFIRMER | dessinées, énergie d’impact non calculée |
| carters de courroie | À CONFIRMER | A2 et fond C seulement ; A1 et poulies côté intérieur ouverts |
| rupture de vis Z | ÉCHEC | aucune seconde retenue |
| enceinte, copeaux, lubrification | DONNÉES INSUFFISANTES | non dessinés |
