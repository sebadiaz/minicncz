# Conception pour petite imprimante FDM

Statut : exigence du mainteneur. La machine doit être conçue **autour de sa fabricabilité avec une petite imprimante**, et non conçue en métal puis simplement réduite en maquette plastique. La Tronxy X1 (volume nominal supposé 150 × 150 × 150 mm, à mesurer ; configuration et plateau à vérifier) est la référence d'entrée. Ne pas exiger d'autre imprimante, CNC, tour ou kit pour le premier niveau.

## Cadre confirmé par le mainteneur (2026-12-29)
Tronxy X1 standard : volume nominal 150 × 150 × 150 mm, **non vérifié physiquement** ; pièces conçues dans 140 mm par axe (indicatif). PLA pour les maquettes ; étudier les autres matériaux sans supposer plateau chauffant ni enceinte. Le PLA des maquettes ne préjuge pas du matériau d'une pièce sous charge (fluage et température à étudier). Toute exception à l'impression est justifiée par une contrainte mécanique, de précision ou de sécurité.

## Objectifs mesurables
- Quasi-totalité des pièces spécifiques fabriquées à la maison avec la petite FDM. Cible de travail proposée pour quantifier l'ambition : ≥ 90 % des références spécifiques uniques imprimées directement, à confirmer après inventaire (non démontré, non contraignant face à la sécurité). Publier aussi le taux pondéré par le nombre réel de pièces, sans fractionnement artificiel pour améliorer cet indicateur.
- Mesurer séparément la part imprimée directement, la part réalisée grâce à un moule/gabarit imprimé, les composants standard et les fabrications sous-traitées. Un moule imprimé produisant une pièce minérale n'est pas une pièce finale FDM.
- Pour chaque référence finale imprimable : bornes XYZ après orientation, volume réellement disponible, supports/adhérence et dégagements, durée et masse estimées, matériau compatible avec la configuration réelle, fonction, limites et plan de contrôle. Concevoir de préférence sous 140 × 140 × 140 mm comme enveloppe de départ conservatrice ; ce chiffre n'est pas une mesure de la Tronxy et n'autorise pas de print sans tranchage vérifié.
- Fractionner les grandes pièces en modules **fonctionnels** remplaçables ; contrôler interfaces, alignement, montage, jeu, dérive et accès. Le nombre de joints a un coût mécanique.

## Catégories à inventorier
| Famille | Option prioritaire à étudier, pas décision de fabrication |
|---|---|
| Caches, capots non protecteurs, boîtiers, passe-câbles, butées non critiques | Impression directe |
| Gabarits, supports de mesure temporaires, guides de montage, guides de perçage | Impression directe, fonction et tolérance à vérifier |
| Corps, supports et interfaces des modules | Comparer FDM directe avec renforts standard, éléments sandwich, ou moule imprimé ; qualification nécessaire |
| Bâti | Assemblage modulaire imprimé ou moules imprimés pour structure minérale, à comparer aux rails/profilés standard ; rigidité et stabilité à démontrer |
| Articulations, vis, rails et roulements | Réaliser les pièces de forme imprimables autour des organes de précision standard ; choisir les organes sous charge après revue |
| Broches, mandrin, outils de coupe, organes tournants rapides et protection de confinement | Composants qualifiés ; ne pas remplacer par impression FDM non justifiée |
| Electronique, moteurs, câblage, visserie | Acheter composants standard nécessaires ; imprimer boîtiers/interfaces admissibles |

L'objectif de maximisation n'est pas de faire un mandrin ou une broche imprimés en plastique. Les pièces critiques de rotation, de maintien, de structure et de protection ne seront pas mises en service en FDM sans justification et validation professionnelle. Voir [sécurité](05-securite.md).

## Travail demandé aux spécialistes
1. Fabriquer un inventaire exhaustif par sous-ensemble et marquer le mode d'obtention de chaque pièce ; chaque exception à l'impression directe reçoit un motif et une alternative.
2. Comparer les architectures pour la quantité de pièces imprimables, la taille et la simplicité d'assemblage. Commencer par les interfaces et la maquette statique, sans énergie ni broche en rotation.
3. Étudier l'anisotropie, le fluage, la température, la fatigue, le jeu et la répétabilité dimensionnelle avec données et éprouvettes adaptées. Les observations d'une petite maquette ne valident pas la structure finale.
4. Trancher et auditer les STL un par un, puis distinguer succès d'impression, conformité dimensionnelle et tenue fonctionnelle.
5. Conserver un tableau de bord des taux (conception / tranchage / impression conforme / pièce fonctionnellement validée) et du coût total.

**Porte de décision** : une solution lourde en composants usinés doit être écartée ou expliquée par des exigences que les alternatives imprimables ne satisfont pas. Aucun objectif chiffré ne permet de contourner un risque.
