# Organisation par modules

Date : 2026-12-30. **L10 est figée comme référence non validée** (commit `27d131a`, [verdict FAIL](../../studies/L10-tour-fraiseuse/README.md)).
Ses fichiers et résultats ne sont plus modifiés. Pas de L11 tant que le [bilan de faisabilité](../../studies/faisabilite-structurelle/bilan.md)
n'a pas tranché l'architecture et la précision visée. Aucun achat ni fabrication avant validation qualifiée.

Invariants : Tronxy X1 (pièces ≤ 140 mm), deux orientations indépendantes, tour-fraiseuse, approvisionnement REQ-11.

## Modules
| Module | Fiche |
|---|---|
| Bâti et guidages | [bati-guidages](bati-guidages.md) |
| Porte-pièce | [porte-piece](porte-piece.md) |
| Tête et porte-outil | [tete-porte-outil](tete-porte-outil.md) |
| Transmissions | [transmissions](transmissions.md) |
| Commande | [commande](commande.md) |
| Métrologie | [metrologie](metrologie.md) |
| Sécurité | [securite](securite.md) |

La CAO n'est pas encore découpée ainsi : `cad/l10/` reste monolithique. Le découpage se fera module par module, quand
une variante aura été retenue sur modèle simplifié.

## Méthode
1. Une tâche = un module ; ne charger que sa fiche, ses interfaces et les fichiers qu'elle cite.
2. Comparer les variantes sur modèle simplifié avant de détailler la CAO.
3. Un agent produit, un autre vérifie ([routage](../08-agents.md)).
4. Après deux tentatives infructueuses : consigner le blocage dans la fiche et changer d'approche.
5. Un test n'est jamais assoupli pour passer ; un seuil ne change que par une entrée datée et motivée.

## Trois niveaux de tests : `python3 scripts/essais.py <niveau> [module]`
| Niveau | Contenu | Quand |
|---|---|---|
| `rapide` | Calculs ciblés d'un module (secondes) | à chaque changement du module |
| `integration` | Montage et outil/pièce entre modules (dizaines de minutes) | quand deux modules changent ensemble |
| `global` | Campagne L10 complète (environ 90 min) | seulement après changement d'une interface |

Les assertions rapides portent sur les paramètres et la géométrie de la CAO ; `scripts/test_essais.py` leur injecte des
défauts et vérifie le cache. Une cible sans assertion est un échec.

Les résultats sont mis en cache dans `.essais/` (non versionné) selon une empreinte du code d'entrée, commentaires
exclus, et des versions des outils : une entrée inchangée n'est pas recalculée. Les sorties vont dans `.essais/`, jamais dans L10.
