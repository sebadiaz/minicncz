# Matrice des modules communs

Date : 2026-12-30. Ces modules servent à **toutes** les architectures ; ils se choisissent avant elle
([pourquoi](../comparaison-equitable/README.md)). Calculs et simulations sur [hypothèses communes](../conventions/hypotheses.py).
**Aucune mesure, aucune fiche ouverte, aucun coût connu, aucune solution retenue.** Format : [FORMAT](FORMAT.md).

Préfixes d'essais : PP = étude porte-pièce, GT = guidages-transmissions (T1 y désigne aussi une courroie).

« À porter » = à étudier en premier, pas une validation. Détail et rejets : étude de chaque module et son `solutions.csv`.

| Fonction | L10 | À porter | Gain calculé, central | Repli | Statut et verrou | Preuve qui débloque |
|---|---|---|---|---|---|---|
| [Broche pièce](porte-piece/README.md) | 2 × 6806 à 25 mm, sans précharge | **PB3** : mêmes 6806 en O, 47 mm, ressort, nez acier sous-traité | 59 → 12 µm à la pièce sous 5 N | PB1, entraxe L10 avec ressort : 15 µm | CANDIDATE ; bague arrière qui glisse et roule | fiche RB3010 sans jeu (PB10), sinon essais PP-T1 et PP-T7 |
| Serrage de la pièce | mandrin 3 mors Ø50 | **PS4** : 3 mors sur bride réglable | excentration à la reprise 37 → 10 µm (plages 25–50 et 5–15) | PS1, 4 mors | BLOCKED ; aucune fiche | plan coté, faux-rond et vitesse admise du mandrin |
| Indexage de C | courroie sans tendeur | **PC1** moteur coulissant + frein à lames opposées (PC3) | torsion 16 µm à 5 N sans frein ; avec frein : raideur supposée, décalage au serrage INCONNU | PC5 doigt | frein BLOCKED | essai PP-T3 |
| Inclinaisons Bp, Bo | vis dans le PLA | goupille conique puis frein (**B3**), pince symétrique | les 154 µm de jeu de courroie au bec de Bo ne disparaissent que si la goupille se répète **et** si le frein tient | B1, avec re-mesure | BLOCKED ; décalage au serrage inconnu | essais GT-T4, GT-T5 |
| [Porte-outil](tete-porte-outil/README.md) | cartouche, 2 vis d'un côté | **TPO-1** collier fendu à clavette | marge pessimiste après fluage 0,1 → 4,7 ; repose centrale 137 → 10,3 µm (pessimiste 78), à la limite | TPO-5 bride et goupilles | CANDIDATE | essai E1, puis E2 |
| Broche outil | 2 × 6001, moteur 775 | broche du commerce en collier (**TPO-7**) | non chiffrable | broche L10 préchargée | BLOCKED | diamètre, masse, faux-rond sur fiche |
| Alésage Ø6, Ø8 | sans avant-trou | avant-trou à la **fraise**, même serrage | tient 5 N ; perçage en plein : Ø0,4 à 0,7 seulement | avant-trou hors machine | CANDIDATE ; effort axial non chiffré | E4, puis essais de coupe qualifiés |
| [Guidages](guidages-transmissions/README.md) | MGN12H, entraxes courts | **G2** MGN12H préchargés, entraxes élargis | raideur 1,5 → 3,2 N/µm ; jeu INCONNU, 38 µm si le jeu commun subsiste | G1, entraxes L10 | BLOCKED ; Y à redessiner | classe de précharge sur fiche ou essai GT-T1 |
| Vis X, Y | Tr8, écrou simple | **V2** Tr8x2, deux écrous et ressort 40 N, paliers préchargés | jeu 105 → 2 µm | V4, V6 rappel 40 N | CANDIDATE | essai GT-T2 |
| Vis Z | Tr8, écrou simple | **V1Z** écrou plaqué par le poids + retenue indépendante | jeu de l'écrou plaqué sous 5 N | V2 et retenue | CANDIDATE sous condition ; sécurité | revue qualifiée de la retenue |
| Courroies | dents non entières | **T1** boucles 200, 260, 240, 180, moteur coulissant | entraxes exacts, tendeur dimensionné | T3 secteur | CANDIDATE ; formats supposés | longueurs réellement vendues |
| [Mesure](metrologie/README.md) | pied à coulisse | **MET-1** micromètre et piges, **MET-2** comparateur | U 41 → 7 µm sur un diamètre | MET-5 marbre | CANDIDATES | fiches et étalonnage |

## Ce que la matrice change
1. **La précharge est le premier gain, partout** : broche, vis, patins, Bo. Sans elle, mesurer puis corriger ne sert à rien :
   le reste sur un diamètre est de 548 µm, contre 36 avec elle ([budget](../budget-cotes/README.md), quadratique, central).
2. Avec elle, le budget reste **BLOCKED** et non PASS : pire cas 126 µm pour ±50, fluage et vibrations inconnus.
3. La raideur vient ensuite des **supports imprimés** (berceau, supports de vis), pas des roulements.
4. En série, G2, V2, frein B1 et TPO-1 font 0,87 N/µm en X (goupille non comptée), donc 6 µm sous 5 N **avant** bâti, broches et outil.

## Interfaces à modifier quand la preuve existera
Non reportées dans [interfaces.py](../../cad/modules/interfaces.py), qui décrit L10 : paliers de broche −59,5 et −106,5 ; fond du
berceau −120 ; moteur C relevé de 20 mm ; entraxes de patins 90 ; largeur de poulie 15 ; lumière de moteur 4 ; frein Bo de rayon ≤ 43 et Bp ≤ 53 ;
oreilles de collier à l'avant de la tête ; réglage de hauteur de pointe ; trois références de mesure.

## Essais non motorisés, par valeur de décision
Aucun n'est autorisé par ce document : validation qualifiée et accord d'achat d'abord ([sécurité](../../docs/05-securite.md)).

| Ordre | Essai | Pourquoi ici | Critère fixé d'avance |
|---|---|---|---|
| 1 | GT-T2 écrou ([guidages](guidages-transmissions/README.md)) | plus gros jeu hors courroies ; V2 contre V4 | pas de saut avant 36 N ; hystérésis ≤ 10 µm |
| 2 | GT-T1 patins | un échec ne laisse aucun guidage étudié | retour ≤ 10 µm crête à crête ; ≥ 4 N/µm |
| 3 | GT-T4 frein, avec GT-T5 indexage | un échec ne laisse aucun maintien imprimé de Bp et Bo | glissement ≤ 5 µm en 24 h ; décalage au serrage ≤ 10 µm ; goupille ≤ 10 µm sur 10 poses |
| 4 | E1 repose ([tête](tete-porte-outil/README.md)) | TPO-1, 3 ou 5 | étendue ≤ 20 µm par axe sur 20 poses |
| 5 | PP-T1 broche ([porte-pièce](porte-piece/README.md)) | valide la précharge avec PB1 ; PB3 attend la décision sur le nez sous-traité | flèche ≤ 5 µm sous 5 N, mesurée depuis le berceau ; **PB1 devrait échouer** (6,8 calculés) |

Protocoles, fiches et matériel : [dossier d'essais](../essais-non-motorises/README.md). Précisions **proposées**, à valider en revue : palier de charge à
36 N et saut défini à 10 µm (GT-T2) ; pas de PASS si le jeu extrapolé dépasse 10 µm, car le poids peut le cacher (GT-T1).

Frein de Bo : 0,40 N·m de coupe, 0,61 avec le balourd, 1,8 avec la marge de 3.
