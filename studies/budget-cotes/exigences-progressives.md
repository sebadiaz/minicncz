# Exigences progressives, par fonction

Date : 2026-12-30. **±0,05 mm sur les cotes fonctionnelles finies reste l'exigence finale.** Les niveaux 1 et 2 sont des
jalons : les passer autorise à continuer, jamais à déclarer une pièce conforme. Une pièce à ±0,08 mm au niveau 2 est non
conforme. Mesurer puis refaire une passe est admis. Aucun niveau n'autorise achat, mise sous tension ou coupe
([sécurité](../../docs/05-securite.md)).

Statuts : **E** exigence du mainteneur ; **P** proposition à accepter ; **C** calcul du [budget](README.md) ; **H** hypothèse.

## Fonctions et tolérances finales (niveau 3)

| Pièce, fonction | Cote | Final | Raison |
|---|---|---|---|
| T1 centrage sur l'arbre | alésage Ø6 | ±0,05 **E** | voir la réserve « ajustement » |
| T1 portée de la roue | Ø épaulement | ±0,05 **P** | même fonction de centrage que l'alésage |
| T1 position axiale de la roue | longueur 15 ; longueur d'épaulement | ±0,05 **E** ; ±0,05 **P** | jeu axial du mobile |
| T1 roue qui tourne rond | coaxialité Ø6 / épaulement | Ø0,05 **P** | battement 0,05 ; varie le jeu de denture d'environ 0,018 mm en ± (2·tan 20°·0,025, denture à 20° H) |
| T1 roue qui ne voile pas | perpendicularité épaulement / Ø6 | 0,05 sur Ø25 **P** | voile 0,10 sur une roue Ø50 (H) |
| T1 appui de la roue | rayon de raccord | 0,4 maximum **P** | la roue doit porter sur la face ; chanfrein opposé ≥ 0,5 |
| T2 centrage sur l'axe | alésage Ø8 | ±0,05 **E** | voir la réserve « ajustement » |
| T2 portée de jante | Ø30 ; longueur 25 | ±0,05 **E** | centrage et position axiale |
| T2 roue équilibrée | coaxialité Ø8 / Ø30 | Ø0,05 **P** | balourd : 44 g × 0,025 mm = 0,30 N à 5 000 tr/min (H), 4,9 N à 20 000 |
| T2 voile de jante | perpendicularité face / Ø8 | 0,05 sur Ø30 **P** | 0,12 de voile sur Ø70 (H) |
| T2 entraînement | méplats : distance à l'axe | ±0,05 **P** | deux méplats à 13 mm, largeur 15 : 0,10 de jeu total donne 0,38° de jeu angulaire |
| T2 deux méplats opposés | position angulaire | ±0,05 à r = 15 (0,19°) **P** | les deux faces portent ensemble |
| T2 longueur d'appui | longueur des méplats | ±0,05 **P** | à requalifier si non fonctionnelle |
| T2 vis de pression | perçage radial : position ; profondeur | ±0,05 ; ±0,05 **P** | la vis doit tomber sur l'axe ; à requalifier si non fonctionnelle |
| T2-b | angle 45° ; position | ±0,3° ; ±0,05 **P** | 0,29° = 0,05 mm sur 10 mm de trou |

Les diamètres percés dépendent du foret et de l'usage (vis, taraudage) : tolérance à fixer avec la vis choisie.

**Réserve « ajustement », à trancher.** ±0,05 sur un alésage ne garantit ni glissement ni serrage : avec un arbre au nominal,
le jeu va de −0,05 à +0,05. Un ajustement H7 vaut 0 à +0,012 (Ø6) et 0 à +0,015 (Ø8) (ISO 286, de mémoire, **à vérifier**), plus fin
que l'exigence. Proposition sans rien relâcher : garder ±0,05 et ajouter une exigence d'**appairage**, alésage repris jusqu'au
passage de l'arbre ou de la pige réelle, jeu diamétral visé 0 à 0,03. Le jeu ajouté se cumule au battement. Le reste central
calculé pour un alésage est de 33 µm en quadratique, jeux tenus : l'appairage n'est pas démontré.

**Nominaux manquants (P).** Méplats à 13 mm de l'axe et trou radial à 9 mm de la face : valeurs déjà utilisées par le modèle de comparaison. Les
nominaux d'épaulement restent à donner.

## Niveau 1 : maquette non motorisée
On ne mesure aucune pièce usinée : on vérifie que les termes du budget existent et sont tenus. Essais à la main, à faire valider avant exécution.

| Fonction préparée | Jalon (P) | Raison |
|---|---|---|
| Diamètres, coaxialité | broche pièce : boucle 0, +5, 0, −5, 0 N à la face ; retour à ±5 µm, sans palier de jeu | ±5 µm au rayon = reprise de contact supposée au budget |
| Longueurs, épaulement, voile | même boucle, axiale, sur la broche et sur chaque vis | jeu axial calculé : ±40 µm par palier non préchargé, soit 0,08 au total |
| Diamètres, positions | même boucle au bec, en X, Y, Z ; retour à ±10 µm | trois axes en série |
| Entraînement par méplats | C indexé 10 fois du même côté puis freiné : ±20 µm à r = 15 | moins de la moitié de ±50 ; courroie libre calculée à ±39 |
| Coaxialité après reprise | étalon repris et dégauchi 10 fois : battement ≤ 0,02 | reste supposé au budget |
| Tous | dérive au comparateur pendant 1 h, charge et température relevées | premier chiffre pour le fluage, aujourd'hui inconnu |
| Alésages | arbre témoin entrant à la main dans un alésage étalon, piges au pas de 0,01 | valide la mesure avant la machine |

## Niveau 2 : premier prototype
Seulement après les portes G4 à G6 de [validation](../../docs/04-validation.md). Trois pièces par témoin, corrigées une fois, pièces de réglage et pièces jugées distinctes.

| Cotes | Jalon (P) | Raison (C, jeux tenus, central) |
|---|---|---|
| Diamètres, alésages | écart ≤ ±0,10 **et** étendue des 3 pièces ≤ 0,05 | pire cas calculé 88 à 90 µm : au-delà de 0,10, un terme est faux ou oublié |
| Longueurs, méplats, positions | ±0,05 dès ce niveau | pire cas calculé 39 à 50 µm |
| Coaxialité au même serrage ; perpendicularité | Ø0,05 ; 0,05 dès ce niveau | pire cas 24 ; 26 µm |
| Coaxialité après reprise | Ø0,10 | pire cas 51 µm, avec dégauchissage |
| Appairage | l'arbre témoin entre dans les 3 alésages | fonction, pas chiffre |
| Angle 45° | mesuré et publié, sans seuil | foret et indexage inconnus |

## Niveau 3 : machine finale
Toutes les tolérances finales ci-dessus. Accepter seulement si écart mesuré + U ≤ tolérance, avec U ≤ 0,025 mm : pas de pied à coulisse
([calcul](../modules/metrologie/README.md)). Trois exemplaires, deux sections, deux azimuts, trois lectures, données brutes publiées.

## À accepter par le mainteneur
1. Les tolérances **P** du tableau final, dont coaxialité Ø0,05 et angle ±0,3°.
2. L'exigence d'appairage des alésages.
3. Les méplats (longueur) et la position du trou de vis sont-ils fonctionnels ?
4. Les jalons du niveau 2, dont ±0,10 mm sur les diamètres.
