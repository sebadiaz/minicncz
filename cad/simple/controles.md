# Contrôles sur ordinateur

Dans `cad/simple`, avec OpenSCAD, trimesh et manifold3d :

| Commande | Durée | Ce qu'elle vérifie |
|---|---|---|
| `python3 controle.py` | 1 à 2 min | refait les STL ; maillages, ≤ 140 mm, appui ; interférences de **tous** les objets, vis et écrous compris, en 7 configurations |
| `python3 montage.py` | 5 s | 25 étapes de montage en ligne droite ; clé sur 100 vis ; vis de blocage qui touchent bien les tiges ; bagues intérieures de roulement libres |
| `python3 trajectoires.py` | 1 min | environ 1800 poses : courses X, Y, Z, angles seuls et croisés, cartes X-Z ; détail dans [trajectoires.csv](trajectoires.csv) |
| `python3 acces_outil.py` | 1 min | le barreau et la fraise atteignent-ils la pièce, dans les courses et sans toucher ; détail dans [acces_outil.csv](acces_outil.csv) |
| `python3 raideur.py` | 1 s | ordres de grandeur de flexion, joints, vibrations, vis Z |
| `python3 banc/analyse.py --autotest` | 1 s | le calcul de la fiche de contrôle |
| `python3 achats/nomenclature.py` ; `python3 vues.py` | 10 s | refont les listes ; les images |

Courses sans contact, chaque axe seul : **X −105 à 6, Y −10 à 51, Z 178 à 280** ; pièce 0 à 90°, outil −45 à 45°.

## Atteindre la pièce ([acces_outil.py](acces_outil.py))
Balaye 11 à 16 points par serrage, sur 2 rayons, plus les angles. Le tranchant est supposé à ± 4 mm de l'axe du barreau.

| | ER32 | ER40 | mandrin Ø50 (étude, X revissé 45 mm plus loin) | T1 sur vis M6 | T2 sur vis M8 |
|---|---|---|---|---|---|
| tournage, barreau droit | **16/16, dès 1 mm du nez** | **16/16** | 16/16 | **11/11** | **15/15** |
| dont barreau tourné vers le bout | 1 à 23 mm | 1 à 23 mm | 1 à 23 mm | 0 à 15 | 0 à 25 |
| dont barreau tourné vers le nez | 1 à 19 mm | 1 à 14 mm | 1 à 9 mm | 0 à 12 | 0 à 12 |
| barreau incliné à ±15° | 21/28 | 19/28 | 17/28 | 18/20 | 22/28 |
| perçage d'équerre **en bout** | pièce 60°, outil 30° **seulement** | idem | **aucun** | impossible : vis | impossible : vis |
| fraisage d'équerre **dessus** | outil 0° ; −15° ; −45° | 0 ; −15 ; −30 ; −45° | −30° seulement | 0 ; −15 ; −30 ; −45° | 0 ; −15 ; −30 ; −45° |

« Tout le brut » = **en deux réglages** : porte-barreau retourné d'un demi-tour si besoin. Ce qui bloquait avant : barreau trop court, centré, et X trop près. Corrigé par un porte-barreau
excentré de 12 mm et l'axe X vissé 4 mm plus loin. **Aucune pièce de l'axe n'a changé pour cela.**

**Règle de mouvement : reculer X à fond et monter Z à fond avant de changer un angle.** Ainsi les 49 combinaisons testées sont libres. En tournage, X laissé à −60, 10 combinaisons sur 36
font toucher le nez et l'outil. X et Z ensemble peuvent aussi se toucher : lire la carte dans [trajectoires.csv](trajectoires.csv).

## Non vérifié
Le câble de la mini-perceuse quand l'outil est incliné ; mouvements mêlant Y et l'inclinaison de la pièce ; entre deux pas de la grille ; ordre de montage de Y, Z et de la colonne ; câbles ; filets et fluage du plastique ; cotes réelles
des articles achetés ; forme réelle du tranchant ; toute coupe.

## Vérifications indépendantes
1. Montage **refusé** : deux défauts bloquants, huit importants. 2. Bloquants levés, cinq importants de plus.
3. Axe relu après corrections : **aucun bloquant**, cinq importants. Corrigés : paroi de 0,7 mm portée à 1,2 ; rondelles de roulement ; pièce de réglage imprimée debout ; vis M4 ; guide.
   Le remplacement du ressort central par deux petits ressorts et ces corrections n'ont été relus **que par les contrôles automatiques**.
4. Retenue Z et serrage : deux passes de l'agent sécurité, voir [axe-z](axe-z.md).

Restent 3,8 mm de plastique derrière les écrous M8 du pivot de la pièce : serrer modérément.
