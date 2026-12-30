# L10 — Tour-fraiseuse à deux berceaux : cohérence mécanique

Date : 2026-12-30. Suite de [L9](../L9-grande/README.md), dont les résultats restent inchangés. CAO :
[`cad/l10/`](../../cad/l10/) ; nomenclature : [bom/l10-nomenclature.md](../../bom/l10-nomenclature.md).
**Tout est simulation sur hypothèses : rien n'est fabriqué ni mesuré. Aucune commande, fabrication ou mise sous
tension n'est autorisée.**

> **Verdicts en cours de révision (2026-12-30).** Deux revues indépendantes ont conclu **FAIL** sur la version
> `962d85b` (opérations de tournage incomplètes, broche et porte-outil mal retenus, courroie et câbles absents).
> Ne pas se fier au tableau ci-dessous avant sa mise à jour.

## Conclusion
La géométrie est cohérente pour les opérations étudiées (collisions, jeux, montage). **La machine n'atteint pas la
précision visée** : sous 5 N la flèche calculée est de 66 µm (41 à 126) pour un critère de 15 µm, et aucune solution
comparée ne s'en approche. 5 N n'est pas une capacité d'usinage mesurée.

## Ce qui change par rapport à L9
- Mandrin 3 mors Ø50 (Ø63 contrôlé en tournage) sur un nez Ø30 porté par deux 6806, C entraîné en 60/16.
- Porte-outil de tournage Ø40 à la place de la broche de fraisage, bloqué par deux vis dans la tête.
- Corrections de défauts de L9 que ses contrôles ne voyaient pas : voir [cinématique](cinematique.md).

## Verdicts ([critères figés avant les résultats](criteres.md))
| ID | Sujet | Statut | Portée et réserves |
|---|---|---|---|
| C1 | Serrage Ø25 et Ø30 sans trou | PASS (modèle) | Prise 10 et 12 mm. Capacité réelle du mandrin, faux-rond, effort de serrage : **BLOCKED** (aucune fiche) |
| C2 | Porte-outil distinct | PASS (modèle) | Vis M3 en pointe : tenue en coupe non démontrée. Démontage de la courroie et du moteur non simulé |
| C3 | Six opérations | PASS (collisions) | Perçages : enveloppe de fraise, poussée de foret incompatible avec 5 N (**FAIL** procédé). Alésage : avant-trou non réalisable sur cette machine (**BLOCKED**) |
| C4 | Cinématique avec C | PASS | Gamme choisie à la main, matière enlevée non simulée |
| C5 | Jeux ≥ 1 mm (câbles 2 mm) | PASS | Contacts voulus listés un à un ; courroies et câbles en enveloppes fixes |
| C6 | Courses + 2 mm | PASS (collisions) | Longueurs réelles de rails, vis et écrous achetés : NOT RUN |
| C7 | Contrôles qui échouent | PASS | 11 cas pour les trajectoires, 5 pour le montage ; `raideur_l10.py` rapporte sans code d'échec |
| C8 | Flèche ≤ 15 µm sous 5 N | **FAIL** | [Comparaison](raideur.md) : 64 à 98 µm ; scénario métal 43 µm |
| C9 | Budget d'erreur | **FAIL** | [Établi mais non bouclé](budget-erreur.md) ; fluage et vibrations NOT RUN |
| C10 | Impression ≤ 140 mm | PASS | Exceptions listées dans la nomenclature ; impression réelle NOT RUN |
| C11 | Nomenclature | **BLOCKED** | Complète par rapport au modèle ; aucune référence admise (REQ-11), nez, porte-outil et bagues à sous-traiter |
| C12 | Sécurité | **BLOCKED** | [Analyse préliminaire](risques.md) ; revue qualifiée nécessaire |

Autres points : axe C en broche de tournage (couple à la vitesse) **BLOCKED** ; tension des courroies, aucun tendeur :
**NOT RUN** ; précision physique : **NOT RUN**.

## Décisions attendues du mainteneur
1. Portée de ±0,05 : diamètres, longueurs ou positions ? Passes d'essai avec correction admises ?
2. Effort de finition, ou tolérance relâchée, ou architecture plus raide ([raideur](raideur.md#décisions-à-prendre-mainteneur)).
3. Perçage et avant-trou : hors machine, ou dérogation d'effort axial.
4. [ADR-003](../../decisions/ADR-003-axe-C.md) (réduction de C).

## Reproduire
`./tout.sh` dans ce dossier (environ une heure sur 4 cœurs ; code non nul si un contrôle géométrique échoue).
Entrées : `cad/l10/`, `cad/grande/`, `cad/compacte/`. Sorties : `sortie_*.txt`.

Pièces : [serrage et tournage](serrage-tournage.md) · [cinématique](cinematique.md) · [raideur](raideur.md) ·
[budget](budget-erreur.md) · [risques](risques.md).
