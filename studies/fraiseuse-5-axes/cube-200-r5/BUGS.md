# Défauts ouverts

31-12-2026. Géométrie : aucune collision connue dans les contrôles.

## Revue indépendante du 31-12-2026 : **FAIL**
| Gravité | Constat (non corrigé) |
|---|---|
| bloquant | bride C impossible à serrer avec le brut de 200 (2 mm entre la vis et le cube) |
| bloquant | pesanteur sans la torsion de l'axe A : écart réel d'environ 169 µm (rappel 155 N) ou 89 µm (335 N), pas 63,5 ; total 3+2 dessiné d'environ 363 ou 296 µm, pas 278 ; la r4 a la même omission |
| majeur | comparaison 3+2 à périmètre inégal : 2,25 à 3,49 µm/N selon la convention de serrage ; « pire que r3 » **non établi**. En 5 axes, r5 reste 38 % plus souple que r4 |
| majeur | rappel dessiné irréalisable avec un vérin à gaz (course 103 mm, longueur fermée 150) |
| majeur | premier mode de machine : résonance de A à 37 Hz, donc sous les 50 Hz |
| mineur | pile coaxiale C sans contrôle dans `test.js` ; résultats JSON sans empreinte du modèle |

## Autres défauts
| Gravité | Défaut |
|---|---|
| bloquant | aucune interface moteur (Ø8) / réducteur (alésage 19), pont sans passage d'arbre |
| bloquant | pas de seconde retenue de A, centre de gravité au-dessus de l'axe |
| majeur | précision : aucun objectif tenu à 50 N |
| majeur | couple A du brut de 200 au-dessus de 50 % même avec rappel réglé |
| majeur | un rappel unique ne convient pas à toutes les tailles ; accrochage non conçu |
| majeur | raideur, hystérésis et perçages du réducteur inconnus |
| majeur | bridage des bruts de 50 et 100 non conçu |
| majeur | arbre A gauche sans liaison dessinée à la joue ; banc non décidé ; flexion du banc sous les paliers ignorée |
| moyen | à +110° le coulant Z heurte le brut là où −110° passe |
| moyen | résonance de A vers 37 Hz (brut 200) |
| moyen | jeu de 1 mm entre disque gauche et colonne de butée : aucune marge |
| moyen | câbles, fins de course, arrêt d'urgence, enceinte, goupille de A non dessinés |
