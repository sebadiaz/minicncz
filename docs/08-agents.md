# Agents Claude Code

Les définitions sont des fichiers projet sous `.claude/agents/`, chargés automatiquement par Claude Code. Les agents sont spécialistes de recherche/revue ; le coordinateur principal intègre les fichiers après vérification. Pas d'obligation de lancer toute l'équipe : choisir les rôles utiles, séparer auteur et reviewer. Le modèle hérite de celui choisi par l'utilisateur.

| Agent | Mission |
|---|---|
| [architecte-systeme](../.claude/agents/architecte-systeme.md) | Arbitrer les architectures, exigences, interfaces et les compromis système. |
| [cinematique](../.claude/agents/cinematique.md) | Modéliser la mobilité, les repères, singularités et trajectoires hors ligne. |
| [analyste-structures](../.claude/agents/analyste-structures.md) | Analyser rigidité, contraintes, fatigue, vibrations et déformations. |
| [verifieur-composants](../.claude/agents/verifieur-composants.md) | Vérifier références, fiches techniques, tolérances et interfaces des composants. |
| [concepteur-cao](../.claude/agents/concepteur-cao.md) | Concevoir les modèles paramétriques et interfaces 3D. |
| [ingenieur-usinage](../.claude/agents/ingenieur-usinage.md) | Analyser opérations de tournage, fraisage, outillage et pièces de référence. |
| [fabrication](../.claude/agents/fabrication.md) | Étudier fabricabilité, assemblage, impression Tronxy, sous-traitance. |
| [commande-cnc](../.claude/agents/commande-cnc.md) | Étudier commande, modes tour-fraiseur, FAO et simulateur. |
| [metrologue](../.claude/agents/metrologue.md) | Établir mesures, étalonnage, incertitudes, critères de validation. |
| [securite-machine](../.claude/agents/securite-machine.md) | Évaluer risques mécaniques, électriques et conditions de mise en service. |
| [veille-scientifique](../.claude/agents/veille-scientifique.md) | Rechercher études universitaires et références industrielles originales. |
| [economiste-bom](../.claude/agents/economiste-bom.md) | Comparer coût total, scénarios de fabrication et disponibilité. |
| [revue-independante](../.claude/agents/revue-independante.md) | Vérifier contradictoirement calculs, modèles et affirmations avant une décision. |
| [verificateur-montage](../.claude/agents/verificateur-montage.md) | Vérifier montage, vis, retenue des pièces et fonction d'un assemblage CAO. |
| [documentaliste](../.claude/agents/documentaliste.md) | Maintenir architecture documentaire, traçabilité, décisions et backlog. |

### Workflow
1. Le coordinateur choisit une tâche et les agents nécessaires.
2. Chaque agent rend les preuves et limites, avec une proposition de fichier d'étude.
3. Le coordinateur intègre le résultat et lance un contrôle indépendant sur les points critiques.
4. Mettre à jour roadmap et ADR, lancer le contrôle documentaire ; présenter la PR au mainteneur.

Première mission Claude : partir de L1, demander aux spécialistes architecture, cinématique et veille de comparer A/B/C/D. Rendre un rapport séparé et une liste des données manquantes avant de concevoir une pièce définitive.
