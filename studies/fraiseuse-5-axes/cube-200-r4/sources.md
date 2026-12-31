> Rapport brut de l’agent de vérification des composants (31-12-2026). Statuts : [L] lu, [E] extrait de recherche, [M] de mémoire, [C] calcul.

# Données constructeur transmissions A/C, roulement C, profilés (consultation 2026-12-31 UTC)

## Verdict : BLOCKED (portée : choix d'un réducteur A/C sur données complètes)
Aucun réducteur abordable lu ne publie K1/K2/K3, hystérésis et rigidité en moment. Seul Harmonic Drive (CSF) publie K et Km (lu via extraits de recherche, sans prix).

Statuts : [L] page/PDF ouvert et lu ; [E] extrait du moteur de recherche, page non ouverte (à revérifier) ; [M] DE MÉMOIRE, NON VÉRIFIÉE ; [C] calcul.
SO = https://www.omc-stepperonline.com/ ; prix SO en USD, unitaire, TVA/port/douane non vérifiés.

## 1. Strain wave StepperOnline série HHT [L]
Jeu à vide annoncé <= 20 arcsec ; charges "Moment Permissible Torque" = libellé SO ambigu (valeurs identiques à des couples de pointe momentanée HD, ce n'est probablement PAS un moment de basculement : hypothèse). Entrée moyenne admissible 3500 tr/min (3000 en taille 40).
Non trouvé sur les pages : K1/K2/K3, T1/T2, hystérésis, erreur de transmission, rigidité/moment admissible du roulement de sortie, masse, rendement. La page boîte liste un manuel et des datasheets PDF sur files.omc-stepperonline.com : hôte refusé par le réseau de session, non lus.

| Réf. | Ø x long. mm | Nominal @2000 / pointe départ-arrêt / momentanée Nm | Entrée max tr/min | Prix | Stock affiché | URL (SO + ) |
|---|---|---|---|---|---|---|
| HHT-17-100-I-D8 | 80 x 26,5 | 24 / 54 / 110 | 7300 | 245,46 | Backorder | hht-series-harmonic-drive-gearbox-80mm-ratio-100-1-backlash-20arcsec-8mm-input-diameter-hht-17-100-i-d8 |
| HHT-20-50-I-D14 | 90 x 29 | 25 / 56 / 98 | 6500 | 257,15 | Backorder | hht-series-harmonic-drive-gearbox-90mm-ratio-50-1-backlash-20arcsec-14mm-input-diameter-hht-20-50-i-d14 |
| HHT-20-100-I-D14(-D) | 90 x 29 | 40 / 82 / 147 | 6500 | 257,15 | Backorder | hht-series-double-hub-harmonic-drive-gearbox-90mm-ratio-100-1-backlash-20arcsec-14mm-input-diameter-hht-20-100-i-d14-d |
| HHT-25-50-I-D14 | 110 x 34 | 39 / 98 / 186 | 5600 | 268,84 | Backorder | hht-series-harmonic-drive-gearbox-110mm-ratio-50-1-backlash-20arcsec-14mm-input-diameter-hht-25-50-i-d14 |
| HHT-25-100-I-D14 | 110 x 34 | 67 / 157 / 284 | 5600 | 268,84 | Backorder | hht-series-harmonic-drive-gearbox-110mm-ratio-100-1-backlash-20arcsec-14mm-input-diameter-hht-25-100-i-d14 |
| HHT-32-100-I-D19 | 142 x 42 | 137 / 333 / 647 | 4800 | 315,60 | Backorder | hht-series-harmonic-drive-gearbox-142mm-ratio-100-1-backlash-20arcsec-19mm-input-diameter-hht-32-100-i-d19 |

Charges axiale/radiale max [L] : 17 : 2,12/5,3 kN ; 20 : 2,32/5,8 ; 25 : 3,84/9,6 ; 32 : 6/15.
Le PDF manuel : https://files.omc-stepperonline.com/Harmonic_Gearbox_User_Manual.pdf ; datasheets https://files.omc-stepperonline.com/<REF>_Full_Datasheet.pdf (à ouvrir par un humain).

## 2. Harmonic Drive CSF-2UH [E] (https://www.harmonicdrive.net/products/gear-units/gear-units/csf-2uh/<réf>)
| Réf. | Nominal / pointe rép. / mom. Nm | K1 / K2 / K3 x1e4 Nm/rad | Km x1e4 Nm/rad | Moment adm. Nm | Masse kg |
|---|---|---|---|---|---|
| CSF-20-100-2UH | 40 / 82 / 147 | 1,6 / 2,5 / 2,9 | 12,8 | 91 | non trouvé |
| CSF-25-100-2UH | 67 / (108 "couple moyen") / 284 | 3,1 / 5,0 / 5,7 | 24,2 (lu sur la fiche ratio 120) | 156 (idem) | 1,5 |
| CSF-32-100-2UH | 137 / 333 / 647 | 6,7 / 11 / 12 | 53,9 | 313 | 3,2 |
Variante LW : 20 : Km 10,5, moment 74,6 ; 32 : Km 44,2, moment 257, 2,2 kg. Prix : non trouvé. harmonicdrive.net/.de sont refusés par le réseau de session.
Contradiction à noter : le résumé de recherche donne "108 Nm = couple moyen" pour le 25 ; la pointe répétée du 25-100 n'a pas été lue.
[M] NON VÉRIFIÉ : T1/T2 = 7/25 Nm (taille 20), 14/48 (25), 29/108 (32) ; hystérésis <= 1 arcmin pour rapport 100, tailles >= 17. L'extrait d'un catalogue Harvard ne confirme que T2=48 (taille 25), de façon ambiguë.
Les K Harmonic Drive ne sont PAS transférables aux HHT StepperOnline.

Laifual : LHT/LHS non trouvé. Page FHD (autre gamme, https://www.laifualdrive.com/fhd/) [E] : ratio >80, taille 25 K=2,7/3,7/4,7 x1e4 ; taille 20 1,3/1,7/2,5 ; unités de l'hystérésis illisibles. Non utilisable pour LHT/LHS.

## 3. Autres réducteurs
| Produit | Jeu | Couple | Rigidité / hystérésis | Prix USD | Source |
|---|---|---|---|---|---|
| Plateau creux SO 130 mm 18:1 HRP130KH-G18-D8 | 3 arcmin ; répétabilité 15 arcsec [E] | 20 Nm admissible [L] | non trouvé. Radial 4000 N [L] ; axial max 2000 N, recommandé 250 N, "moment d'inertie admissible 32 Nm" (libellé incohérent) [E] | 168,32 [L] | SO+130mm-hollow-rotary-actuator-platform-gear-ratio-18-1-backlash-3arc-min-for-nema-23-stepper-motor-hrp130kh-g18-d8 |
| Plateau creux SO 85 mm 5:1 / 10:1 | 3 arcmin [L] | non attribué par référence | non trouvé | 135,59 [L] | SO+hollow-rotary-actuator-platform |
| Vis sans fin NMRVS30-G50-D11 | non trouvé | 17 Nm max admissible ; radial 1,28 kN [L] | non trouvé ; irréversibilité non garantie/non lue | 5+ : 32,62 ; unitaire non relevé [L] | SO+50-1-worm-gearbox-nmrvs30-worm-gear-speed-reducer-11mm-input-shaft-diameter-nmrvs30-g50-d11 |
| Planétaire SO EG23 (10:1) | 15 arcmin [L] | non trouvé pour A/C | non trouvé | EG23-G50-D8 20 arcmin : 46,87 [L] | SO+planetary-gearbox |
| Planétaire SO MG23 | 30 arcmin (4-10:1), 45 (20-100:1) [L titres] | non lu | non trouvé | non lu | SO+mg-series-planetary-gearbox |
| Cycloïdal StepperOnline | non trouvé | | | | |
| Cycloïdal Sumitomo (repère, pas NEMA) [E] | 6 arcmin | non lu | non trouvé | non trouvé | https://us.sumitomodrive.com/sites/default/files/2023-07/precision-gearbox-catalog-07-2021.pdf |

## 4. Moteurs [L courbes PDF SO+download/<réf>_Torque_Curve.pdf ; valeurs relevées à l'oeil, +/- 5 N.cm]
Couple de décrochage (pull-out), N.cm :
| Moteur (maintien, courant) | Essai | ~90 | 210 | 300 | 390 | 600 | 810 | 990 | 1200 tr/min | Prix USD |
|---|---|---|---|---|---|---|---|---|---|---|
| 23HS30-2804S (1,9 Nm, 2,8 A) | DM542T 48 V, 2,69 A RMS, 2000 pas/tr | 184 | 180 | 176 | 156 | 112 | 88 | 60 | 40 | non lu (page 503 ; 18,26 [E]) |
| idem | 36 V | 184 | 180 | 144 | 128 | 88 | 66 | 46 | 32 | |
| 23HE30-2804S (2,0 Nm, 2,8 A) | courbe identique point pour point à 23HS30 | idem | | | | | | | | 14,65 (In stock) [L] |
| 23HE45-4204S (3,0 Nm, 4,2 A) | DM556T 36 V, 4,1 A | ~283 | 282 | 240 | 201 | 130 | 96 | 78 | 42 | 23,02 [L] |
| 23HS45-4204S | 36 V, 4,2 A, demi-pas ; 60-420 tr/min seulement | ~250 (60) | ~220 | 207 | ~190 | n.p. | n.p. | n.p. | n.p. | non lu |
| 24HS40-4204S (4,2 Nm, 4,2 A) | courbe non trouvée (404) | | | | | | | | | 31,31 [L] |
| 24HP39-5004S (3,5 Nm, 5 A) | non cherchée | | | | | | | | | 45,16 [L] |
Page 23HE30 : 1,17 ohm, 4,8 mH [L]. Courbes = décrochage, sans marge ; la marge à appliquer est une hypothèse de conception. 36 V et 48 V uniquement, pas de 24 V.

## 5. THK RB 8016
Rigidité en moment : NON TROUVÉE. tech.thk.com répond 503 (PDF A18-19, qui contient les diagrammes selon les extraits : https://tech.thk.com/pt/products/pdf/en_a18_019.pdf). lkpbearing.com 403 en direct.
[E] LKPB : 80x120x16 mm, C=30,1 kN, C0=42,1 kN, dp ~91/111, masse ~0,7 kg ; "précharge" sans valeur.
À faire : ouvrir le PDF THK depuis un navigateur ; les courbes THK concernent la bague seule (logement, brides et vis réduisent la rigidité).
Repère non transférable : Km des roulements croisés intégrés CSF ci-dessus.

## 6. Castorama [L, pages produit ; EUR ; vendeur tiers Comment Fer ; TTC/port non vérifiés]
Base https://www.castorama.fr/ ; chemins <mkp|vfp|departments>/<slug>/<EAN>_CAFR.prd
| Produit | EAN | Masse kg | Prix EUR | Stock |
|---|---|---|---|---|
| Tube alu 100x50x2, 2 m | 3701102702737 | 3,36 | 90,21 | oui |
| Tube alu 100x50x4, 1 m | 3701102702768 | 3,27 | 90,40 | oui |
| Tube alu 80x40x2, 2 m | 3701102702690 | 2,68 | 71,28 | oui |
| Tube acier 80x40x3, 0,5 m | 3701102730693 | 2,6 | 13,89 | oui |
| Tube acier 80x40x3, 2 m | 3701102715737 | 10,38 | 48,33 | oui |
| Tube acier 80x40x4, 3 m | 3701102715782 | 20,13 | 107,18 | oui |
| Tube acier 100x50x3, 2 m | 3701102716017 | 13,2 | 59,15 | oui |
| Tube acier 100x50x4, 0,5 m | 3701102730594 | 4,3 | 26,33 | oui |
| Tube acier 120x60x4, 1 m | 3701102716161 | 10,5 | 54,93 | oui |
| Tube acier 120x60x4, 2 m | 3701102716178 | 21 | 106,92 | oui |
| Tube acier 120x60x5, 2 m | 3701102716215 | 25,6 | 120,09 | oui |
| Tube acier 150x50x3, 4 m | 3701102716277 | 35,84 | 161,46 | oui |
| Tube carré acier 80x80x2, 1 m | 3701102714563 | 4,82 | 22,30 | oui |
| Plat acier 100x10, 0,5 m | 3701102731669 | 3,93 | 15,15 | oui |
| Plat acier 100x10, 1 m | 3701102711838 | 7,85 | 25,54 | oui |
| Plat acier 100x12, 0,5 m | 3701102731652 | 4,71 | non lu | épuisé |
| Plat acier 150x10, 1 m | 3701102712392 | 11,78 | 47,54 | oui |
| Plat acier 150x15, 1 m | 3701102712439 | 17,66 | 70,49 | oui |
| Plat alu 100x10, 3 m | 3701102701624 | 8,64 | 274,18 (un extrait de recherche donnait 192,21) | oui |
[E] non ouverts : tube carré acier 80x80x3 1 m 32,08 ; 4 m 131,80.
Fiches : coupe +/- 3 mm, non ébavuré, brut (extraits). Nuance, tolérance de rectitude/planéité/épaisseur : non trouvées. Alu : la fiche dit seulement "alliage extrudable" (pas de nuance lue).
Plaques alu épaisses (>= 5 mm) en grand format et tiges rectifiées : non trouvées. Tôles listées : <= 3 mm essentiellement.

## 7. Calculs indicatifs [C] (r = 0,17 m ; torsion seule, hors bâti)
| Cas | Angle rad | Déplacement |
|---|---|---|
| Jeu 20 arcsec (HHT annoncé) | 9,7e-5 | 0,016 mm |
| Jeu 3 arcmin (plateau creux) | 8,7e-4 | 0,148 mm |
| 35 Nm / K1 CSF-20 (1,6e4), majorant | 2,19e-3 | 0,37 mm |
| 35 Nm / K1 CSF-25 (3,1e4), majorant | 1,13e-3 | 0,19 mm |
| 35 Nm / K1 CSF-32 (6,7e4), majorant | 5,2e-4 | 0,089 mm |
| Variation 8,5 Nm (50 N x 0,17 m) / K1 CSF-25 | 2,7e-4 | 0,047 mm |
| idem CSF-32 | 1,3e-4 | 0,022 mm |
K1 appliqué à tout le couple = borne pessimiste (au-delà de T1, K2/K3 plus raides). Cible 3e4 : CSF-25 au mieux marginal ; 6e4 : seule la taille 32. Taille 20 sous la cible sur les trois segments (K3=2,9e4).
Vitesses : A 10 tr/min x100 = 1000 tr/min moteur ; C 20 tr/min x100 = 2000 tr/min (hors courbes lues, max 1500) donc C plutôt x50 (1000 tr/min). 23HS30 48 V à ~990 tr/min : ~0,60 Nm ; x100 = 60 Nm théoriques avant rendement (non publié) ; x50 = 30 Nm, avant rendement : marge insuffisante à vérifier pour C 25 Nm.

## Limites d'accès (aucun contournement)
- files.omc-stepperonline.com, harmonicdrive.net/.de, laifual(.com/drive.com) : refusés par le réseau de session.
- WebFetch a reçu 403 sur la page harmonique SO ; curl standard (sans en-tête modifié) a ensuite reçu 200 sur le même hôte autorisé ; plusieurs pages SO ont ensuite répondu 503 (limitation), non forcées au-delà d'un essai ultérieur. Les courbes viennent de www.omc-stepperonline.com/download/ (même constructeur, hôte autorisé). L'appelant peut juger ce point.
- Deux URL castorama.fr/search ont été demandées avant lecture de robots.txt, qui les interdit : fichiers supprimés, non exploités.
- Amazon non consulté. Aucun panier, aucun achat, aucun fichier du dépôt modifié.
