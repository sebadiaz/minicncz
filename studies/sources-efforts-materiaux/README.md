# Sources : efforts de coupe, PLA imprimé, organes mécaniques

Recherche du 2026-12-30. **Aucune page n'a été ouverte** : les quatre ouvertures tentées (iscar.com, live.copper.org, sandvik.coromant.com, link.springer.com) ont échoué, hors des domaines réseau autorisés ; aucune autre n'a été tentée. Toutes les valeurs « source » sont des **extraits de moteur de recherche, non vérifiés**, à relire avant tout usage dimensionnant. Licences non vérifiées. Verdict : BLOCKED pour la vérification des sources ; rien n'est mesuré.

## 1. Efforts de coupe

Kienzle : `kc = kc1.1 · h^-mc` (N/mm², h en mm) ; `Fc = kc · b · h` (N).

| Matière (statut : source, extrait non vérifié) | kc1.1 N/mm² | mc | URL |
|---|---|---|---|
| Corroyés Al durcissables, groupe 22 (rattachement de 2017/6061 : hypothèse) | 800 | 0,25 | https://www.iscar.com/lms/wp-content/uploads/2021/04/Materials-group.pdf |
| AlCuMg1 (2017), AlMgSi1 | 800 | 0,25 | https://www.machiningdoctor.com/glossary/specific-cutting-force-kc-kc1/ |
| AlMgSi 6082-T6 (pas 6061) | 750 | non relevé | https://www.cncrechner.de/ratgeber/schnittdaten-aluminium/ |
| Cuivreux de décolletage (>1 % Pb) | 700 | 0,27 | ISCAR ci-dessus |
| CuZn39Pb3 | 780 | 0,28 | cncrechner.de (URL exacte de la ligne à confirmer) |
| CuZn39Pb3 à 200 m/min, texte altéré | 539 | ~0,21 (déduit) | https://live.copper.org/applications/marine/cuni/pdf/DKI-Machining.pdf (attribution à confirmer) |

- Angle de coupe : environ -1,5 % d'effort par degré plus positif (extrait, non vérifié ; source non isolée).
- Avance et passive : aucune valeur trouvée pour ces alliages. Les rapports kf ≈ kc/5 et kp ≈ kc/6 cités pour l'**acier** (Tabellenbuch, https://beckassets.blob.core.windows.net/product/readingsample/15052006/9783808514733_excerpt_004.pdf) ne sont pas transposables.
- Petites épaisseurs : effet de taille quand h < rayon d'arête ; copeau minimal de 5 à 38 % du rayon (extraits ; par ex. https://pmc.ncbi.nlm.nih.gov/articles/PMC7600950, attribution à confirmer).

### Calculs indicatifs (statut : calcul sur données non vérifiées)

Entrées : Al 800 / 0,25 ; laiton 780 / 0,28 ; tournage κr = 90° (b = ap, h = f). Les avances sont des **hypothèses**. Sous h ≈ 0,05 mm il s'agit d'une extrapolation de Kienzle.

| Cas | Al (N) | Laiton (N) |
|---|---|---|
| Tournage Fc, ap 0,05, f 0,02 mm/tr | 2,1 | 2,3 |
| Tournage Fc, ap 0,1, f 0,02 | 4,3 | 4,7 |
| Tournage Fc, ap 0,5, f 0,05 | 42 | 45 |
| Tournage Fc, ap 0,5, f 0,1 | 71 | 74 |
| Fraisage, effort de crête d'une dent, ap 0,5, fz 0,01 | 13 | 14 |
| Idem, fz 0,02 | 21 | 23 |

Fraisage : rainure, hmax = fz ; hélice, faux-rond, usure et recouvrement des dents ignorés ; le diamètre (Ø2 à 6) n'intervient pas dans cet effort de crête.

Perçage, `Ff ≈ 0,5·kc·(D/2)·fn·sin κr`, κr = 59°, h = (fn/2)·sin κr. **Formule non retrouvée dans les sources (hypothèse)** ; elle ignore l'arête centrale et peut fortement sous-estimer la poussée.

| D (mm), fn (mm/tr) | Al (N) | Laiton (N) |
|---|---|---|
| 1 ; 0,01 | 7 | 8 |
| 3 ; 0,05 | 67 | 74 |
| 8 ; 0,1 | 300 | 320 |

Aucune mesure de poussée laiton/2017 en Ø1 à 8 trouvée. Piste à lire : https://bura.brunel.ac.uk/handle/2438/14613.

