# L3 — Double tripode, les deux côtés inclinables (première passe)

Date : 2026-12-29. Priorité d'étude du mainteneur : [REQ-02](../../docs/01-exigences.md). Témoins : [docs/11](../../docs/11-pieces-temoins.md). Décision : [ADR-001](../../decisions/ADR-001-architecture.md), proposée.

**Statut : calculs cinématiques sur géométries supposées. Collisions, encombrement des broches, tranchage, sécurité : NOT RUN. Rien n'est un plan.**

> **Suite** : le mainteneur vise une petite machine à petits efforts ; les flèches ci-dessous, calculées à 100 N, sont reprises à efforts réduits dans [L4](../L4-petits-efforts/README.md).

## Modèle

Deux 3-PRS face à face (pièce P, outil O), mandrin indépendant C sur P, glissières X/Y sur O (choix d'étude). a : rayon des rotules de plateforme ; Rb : rayon des glissières de base ; L : longueur de tige ; h = 100 mm du plan des rotules au point de coupe, de chaque côté. γ : angle entre axe pièce et axe outil (0° axial, 90° radial). β : inclinaison **fixe** entre les deux bases. Les deux tripodes se partagent également γ − β.

## Résultats (calcul, [sortie.txt](sortie.txt))

Une [revue contradictoire](revue.md) a fait corriger la première version. **Aucune géométrie n'est retenue.** Trois candidates sont comparées (a / Rb / L en mm).

**1. Enveloppe de 140 mm, pièce par pièce** (10 mm de matière supposés autour des centres de rotule, plateforme triangulaire d'un bloc, tige posée en diagonale) :

| Candidate | Plateforme | Tige |
|---|---|---|
| 55/55/110 et 55/44/110 | 112 | 106 |
| 70/70/150 | 137 | 134 |
| Référence L1, 75/120/150 | 145 | 134 |

Une plateforme de a = 75 devrait être segmentée ou réduite. Sur le balayage a = 45–70, Rb = 0,8–1,25 a, L = 90–150, la première singularité trouvée va de 52° à 75° : Rb plus petit et L plus grand l'éloignent. 55/55/110 : 65° ; 70/70/150 : 66°. Largeurs réelles, bâti, bases et guidages ne sont pas examinés.

**2. Incliner les bases réduit l'angle demandé à chaque tripode** pour couvrir γ de 0 à 90° :

| β | θ max par côté | Demi-cône de rotule (55/55/110) |
|---|---|---|
| 0° | 45° | 49,5° |
| 30° | 30° | 32,0° |
| 45° | 22,5° | 23,6° |

**3. Souplesse outil/pièce**, deux modules, F = 100 N, pire direction, min à max selon le calage des jambes, en µm ; k = 10 N/µm par actionneur, k_t = 10 N/µm sauf mention :

| Candidate, β | γ = 0° | 45° | 90° |
|---|---|---|---|
| 55/55/110, 0° | 57 | 61–72 | 55–99 |
| 55/55/110, 30° | 60–66 | 55–61 | 51–79 |
| 55/55/110, 45° | 63–72 | 57 | 51–72 |
| 55/44/110, 30° | 65–74 | 60–68 | 56–93 |
| 70/70/150, 30° | 42–47 | 39–43 | 35–56 |
| 55/55/110, 30°, k_t = 3 | 91–101 | 87–93 | 95–127 |
| 55/55/110, 30°, k_t = 1 | 186–200 | 178–185 | 220–264 |

- **Ces raideurs sont sans source** et probablement très optimistes pour des liaisons en PLA. k_t dépend de L et n'est pas modélisé : l'avantage de 70/70/150, à tiges plus longues, est à confirmer.
- Pour 55/55/110, β = 30° réduit la pire valeur à 90° mais augmente celle à 0°.
- Avec 55/55/110, toutes les valeurs dépassent les 50 µm illustratifs de [docs/03](../../docs/03-faisabilite.md), avant bâti, broches et jeu. C'est le principal signal d'alerte.

**4. Courses sur les opérations témoins** (10 mm d'approche, sans garde de collision ni longueur d'outil réelle, avance Z entièrement sur O, méplats traversés sur ±25 mm par hypothèse) pour 55/55/110 :

| β | Glissière X | X | Y | Actionneurs O | Actionneurs P |
|---|---|---|---|---|---|
| 0° | — | 28 | 50 | 117 | 61 |
| 30° | horizontale | 52 | 50 | 136 | 42 |
| 30° | sur la base outil | 45 | 50 | 114 | 42 |
| 45° | horizontale | 74 | 50 | 155 | 42 |
| 45° | sur la base outil | 52 | 50 | 108 | 42 |

L'effet de β sur les courses O dépend donc du montage des glissières : monter X sur la base outil (perpendiculaire à son axe) les fait **diminuer** avec β. Y vient de la traversée supposée des méplats, non cotés.

## Suite proposée (non décidée)

1. Faire de β = 30° avec X sur la base outil la variante de travail à étudier, sans la figer.
2. Chercher la raideur : tiges et plateaux réalistes en PLA, k_t(L) calculé, rotules candidates sourcées. Sans cela, on ne peut pas choisir entre 55/55/110 et 70/70/150.
3. Vérifier collisions et passage broche/mandrin avant toute CAO.

Exceptions à l'impression à attendre, à justifier une par une : broches, mandrin, outils (rotation et sécurité) ; guidages, vis, roulements et rotules (précision, à confirmer) ; moteurs et électronique. Des courses de plus de 100 mm, chariot compris, peuvent exiger des guidages plus longs que 140 mm, donc standard.

## Autres mécanismes de même mobilité (non évalués)

| Variante | Intérêt à vérifier | Coût à vérifier |
|---|---|---|
| 3-RPS des deux côtés | pas de glissière dans le tripode | actionneurs mobiles ; même mouvement parasite |
| 3-UPS + jambe centrale P-U | pas de translation parasite au centre U | jambe et articulations en plus |
| Un tripode d'un côté, berceau basculant de l'autre | moins de liaisons qu'en double tripode | deux technologies à concevoir |
| Table basculante + C côté pièce, tête B côté outil | peu de liaisons, plus simple à modéliser | grandes portées et paliers imprimés empilés |

Pour la coupe, seuls comptent les mouvements **relatifs** : incliner les deux côtés est une exigence du mainteneur, pas un degré de liberté relatif de plus.

## Non fait et limites

- Collisions entre plateformes, broches et mandrin ; passage d'une broche et d'un mandrin au centre d'une plateforme de rayon 55 mm.
- Singularités : changement de signe de det(G), pas de 1° et azimuts tous les 10° ; pas de critère de conditionnement.
- Modèle inverse complet avec erreurs, raideurs de rotules et de bâti, fluage du PLA, jeu.

## Reproduire

`python3 studies/L3-double-tripode/etude.py > studies/L3-double-tripode/sortie.txt` (numpy, [version](../L1-benchmark-architectures/cinematique/requirements.txt)). Le code réutilise `tripode.py` de L1.
