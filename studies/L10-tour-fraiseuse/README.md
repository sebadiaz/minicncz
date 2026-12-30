# L10 — Tour-fraiseuse à deux berceaux : cohérence mécanique

Date : 2026-12-30. Suite de [L9](../L9-grande/README.md), dont les résultats restent inchangés. CAO :
[`cad/l10/`](../../cad/l10/) ; nomenclature : [bom/l10-nomenclature.md](../../bom/l10-nomenclature.md).
**Tout est simulation sur hypothèses : rien n'est fabriqué ni mesuré. Aucune commande, fabrication ou mise sous
tension n'est autorisée.**

> **Verdict d'ensemble : FAIL.** L'avant-projet n'est pas encore une conception mécaniquement cohérente. Les
> opérations de tournage et de méplats passent en simulation ; la transmission, plusieurs retenues, les perçages et la
> raideur ne passent pas. Les dernières corrections n'ont pas été relues ([revues](revue.md)).

## Conclusion
Les trajectoires étudiées sont sans collision avec les jeux demandés, et les contrôles de montage passent. Restent :
courroies sans tension réglable et de longueurs irréalisables, vis de poulies sous les courroies, mandrin sans
centrage, porte-outil sans anti-rotation, aucun foret. **La précision visée n'est pas atteinte** : sous 5 N la flèche
calculée est de 66 µm (41 à 126) pour un critère de 15 µm, et aucune solution comparée ne s'en approche. 5 N n'est pas
une capacité d'usinage mesurée.

## Ce qui change par rapport à L9
- Mandrin 3 mors Ø50 (Ø63 contrôlé) sur un nez Ø30 porté par deux 6806, C entraîné en 60/16.
- Porte-outil de tournage Ø40 à la place de la broche de fraisage, butée par collerette et deux vis.
- Corrections de défauts de L9 que ses contrôles ne voyaient pas : voir [cinématique](cinematique.md).

## Verdicts ([critères figés avant les résultats](criteres.md))
| ID | Sujet | Statut | Portée et réserves |
|---|---|---|---|
| C1 | Serrage Ø25 et Ø30 sans trou | PASS (modèle) | Prise 10 et 12 mm. Capacité du mandrin, faux-rond, effort de serrage, éjection : **BLOCKED** (aucune fiche) |
| C2 | Porte-outil distinct | **FAIL** | Modélisé, changement contrôlé à X = 60, Z = 60. Retenue : deux vis en pointe, pas d'anti-rotation, non calculée |
| C3 | Six opérations | **FAIL** | Dressage, chariotage, méplats : PASS (modèle). Aucun foret : perçages **NOT RUN**, et poussée incompatible avec 5 N. Alésage : avant-trou non réalisable (**BLOCKED**) |
| C4 | Cinématique avec C | PASS | Six opérations ; gamme choisie à la main, matière enlevée non simulée |
| C5 | Jeux ≥ 1 mm (câbles 2 mm) | **FAIL** | Aucun défaut relevé, mais tout l'outil est exempté contre le brut pendant la coupe |
| C6 | Courses + 2 mm | PASS (modèle) | Guidages du modèle. Longueurs réelles de rails, vis, écrous : NOT RUN |
| C7 | Contrôles qui échouent | **FAIL** | 13 cas (trajectoires) et 10 (montage), mais [plusieurs contrôles sans défaut injecté](revue.md#constats-ouverts) |
| C8 | Flèche ≤ 15 µm sous 5 N | **FAIL** | [Comparaison](raideur.md) : 64 à 98 µm ; scénario métal 43 µm |
| C9 | Budget d'erreur | **FAIL** | [Établi mais non bouclé](budget-erreur.md) ; fluage et vibrations non chiffrés |
| C10 | Impression ≤ 140 mm | PASS | Dimensions seulement ; impression réelle NOT RUN |
| C11 | Nomenclature | **FAIL** | Couvre le modèle, mais sources « non cherché » ; ni électronique, ni alimentation, ni forets |
| C12 | Sécurité | **BLOCKED** | [Analyse préliminaire](risques.md) ; revue qualifiée nécessaire |

Hors critères : montage et transmission **FAIL** ([liste](revue.md#constats-ouverts)) ; couple de l'axe C en tournage
**BLOCKED** ; précision physique **NOT RUN**.

## Décisions attendues du mainteneur
1. Portée de ±0,05 : diamètres, longueurs ou positions ? Passes d'essai avec correction admises ?
2. Effort de finition, ou tolérance relâchée, ou architecture plus raide ([raideur](raideur.md#décisions-à-prendre-mainteneur)).
3. Perçage et avant-trou : hors machine, ou dérogation d'effort axial.
4. [ADR-003](../../decisions/ADR-003-axe-C.md) (réduction de C).

## Reproduire
`./tout.sh` dans ce dossier (environ une heure et demie sur 4 cœurs ; code non nul si un contrôle géométrique ou de
montage échoue). Entrées : `cad/l10/`, `cad/grande/`, `cad/compacte/`. Sorties : `sortie_*.txt`.

Pièces : [serrage et tournage](serrage-tournage.md) · [cinématique](cinematique.md) · [raideur](raideur.md) ·
[budget](budget-erreur.md) · [risques](risques.md) · [revues](revue.md).