**Constat** : une hypothèse de 5 N ne couvre que les très petites passes (ordre de ap 0,1 × f 0,02). À ap 0,5 le calcul donne 40 à 75 N sur Fc seul.

## 2. PLA imprimé FDM

| Grandeur (extrait, non vérifié) | Valeur | Contexte, limite | URL |
|---|---|---|---|
| Module en traction, sur chant / debout | 3,5 GPa / environ 40 % d'écart | éprouvettes, corrélation d'images ; le remplissage pèse plus que le motif | https://link.springer.com/article/10.1007/s00170-020-06138-4 |
| Module Prusament PLA, horizontal / XZ | 2,3 ± 0,1 / 2,4 ± 0,1 GPa | ISO 527-1, fiche v1.1 ; XZ n'est pas une traction entre couches | copie MatterHackers, lien exact à confirmer |
| Module, une autre étude FDM | 0,57 à 0,87 GPa (moy. 0,70) | prépublication | https://assets-eu.researchsquare.com/files/rs-10587469/v1_covered_68f90aa3-4aac-4820-82e4-375f6f2cc6fa.pdf |
| HDT 0,45 MPa | 55 °C (Prusament) ; 60 °C (PolyLite) | ISO 75, pas une température de service | https://polymaker.com/wp-content/uploads/lana-downloads/PolyLite-PLA_TDS_EN_V5.4.pdf |
| Fluage en flexion, module après 170 h | environ 1,04 GPa | Ultrafuse PLA, résumé secondaire | https://sfmth.github.io/3d_printing_info/articles/creep-stress-relaxation-fdm-parts.html |
| Fluage en traction 25/40/60 °C, 10 et 20 MPa, 3 h | croît avec contrainte et T ; valeurs non relevées | convient à T ambiante et très faibles charges | https://www.sv-jme.eu/wp-content/uploads/ns_articles/files/ojs30/191/63073da9a438a.pdf |
| Fluage traction 15 MPa | rupture moyenne 2,1 h | paramètres d'impression variables | https://publications.aston.ac.uk/id/eprint/43316/1/polymers_12_02962_v2.pdf |

Proposition (hypothèse) : balayer E de 0,7 à 3,5 GPa et ne pas retenir une valeur unique. Compression, précharge de vis et perte de serrage : rien trouvé.

## 3. Guidages, vis, roulements

| Organe (extrait, non vérifié) | Valeur | Limite | URL |
|---|---|---|---|
| HIWIN MGN12H | C0 5 880 N ; C 3 720 N ; moments statiques 38,2 / 36,3 / 36,3 N·m | copie tierce ; **ne vaut pas pour un MGN12 sans marque** | https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf |
| MGN12H raideur radiale, charge lourde | 63 N/µm (Z0) ; 81 N/µm (Z1) | rail seul, hors support imprimé | idem |
| MG jeu / précharge | ZF 4 à 10 µm ; Z0 « 0 à 3 µm » ; Z1 précharge 0,02 C | extraits contradictoires sur Z0 (jeu ou précharge) | https://s3.amazonaws.com/www.motionusa.com/hiwin/2025/MG%20Series-2025.pdf |
| 6806 charges | C 5 200 N ; C0 3 650 N (dits NSK) | à confirmer par référence | https://www.nsk.com/engineering/6806zzcmp5-apn.html |
| Jeu radial CN, alésage 24 à 30 mm | 5 à 20 µm | colonne reconstituée ; jeu **axial** non couvert | https://nsk.com.br/upload/file/flipbook/NSK_CAT_E1102m_A7-141/files/basic-html/page42.html |
| Écrou T8 standard | jeu axial 0,1 à 0,3 mm | affirmation de vendeur, page non identifiée | non retenu |
| Écrou anti-jeu (igus) | précharge par ressort, dépassable par la charge | pas de Tr8, ni raideur ni jeu chiffrés | https://igus.eu/info/backlash-reduced-nuts (attribution à confirmer) |

## Suite proposée

1. Autoriser les domaines ci-dessus dans les réglages réseau, puis lire les sources et corriger les tableaux.
2. Faire une revue indépendante avant de dimensionner ; garder des cas d'effort par opération et non un 5 N unique.
3. Mesurer : module et fluage d'éprouvettes imprimées sur la X1, jeu et raideur de la vis et de l'écrou achetés, efforts de coupe (protocole et autorisation selon docs/05-securite.md).
