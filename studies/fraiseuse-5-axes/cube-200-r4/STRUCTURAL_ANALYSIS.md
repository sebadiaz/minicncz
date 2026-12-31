# Analyse de structure (éléments finis)

31-12-2026. [fem/](fem/) : Gmsh → CalculiX, tétraèdres à 10 nœuds, géométrie exportée de `model.js`. **Calculs sur hypothèses, aucune mesure.**

```sh
python3 fem/fem.py                     # poutre témoin
FEM_CACHE=/tmp/femcache python3 fem/etude.py        # plus d'une heure sur 4 cœurs
FEM_CACHE=/tmp/femcache python3 fem/accessible.py   # après etude.py
python3 fem/sensibilite.py .           # que gagne-t-on en rigidifiant un groupe ?
```

## Modèle et conditions
- Deux chaînes séparées : **outil** (banc appuyé à ses quatre coins, portique, coulant, broche) et **pièce** (semelles A collées, paliers, réducteurs, berceau, plateau, brut).
- **Contacts vissés = collés** : optimiste. Alu E = 70 GPa, acier 210 GPa.
- Patins : blocs à raideur équivalente 150 N/µm. Roulement de sortie des réducteurs : anneau calibré à 270 kN·m/rad en basculement. Palier gauche : libre en rotation et en axial.
- Ajoutés analytiquement : torsion des axes A et C, vis (60 N/µm), broche (20 N/µm).

## Vérification
Console témoin : 1,6 % au plus sur la flèche, 0,3 % sur le premier mode. Convergence r4 : 1,1 % (outil) et 1,0 % (pièce) entre 14 et 10 mm. Le balayage des orientations utilise 30 mm (pièce) et 20 mm (outil), à quelques pour cent du maillage fin.

## Résultats : [resultats/structure.json](resultats/structure.json), [accessible.json](resultats/accessible.json)

Déplacement relatif outil / pièce, µm par newton :

| | r3 3+2 | r4 3+2 | r3 5 axes | r4 5 axes |
|---|---:|---:|---:|---:|
| **configurations réellement atteignables (pire)** | 3,21 | **2,21** | 6,13 | **2,46** |
| pires positions combinées (majorant) | 4,13 | 3,16 | 7,08 | 3,31 |

À 10 / 20 / 50 / 100 N en r4 : 22 / 44 / 111 / 221 µm en 3+2, 25 / 49 / 123 / 246 µm en 5 axes.

## Ce qui limite
- r3 : basculement du plateau sur le RB 8016 (côté pièce de 1,45 à 0,23 µm/N s'il était rigide). Corrigé par le roulement du réducteur.
- r4 : la fraise de 25 mm en Ø6 acier vaut à elle seule 0,39 µm/N (une fraise carbure en vaut environ le tiers), puis les patins, puis les axes A et C.
- Modes propres de structure : 52 Hz (outil), 50 Hz (pièce). Avec la souplesse des réducteurs, **A résonne vers 33 Hz** et C vers 67 Hz : accélérations à limiter, à mesurer.
- Pesanteur : le berceau se déforme de 13 à 80 µm selon A (205 en r3), compensable en partie par une table.

## Non fait
Contacts et serrages réels, précontrainte des vis, amortissement, réponse forcée, thermique, rails non plans sur tubes bruts, serrages manuels (supposés à 50 kN·m/rad).
