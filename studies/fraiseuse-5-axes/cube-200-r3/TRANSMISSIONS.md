# Transmissions A et C

31-12-2026. Calculs : [calc/transmissions.js](calc/transmissions.js) → [resultats/transmissions.json](resultats/transmissions.json).

## Vérification des dentures du commit 87d6754

Le code avait **15/90 aux deux étages de A (36:1)**, et non 15/90 puis 30/80 (16:1). Les entraxes de 231,0 et 157,4 mm sont compatibles avec les deux. À 36:1, la courroie de sortie de 15 mm était sous le couple moteur maximal (4,0 N·m corrigés pour 9,7) : changée.

## Dessin r3 (profil GT3 5MGT, à cause des poulies disponibles)

| Étage | Poulies Gates PCGT | Courroie | Entraxe | Capacité / couple moteur | Dents en prise |
|---|---|---|---:|---:|---:|
| A1 | 5M 18S 15 → 5M 90S 15 | 600-5MGT, 15 mm | 154,23 | 2,7 | 6,8 |
| A2 | 5M 26S 25 → 5M 112S 25 | 850-5MGT, 25 mm | 242,79 | 1,8 | 10,6 |
| C | 5M 18S 15 → 5M 112S 15 | 625-5MGT, 15 mm | 127,31 | 2,3 | 5,4 |

| | A (21,5:1) | C (6,22:1) |
|---|---:|---:|
| couple maximal en sortie (NEMA23 1,9 N·m, rendement 0,92 par étage) | 34,6 N·m | 10,9 N·m |
| couple de service en 5 axes, 50 N au coin + accélération | 16,8 N·m (49 %) | 8,8 N·m (**81 %, ÉCHEC**) |
| coupe indexée 100 N | frein | 14,1 N·m : bride |
| jeu à l'inversion, ramené au coin | 0,25 mm | 0,16 mm |
| erreur élastique sous 50 N (raideur de courroie 2 à 8 kN par mm de largeur) | 0,48 à 0,12 mm | 0,22 à 0,05 mm |

La capacité applique la table **HTD** à une courroie **GT3** (Gates l'annonce plus capable) : à confirmer avec la table GT3. Aucune extrapolation : sous 100 tr/min on garde la colonne 100. Le facteur de service 2 (pas à pas, inversions) n'est pas lu chez Gates.

## Tendeurs (sans ressort)

1. **A2 d'abord** : le logement de l'arbre relais glisse le long de la droite pivot-relais (bride vissée par quatre vis dans des lumières, vis de poussée, contre-écrou).
2. **A1 ensuite** : l'équerre du moteur glisse suivant Y ; elle rattrape aussi le déplacement du relais.
3. **C** : la platine moteur glisse sous quatre colonnettes ; vis en traction logée dans la joue droite, accessible berceau à ±90°.

Course ±6 mm chacun, vérifiée sans collision aux deux bouts. L'allongement de montage demandé par Gates n'est pas lu. **Non dessinés** : lumières elles-mêmes, outils, clavettes et douilles coniques. Changement de courroie A1 : détendre A1. A2 : détendre, déposer le carter (la courroie passe entre platine et poulie). C : ôter le fond et la poulie.

## Effort sur les arbres (au couple moteur maximal)

A1 156 N, A2 501 N, C 151 N ; prétensions par brin 80, 253, 80 N (hypothèse : 0,6 × effort tangentiel).

## Équilibrage de A

Vérin à gaz à traction, **525 N** (465 avant fermeture de la traverse), course 95 mm, couple résiduel 4,7 N·m (88 % compensé) avec une force supposée constante. Aucune référence.

## Alternatives (jugement d'ingénieur, aucune fiche lue : DONNÉES INSUFFISANTES pour choisir)

| Solution | Jeu | Raideur | Coût | Encombrement / fabrication | Avis |
|---|---|---|---|---|---|
| courroies GT3 (actuel) | moyen | faible | bas | grand, facile | suffit en indexé avec frein et codeur de sortie |
| GT4 | proche GT3 | un peu plus | bas | idem (pas 8 et 14 au catalogue lu) | sans intérêt ici |
| harmonique | très faible | moyenne | élevé | compact, coaxial | meilleur candidat 5 axes |
| cycloïdal | faible | bonne | moyen à élevé | compact | à étudier |
| planétaire à faible jeu | faible mais non nul | moyenne | moyen | compact | en dernier étage, insuffisant seul |
| vis sans fin de précision | réglable | bonne, souvent irréversible | moyen | usinage exigeant, vitesse limitée | bon candidat pour C |
| moteur couple | nul | dépend de l'asservissement | très élevé | codeur haute résolution obligatoire | hors budget |

Exigence pour 0,05 mm au coin sous 50 N, moitié allouée à A : **60 000 N·m/rad** ; les courroies calculées donnent 3 000 à 13 000. La transmission est conservée pour l'indexé ; l'analyse justifie de la remplacer pour du 5 axes en coupe précise.
