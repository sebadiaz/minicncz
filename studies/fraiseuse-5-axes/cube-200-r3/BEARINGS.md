# Roulements et arbres

31-12-2026. Calculs : [calc/roulements.js](calc/roulements.js) → [resultats/roulements.json](resultats/roulements.json). Effort de coupe de dimensionnement 100 N, brut aluminium 21,6 kg.

## Axe C : THK RB 8016

Cartouche (cotes dans `COAX` de [model.js](model.js), de haut en bas) : plateau Ø300 → bossage Ø91 → moyeu Ø80 dans la bague intérieure, serrée par la bride interne vissée ; bague extérieure séparable, prise entre le fond du logement et le couvercle vissé ; bout d'arbre Ø40 pour la poulie 112 dents. Jupe Ø184/190 en chicane contre les copeaux, graisseur sur le fond.

| Résultat | Valeur |
|---|---:|
| moment de renversement maximal (au centre du roulement, tension de courroie comprise) | 70 N·m |
| charge statique équivalente P0 = Fr + 2M/dp + 0,44 Fa | 1,9 kN |
| sécurité statique C0 / P0 | 22 |
| durée de vie à 20 tr/min, fw = 1,5 | > 2 millions d'heures (non limitante) |

La résistance n'est pas le sujet ; **la rigidité en basculement** l'est : c'est le premier poste de flèche ([STRUCTURAL_ANALYSIS](STRUCTURAL_ANALYSIS.md)) et elle n'est pas lue. Épaulements : 91/111 dessinés, 88/110 possibles (`params.js`, à confirmer avant usinage). **Non dessinés** : vis du couvercle et de la bride, gorge et perçage de graissage, joint (la chicane seule n'arrête pas un liquide), ajustements.

Maintenance : déposer le carter, la courroie et la poulie par dessous, puis le couvercle par le dessus (plateau percé d'accès : non dessiné) ; la cartouche sort par le haut.

## Axe A

- **Palier fixe à droite**, côté poulie : SKF 7008 ACD/P4ADBA appariés dos à dos (40 × 68 × 30), écrou SKF KMT 8 (M40 × 1,5, Ø65 × 22).
- **Palier libre à gauche** : SKF 6008, bague extérieure coulissante. Dilatation différentielle supposée 10 K sur 460 mm : 0,11 mm. Deux appuis fixes seraient hyperstatiques.

| | charge radiale max | sécurité statique |
|---|---:|---:|
| paire 7008 | 0,78 kN | 24 |
| 6008 | 0,87 kN | 13 |

Arbre de sortie Ø40, 64 mm de porte-à-faux sous la poulie : 14 µm, 5 MPa. Arbre relais Ø20 sur deux 6004 espacés de 22,5 mm (réactions 0,8 et 1,1 kN, sécurité 4,4), bout Ø16 pour la poulie de 26 dents (22 MPa à l’épaulement, 4 µm).

**Rouleaux croisés pour A ?** Non retenu : rendre les paliers A parfaitement rigides ne gagne rien sur 3,67 µm/N. Le gain serait ailleurs.

**Non traités** : ajustements (hypothèse habituelle : arbre k5, logement H7, H7 glissant côté libre), précharge, défaut d'alignement entre les deux supports séparés (alésage en une prise ou calage), outillage de montage.
