# Approvisionnement autorisé

**REQ-11 (mainteneur, 2026-12-29)** : tout ce qui n'est pas imprimé sur la Tronxy X1 s'achète chez **Castorama ou Amazon**. Aucune commande n'est autorisée par ce document.

Précision du mainteneur :
- **Castorama** : pas de vendeur tiers (les fiches dont l'adresse contient `/mkp/` sont exclues).
- **Amazon** : vendeur tiers admis **seulement si l'article est expédié par Amazon**. À contrôler sur la fiche au moment de l'achat : l'expéditeur peut changer.

Interprétation : outils de coupe, pinces et électronique sont aussi concernés.

## Règle de conception
Les annonces changent et disparaissent : dessiner les interfaces autour de **formats normalisés** (roulement 608, NEMA 17, vis T8, embout SA6, pince ER11, rail MGN12), pas autour d'une référence vendeur. Mesurer chaque pièce reçue avant d'imprimer ce qui s'y ajuste.

## Premiers repérages (2026-12-29)
Extraits de moteur de recherche seulement : fiches non ouvertes, caractéristiques, prix et stock **non vérifiés**, souvent contradictoires entre annonces.

| Fonction | Trouvé | Où | À vérifier |
|---|---|---|---|
| Tiges filetées M8, acier et inox | oui | [Castorama](https://www.castorama.fr/tige-filetee-en-acier-inoxydable-a2-diametre-8-mm-x-1-m/3663602754527_CAFR.prd) | rectitude |
| Coulisses de tiroir à billes | oui | [Castorama](https://www.castorama.fr/coulisses-a-billes-pour-tiroirs-en-acier-zingue-diall-l-34-2-cm/3101780392235_CAFR.prd) | jeu probablement trop grand pour un axe de précision |
| Roulement 608 | Castorama : vendeur tiers seulement, **exclu** | Amazon, à chercher | classe, jeu |
| Mini-outil rotatif | oui | [Castorama](https://www.castorama.fr/mini-outil-dremel-3200-filaire-130w-90-accessoires/4053423254297_CAFR.prd) | faux-rond, fixation rigide |
| Moteur NEMA 17 à vis T8, 150 mm | oui | [Amazon](https://www.amazon.fr/17HS8401-S-lin%C3%A9aire-100-500-trap%C3%A9zo%C3%AFdale-imprimante/dp/B07RLWW96S) | jeu de l'écrou, pas, effort |
| Embout à rotule M6 (SA6 T/K) | oui | [Amazon](https://www.amazon.fr/OTOTEC-Roulements-M6x1-0mm-Hydraulique-Amortisseur/dp/B08LVMC7M5) | **jeu** et débattement réel (32° nécessaires à β = 30°) |
| Broche ER11 500 W, corps Ø52 | oui | [Amazon](https://www.amazon.fr/RATTMMOTOR-Moteur-broche-CNC-ER11/dp/B09VKR4PG5) (indisponible lors de la recherche) | longueur ~200 mm, masse, faux-rond annoncé 0,01–0,05 mm, tension |
| Mandrin 3 mors Ø50, M14 | oui | [Amazon](https://www.amazon.fr/EVTSCAN-m%C3%A2choires-daccessoires-r%C3%A9versibles-automatique/dp/B0BGX8WF7X) | faux-rond, serrage, vitesse admise |
| Rails linéaires (MGN12) | non recherché avec succès | — | |
| Carte de commande pour 9 axes | **non trouvée** | — | point ouvert |

Moteurs pas à pas et commande CNC : non trouvés chez Castorama dans ces recherches.

Pour toutes les lignes Amazon, **« expédié par Amazon » n'est pas vérifié** : les extraits de recherche ne le disent pas. Aucune n'est donc encore admise.

## Conséquences pour la conception
- Une broche Ø52 × 200 mm et un mandrin Ø50 sont grands devant une plateforme de rayon 45 mm : passage et encombrement à dessiner avant de fixer la taille ([L4](../studies/L4-petits-efforts/README.md)). Une broche plus petite serait préférable pour des efforts de 30 N ; à chercher.
- 9 axes (6 actionneurs, X, Y, C) : réduire le nombre d'axes (par exemple supprimer Y au profit d'une interpolation X + C) est à étudier.
- Broches, mandrin et alimentations achetés ne sont pas pour autant qualifiés : [sécurité](../docs/05-securite.md) inchangée ; préférer la très basse tension.
