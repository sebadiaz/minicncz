# Contre-vérification de achats-castorama.csv (2026-12-30)

**Verdict.** Commercial : **PASS avec corrections** (25 lignes VERIFIEE / NON_VALIDEE, 24 fiches rouvertes).
Compatibilité mécanique en CAO : **BLOCKED** (aucune ligne entièrement vérifiée). Qualification physique : **NOT RUN**.

**Portée et méthode.** curl par défaut, 3 s entre requêtes, robots.txt lu, aucun panier. Contrôlés sur la fiche :
vendeur, prix TTC, disponibilité (donnée structurée), EAN, caractéristiques. Sur les 25 lignes : « Vendu par
Castorama », prix, disponibilité et EAN conformes au CSV. La fiche n'indique pas d'expéditeur. Stock magasin,
délai, livraison, fiches fabricant, FDS, TDS et les lignes NON_TROUVE ne sont pas contrôlés.

Statuts : C = référence commerciale vérifiée ; CAO = compatibilité contre une cote ; P = qualification physique.
P = non réalisée pour toutes les lignes. « non » = non vérifiée. « Attente » = dépend de l'architecture.

| Besoin, article | Statut CSV | C | CAO | Attente | Constat |
|---|---|---|---|---|---|
| B065 forets Erbauer 23,90 | VERIFIEE | oui | non | oui | 1,5 à 6,5 mm : rien pour Ø7 / Ø8. « 170 mm » est la longueur du coffret (17 x 9,5 x 2 cm). Doublon de B118, non recompté. |
| B071 scie 2,99 | VERIFIEE | oui | non | non | Lame 300 mm, 24 TPI. Capacité Ø32 non indiquée. |
| B071 étau 21,90 | VERIFIEE | oui | non | non | Mâchoires 70 mm ; ouverture non indiquée. |
| B073 inserts M4 2,59 | NON_VALIDEE | oui | non | oui | Fiche classée « Écrou à sertir » (tôle) : rien ne prouve un insert pour PLA. Ø5 contre avant-trou M4 modèle 3,3 : logement absent de la CAO. |
| B074 graisse 9,89 | VERIFIEE | oui | non | non | Compatibilité PLA non déclarée. |
| B075 Loctite 243 11,50 | NON_VALIDEE | oui | non | non | La fiche ne vise que les métaux. Rejet pour PLA maintenu (TDS non ouverte). |
| B086 colliers 6,99 | VERIFIEE | oui | non | oui | Fiche incohérente : « serrage max 80 mm » impossible avec 100 mm de long (Ø théorique <= 32). |
| B086 gaines 8,99 | VERIFIEE | oui | non | oui | Ø2 à 8, 150 mm, EVA. Température et tension absentes. |
| B087 Wago 222 5,99 | VERIFIEE | oui | non | oui | 0,08-4 mm², 32 A, 400 V. Non détrompée : l'exigence du besoin n'est pas remplie. |
| B095 thermomètre IR 41,90 | NON_VALIDEE | oui | non | non | Hauteur 132 mm sur la fiche (CSV : « non relevée »). ±2 °C. |
| B098 pied à coulisse 19,13 | VERIFIEE | oui | sans objet | non | 0,02 mm annoncé, sans certificat. Catégorie « Promotion » : prix susceptible de changer. |
| B101 multimètre 35,90 | VERIFIEE | oui | sans objet | non | 600 V ; CAT III au titre seulement, calibres et norme absents. |
| B103 coffret chantier 89,90 | NON_VALIDEE | oui | non | oui | Différentiel 40 A type AC, disjoncteur 20 A. Titre « 8 modules », tableau « 13 voies ». |
| B104 contacteur 56,90 | NON_VALIDEE | oui | non | oui | Rupture confirmée. Contacteur **jour/nuit avec marche forcée** : à exclure, pas seulement « ordinaire ». |
| B106 différentiel ABB 90,90 | VERIFIEE | oui | non | oui | 16 A, 30 mA, type AC. Courbe et pôles absents ; choix non qualifié. |
| B107 câble 3G1,5 9,99 | VERIFIEE | oui | non | oui | Marque Nexans, H05VV-F, 5 m. Sans fiche secteur. |
| B112 lunettes 8,99 | VERIFIEE | oui | sans objet | non | Marquage **5-1.7** = filtre solaire (EN 172, connaissance générale), verre teinté : inadapté à un atelier intérieur. |
| B113 bouchons 2,09 | VERIFIEE | oui | sans objet | non | SNR 38 dB, EN 352-2. 5 pièces jetables (nombre impair : 2 paires). |
| B114 extincteur 44,90 | VERIFIEE | oui | sans objet | non | « 8A 7BC » paraît faible pour 2 kg ABC (hypothèse) : lire l'étiquette. Feux électriques non traités. |
| B115 huile WD-40 10,90 | VERIFIEE | oui | non | oui | Paraffine chlorée ; FDS non lue ; brosse et bac non couverts. |
| B116 rondelles Ø3 2,00 | VERIFIEE | oui | non | oui | Ø extérieur absent. Lamages modèle : 5,7 mm (M3). Une rondelle « moyenne » d'environ 8 mm (hypothèse) n'y entre pas. |
| B116 rondelles Ø4 2,10 | VERIFIEE | oui | non | oui | Idem ; lamage 7,6 mm. |
| B116 rondelles Ø5 2,20 | VERIFIEE | oui | non | oui | Idem ; lamage 9,5 mm. |
| B118 tarauds/filières 24,90 | VERIFIEE | oui | partielle | oui | M3x0,5, M4x0,7, M5x0,8 : diamètres nominaux de cad/grande/visserie.py. Un seul taraud par taille d'après la liste ; trous borgnes non couverts (hypothèse). |
| B118 forets Erbauer 23,90 | VERIFIEE | oui | partielle | oui | Avant-trous modèle (grande.py) 2,46 / 3,28 / 4,1 ; passages 3,3 / 4,4 / 5,5. 2,5, 4,2, 4,5, 5,5 présents ; **3,3 absent** (3,2 ou 3,5). |

