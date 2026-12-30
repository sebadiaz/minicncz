# Matrice des modules communs

Date : 2026-12-30. Ces modules servent à **toutes** les architectures ; ils se choisissent avant elle
([pourquoi](../comparaison-equitable/README.md)). Calculs et simulations sur [hypothèses communes](../conventions/hypotheses.py).
**Aucune mesure, aucune fiche ouverte, aucun coût connu, aucune solution retenue.** Format : [FORMAT](FORMAT.md).

« À porter » = à étudier en premier, pas une validation. Détail et rejets : étude de chaque module et son `solutions.csv`.

| Fonction | L10 | À porter | Gain calculé, central | Repli | Statut et verrou | Preuve qui débloque |
|---|---|---|---|---|---|---|
| [Broche pièce](porte-piece/README.md) | 2 × 6806 à 25 mm, sans précharge | **PB3** : mêmes 6806 en O, 47 mm, ressort, nez acier sous-traité | 59 → 12 µm à la pièce sous 5 N | PB1, entraxe L10 avec ressort : 15 µm | CANDIDATE ; bague arrière qui glisse et roule | fiche RB3010 sans jeu (PB10), sinon essai T1 et T7 |
| Serrage de la pièce | mandrin 3 mors Ø50 | **PS1** : 3 mors sur bride réglable | excentration à la reprise 25–50 → 5–15 µm | 4 mors | BLOCKED ; aucune fiche | plan coté, faux-rond et vitesse admise du mandrin |
| Indexage de C | courroie sans tendeur | **PC1** moteur coulissant + frein à lames opposées (PC3) | torsion 31 µm (10 N) → < 1,2 | PC5 doigt | frein BLOCKED | essai T3 du porte-pièce |
| Inclinaisons Bp, Bo | vis dans le PLA | goupille conique puis frein (**B3**), pince symétrique | jeu de courroie 154 µm au bec supprimé si le frein tient | B1, avec re-mesure | BLOCKED ; décalage au serrage inconnu | essais T4, T5 des guidages |
| [Porte-outil](tete-porte-outil/README.md) | cartouche, 2 vis d'un côté | **TPO-1** collier fendu à clavette | marge de retenue 0,1 → 4,7 ; repose 137 → 10 µm | TPO-5 bride et goupilles | CANDIDATE | essai E1, puis E2 |
| Broche outil | 2 × 6001, moteur 775 | broche du commerce en collier (**TPO-7**) | non chiffrable | broche L10 préchargée | BLOCKED | diamètre, masse, faux-rond sur fiche |
| Alésage Ø6, Ø8 | sans avant-trou | avant-trou à la **fraise**, même serrage | tient 5 N ; perçage en plein : Ø0,4 à 0,7 seulement | avant-trou hors machine | CANDIDATE ; effort axial non chiffré | E4, puis essais de coupe qualifiés |
| [Guidages](guidages-transmissions/README.md) | MGN12H, entraxes courts | **G2** MGN12H préchargés, entraxes élargis | raideur 1,5 → 3,2 N/µm ; jeu nul si précharge réelle | G1, entraxes L10 | BLOCKED ; Y à redessiner | classe de précharge sur fiche ou essai T1 |
| Vis X, Y | Tr8, écrou simple | **V2** Tr8x2, deux écrous et ressort 40 N, paliers préchargés | jeu 105 → 2 µm | V4, V6 rappel 40 N | CANDIDATE | essai T2 |
| Vis Z | Tr8, écrou simple | **V1Z** écrou plaqué par le poids + retenue indépendante | jeu de l'écrou plaqué sous 5 N | V2 et retenue | CANDIDATE sous condition ; sécurité | revue qualifiée de la retenue |
| Courroies | dents non entières | **T1** boucles 200, 260, 240, 180, moteur coulissant | entraxes exacts, tendeur dimensionné | T3 secteur | CANDIDATE ; formats supposés | longueurs réellement vendues |
| [Mesure](metrologie/README.md) | pied à coulisse | **MET-1** micromètre et piges, **MET-2** comparateur | U 41 → 7 µm sur un diamètre | MET-5 marbre | CANDIDATES | fiches et étalonnage |

## Ce que la matrice change
1. **La précharge est le premier gain, partout** : broche, vis, patins, Bo. Sans elle, mesurer puis corriger ne sert à rien :
   le reste sur un diamètre est de 303 µm, contre 36 avec elle ([budget](../budget-cotes/README.md), quadratique, central).
2. Avec elle, le budget reste **BLOCKED** et non PASS : pire cas 126 µm pour ±50, fluage et vibrations inconnus.
3. La raideur vient ensuite des **supports imprimés** (berceau, supports de vis), pas des roulements.
4. En série, guidages, vis, frein et porte-outil font 0,83 N/µm en X, donc 6 µm sous 5 N **avant** bâti, broches et outil.

## Interfaces à modifier quand la preuve existera
Non reportées dans [interfaces.py](../../cad/modules/interfaces.py), qui décrit L10 : paliers de broche −59,5 et −106,5 ; fond du
berceau −120 ; moteur C relevé de 20 mm ; entraxes de patins 90 ; largeur de poulie 15 ; lumière de moteur 4 ; frein Bo de rayon ≤ 43 et Bp ≤ 53 ;
oreilles de collier à l'avant de la tête ; réglage de hauteur de pointe ; trois références de mesure.

## Essais non motorisés, par valeur de décision
Aucun n'est autorisé par ce document : validation qualifiée et accord d'achat d'abord ([sécurité](../../docs/05-securite.md)).

| Ordre | Essai | Tranche | Critère fixé d'avance |
|---|---|---|---|
| 1 | T1 broche ([porte-pièce](porte-piece/README.md)) | précharge, PB1 contre PB3 | flèche ≤ 5 µm sous 5 N, mesurée depuis le berceau |
| 2 | T2 écrou ([guidages](guidages-transmissions/README.md)) | V2 contre V4 | pas de saut avant 36 N, hystérésis ≤ 10 µm |
| 3 | T1 patins (même étude) | faisabilité des guidages | retour ≤ 10 µm crête à crête |
| 4 | E1 repose ([tête](tete-porte-outil/README.md)) | TPO-1, 3 ou 5 | étendue ≤ 20 µm par axe sur 20 poses |
| 5 | T4 frein (guidages) | tout maintien imprimé | glissement ≤ 5 µm en 24 h |
