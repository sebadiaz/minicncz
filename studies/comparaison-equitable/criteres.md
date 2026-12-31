# Comparaison équitable : critères fixés avant exécution

Date : 2026-12-30. Ce fichier est commité **avant** le modèle. Toute modification ultérieure est datée en bas de page.
Remplace, pour la décision, la [première comparaison](../comparaison-architectures/README.md), conservée telle quelle.

## Ce qui était inéquitable
| Défaut de la première comparaison | Effet | Correction |
|---|---|---|
| Colonnes en aluminium pour tous, mais tiges de tripode imposées en PLA | contre F, G | deux classes de matériau, appliquées à toutes les variantes |
| Angle mal partagé (jusqu'à 60° côté outil) | contre F, G | partage égal de l'angle relatif entre les deux tripodes |
| Tours portant les rails des tripodes supposées rigides | pour F, G | tours modélisées, même règle de section |
| Sections figées, choisies pour L10 | contre B à G | sections optimisées à **volume de matière identique** |
| Jeu total compté en ± | tous, ×2 | [conventions](../conventions/README.md) |
| Cinq cotes d'interface fausses | tous | corrigées et contrôlées contre la CAO |

## Identique pour toutes
- Effort de 5 N en boucle fermée, mêmes points de coupe et mêmes angles relatifs (-30 à 90°), pièce T2, même broche C,
  même mandrin, mêmes porte-outils, mêmes tubes de bâti, mêmes raideurs et jeux de liaison.
- Classe **IMP** : tous les membres hors bâti en PLA plein. Classe **HYB** : chaque membre droit devient un tube
  aluminium de même section extérieure, paroi 2 mm, avec un assemblage souple à chaque bout (raideur des pieds de bâti).
- Volume : à la classe IMP, la somme des volumes des membres est plafonnée à celle de A ; chaque groupe de membres peut
  varier de 0,6 à 1,8 fois ses dimensions. Même recherche, même nombre d'itérations pour toutes.
- Les tripodes sont essayés aussi avec une base d'outil inclinée de 30° (course de chaque côté réduite de ±45 à ±30° +/-).

## Mesures calculées
| ID | Grandeur | Seuil |
|---|---|---|
| P1 | flèche relative, pire pose, niveau moyen | ≤ 15 µm (inchangé) |
| P2 | jeu à la pièce, demi-largeur, pire cas, composants courants | ≤ 15 µm (inchangé) |
| P3 | effort maximal dans chaque famille de liaisons sous 5 N = précharge minimale à fournir | publié, pas de seuil |
| P4 | demi-cône balayé par les rotules des tripodes | publié ; à comparer à une fiche réelle |
| P5 | nombre d'axes motorisés et de liaisons à jeu dans la chaîne | publié |

## Décision
- X **bat** Y si flèche X/Y ≤ 0,75 dans au moins 95 % des tirages appariés **et** jeu X ≤ jeu Y aux trois niveaux.
- X est **éliminée** seulement si une même autre variante la bat en classe IMP **et** en classe HYB, sections optimisées.
- X est **retenue** seulement si elle bat toutes les autres dans les deux classes. Sinon : BLOCKED, avec la donnée qui
  départagerait. Collisions, résistance, fluage et modes propres : NOT RUN ici, donc aucune fabrication autorisée.
- Contrôles : console analytique ; somme des énergies = déplacement ; à sections d'origine et classe IMP, A est comparée
  aux 65,8 µm de L10 (indicatif : les deux modèles partagent leurs hypothèses).

## Modifications datées
**2026-12-30, après une première exécution rejetée.** L'optimiseur retenait comme point de départ des sections dépassant
le plafond de volume (B 1140, C 1363, D 1003, G 936 et E 1051 cm³ pour 765 admis). Corrigé pour appliquer le critère écrit
plus haut, avec une assertion ; aucun seuil modifié. Ajout d'une borne favorable (membres rigides), hors décision.

**2026-12-30, avant l'exécution retenue.** Terme oublié signalé par le métrologue : le jeu axial des roulements à gorge
(environ 8 fois le jeu radial) et celui des paliers de vis. Ajouté à toutes les variantes. Les pivots de jambes gardent
leur jeu radial dans toutes les directions : hypothèse **favorable** aux tripodes.

**2026-12-30, avant l'exécution retenue.** Jeux repris de [hypotheses.py](../conventions/hypotheses.py), communs à toutes les
études (écrou 0,05/0,15/0,30 mm, palier de vis 688).

**2026-12-30, après [revue indépendante](revue.md), avant la deuxième exécution retenue.** Seuils et règle d'élimination inchangés.
- Géométrie des tripodes balayée ([balayage.txt](balayage.txt), 60 dessins) : jambe, rayon, écartement des pivots, base. G et I (70/150)
  sont remplacées par J (55/80) et K (70/65) ; leurs résultats restent dans [sortie-v1.txt](sortie-v1.txt).
- Tourillon de A et C en tube aluminium dans la classe tube, comme l'exigeait déjà ce fichier.
- Base d'outil des tripodes à hauteur fixe : la course Z est dans les tours, dont la longueur compte. Portique rapproché de la base inclinée.
- « Volume identique » s'entend du **gabarit extérieur** ; la matière réelle des membres et du bâti est publiée à côté.
- La condition de réouverture (flèche/A ≤ 1), plus dure que l'élimination, est supprimée : la règle écrite plus haut vaut pour toutes.
- Les cotes de A à E restent celles de L10 : l'exploration géométrique favorise désormais les tripodes.
