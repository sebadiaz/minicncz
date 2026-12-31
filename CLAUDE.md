# MiniCNCZ — règles de travail

- Lire [README.md](README.md), puis uniquement les fichiers pertinents de [docs/index.md](docs/index.md).
- Nouveau sujet = **nouveau fichier dédié**, indexé. Ne jamais accumuler études, calculs, BOM ou décisions dans ce fichier.
- Priorité de conception : quasi-totalité des pièces spécifiques fabriquées avec une petite FDM (Tronxy X1). Lire [les règles d'impression](docs/10-impression-fdm.md) avant tout dessin ; justifier chaque exception.
- Objectif civil : horlogerie, modélisme RC, micro-usinage. Cap actuel : [ADR-008](decisions/ADR-008-fraiseuse-5-axes.md) et [ADR-009](decisions/ADR-009-cube-200.md), fraiseuse XYZAC pour cube réel de 200 mm ; les architectures six axes et tour-fraiseuse sont historiques.
- Tout chiffre porte un statut : exigence, hypothèse, calcul, simulation, mesure ou source. Aucune valeur cible n'est une performance validée.
- Décomposer le travail en tâches bornées. Employer les agents de [.claude/agents](.claude/agents) selon [leur matrice](docs/08-agents.md). Les travaux à risque ou dimensionnants exigent une revue indépendante.
- Préserver les données brutes, unités SI, repères, versions, hypothèses, incertitudes et références. Isoler les études dans leur dossier ; une étude = un rapport + ses entrées + résultats reproductibles.
- Pas de commande de matériel, fabrication risquée, mise sous tension ou usinage avant les étapes d'autorisation de [sécurité](docs/05-securite.md). Rien ne remplace la revue qualifiée.
- Avant clôture : lancer `python3 scripts/check_repo.py`, relire les changements, signaler ce qui n'a pas été vérifié et mettre à jour le backlog. Ne pas fusionner de PR sans accord du mainteneur.
