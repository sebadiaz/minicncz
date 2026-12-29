# ADR-002 — Effort de coupe de dimensionnement : 5 N

Date : 2026-12-29. Statut : **accepté par le mainteneur** (exigence).

## Décision
La machine est dimensionnée pour **5 N** sur la pointe d'outil (micro-usinage, petites passes), à la place des
30 N proposés. 30 N n'est plus un cas de dimensionnement.

## Conséquences (calcul sur hypothèses, rien de mesuré)
Couple moteur NEMA17 supposé 0,4 N·m, rendement de courroie 0,9, bras Bo 80 mm, Bp 44 mm, C 30 mm ;
gravité 0,19 (Bo) et 0,37 N·m (Bp).

| Axe | Besoin | Moteur seul après réduction | Marge |
|---|---|---|---|
| Bo (26/8) | 0,59 N·m | 1,17 N·m | 2,0 |
| Bp (26/8) | 0,59 N·m | 1,17 N·m | 2,0 |
| C (14/8) | 0,15 N·m | 0,63 N·m | 4,2 |

- C n'a pas besoin de frein ; Bp et Bo gardent leurs vis-freins en complément (jeu des courroies).
- Suppose des courroies dentées, **pas encore dessinées**, et un moteur maintenu sous tension.
- La précision reste à mesurer : la flèche simulée à 5 N (≈ 0,05 mm) consomme toute la cible REQ-06.

## Limites de ce calcul
Les rapports 26/8 et 14/8 sont des rayons du modèle, pas des nombres de dents. 0,4 N·m est un couple de maintien
supposé, plus faible en mouvement. La gravité suppose un moteur C de 0,28 kg et une broche de 0,35 kg. Moteur hors
tension, Bp n'est probablement pas tenu sans serrer les vis-freins.
