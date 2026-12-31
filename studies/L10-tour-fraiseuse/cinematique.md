# L10 — Cinématique et contrôle des trajectoires

Date : 2026-12-30. Scripts : [cinematique.py](cinematique.py), [operations.py](operations.py),
[controle.py](controle.py), [test_mutations.py](test_mutations.py), [montage_l10.py](montage_l10.py) ; tout relancer :
`./tout.sh`. Géométrie : [`cad/l10/l10.py`](../../cad/l10/l10.py). Résultats : fichiers `sortie_*.txt`.

## Modèle
Repère pièce à l'origine au pivot Bp. `r = (−LO·sinBo − x, y, d + z − LO·cosBo)`, `d = ZO − ZP` ;
`p = Rz(−C)·Ry(−Bp)·r` ; axe outil `a = Rz(−C)·Ry(Bo−Bp)·ez`. Vérifié contre les transformations d'assemblage sur 500
tirages (calcul). Bo = Bp rend C singulier : aucune trajectoire L10 n'interpole C près de cette pose.

## Ce qui est contrôlé
- Six opérations témoins : approche, travail, retrait, puis montée à Z = 44 avant tout changement d'orientation.
- Pas tel qu'aucun point mobile ne bouge de plus de 1 mm entre deux échantillons ; C balayé sur 360° en tournage.
- Jeu ≥ 1,0 mm (câbles 2,0 mm) entre solides de corps différents ; contacts voulus listés un à un dans `controle.py`.
- Courses : 2 mm de plus à chaque extrême atteint, sans nouvelle pénétration.
- Code de sortie non nul au moindre défaut ; 13 défauts ou témoins injectés par `test_mutations.py`.
- Guidages : chaque patin reste dans la longueur de son rail du modèle aux extrêmes, marge comprise.

## Limites
- La matière enlevée n'est pas simulée : le brut reste entier. Sur les segments de travail, **tout l'outil** (queue et
  barreau compris) peut traverser le brut sans alerte : un talonnage pendant la coupe n'est pas détecté.
- Poses de gamme choisies à la main : ce n'est pas un générateur de trajectoires, et une autre gamme reste à contrôler.
- Courroies et câbles : enveloppes fixes, hypothèses de section et de rayon ; ni flexion des câbles, ni tension.
- La « marge de course » teste la collision à +2 mm et les rails du modèle, pas la longueur réelle des rails et vis achetés.
- Maillages simplifiés à 0,005 mm ; erreur de corde de l'ordre de 0,06 mm.

## Défauts trouvés et corrigés pendant L10
Frottements hérités de L9 et non vus par les contrôles précédents : vis Y sous la table, tourillon arrière contre son
montant, poulie Bo contre la bague fixe de son roulement, 0,15 mm autour du tourillon de tête. Défauts L10 : têtes de
vis du mandrin contre un roulement, câble Bo dans la colonne (sortie latérale imposée), dégagement du chariotage à
travers le brut.

Trouvés par les revues indépendantes et corrigés ensuite : chariotage arrêté avant le bas de la partie finie, téton
laissé au centre au dressage, arête du barreau hors hauteur de pointe, courroie de broche et câbles Y, Z, broche absents
du modèle, pose de changement d'outil impossible. Détail : [revues](revue.md).
