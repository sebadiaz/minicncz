# Liste de courses

Produite par [liste_courses.py](liste_courses.py) ; ne pas modifier à la main. **Ce n'est pas un bon de commande.**
Sources : [besoins](besoins.csv), [Castorama](achats-castorama.csv) ([contre-vérification](achats-castorama-revue.md)),
[Amazon](achats-amazon.csv). « Vérifiée » = fiche commerciale seulement : aucune compatibilité n'est prouvée par une
qualification physique. Prix TTC relevés le 2026-12-30, **livraison non vérifiée**.

Besoins : 121. Avec au moins une référence vérifiée : 14. Sans : 107.
**Aucune référence n'est entièrement vérifiée en CAO** ; qualification physique : NOT RUN.
10 besoins n'ont encore été recherchés sur aucune enseigne.
Amazon.fr interdit aux robots de Claude (`robots.txt`) : aucune fiche ouverte, toutes les lignes Amazon sont BLOQUÉES.

## Coût de la machine

**Coût de la machine : INCONNU.** Composants de la machine chiffrés : **0 / 93** besoins ([classement](classement.csv), colonne `dans_cout_machine`).

L'outillage général, les protections personnelles et les consommables (hors filament) **ne sont jamais le coût de la machine** ;
leurs totaux restent séparés. Certains de ces outils sont peut-être déjà possédés.

| Total séparé | Hors attente | En attente d'architecture |
|---|---|---|
| Hors machine : outillage, protections personnelles, consommables | 136,80 € | 59,70 € |
| Composants de la machine (partiel) | non chiffré | non chiffré |

Le pied à coulisse (B098) sert aux contrôles généraux ; il ne qualifie pas à lui seul une cote à ±0,05 mm.

| Classe | Besoins | Dont chiffrés | Sous-total hors attente | Sous-total en attente d'architecture |
|---|---|---|---|---|
| Outil éventuellement possédé | 16 | 4 | 79,92 € | 48,80 € |
| Composant commun de la machine | 26 | 0 | non chiffré | non chiffré |
| Propre à une architecture (L10) | 58 | 0 | non chiffré | non chiffré |
| Protection | 11 | 2 | 46,99 € | non chiffré |
| Consommable | 10 | 2 | 9,89 € | 10,90 € |