« partielle » ne change pas le statut CSV NON_VERIFIEE.

## Sommes

- 205,49 EUR : exact (11 lignes VERIFIEE avec coût). 145,79 EUR : exact (8 lignes hors attente) ; reste 59,70 EUR.
- 205,49 n'est pas le total des références vérifiées : 8 lignes « A_DEFINIR » sans coût (B086 x2, B087, B106, B107,
  B116 x3) valent 129,16 EUR à un lot chacune. Avec elles : 334,65 EUR (forets comptés une fois).
- Rondelles : la nomenclature compte 119 vis M3 ; un lot de 10 ne suffirait pas si toutes en recevaient.

## Autres écarts

- 85 besoins sur 118 ont une ligne ; les 33 autres (dont B072, B089, B102, B117) n'en ont aucune.
- B017 : besoins.csv dit A_FAIRE_USINER, le CSV met attente_architecture = oui (à confirmer).

## Corrections proposées au CSV

1. B065 (dimensions / caractéristiques) : « 170 mm » = coffret 170 x 95 x 20 mm, pas les forets.
2. B118 forets (preuve) : « avant-trous 2,5 et 4,2 ; M4 : 3,3 absent (3,2 proposé, à valider) ; passages 4,5 et 5,5 ; M3 : 3,5 ».
3. B095 (dimensions) : « 95 x 37 x 132 mm ».
4. B112 : statut_commercial NON_VALIDEE (filtre solaire) ; chercher un oculaire incolore. Totaux : 196,50 et 136,80 EUR.
5. B104 (preuve) : « contacteur jour/nuit à marche forcée, incompatible avec un arrêt de sécurité ; rupture ».
6. B073 (preuve) : « classé écrou à sertir par la fiche ; usage en PLA non établi ».
7. B087 (preuve) : « non détrompée : exigence non remplie ».
8. B086 colliers (preuve) : « serrage max 80 mm de la fiche incohérent ».
9. B116 (preuve) : « Ø extérieur inconnu ; lamages CAO 5,7 / 7,6 / 9,5 mm ».

Puis régénérer liste-courses.md avec liste_courses.py. Aucune certification de sécurité : les lignes sécurité et
secteur exigent une revue qualifiée.
