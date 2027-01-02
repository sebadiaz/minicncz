# Backlog priorisé

## Version bois (cad/bois) : prioritaire
[Chariot Y](../cad/bois/README.md) : à relire, puis fabriquer et mesurer après accord. Poutre X et coulant Z dessinés (relecture FAIL, corrections non relues). Ensuite portique, vis, retenue Z, table et axes A et C en bois.

## Révision économique (cad/eco)
[Dossier](../cad/eco/README.md). Dans l'ordre : 1) corriger les constats de revue ; 2) imprimer la pièce de réglage et un chariot, mesurer la raideur d'un galet ([essais](../cad/eco/ESSAIS.md) 1 et 2) ; 3) retenues indépendantes de A et de Z ; 4) vérifier à la main les prix Amazon ; 5) dessiner supports moteurs et carter (V2).
Les lots ci-dessous (réducteurs harmoniques) sont en attente.

## Module A : prioritaire, revue FAIL
[Étude](../studies/fraiseuse-5-axes/module-a/README.md). Rien n'est intégré à la machine. Dans l'ordre : 1) mesurer la raideur et le mouvement perdu d'un réducteur ([banc](../studies/fraiseuse-5-axes/banc-reducteur/README.md) : dossier à relire, accord requis) ; 2) fiches ouvertes des réducteurs ; 3) choisir un ou deux côtés ; 4) dessiner équilibrage redondant, frein ≥ 61 N·m ou détrompeur, retenue Z ; 5) recalculer la machine complète avec le palier gauche corrigé ; 6) revue.

## r7 : côté outil (criblage)
[Étude](../studies/fraiseuse-5-axes/cube-200-r7/README.md). À faire : revue indépendante, collisions et fixation des jambes, puis intégration à une machine complète ; ressort Z.

## Cube 200 r6 (pivot bas) : ouvert
Dans l'ordre, [défauts r6](../studies/fraiseuse-5-axes/cube-200-r6/BUGS.md) : 1) précision (portique et berceau plus raides, réducteur mesuré) ; 2) sources d'acier et d'aluminium, usinages au tour ; 3) retenue Z ; 4) retenue de A sans vérin ; 5) étrier, vérin et frein détaillés et référencés ; 6) câbles, porte-outil, sécurité.

## Cube 200 r5 (pivot bas) : remplacée par la r6

Décision mainteneur : taille de brut courante (50–100 → r5 ; 200 → r4). Puis : [défauts r5](../studies/fraiseuse-5-axes/cube-200-r5/BUGS.md).

## Cube 200 r4 : ouvert

[Défauts](../studies/fraiseuse-5-axes/cube-200-r4/BUGS.md), dans l’ordre : mesurer un réducteur (essai 1, demande un accord d’achat) ; obtenir les plans du HHT ; seconde retenue Z ; câbles et sécurité ; références vis, rails, broche.

## Cube 200 r3 (remplacée)

[Défauts](../studies/fraiseuse-5-axes/cube-200-r3/BUGS.md), dans l’ordre : raideur en basculement du RB 8016 (fiche) ; transmission 5 axes (réducteurs à comparer sur fiches, couple C) et codeurs de sortie ; frein A fail-safe et vérin réel ; vis, rails et capteurs X, Y, Z ; revue des corrections post-revue ; calcul par éléments finis de la traverse.

## Transmissions A, C et retenue Z (31-12-2026)
[Module](../studies/fraiseuse-5-axes/modules/transmissions/README.md) : à faire : ressort d'équilibrage réel et sa sécurité, tendeurs et portées, paliers de vis, seconde retenue Z, fiches moteurs.

## Référence : révision 2 (31-12-2026)
[cube-200-r2](../studies/fraiseuse-5-axes/cube-200-r2/README.md) intègre le recul de 80 mm et le berceau corrigé ; les P0 ci-dessous restent (flèche, fiches, prise du cube, limites logicielles).

## Coulant Z : deux défauts de géométrie dans la référence (31-12-2026)
[Module](../studies/fraiseuse-5-axes/modules/coulant-z/README.md) : broche dans le chariot X au-dessus de 430 mm et dans le coulant. P0, décision du mainteneur : reculer le portique de 80 mm (essayé, tests conservés) et l'intégrer à la référence. Puis retenue Z, portique, revue.

