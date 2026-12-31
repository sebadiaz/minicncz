# Volume d'usinage et collisions

31-12-2026. [calc/collisions.js](calc/collisions.js) → [resultats/collisions.json](resultats/collisions.json), carte point par point [accessibilite.csv](resultats/accessibilite.csv.gz). Contrôle sur enveloppes (boîtes, cylindres traités en boîtes) : prudent, mais aveugle à ce qui n'est pas dessiné (câbles, flexibles, aspiration, enceinte, serrage réel).

Brut de 200 : diagonale de face 282,8 mm, diagonale spatiale 346,4 mm ; centre du cube sur l'axe A, sur l'axe C.

- Balayage A de −110 à +110° et C sur 360°, pas de 5° × 10°, raffiné près des passages serrés.
- Accessibilité : grille de 25 mm sur les six faces, arêtes et sommets compris, avec une orientation A/C au moins et une descente d'outil échantillonnée.
- Les **huit sommets** et les cinq faces libres sont accessibles. La face de bridage ne l'est pas : reprise obligatoire.
- Changement d'outil : **A = 0** obligatoire.
- Tailles de brut : l'essai des cubes de 100 et 150 mm échoue sur une partie des faces avec les orientations du harnais (outil de 25 mm trop court près du plateau) : à étudier, pas un résultat de la carte complète.

Chiffres à jour : [VALIDATION.md](VALIDATION.md). La [maquette](maquette.html) montre la carte (case « Zones d'accès ») et le volume balayé.
