# Défauts

31-12-2026.

## Corrigés
| Défaut | Correction |
|---|---|
| r3 : « huit sommets » VALIDÉ 0/8 si la liste est vide ; faces absentes ignorées (signalé par le mainteneur) | [verif.js](verif.js), utilisé par r3 et r4, 46 tests négatifs |
| r3 et r4 : pires positions d'outil et de pièce combinées même si incompatibles | [accessible.json](resultats/accessible.json) ; les deux valeurs sont publiées |
| r3 : plateau C basculant sur le roulement | roulement de sortie du réducteur |
| r4 en cours : palette de 220 mm gênant la fraise, molette du frein dans le disque, chariot X dans le support du moteur Z | cotes reprises |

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
