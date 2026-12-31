# Défauts

31-12-2026.

## Corrigés
| Défaut | Correction |
|---|---|
| r3 : « huit sommets » VALIDÉ 0/8 si la liste est vide ; faces absentes ignorées (signalé par le mainteneur) | [verif.js](verif.js), utilisé par r3 et r4, 46 tests négatifs |
| r3 et r4 : pires positions d'outil et de pièce combinées même si incompatibles | [accessible.json](resultats/accessible.json) ; les deux valeurs sont publiées |
| r3 : plateau C basculant sur le roulement | roulement de sortie du réducteur |
| r4 en cours : palette de 220 mm gênant la fraise, molette du frein dans le disque, chariot X dans le support du moteur Z | cotes reprises |

## Constats de la revue indépendante du 31-12-2026 (verdict : FAIL)
| Gravité | Défaut | État |
|---|---|---|
| bloquant | vis de palette impossibles à poser | ouvert en r4 (la r5 supprime les entretoises) |
| bloquant | gain 3+2 sur r3 dû à la raideur supposée du réducteur : 2,32 / 2,63 / 3,40 µm/N à 270 / 135 / 60 kN·m/rad (r3 : 3,21) | statut abaissé ; mesure nécessaire |
| bloquant | aucune interface moteur (Ø8) / réducteur (alésage 19) | ouvert |
| bloquant | quatre contrôles « VALIDÉ » sans données | **corrigé**, tests négatifs ajoutés |
| majeur | pesanteur : différence de normes au lieu de vecteurs ; 83 à 160 µm et non 67 (total 5 axes à 50 N jusqu'à 309 µm) | ouvert en r4 |
| majeur | moteurs X et Z absents des modes : 49,99 Hz au lieu de 51,8 | ouvert en r4 |
| majeur | banc : semelles encastrées côté pièce, matière non décidée | ouvert |
| majeur | arbre A gauche sans liaison à la joue ; sa torsion oubliée (+20 % sur ce terme) | ouvert |
| majeur | réducteur C : 1,11 kg dans les masses, 2,2 dans la FEM, 3,2 au catalogue | ouvert en r4 |

## Ouverts, par gravité
1. Précision : aucun objectif tenu sous 50 N.
2. Raideur, hystérésis, perçages et alésage d'entrée du réducteur HHT inconnus.
3. Aucune seconde retenue si la vis Z casse.
4. Axe A : couple de service à 53 % du disponible (limite 50 %).
5. Résonance de A vers 33 Hz.
6. Tubes d'acier bruts : faces de rails à dresser, procédé non éprouvé.
7. Câbles, fins de course, arrêt d'urgence, enceinte non dessinés.
8. Vérin, serrages manuels, vis, rails, broche sans référence.
9. Butées A et disque gauche à 1 mm ; changement d'outil seulement à A = 0.
10. Cubes plus petits que 200 mm partiellement accessibles.
