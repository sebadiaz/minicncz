# Fraiseuse 5 axes r6 — pivot bas, mécanique revue

**Étude. Non fabricable en l'état, aucune cible de précision atteinte, aucune mesure, aucun achat.** Reprend la [r5](../cube-200-r5/README.md) (inchangée) et ses [défauts](../cube-200-r5/BUGS.md).

| Fichier | Contenu |
|---|---|
| [RESULTATS.md](RESULTATS.md) | comparaison r3 à r6, par brut, causes d'erreur, sensibilité, précision, efforts |
| [VALIDATION.md](VALIDATION.md) | statut de chaque exigence |
| [CONCEPTION.md](CONCEPTION.md) | ce qui a changé et pourquoi |
| [BUGS.md](BUGS.md) | défauts ouverts — à lire avant tout usage |
| [BOM.md](BOM.md), [ASSEMBLY.md](ASSEMBLY.md), [SAFETY.md](SAFETY.md), [CRITERES.md](CRITERES.md) | achats, montage, risques, seuils |
| [maquette.html](maquette.html) | 3D, vue éclatée, coupe, volume balayé |
| [vues/profil.png](vues/profil.png), [plans](plans/plaques.svg), [débit](plans/debit.md) | profils à 0, 45, 90, ±110° ; contours cotés |

## Reproduire
```
sh calc/variantes.sh && node analyse.js && node check_path.js && node calc/sens_de_a.js && node calc/collisions.js && gzip -9nf *.csv resultats/accessibilite.csv
node calc/equilibrage.js && node calc/efforts.js && node calc/alternatives.js
cd fem && FEM_CACHE=/tmp/femcache6 python3 etude.py && cd ..     # 4 à 5 h, 4 cœurs, 15 Go
python3 calc/assemblage.py && node calc/precision.js && node calc/rapport.js
node export.js && node vues.js && node plans.js && node check_viewer.js && node test.js
```
`resultats/anciens.json.gz` (matrices r3 à r5) se régénère avec `calc/anciens.py` à partir des caches de leurs études.
