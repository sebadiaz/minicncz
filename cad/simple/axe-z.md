# Axe Z : ne pas tomber sans énergie

La vis Tr8x2 ne suffit pas : elle se dévisse seule si le frottement descend sous **0,09** (calcul, [raideur.py](raideur.py)), ce qu'une bonne graisse peut donner. Le second écrou à ressort
n'est pas une sécurité non plus.

## Maquette manuelle : retenu
**Deux bagues fendues en acier Ø12, une par tige, serrées juste sous le chariot Z** (objet `z_butees` du dessin). Elles ne dépendent ni de la vis Tr8 ni des écrous.
Elles dépendent encore du bout palier imprimé : les tiges y reposent sur un fond de 2 mm, en plus des vis M4. **La cale de bois reste donc obligatoire** dès que des mains passent dessous.
Les bagues portent sur la tête des vis M3 du chariot : normal.
1. Avant de mettre les mains ou un outil sous la tête, ou de démonter vis, écrou ou accouplement : descendre jusqu'aux bagues, les serrer, **puis** pousser vers le bas pour vérifier.
2. Dans tous les cas, cale de bois sous le support d'outil.
3. Une seule bague doit pouvoir tenir la tête (2,5 à 4,5 kg supposés, soit 25 à 45 N). **À essayer avec 100 N, tête posée sur cale**, après validation : tenue des bagues non sourcée.

Avec elles, Z descend jusqu'à `pz` = 181.

## Motorisation : à étudier, rien d'autorisé
| Solution | Pour | Contre |
|---|---|---|
| **Bagues + frein à ressort sur la vis** (serré sans courant) | standard, agit coupure comprise | ne protège pas d'un écrou cassé : les bagues restent |
| Contrepoids | simple, agit toujours | masse en plus, câble à protéger ; ne bloque pas |
| Ressort à gaz | compact | force fixe, s'use |
| Moteur alimenté à l'arrêt | gratuit | **refusé** : tombe avec le courant |

Proposition : frein à ressort dimensionné à deux fois la charge, bagues gardées. À faire relire par une personne qualifiée.