## Berceau A/C : calculé, FAIL (31-12-2026)
[Module](../studies/fraiseuse-5-axes/modules/berceau-ac/README.md) : flèche B2/B7 non tenue avec les raideurs supposées. À faire : (1) fiches du palier C, du frein et de la réduction A (100 N·m nominaux) ; (2) équilibrage du pendule de 31 N·m ; (3) prise du cube par dessous ; (4) éléments finis et traverse réelle avec alésage ; (5) mode 5 axes continu.

## Cas dimensionnant clarifié : cube réel 200 (31-12-2026)
[ADR-009](../decisions/ADR-009-cube-200.md) : le cube de 200 × 200 × 200 mm doit tourner et atteindre les extrémités. Le [modèle candidat à portique XYZ et berceau AC fixe](../studies/fraiseuse-5-axes/cube-200/README.md) passe les contrôles géométriques échantillonnés de rotation et d'accès aux cinq faces. Priorité P0 : masse réelle du brut, A/C et serrage, rigidité du coulant Z et du portique en extension, composants et protection, sans perdre les accès géométriques. Les autres variantes restent comparatives ; pas de fabrication/commande/usinage avant revue et mesures.

## Direction actuelle (31-12-2026)
[ADR-008](../decisions/ADR-008-fraiseuse-5-axes.md) et [fraiseuse XYZAC](../studies/fraiseuse-5-axes/README.md) remplacent le cap face à face six axes. Priorité P0 : détailler le module table inclinable A + rotatif C (paliers, bridage, rigidité, jeu), puis axes XYZ et portique fixe. Produire tests courts par module, CAO paramétrique et réexaminer les accès sur T1/T2 et collerette témoin. 3+2 indexé avant interpolation simultanée réelle. Aucune commande, impression risquée, rotation ni coupe à ce stade.

**Les sections ci-dessous sont historiques ; elles ne définissent plus l'architecture. Les bancs de mesure peuvent être réutilisés si compatibles.**

## Nouvelle direction d'étude de la machine complète (30-12-2026)
[ADR-007](../decisions/ADR-007-face-a-face.md) et [variante face-à-face](../studies/face-a-face/README.md) : commencer par la cinématique et le domaine accessible du porte-pièce à six axes, avec broche de fraisage horizontale fixe. Les anciens lots de la machine simple restent des références de modules et de maquettes réutilisables, pas la CAO de référence de la nouvelle machine. Ne pas commander avant validation. Les contrôles et les garde-fous restent applicables.

### Étape V2 (nouvelle référence d'étude, non constructible)
[Résultats V2](../studies/face-a-face/v2/README.md) : maquette de positionnement, 11 025 poses et étude de déport A-C. Reprendre cette étude, pas le brouillon à 452 mm. Priorité : modéliser les interfaces réelles du module A/B/C et comparer les variantes +25/+45 mm sous charge, puis les montants Z, le tablier, les fixations et le budget de jeu. Aucun achat ni usinage avant qualification. Les anciens lots de l'axe restent utiles en tant que bancs autonomes.

