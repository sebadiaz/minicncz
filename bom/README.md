# Composants / coûts

Sources autorisées : [Castorama ou Amazon](approvisionnement.md).
Remplir [inventaire.csv](inventaire.csv) par fonction et référence réellement vérifiée ; aucune commande autorisée. Pour chaque composant : source fabricant datée, performances dans la configuration, tolérances, dimensions, interface, charge admissible, prix et devise (TTC/HT), disponibilité, transport, substituts, risque. Ne pas choisir d'actionneur avant le dimensionnement. Distinguer : pièce finale FDM, pièce finale fabriquée grâce à un moule/gabarit FDM, composant standard à acheter, pièce à sous-traiter. Pour chaque référence spécifique, suivre quantité et état d'imprimabilité ; justifier les exceptions. Voir [les règles et métriques FDM](../docs/10-impression-fdm.md). Éviter les catalogues non vérifiables et les chiffres inventés.

Liste par fonction pour la machine à six tiges (références et prix non vérifiés) : [cad/machine](../cad/machine/README.md).

Relevés Amazon à la main (aucune requête automatique vers amazon.fr) : [articles à chercher](amazon-a-verifier.csv), triés par
priorité ; copier puis remplir le [modèle de fiche](fiches-amazon-modele.csv), captures dans `bom/preuves-amazon/` ; importer et
faire relire par un second agent avec [importer_fiches.py](importer_fiches.py) (`--grille`, `--valider`, puis `--controler`).
La relecture porte sur le relevé, jamais sur l'authenticité ni la compatibilité ; suite de la [revue](achats-amazon-revue.md). [Classement](classement.csv) des besoins : outils,
composants communs, propres à une architecture, protections, consommables.
