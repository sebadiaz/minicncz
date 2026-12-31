# Budget de précision

31-12-2026. [calc/precision.js](calc/precision.js) → [resultats/precision.json](resultats/precision.json). Erreur au coin du brut. **Aucune mesure** ; hors flexion, toutes les contributions sont des ordres de grandeur supposés.

`erreur linéaire = rayon × angle (rad)` : 0,01° à 150 mm = 0,026 mm.

| Dessin actuel, raideurs nominales | 10 N | 20 N | 50 N |
|---|---:|---:|---:|
| indexé (frein et bride) | 0,14 mm | 0,18 mm | 0,29 mm |
| 5 axes continu | 0,37 mm | 0,44 mm | 0,64 mm |

| Avec codeurs sur A et C, vis préchargées, géométrie compensée (non dessiné) | 10 N | 20 N | 50 N |
|---|---:|---:|---:|
| indexé | 0,11 mm | 0,15 mm | 0,26 mm |
| 5 axes continu | 0,36 mm | 0,43 mm | 0,63 mm |

Un codeur ne supprime pas le jeu de la courroie quand l'effort s'inverse : en continu, le gain est presque nul.

## Objectifs

| Au coin | Atteint ? | Effort maximal par la seule flexion : indexé / continu | Raideur A requise (50 N, moitié de la cible) |
|---:|---|---|---:|
| 0,10 mm | non | 27 N / 15 N | 30 000 N·m/rad |
| 0,05 mm | non | 14 N / 8 N | 60 000 |
| 0,02 mm | non | 5 N / 3 N | 150 000 |
| 0,01 mm | non | 3 N / 2 N | 300 000 |

## Ce qui est réaliste

Bois, cire, plastiques en finition légère et indexée : **0,15 à 0,3 mm** au coin d'un brut de 200 mm. Près de l'axe de rotation les erreurs angulaires diminuent. Aluminium : ébauche seulement, précision non tenue. **Titane : exclu.** 0,02 mm demande une autre machine (réducteurs ou entraînement direct, rigidité bien supérieure), pas un réglage.
