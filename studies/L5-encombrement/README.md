# L5 — Encombrement des broches dans les tripodes (première vérification)

Date : 2026-12-29. **Calcul géométrique simplifié, non relu.** Broche cylindrique, tiges de rayon 8 mm, jeu 3 mm, θ ≤ 30° (β = 30°). Glissières, bâti, mandrin, câbles et second tripode non pris en compte : les diamètres réels admissibles sont plus petits.

## Résultat ([sortie.txt](sortie.txt))

Diamètre maximal du corps de broche selon sa longueur **derrière** le plan des rotules (mm) :

| Géométrie | 0 | 20 | 40 | 60 | 100 |
|---|---|---|---|---|---|
| 45/45/90 | 60 | 44 | 27 | 11 | impossible |
| 55/55/110 | 78 | 62 | 46 | 29 | impossible |
| 70/70/150 | 105 | 89 | 72 | 55 | 22 |

**Une broche longue ne peut pas traverser la plateforme** : elle heurte les tiges à l'inclinaison. Elle doit être presque entièrement devant, ce qui éloigne le point de coupe et assouplit la machine. Pire flèche pour 55/55/110, F = 30 N, k = k_t = 10 N/µm, h appliqué aux deux côtés (majorant) : h = 100 mm : 24 µm ; 150 : 45 µm ; 230 : 94 µm.

## Conséquences
- **La broche 500 W (Ø52, environ 200 mm) est à écarter** pour ce montage.
- **Côté outil** : un moteur 775 à pince ER11 (corps d'environ Ø42 × 67 mm d'après des annonces [Amazon](https://www.amazon.fr/coupe-tige-dextension-refroidie-bricolage-pr%C3%A9cision/dp/B0CTGZDKWM) lues en extrait) tiendrait dans la compacte avec 20 mm derrière, h d'environ 100–120 mm. Faux-rond, rigidité des roulements et expédition par Amazon **non vérifiés** ; un faux-rond trop grand compromettrait ±0,05.
- **Côté pièce** : mandrin, rotation de tournage et indexation C dans une tête courte restent **sans solution**. C'est le point le plus difficile : moteur déporté (courroie) et palier court à étudier ; un palier imprimé portant un mandrin tournant exige une justification de sécurité.

Reproduire : `python3 studies/L5-encombrement/broche.py > studies/L5-encombrement/sortie.txt`.
