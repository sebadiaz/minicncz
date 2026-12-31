# L10 — Budget d'erreur proposé (5 N, écart sur la pièce)

> Première proposition. La [revue métrologique](#revue-métrologique-indépendante-2026-12-29) ci-dessous la complète et prime.

Date : 2026-12-29. Source : agent `analyste-structures`. **Aucune mesure.** Les allocations sont une proposition à
arbitrer avec le métrologue et le mainteneur ; elles ne sont pas des performances.

| Terme | L9 estimé (µm) | Statut | Allocation (µm) |
|---|---|---|---|
| Flèche statique | 134 (72–275) | simulation + hypothèses | ≤ 20 |
| Jeu vis/écrou T8, X et Y | 50–150 (anti-jeu : 5–20) | hypothèse | ≤ 5 |
| Jeu courroie C à r = 30 | 52–260 | calcul sur hypothèse | ≤ 5 |
| Jeu radial des roulements de broche non préchargés | 10–60 | hypothèse | ≤ 5 |
| Faux-rond (chaque broche) | 10–50 | hypothèse | ≤ 8 |
| Géométrie et pivots après calibration | 20–50 | hypothèse | ≤ 10 |
| Gravité, Bp de 0 à 90° | 17 | calcul, masses supposées | ≤ 5 ou compensé |
| Thermique, ΔT 2 à 10 K | 20–100 | ordre de grandeur | ≤ 8 |
| Fluage, perte de précharge | inconnu | NOT RUN | ≤ 5 |
| Vibrations (1ers modes ≈ 61–75 Hz) | inconnue | NOT RUN | ≤ 8 |
| Mesure, incertitude élargie | ≤ 25 | exigence à valider | ≤ 10 |

Règle : sommer **linéairement** les termes de même signe (flèche, jeux, thermique) ; quadratiquement les seuls termes
indépendants. La somme linéaire des allocations hors mesure vaut 79 µm, au-delà de ±50 : la cible n'est tenable que si
les termes indépendants le sont réellement. **Le budget n'est pas bouclé.**

Le calcul L9 (47 µm) omettait la souplesse de l'axe C (≈ 74 µm à r = 30 mm, moteur seul), le porte-à-faux des broches
et l'emmanchement du plateau. La conclusion « C n'a pas besoin de frein » de
[l'ADR-002](../../decisions/ADR-002-effort-5N.md) confondait couple tenu et raideur.

Variantes comparées : [raideur](raideur.md).

## Revue métrologique indépendante (2026-12-29)
Agent `metrologue`, lecture seule. **C8 : FAIL en simulation et non défendable comme preuve de ±0,05. Répartition :
FAIL. Précision physique : NOT RUN.**

- ±0,05 sur un diamètre vaut ±25 µm au rayon ; ±50 µm ne vaut que pour une position ou une longueur.
- C8 (15 µm) et l'allocation de flèche (20 µm) diffèrent ; aucun des deux n'est dérivé.
- L'incertitude de mesure U se retranche de la tolérance (bande de garde), elle ne s'ajoute pas aux erreurs.

Demi-largeur en µm. L : somme linéaire ; Q : quadratique ; H : hypothèse. Italique : termes ajoutés par la revue.

| Terme | Statut | Bas–haut | Allocation | Somme |
|---|---|---|---|---|
| Flèche 5 N (composante normale) | simulation + H | 45–123 | 20 | L |
| Jeu vis X/Y | H | 5–150 | 5 | L |
| Jeu courroie C, r = 30 | calcul sur H | 52–260 | 5 | L |
| Jeu roulements | H | 10–60 | 5 | L |
| Thermique machine | ordre de grandeur | 20–100 | 8 | L |
| *Thermique pièce (alu 30 mm, 2–10 K)* | calcul sur H | 1–7 | 4 | L |
| Faux-rond de broche | H | 10–50 | 8 | Q |
| Géométrie, pivots | H | 20–50 | 10 | Q |
| Gravité | calcul sur H | 17 | 5 | Q |
| Fluage, précharge | NOT RUN | ? | 5 | Q |
| Vibrations | NOT RUN | ? | 8 | Q |
| *Origine outil, repose de la cartouche* | H | 10–50 | 10 | Q |
| *Rayon ou diamètre d'outil* | H | 5–25 | 5 | Q |
| *Usure d'outil* | H | 2–10 | 3 | Q |
| *Pas de vis, micropas* | H | 5–50 | 8 | Q |
| *Hauteur de pointe* | H | 0–2 | 2 | Q |
| *Serrage, déformation de la pièce* | H | 0–5 | 3 | Q |
| *Bavure, rugosité* | H | 2–10 | 3 | Q |
| Mesure U (hors sommes) | exigence proposée | ≤ 25 | ≤ 10 | — |

| Sommation des termes connus | Allocations | Estimations basses | Estimations hautes |
|---|---|---|---|
| Linéaire (pire cas) | 117 | 204 | 969 |
| Quadratique | 32 | 79 | 361 |
| Mixte (L + quadratique des Q) | 69 | — | — |

**Le budget ne boucle pas**, même à ±50 µm. Tous les termes ne s'appliquent pas à chaque cote (le jeu de C n'a pas
d'effet radial en tournage). Une reprise en 3 mors ajoute 50–100 µm (H) à la coaxialité.

### Cotes témoins à ±0,05
| Cote | Avis |
|---|---|
| Ø25, Ø30, épaulement | Conditionnel : passes d'essai, mesure, correction |
| Longueurs 15 et 25 | Conditionnel ; face arrière en reprise |
| Alésages Ø6, Ø8 | Non plausibles en l'état (avant-trou, barre souple) |
| Méplats | Conditionnel avec frein de C |
| Perçage radial | Position non plausible ; FAIL à 5 N au-delà d'environ Ø1,5 |
| 45°, coaxialité arrière | Non plausibles ou cotes à définir |

### Plan de mesure minimal (rien à commander)
Micromètres 0–25 et 25–50 (U ≤ 10 µm), piges ou micromètre d'alésage, comparateur 0,001 avec marbre, V et étalons,
thermomètre ; pas de pied à coulisse pour accepter. Axes : 10 répétitions, 5 positions, deux sens. Broches et
porte-outil : 10 remontages. Raideur à blanc 0–5–0 N, 3 cycles. Pièces : 3 exemplaires. Données brutes en CSV
(identifiant, révision, instrument, étalonnage, température, réglages, sens, consigne et mesure séparées, unité).
Tout essai motorisé attend les autorisations de [sécurité](../../docs/05-securite.md).
