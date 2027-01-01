# Nomenclature r6

**Aucun achat.** Dimensions : modèle et [liste de débit](plans/debit.md). Règle : Castorama en vente directe, ou Amazon expédié par Amazon (**Amazon non consulté** : lecture automatique interdite). Lecture du 01-01-2027.

## 1. Composants achetés
| Composant | Référence | Qté | Prix lu | Vérification |
|---|---|---:|---|---|
| réducteur A et C | StepperOnline HHT 32-100 (Ø142 × 42) | 2 | 315,60 USD (31-12-2026) | page lue ; « Backorder » ; raideur non publiée |
| moteur à frein A, Z | 23HS22-2804D-B200 | 2 | 50,70 USD | page lue |
| moteur C | 23HS30-2804S | 1 | 18,26 USD | lu en r3 |
| vérin à gaz en compression | [ACE GS-15-150](https://s3.amazonaws.com/tsisolutions/specifications/ACE_Gas_Spring_GS15_Spec.pdf), œillets, **350 N** | 1 | non lu | fiche ouverte (hébergée par un tiers) ; entraxe comprimé estimé |
| frein à manque de courant ≥ 12 N·m | piste : Matrix SMB130 24 V (RS 194-6347), 16 N·m, Ø102, alésage 43 | 1 | non lu | extrait seulement ; **longueur non vérifiée** ; moyeu 43 vers 40 à trouver |
| roulement A libre | SKF 6008 | 1 | — | catalogue fourni |
| flasque-support d'arbre Ø40 (type SHF40) | — | 1 | — | non vérifié |
| douilles 8 vers 19 mm (moteur vers réducteur) | — | 2 | — | non vérifié |
| vis M10 axiale + molette, deux colonnettes et ressorts (étrier flottant) ; goupille Ø8 | — | 1 | — | non vérifié |
| tube acier 60×60×4 (poteau de vérin), 520 mm | — | 1 | — | non vérifié |
| moteurs X, Y (×2), rails, patins, vis à billes, broche | — | — | — | non vérifié |
| pilotes, alimentation, carte 5 axes, fins de course, arrêt d'urgence | — | — | — | non vérifié |

## 2. Métal standard
| Besoin | Lu sur castorama.fr | Conforme à la règle ? |
|---|---|---|
| [100 vis H M8×40](https://www.castorama.fr/100-vis-a-metaux-tete-hexagonale-zingue-8-x-40-mm/3663602754985_CAFR.prd) : 17,90 € | page ouverte | oui (vendu par Castorama) ; classe non lue |
| [10 boulons M6×70](https://www.castorama.fr/10-boulons-tete-hexagonale-zingue-6-x-70-mm/3663602754855_CAFR.prd) : 6,29 € | page ouverte | oui ; longueur à adapter |
| [plat acier 100×10, 0,5 m](https://www.castorama.fr/vfp/fer-plat-acier-100mm-ep-10-mm-longueur-0-5-m-tre-comment-fer/3701102731669_CAFR.prd) : 15,15 € | page ouverte | **non : vendeur tiers** |
| tube 120×60×4 | 50,86 € le mètre (extrait) | **non : vendeur tiers** |
| tube rond acier 40×5, plaques alu 8 à 30 | non trouvés | — |

**Les plaques et tubes n'ont aucune source conforme à la règle d'achat.** Il faut soit l'assouplir (négoce d'acier avec découpe à longueur), soit vérifier Amazon à la main. Pas de total : il serait faux.

## 3. Imprimé (Tronxy X1, sans ABS) — jamais sur le chemin d'effort
Gabarits de perçage des plaques (le plus utile), carters, molettes, guide-câbles, cale d'angle pour la goupille.

## 4. Difficile sans autre CNC
Alésage du logement 6008 et des centrages de réducteur, palier gauche de 30 mm, disque Ø320 et ses trous d'indexage au rayon 140, plateau Ø200 : à sous-traiter au tour, ou à remplacer par des pièces du commerce. **Non résolu.**
