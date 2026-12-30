# Contrôles sur ordinateur

Dans `cad/simple`, avec OpenSCAD, trimesh et manifold3d :

| Commande | Durée | Ce qu'elle vérifie |
|---|---|---|
| `python3 controle.py` | 1 à 2 min | refait les STL ; maillages, ≤ 140 mm, appui ; interférences de **tous** les objets, vis et écrous compris, en 6 configurations |
| `python3 montage.py` | 5 s | 25 étapes de montage en ligne droite ; clé sur 100 vis ; vis de blocage qui touchent bien les tiges ; bagues intérieures de roulement libres |
| `python3 trajectoires.py` | 1 min | 1614 poses : courses X, Y, Z, angles seuls et croisés, cartes X-Z ; détail dans [trajectoires.csv](trajectoires.csv) |
| `python3 raideur.py` | 1 s | ordres de grandeur de flexion, joints, vibrations, vis Z |
| `python3 banc/analyse.py --autotest` | 1 s | le calcul de la fiche de contrôle |
| `python3 achats/nomenclature.py` ; `python3 vues.py` | 10 s | refont les listes ; les images |

Courses sans contact, chaque axe seul : **X −101 à 10, Y −10 à 51, Z 181 à 280** ; pièce 0 à 90°, outil −45 à 45°. **Pas de combinaison libre pour autant** : X et Z ensemble peuvent se
toucher, surtout le berceau et le support d'outil. Lire la carte avant de bouger les deux.

## Non vérifié
Mouvements mêlant Y et les angles à toutes les hauteurs ; entre deux pas de la grille ; clés coudées dans les coins ; ordre de montage de Y, Z et de la colonne ; câbles ; filets et fluage
du plastique ; cotes réelles des articles achetés ; toute coupe. Le barreau de tournage atteint le bout du brut, pas toute sa longueur près de la pince.

## Vérification indépendante
Un second agent a relu le montage le 2026-12-30 et l'a d'abord **refusé** : deux défauts bloquants (vis de blocage trop courtes, corps de broche frottant sur la bague intérieure) et huit
importants, invisibles aux premiers contrôles. Seconde passe : bloquants levés, puis cinq points importants de plus, surtout dans les documents, corrigés ensuite.
**Ces dernières corrections n'ont été relues que par les contrôles automatiques.** Restent des parois de 0,8 à 1 mm entre certains perçages, et 3,8 mm de plastique derrière les
écrous M8 du pivot de la pièce : serrer modérément.
