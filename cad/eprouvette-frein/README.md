# Éprouvette du frein d'inclinaison (2026-12-29)

But : **mesurer** ce que la simulation de [L9](../../studies/L9-grande/README.md) suppose. Impression et essai à la
main seulement : aucun moteur, aucune tension.

Fichiers : `eprouvette.py` → `stl/`. PLA, 4 périmètres, 40 % de remplissage (hypothèse).
Achats : 2 vis sans tête M5 (longueur ≥ 12 mm) et, pour les logements, un roulement 6806 et un 6805.

## Essai
1. Tarauder les deux trous du palier (M5). Glisser l'arbre ; il doit tourner librement, sans jeu marqué.
2. Brider le palier à un bord de table, levier horizontal.
3. Serrer les deux vis fermement, à la clé Allen tenue par le petit côté. Noter la façon de serrer.
4. Suspendre au trou des masses croissantes (bouteille d'eau : 1 L ≈ 1 kg). Noter la masse au premier glissement.
5. Recommencer 3 fois ; puis refaire après 24 h serré (fluage).

Couple tenu = masse (kg) × 9,81 × 0,1 N·m.

## Critères ([5 N retenus](../../decisions/ADR-002-effort-5N.md) ; calcul, gravité comprise)
Besoin : 0,59 N·m. Le moteur seul devrait le tenir ; le frein sert contre le jeu des courroies.

| Masse tenue à 100 mm | Couple | Conclusion |
|---|---|---|
| ≥ 1,2 kg | ≥ 1,2 N·m | le frein seul tient avec une marge de 2 |
| 0,6 à 1,2 kg | 0,6 à 1,2 N·m | frein juste suffisant : compter aussi sur le moteur |
| < 0,6 kg | < 0,6 N·m | frein à revoir |

## Logements
Le roulement doit entrer à la main et ne pas tourner librement dans le logement. Sinon, noter le diamètre
qui convient : il remplacera 42,3 / 37,3 dans le modèle.
