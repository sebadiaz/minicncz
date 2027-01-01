# Résultats r6 (généré par `node calc/rapport.js`)

**Calculs sur hypothèses. Aucune mesure.** Souplesse en µm/N (pire configuration atteignable), déplacements en µm.

## r3 à r6, mêmes conditions (brut de 200)

| Révision | 5 axes | 3+2 | 3+2, bride seule | pesanteur : structure | torsion de A | total |
|---|---|---|---|---|---|---|
| r3 | 6.132 | 3.143 | 3.303 | 217.3 | 127.7 | 272.7 |
| r4 | 2.464 | 1.958 | 2.285 | 87.1 | 23.5 | 78.5 |
| r5 | 3.39 | 2.187 | 3.099 | 63.5 | 131.7 | 195.2 |
| r6 | 3.387 | 1.751 | 1.968 | 64.5 | 38.3 | 85.7 |

Convention : contacts collés ; même raideur tangentielle de serrage (K_t = 13007 N/mm) au rayon dessiné ; entraînement engagé en parallèle en 3+2 ; r4 à r6 avec le même réducteur supposé, r3 avec sa courroie. La pesanteur est l’écart vectoriel par rapport à A = 0.

r6, brut de 200 **sans le vérin** (oubli ou panne) : pesanteur 265.6 µm, couple 24.5 N·m.

## r6 par brut

| Brut | 5 axes | 3+2 | pesanteur | 10 N (3+2) | 20 N | 50 N | 100 N | 50 N (5 axes) |
|---|---|---|---|---|---|---|---|---|
| 50 | 1.6 | 1.418 | 13.766 | 14 | 28 | 71 | 142 | 80 |
| 100 | 1.995 | 1.374 | 4.12 | 14 | 27 | 69 | 137 | 100 |
| 200 | 3.387 | 1.751 | 85.7 | 18 | 35 | 88 | 175 | 169 |

## Causes d’erreur, brut de 200 sous 50 N

**5 axes** : 169 µm de flexion.

| Source | part (µm) | gain si raideur doublée (µm) |
|---|---|---|
| axe A (entraînement, serrage, support) | 82.4 | 41.2 |
| portique, coulant, broche | 32.7 | 16.3 |
| structure côté pièce | 21.1 | 10.5 |
| axe C | 29.8 | 2.4 |
| vis et broche | 3.3 | 1.7 |

**3+2** : 88 µm de flexion.

| Source | part (µm) | gain si raideur doublée (µm) |
|---|---|---|
| portique, coulant, broche | 29.4 | 14.7 |
| axe A (entraînement, serrage, support) | 29.3 | 13 |
| structure côté pièce | 25.6 | 12.4 |
| vis et broche | 3.3 | 1.6 |
| axe C | 0 | 0 |

## Sensibilité (r6, 200)

| Hypothèse | 5 axes | 3+2 | pesanteur (µm) |
|---|---|---|---|
| reference | 3.387 | 1.751 | 85.7 |
| reducteur x0.5 | 5.632 | 1.843 | 121.1 |
| reducteur x2 | 2.264 | 1.627 | 75.1 |
| serrage x0.5 | 3.387 | 1.907 | 85.7 |
| serrage x2 | 3.387 | 1.668 | 85.7 |
| basculement reducteur 135 | 3.605 | 2.017 | — |
| basculement reducteur 60 | 4.27 | 2.681 | — |
| serrage au rayon 62 de r4 r5 | 3.387 | 2.563 | 85.7 |

## Précision au coin sous 50 N (flexion + reste supposé)

| Brut | 3+2 dessiné | 3+2 amélioré | 5 axes dessiné | 5 axes amélioré |
|---|---|---|---|---|
| 50 | 161 | 119 | 170 | 128 |
| 100 | 160 | 129 | 191 | 160 |
| 200 | 292 | 206 | 373 | 288 |

Cibles exploratoires : 100, 50, 20 µm. « Amélioré » suppose vis préchargées, pas compensé et pesanteur corrigée à 70 %.

## Équilibrage (brut de 200)

| Solution | couple restant (N·m) | inertie ajoutée (kg·m²) | remarque |
|---|---|---|---|
| aucun équilibrage | 24.5 | 0 | tout le couple tord le réducteur |
| contrepoids à 100 mm sous l’axe | 0.2 | 0.25 | exact et sans énergie, mais masse et volume qui ne tiennent pas sous le berceau |
| ressort de torsion linéaire | 5.8 | 0 | loi linéaire contre loi en sinus ; ressort sur mesure |
| vérin à gaz en compression (retenu) | 4.9 | 0 | référence commerciale non vérifiée ; frottement ; oubli de réglage dangereux |
| moteur plus gros, sans équilibrage | 24.5 | 0 | ne réduit ni la torsion ni la chute hors énergie : écarté |

Vérin : ACE GS-15-150 : étendu 347, comprimé 197 (entraxe estimé), 40 à 400 N. Réglage : 50 mm → retiré (3.559 N·m) ; 100 mm → retiré (1.107 N·m) ; 200 mm → 350 N (4.908 N·m).

## Efforts transmis et assemblages (100 N)

| Brut | couple A (N·m) | couple C (N·m) | serrage A, friction (N·m) | à retenir hors énergie (N·m) |
|---|---|---|---|---|
| 50 | 16.5 | 3.5 | 82.3 | 3.6 |
| 100 | 18.6 | 7.1 | 82.3 | 1.1 |
| 200 | 32.3 | 14.1 | 82.3 | 4.9 |

Au banc : moment 48.5 N·m, réaction verticale ±106 N par palier.

| Assemblage | vis | rotation rapportée au coin (µm) | marge au décollement |
|---|---|---|---|
| brut / palette | 4 x M8 | 0.01 | 423 × |
| palette / plateau | 4 x M6 | 0.02 | 162 × |
| plateau / réducteur C | 8 x M5 | 0.1 | 133 × |
| réducteur C / pont | 8 x M6 | 0.03 | 215 × |
| pont + ailes + fond / joue | 6 x M6 | 0.48 | 40 × |
| joue gauche / moyeu / disque | 4 x M6 | 0.34 | 34 × |
| joue droite / sortie réducteur A | 8 x M5 | 0.23 | 59 × |
| stator A / palier droit | 8 x M6 | 0.06 | 124 × |
| palier / semelle / banc (gauche) | 4 x M8 | 2.11 | 68 × |
| palier / semelle / banc (droite) | 4 x M8 | 0.04 | 68 × |

Bride C : 30 N·m de friction pour 14.1 N·m à 100 N (marge 2.128).
Raideur de contact supposée : 10000 N/mm³. Ces termes ne sont pas ajoutés aux souplesses ci-dessus.

## Maillage et modes

| Côté | mailles (mm) → µm/N |
|---|---|
| outil | 30 → 1.045 ; 20 → 0.944 ; 14 → 0.959 ; 10 → 0.971 |
| piece | 30 → 0.444 ; 20 → 0.447 ; 14 → 0.455 ; 10 → 0.46 |

Premiers modes, A rigide : outil 56.2, 57.2, 127.1, 155.9 Hz ; pièce 74.4, 77.9, 175.3, 216.2 Hz.