## Maintenant : un seul axe ([dossier](../cad/simple/README.md), [décision](../decisions/ADR-006-maquette-pla-un-axe.md))
| # | Tâche | Qui |
|---|---|---|
| S1 | [Vérifier la Tronxy](../cad/simple/imprimante.md), imprimer la pièce de réglage en PLA | mainteneur |
| S2 | Ouvrir à la main les fiches Amazon de la [liste de l'axe](../cad/simple/achats/README.md), d'abord vis et écrou **avance 2 mm**, tiges, douilles ; trouver les 2 petits ressorts | mainteneur |
| S3 | Imprimer et [monter un axe](../cad/simple/guide-axe.md), en suivant la [check-list](../cad/simple/checklist.md), sans moteur | mainteneur |
| S4 | Faire valider puis exécuter le [banc](../cad/simple/banc/README.md) | personne qualifiée, puis mainteneur |
| S5 | Corriger le dessin selon S1 à S4 ; choisir la matière | Claude |
| S6 | [Tenue des bruts](../cad/simple/mandrin.md) : essayer à la main la pince ER32 et le montage sur vis M6/M8, dessiné ; mandrin Ø50 **non confirmé**, seulement si une fiche complète est lue | ensuite, revue qualifiée |
| S7 | [Retenue acier de Z](../cad/simple/axe-z.md) : deux barres, guide haut et câbles dessinés ; barre droite M10 ; câble de la mini-perceuse et cornières D, E à renforcer avant moteur ; faire relire, puis essai statique ; frein avant tout moteur | ensuite, revue qualifiée |
| S8 | Décider des [6 corrections minimales](../studies/validation-mecanique-simple/README.md) issues de la validation mécanique : planche fixée, rondelles larges, berceau, sortie d'outil, goupilles | mainteneur, puis Claude |
| S9 | Remplacer les hypothèses par les mesures du premier axe (jeu et raideur des douilles, module du PLA, serrage après 7 jours), puis refaire `scenarios.py` | après S4 |
| S10 | Référence conservée ([colonne fixe](../studies/colonne-fixe/README.md) écartée). [Courses de 200 mm](../studies/agrandissement/README.md) : calcul favorable **avec cage à rail haut** ; à dessiner, puis interférences et retenue du Z | Claude, puis revue |

**Tout ce qui suit est en pause.**

Date : 2026-12-30. Règle : une tâche n'entre en CAO détaillée que si sa preuve existe. Rien n'est acheté, fabriqué ni mis sous
tension sans validation qualifiée et accord du mainteneur.

## P0 : débloque le plus, sans matériel
| # | Tâche | Qui | Fait quand |
|---|---|---|---|
| 1 | Relever à la main les fiches Amazon de priorité 1 ([liste](../bom/amazon-a-verifier.csv)) : d'abord RB3010 (A019), mandrin (A013), patins préchargés (A051), broche compacte (A007), écrou anti-jeu (A027), boucles GT2 | mainteneur | `importer_fiches.py` accepte la fiche, un second agent la relit |
| 2 | Accepter ou refuser les tolérances et jalons **proposés** ([exigences](../studies/budget-cotes/exigences-progressives.md)) | mainteneur | réponse notée dans [11](11-pieces-temoins.md) |
| 3 | Nez de broche acier sous-traité : oui ou non | mainteneur | sinon ne garder que PB10 et PB3T |
| 4 | Relire les 306 exclusions du budget | revue-independante | empreinte signée |
| 5 | Sourcer frottements, module du PLA, raideurs de patin, billes, efforts de coupe | veille-scientifique | page ouverte et citée, pas un extrait |

## P1 : conception, sans CAO détaillée
| # | Tâche | Dépend de |
|---|---|---|
| 6 | Raidir le berceau : nervures, caisson, tubes alu ; éléments finis à 5 N | rien |
| 7 | Rapprocher les vis de la semelle (raideur ×2 à ×3 calculée) | rien |
| 8 | Supprimer la bague arrière glissante : manchon acier ou RB3010 | 1, 3 |
| 9 | Précharge axiale des paliers de Bo (±39 µm au bec sans elle) | rien |
| 10 | Implantation de G2 en Y contre la table X, freins Bo et Bp, moteur C relevé | rien |
| 11 | Retenue de l'axe Z hors énergie | revue de sécurité qualifiée |
| 12 | [Comparaison](../studies/comparaison-equitable/README.md) : raideurs des modules, cotes de A à E balayées comme celles des tripodes, collisions du tripode à jambes courtes, fiche de rotule à ±40° | 6, 7 |

## P2 : après accord, sans moteur
| # | Tâche | Dépend de |
|---|---|---|
| 13 | Revue qualifiée des cinq essais de la [matrice](../studies/modules/README.md) | 2 |
| 13b | Faire valider un essai non motorisé : flexion d'un assemblage tube alu et PLA (masse suspendue, comparateur) ; il commande le classement A, B, D | 2 |
| 14 | Essais écrou, patins, frein et indexage, repose, puis broche, dans l'ordre de la matrice, avec données brutes | 13 et accord d'achat ; 3 pour la broche PB3 |

## P3 : ensuite seulement
Choix d'architecture (BLOCKED) ; CAO par module ; campagne globale ; commande et FAO ; prototype motorisé (portes G4 à G6).

L10 reste figée comme référence non validée.
