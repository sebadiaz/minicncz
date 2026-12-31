# Budget d'erreur au coin

31-12-2026. [calc/precision.js](calc/precision.js) → [resultats/precision.json](resultats/precision.json). Total = flexion (pire configuration atteignable) + somme quadratique du reste. **Le « reste » est entièrement supposé.**

| r4 | 10 N | 20 N | 50 N | 100 N |
|---|---:|---:|---:|---:|
| dessiné, 3+2 | 0,12 | 0,14 | 0,21 | 0,32 mm |
| dessiné, 5 axes | 0,14 | 0,17 | 0,24 | 0,36 mm |
| amélioré*, 3+2 | 0,06 | 0,08 | 0,14 | 0,25 mm |
| amélioré*, 5 axes | 0,10 | 0,12 | 0,19 | 0,32 mm |

\* codeurs en sortie de A et C, vis préchargées, géométrie mesurée et compensée : **non dessiné, non chiffré**.

Pour mémoire, r3 sous 50 N avec la même méthode est dans `precision.json` : environ 1,6 à 3 fois plus.

## Principaux termes (dessiné)
Mouvement perdu des réducteurs (50 µm A, 41 µm C avec 1′ supposé), vis de commerce (jeu 35 µm, pas 35 µm), équerrage 30 µm, erreur de transmission des réducteurs (25 et 20 µm), dilatation 18 µm.

## Verdict
**0,10 mm n'est pas tenu sous 50 N.** Avec la version améliorée : jusqu'à 30 N en 3+2 et 12 N en 5 axes. 0,05 mm : finition 3+2 sous 8 N seulement. 0,02 mm : non.

La mesure de l'hystérésis d'un réducteur ([essai 1](ESSAIS.md)) est ce qui peut le plus changer ce tableau.
