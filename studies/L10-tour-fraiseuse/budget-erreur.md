# L10 — Budget d'erreur proposé (5 N, écart sur la pièce)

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
