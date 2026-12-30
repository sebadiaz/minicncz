# Critères de comparaison des architectures (fixés avant tout résultat)

Date : 2026-12-30. Écrits avant la première exécution de [modele.py](modele.py). Toute modification ultérieure doit être
une entrée datée et motivée en fin de fichier ; aucun seuil ne change pour faire gagner une variante.

## Cadre identique pour toutes les variantes
- Effort de 5 N (exigence, ADR-002), pire direction, appliqué en boucle fermée : +F à la pointe, -F à la pièce.
- Pièce T2, mêmes opérations témoins, mêmes points de coupe, mêmes angles relatifs ; Bp de 0 à 90°, Bo de -30 à 30°.
- Mêmes courses X, Y, Z (poses aux extrêmes), mêmes guidages, roulements, cartouches d'outil, broche pièce et mandrin,
  mêmes modules et raideurs de liaison, mêmes sections de tubes.
- Deux orientations indépendantes (côté pièce et côté outil) ; tournage et fraisage.
- Facteurs issus de la géométrie seule (longueurs, sections, entraxes) : aucun coefficient de gain.

## Éligibilité
| ID | Critère | Si non démontré |
|---|---|---|
| E1 | Deux orientations indépendantes, tour-fraiseuse, mêmes opérations atteignables | variante exclue ou NOT RUN |
| E2 | Courses et collisions contrôlées en 3D | NOT RUN : interdit de retenir pour fabrication |
| E3 | Pièces imprimées segmentables à 140 mm ; chaque pièce métallique justifiée | exception à consigner |

## Performance
| ID | Critère | Seuil |
|---|---|---|
| P1 | Flèche relative, pire pose (C8, inchangé) | ≤ 15 µm, niveau moyen |
| P2 | Jeux, compté à part de la flèche : somme linéaire pire cas sur la normale à la surface | ≤ 15 µm, niveau central (5 vis + 5 courroie + 5 roulements du budget L10) |

## Règle de départage
Une variante X **bat** la référence R seulement si :
- D1 : flèche pire pose X / R ≤ 0,75 dans au moins 95 % des tirages appariés (toutes les raideurs, le module du PLA
  et les sections imprimées tirés ensemble) ;
- D2 : jeu pire cas X ≤ jeu R aux trois niveaux.

Une variante est **retenue pour CAO détaillée** seulement si elle bat la référence et toutes les autres variantes
éligibles selon D1 et D2. Sinon la décision d'architecture est **BLOCKED** ; on peut alors écarter les variantes
dominées (D1 inversé : autre / X ≤ 0,75 dans 95 % des tirages, et jeu non inférieur).

Le seuil de 25 % est une marge forfaitaire contre l'erreur d'un modèle de poutres (hypothèse, non démontrée).

## Contrôle du modèle
| ID | Contrôle | Seuil |
|---|---|---|
| V1 | Console analytique PL³/3EI retrouvée | écart < 0,1 % |
| V2 | Somme des contributions par énergie = déplacement | écart < 0,1 % |
| V3 | Référence simplifiée contre L10 par éléments finis (65,8 µm, moyen) | écart ≤ 30 % ; au-delà, valeurs absolues inutilisables |

## Ajouts datés
**2026-12-30, consigne après la [revue](revue.md) (les critères ne changent pas).** Après la première exécution :
guidage Y raccordé à l'embase (topologie) ; paliers Bp et Bo rendus axiaux comme en L8/L10 (V3 passe de +32 % à +17 % :
V3 n'est donc **pas** un contrôle indépendant) ; jeux comparés à 0,1 µm près (D2).
