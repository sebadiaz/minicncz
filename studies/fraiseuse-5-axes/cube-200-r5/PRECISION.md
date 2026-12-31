# Précision au coin, sous 50 N

> **Revue indépendante : FAIL.** La comparaison 3+2 n’est pas à périmètre égal et la pesanteur est sous-estimée : lire [BUGS](BUGS.md) avant d’utiliser ces chiffres.

31-12-2026. [calc/precision.js](calc/precision.js) → [precision.json](resultats/precision.json). Flexion (éléments finis) + somme quadratique d'un « reste » **entièrement supposé**.

| brut | 50 | 100 | 200 |
|---|---:|---:|---:|
| dessiné, 3+2 / 5 axes (µm) | 144 / 156 | 169 / 187 | 278 / 303 |
| amélioré*, 3+2 / 5 axes (µm) | 101 / 124 | 124 / 158 | 213 / 264 |
| effort max pour 0,10 mm, dessiné 3+2 | 22 N | 16 N | aucun |
| effort max pour 0,05 mm, amélioré 3+2 | 18 N | 13 N | 4 N |

\* codeurs en sortie de A et C, vis préchargées, géométrie compensée : non dessiné.

Aucun des trois objectifs (0,10 / 0,05 / 0,02 mm) n'est tenu à 50 N, quelle que soit la taille.

Pour le brut de 200 : r3 379 / 667 µm ; r4 209 / 240 µm, valeur sous-estimée par une erreur sur la pesanteur (jusqu'à 286 / 309 selon la revue) ; r5 278 / 303.