Un sous-total ne couvre que les besoins chiffrés de la ligne ; livraison exclue. Protections intégrées à la machine
(arrêt d'urgence, enceinte…) : comptées dans ses composants. Lunettes, bouchons, extincteur : non.
Fiches Amazon à relever à la main : [amazon-a-verifier.csv](amazon-a-verifier.csv), puis [importer_fiches.py](importer_fiches.py).

## Hors attente d'architecture : outillage, consommables, protections

| Besoin | Module | Classe | Désignation | Lots | Coût |
|---|---|---|---|---|---|
| B074 | guidages | Consommable | [Graisse Universelle au Lithium 3-EN-UN TECHNIQUE Tube 150g](https://www.castorama.fr/graisse-universelle-au-lithium-3-en-un-technique-tube-150g/5032227336087_CAFR.prd) | 1 | 9,89 € |
| B098 | métrologie | Outil éventuellement possédé | [Pied à coulisse numérique Magnusson longueur de mesure 0 à 150 mm précision 0,02 mm en acier inoxydable](https://www.castorama.fr/pied-a-coulisse-numerique-magnusson-longueur-de-mesure-0-a-150-mm-precision-0-02-mm-en-acier-inoxydable/3663602816300_CAFR.prd) | 1 | 19,13 € |
| B101 | métrologie | Outil éventuellement possédé | [Multimètre affichage LCD rétroéclairé Diall Premium CAT3](https://www.castorama.fr/multimetre-affichage-lcd-retroeclaire-diall-premium-cat3/5059340161877_CAFR.prd) | 1 | 35,90 € |
| B071 | porte-pièce | Outil éventuellement possédé | [Scie à métaux 425mm Noir 24 dents SW49](https://www.castorama.fr/scie-a-metaux-425mm-noir-24-dents-sw49/3663602820161_CAFR.prd) | 1 | 2,99 € |
| B071 | porte-pièce | Outil éventuellement possédé | [Etau d'établi GR57 acier rouge 70 mm L.230 mm](https://www.castorama.fr/etau-d-etabli-gr57-acier-rouge-70-mm-l-230-mm/3663602819820_CAFR.prd) | 1 | 21,90 € |
| B113 | sécurité | Protection | [Bouchons d'oreille anti-bruit, 5 pièces](https://www.castorama.fr/bouchons-d-oreille-anti-bruit-5-pieces/3663602604570_CAFR.prd) | 1 | 2,09 € |
| B114 | sécurité | Protection | [Extincteur polyvalent Kidde 2 kg ABC](https://www.castorama.fr/extincteur-polyvalent-kidde-2-kg-abc/0090008462962_CAFR.prd) | 1 | 44,90 € |

| Module | Sous-total vérifié |
|---|---|
| guidages | 9,89 € |
| métrologie | 55,03 € |
| porte-pièce | 24,89 € |
| sécurité | 46,99 € |
| **Total hors machine** | **136,80 €** |
| **Total composants de la machine** | **non chiffré** |

## En attente d'architecture (ne pas acheter)

| Besoin | Module | Classe | Désignation | Lots | Coût |
|---|---|---|---|---|---|
| B118 | bâti | Outil éventuellement possédé | [Boîte de tarauds et filières en acier 20 pièces](https://www.castorama.fr/boite-de-tarauds-et-filieres-en-acier-20-pieces/3663602817123_CAFR.prd) | 1 | 24,90 € |
| B118 | bâti | Outil éventuellement possédé | [Coffret de forets métal Erbauer (13 pcs)](https://www.castorama.fr/coffret-de-forets-metal-erbauer-13-pcs-/3663602809258_CAFR.prd) | 1 | 23,90 € |
| B086 | commande | Composant commun de la machine | [100 colliers de serrage en nylon Diall 2,5 x 100 mm transparent](https://www.castorama.fr/100-colliers-de-serrage-en-nylon-diall-2-5-x-100-mm-transparent/3663602792291_CAFR.prd) | ? | non chiffré |
| B086 | commande | Composant commun de la machine | [15 gaines thermorétractable colorées ø8/ø6/ø4/ø3/ø2 mm](https://www.castorama.fr/15-gaines-thermoretractable-colorees-8-6-4-3-2-mm/3663602794707_CAFR.prd) | ? | non chiffré |
| B087 | commande | Composant commun de la machine | [10 bornes à cliquet 2 entrées Wago (série 222) 0,08-4 mm²](https://www.castorama.fr/10-bornes-a-cliquet-2-entrees-wago-serie-222-0-08-4-mm-/3662366024082_CAFR.prd) | ? | non chiffré |
| B065 | porte-outil | Consommable | [Coffret de forets métal Erbauer (13 pcs)](https://www.castorama.fr/coffret-de-forets-metal-erbauer-13-pcs-/3663602809258_CAFR.prd) | ? | non chiffré |
| B106 | sécurité | Protection | [Disjoncteur différentiel 30MA 16A type AC ABB](https://www.castorama.fr/disjoncteur-differentiel-30ma-16a-type-ac-abb/8012542162001_CAFR.prd) | ? | non chiffré |
| B107 | sécurité | Protection | [Câble 3X1,5 mm² H05VVF blanc couronne 5m](https://www.castorama.fr/cable-3x1-5-mm-h05vvf-blanc-couronne-5m/3170231001491_CAFR.prd) | ? | non chiffré |
| B115 | sécurité | Consommable | [Huile de Coupe WD-40 Specialist 250ml](https://www.castorama.fr/huile-de-coupe-wd-40-specialist-250ml/5032227338937_CAFR.prd) | 1 | 10,90 € |
| B116 | transmissions | Composant commun de la machine | [10 rondelles plates moyennes Diall acier zingué Ø3 mm](https://www.castorama.fr/10-rondelles-plates-moyennes-diall-acier-zingue-3-mm/3101785023752_CAFR.prd) | ? | non chiffré |
| B116 | transmissions | Composant commun de la machine | [10 rondelles plates moyennes Diall acier zingué Ø4 mm](https://www.castorama.fr/10-rondelles-plates-moyennes-diall-acier-zingue-4-mm/3101785023769_CAFR.prd) | ? | non chiffré |
| B116 | transmissions | Composant commun de la machine | [10 rondelles plates moyennes Diall acier zingué Ø5 mm](https://www.castorama.fr/10-rondelles-plates-moyennes-diall-acier-zingue-5-mm/3101785023776_CAFR.prd) | ? | non chiffré |

| Module | Sous-total vérifié |
|---|---|
| bâti | 48,80 € |
| commande | 0,00 € |
| porte-outil | 0,00 € |
| sécurité | 10,90 € |
| transmissions | 0,00 € |
| **Total hors machine** | **59,70 €** |
| **Total composants de la machine** | **non chiffré** |

## Pièces à imprimer (modèle L10, non validé : ne pas lancer)

| Pièce | Qté | Encombrement mm |
|---|---|---|
| berceau | 1 | 110x116x106 |
| cartouche_outil | 1 | 40x40x60 |
| chariot_z | 1 | 125x78x140 |
| couv_x | 1 | 2x28x24 |
| couv_y | 1 | 28x2x20 |
| couv_z | 1 | 28x22x2 |
| montant_arriere | 1 | 70x22x139 |
| montant_avant | 1 | 70x40x139 |
| palier_moteur_z | 1 | 44x61x34 |
| palier_vis_z | 1 | 36x52x22 |
| palier_x | 1 | 10x50x30 |
| palier_y | 1 | 50x7x30 |
| poulie_775 | 1 | 20x20x11 |
| poulie_bo | 1 | 52x10x52 |
| poulie_bo_moteur | 1 | 16x10x16 |
| poulie_bp | 1 | 52x10x52 |
| poulie_bp_moteur | 1 | 16x10x16 |
| poulie_broche | 1 | 28x28x11 |
| rondelle_bo | 1 | 29x4x29 |
| support_moteur_x | 1 | 25x57x52 |
| support_moteur_y | 1 | 68x30x70 |
| table_x | 1 | 110x140x43 |
| table_y | 1 | 140x95x60 |
| tete | 1 | 104x120x66 |
| tourillon_avant | 1 | 36x43x36 |

## Exceptions non résolues (ni imprimables, ni achetables telles quelles)

| Besoin | Module | Caractéristiques |
|---|---|---|
| B002 | transmissions | 6 bagues de vis : alesage 8 ; nez Ø10 x 2,2 a 5,5 puis corps Ø14 x 6. 2 bagues d'arbre : Ø18 / alesage 12,1 x 6 et x 4. Vis pointeau. |
| B008 | porte-pièce | filetage NON defini (~M20x1) ; portee Ø19,8 ; Ø28 ; 2 plats a 24 ; vis de blocage M3. SECURITE : aucune alternative non qualifiee. |
| B011 | porte-pièce | Ø33 / Ø30,2 x 18, faces paralleles (tolerance a definir) ; recoit la vis de frein M5. SECURITE : aucune alternative non qualifiee. |
| B016 | porte-pièce | flasque Ø48 x 5 ; centrage Ø32 x 1 ; portee Ø30 (2 x 6806) ; queue Ø20 (poulie) puis Ø19,8 filetee ; alesage 12 ; acier ou alu. SECURITE : aucune alternative non qualifiee. |
| B017 | bâti | plat alu 120 x 326 x 10 ; percages M3 des rails X (8) ; planeite a specifier |
| B032 | porte-outil | alu ; corps Ø40 x 60 ; collerette Ø46 x 3 ; nez Ø30 x 24 ; logement 8 x 8 ou Ø4 ; 2 vis M3 ; anti-rotation a concevoir. SECURITE : aucune alternative non qualifiee. |

## Besoins communs sans référence vérifiée

| Besoin | Module | Fonction |
|---|---|---|
| B064 | bâti | consommable : filament des pieces imprimees |
| B075 | bâti | frein filet, graisse de montage |
| B077 | bâti | consommables d'impression : buse, adhesion plateau |
| B090 | métrologie | micrometre exterieur 0-25 |
| B091 | métrologie | micrometre exterieur 25-50 |
| B092 | métrologie | mesure d'alesage (piges ou micrometre d'alesage) |
| B093 | métrologie | comparateur au 0,001 et support magnetique |
| B094 | métrologie | marbre, V et cales etalons |
| B095 | métrologie | thermometre |
| B096 | métrologie | mesure de force 0 a 5 N et plus |
| B097 | métrologie | equerre de precision |
| B099 | métrologie | tachymetre sans contact |
| B100 | métrologie | mesure d'angle |
| B070 | porte-pièce | bruts des pieces temoins |
| B112 | sécurité | protection oculaire |

Les autres besoins sans référence dépendent de l'architecture : voir [besoins.csv](besoins.csv).
