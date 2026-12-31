# Feuille de route

| Lot | Livrable | Agents principaux | Statut |
|---|---|---|---|
| L0 | Dépôt, règles, dossier d'idée | architecte-systeme, documentaliste | initialisé |
| L1 | Revue de littérature, benchmark A/B/C/D sous contrainte petite FDM | veille-scientifique, architecte-systeme | en cours : [étude préliminaire](../studies/L1-benchmark-architectures/README.md) ; lecture des articles à faire |
| L2 | Pièces témoins et critères mesurables | ingenieur-usinage, metrologue | en cours : [témoins](11-pieces-temoins.md), cotes à compléter |
| L3 | Modèle tripode, singularités et collisions | cinematique, concepteur-cao | en cours : [première passe](../studies/L3-double-tripode/README.md), sans collisions |
| L4 | Efforts, rigidité, jeu, dynamique, budget d'erreur | analyste-structures, metrologue | en cours : [efforts en petites passes](../studies/L4-petits-efforts/README.md) ; raideurs à mesurer |
| L5 | Nomenclature détaillée, taux de pièces imprimables, coût et make/buy | verifieur-composants, fabrication, economiste-bom | à faire |
| L6 | CAO modulaire compatible Tronxy, audit d'imprimabilité et revue contradictoire | concepteur-cao, revue-independante | à faire |
| L7 | Maquette statique Tronxy, sans broche alimentée | fabrication, securite-machine | bloqué par G1/G2 |
| L8 | Jumeau numérique commande/FAO | commande-cnc, cinematique | après choix de topologie |
| L9 | Prototype et validation qualifiée | securite-machine, metrologue, revue-independante | bloqué |

Priorité : ne pas lancer L5 comme liste d'achat avant les charges et interfaces de L3/L4. La fabricabilité sur petite FDM doit être évaluée dès L1, et mesurée sur chaque assemblage dans L6 ; ne pas attendre la maquette. Le choix du système porte-outil est ouvert (manuel, tourelle, automatisé).

Backlog ouvert par L1 (détail : [étude](../studies/L1-benchmark-architectures/README.md)) : cotes restantes des pièces témoins ; L3 : collisions, passage broche/mandrin, β, partage des avances ; lecture des articles ; marge à la singularité du 3-PRS ; raideurs tangentielle et de rotule sourcées.

Ouvert après REQ-11 : carte de commande pour 9 axes, broche compacte, rails, jeu des rotules du commerce.

Encombrement ([première vérification](../studies/L5-encombrement/README.md), non relue) : tête porte-pièce courte à concevoir ; broche 500 W écartée pour ce montage.

Prochaine mesure : [jambe d'essai](../cad/jambe-essai/README.md) (raideur latérale et jeu), NOT RUN.

Après simulation ([L6](../studies/L6-simulation/README.md), non relue) : essai de jambe suspendu ; comparer tripodes et six tiges (collisions, rotules, commande) avant toute pièce.

12 moteurs acceptés par le mainteneur ([L7](../studies/L7-hexapode/README.md), 2026-12-29) : revue indépendante FAIL (cage et nœuds en interférence) ; flèche simulée 0,42 mm sous 30 N, 0,07 mm sous 5 N, cible non atteinte. Ouvert : raideur (chaîne de tige, bâti) ou réduction des efforts ; nœuds de cage ; azimuts et trajectoires ; vitesse de broche pièce ; carte à 13 axes ; cotes des composants.

Demande du mainteneur : machine simple et petite, avec vidéo. [L8](../studies/L8-compacte/README.md) : deux berceaux, 6 axes, flèche simulée 0,23 mm sous 30 N, 0,039 mm sous 5 N. Ouvert : revue, visserie et paliers, courroies, cotes des composants, niveau d'effort à accepter.

Revue L8 : FAIL. Version agrandie demandée ([L9](../studies/L9-grande/README.md), pièce Ø60 × 40) : montage corrigé en partie, flèche simulée 0,28 mm sous 30 N, 0,047 mm sous 5 N ; revue FAIL puis révision : tests de montage PASS, vérification FAIL. Restent : frein de C, écrous et paliers de vis, poulies dentées et courroies, mesure de l'éprouvette de frein, effort de coupe à fixer (5, 10 ou 30 N).

[L10](../studies/L10-tour-fraiseuse/README.md) (2026-12-30) : **verdict FAIL** (simulation). Ouvert : tendeurs et longueurs
de courroies, vis de poulies, centrage du mandrin, anti-rotation du porte-outil, précharge des 6806, foret et avant-trou,
flèche 66 µm pour 15 µm, portée de ±0,05 et effort de finition (mainteneur), capacité du mandrin, moteur de C, sources
REQ-11, revue de sécurité qualifiée.

## Après L10 (2026-12-30) : réorganisation par modules
L10 figée, non validée ; pas de L11 avant arbitrage. Ordre : (1) cote, correction et effort à préciser (mainteneur,
métrologue) ; (2) efforts réels sourcés ; (3) principe de suppression des jeux ; (4) bras de levier sur croquis coté ;
(5) convergence des éléments finis ; (6) essais statiques proposés, après revue qualifiée ; (7) décision d'architecture.
Détail : [bilan](../studies/faisabilite-structurelle/bilan.md), [modules](modules/README.md).

## Convergence (2026-12-30)
Faits (simulation et papier) : budget par cote (diamètres FAIL sans passe d'essai), comparaison de sept architectures
(BLOCKED), liste de courses partielle. Ouverts : lecture de ±0,05 et passes d'essai (mainteneur) ; précharge et entraxe de
broche, anti-jeu des vis ; budget à complétude réelle ; convention de jeu ; relevés Amazon (robots interdits : à relever
à la main) ; vis, tubes, filament et métrologie absents chez Castorama.

## Modules communs d'abord (2026-12-30)
±0,05 porte sur la cote finie, passes de correction admises (mainteneur). Architecture toujours BLOCKED : le verrou est dans
les composants communs. Suite : [backlog priorisé](12-backlog.md), [matrice](../studies/modules/README.md).
