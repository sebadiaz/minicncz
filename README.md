# MiniCNCZ — centre d’usinage parallèle open source

**Statut : recherche / avant-projet (v0.1). Aucun plan de fabrication ni performance validée.**

Un centre de micro-usinage combinant tournage, fraisage et perçage, avec un mandrin porte-pièce motorisé et une tête porte-outil orientable. L’hypothèse originale est inspirée du plateau cyclique d’un hélicoptère : deux tripodes opposés, complétés par des glissières. Les deux modules peuvent se réorienter indépendamment. Il ne s’agit pas de reproduire un rotor d’hélicoptère ni d’un simple routeur cinq axes.

Objectif : concevoir une machine reproductible sans disposer d’une CNC au départ, capable de fabriquer des pièces originales d’horlogerie décorative et de modélisme RC. Garder la Tronxy X1 pour maquettes statiques, moules et gabarits ; acheter ou faire usiner les composants de précision irréalisables à domicile.

- [Exigences et usages](docs/01-exigences.md)
- [Architectures candidates](docs/02-architectures.md)
- [Étude de faisabilité](docs/03-faisabilite.md)
- [Plan de validation](docs/04-validation.md)
- [Sécurité](docs/05-securite.md)
- [Feuille de route](docs/06-roadmap.md)
- [Sources scientifiques et industrielles](docs/07-sources.md)
- [Organisation Claude Code](CLAUDE.md) · [agents](docs/08-agents.md)
- [Nomenclature et choix de composants](bom/README.md)
- [Registre des décisions](decisions/README.md)

## Vérification documentaire
`python3 scripts/check_repo.py` (sans dépendance externe). La vérification ne certifie pas la machine.

## Licence
Voir [LICENSE.md](LICENSE.md). La GPL v3 initiale est conservée ; le choix d'une licence matérielle spécifique sera étudié avant publication de plans. Les futurs plans originaux sont destinés à être ouverts et modifiables. Les sources tierces conservent leurs propres licences.
