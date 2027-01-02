# MiniCNCZ éco : la cinq axes à petit budget

Statut : **ébauche, revue indépendante FAIL, non montable en l'état. Ne rien acheter ni lancer d'impression complète.** [Défauts ouverts](BUGS.md). Dessin et calculs seulement ; les études précédentes sont conservées.

![machine](images/assemblee.png)

## Principe
- XYZAC, pivot A horizontal sous le plateau, brut géométrique de 200 × 200 × 200 mm, cinq faces atteintes.
- Bâti en tube carré acier 25 × 25 × 1,5, tiges filetées et contreplaqué ; toutes les pièces de forme sont imprimées.
- Portique **fixe** haubané, table mobile : une vis par axe.
- A et C sont **indexés à la main et destinés à être bloqués par des tiges et des vis acier** (les yeux et embouts ne sont pas dessinés), sans réducteur ni moteur : usinage 3+2, **pas de cinq axes simultané**.

## Trois niveaux
| Niveau | Contenu | Matières | Budget cumulé |
|---|---|---|---:|
| V1 | Maquette à la main : molettes, stylet | aucune coupe | ≈ 325 € |
| V1 motorisée | XYZ motorisés, stylet | aucune coupe | ≈ 486 € |
| V2 | Broche, carter, aspiration | cire, mousse, bois tendre, après qualification | ≈ 768 € |
| V3 | Rails, vis à billes, renforts | aluminium **non démontré** | ≈ 1 300 € |

Budgets, **incomplets** ([ACHATS](ACHATS.md)) : 500 € couvre la V1, au mieux motorisée sans broche ; la V2 à 800 € n'est **pas acquise** (32 € de marge et des postes manquants) ; 1 200 € ne suffit pas à la V3.
**Dessinée en ébauche : la V1 seule, incomplète.** Les supports de moteurs, le carter, l'aspiration (V2) et tout V3 ne sont **pas dessinés**.

## Courses et limites
| Grandeur | Valeur | Statut |
|---|---|---|
| Courses X, Y, Z | 240, 344, 153 mm | calcul (modele.py) |
| A, C | −10 à +90° ; C à la main, crans de 45° | exigence de conception |
| Brut | 200 mm géométrique ; **3 kg au plus** (V2), soit mousse ou pièce creuse pour le cube entier | hypothèse, à valider |
| Effort de coupe | 5 à 10 N visés (V2) | hypothèse |
| Souplesse à la pointe | 10 à 56 µm/N, 23 en nominal | [calcul sur hypothèses](#rigidité) |
| Précision | **inconnue** ; à 23 µm/N, 10 N déforment déjà de 0,23 mm, jeux en plus | hypothèse |
| Avance | 5 mm/s environ (vis M10 à pas de 1,5 mm) | hypothèse |
| Masse | de l'ordre de 20 kg sans moteurs ni broche | estimation non calculée |

Un brut plein en aluminium de 200 mm pèse 21,6 kg et un bloc de cire 7 kg : ils dépassent la limite. **Géométrie et masse sont deux exigences distinctes.**

## Impression
60 pièces, 26 fichiers, 3,6 kg de PETG, environ 300 h, 23 pièces avec supports ([pieces.csv](pieces.csv), [stl](stl/)). Tranché avec PrusaSlicer 2.7.2 sur les réglages d'[export.py](export.py), à régler sur ta Tronxy. Les plus grandes font 140 mm : **mesurer la course réelle avant** (pièce de réglage de [cad/simple](../simple/imprimante.md)).

Part imprimée : 60 pièces sur 122 en comptant chaque tronçon de tube, de tige et chaque panneau (49 %) ; 100 % des pièces spécifiques se font chez toi (imprimante, scie, perceuse).

## Rigidité
`python3 rigidite.py`. La raideur des galets dans leur logement imprimé est inconnue : c'est la première chose à mesurer.

| Poste (µm/N) | k = 1000 N/mm | k = 3000 N/mm | k = 10000 N/mm |
|---|---|---|---|
| flexion des deux tubes Z | 1.2 | 1.2 | 1.2 |
| galets des guides Z | 14.4 | 4.8 | 1.4 |
| roulis du chariot X sur la poutre | 5.3 | 1.8 | 0.5 |
| flexion des deux poutres X | 16.4 | 8.2 | 4.1 |
| blocage de A (bielles, yeux imprimés) | 15.1 | 5.1 | 1.6 |
| chariot Y et basculement | 3.0 | 1.0 | 0.3 |
| portique : hauban M10 arrière | 0.5 | 0.5 | 0.5 |
| **Total** | **56** | **23** | **10** |
| déformation sous 5 N (mm) | 0.28 | 0.11 | 0.05 |
| déformation sous 10 N (mm) | 0.56 | 0.23 | 0.10 |
| déformation sous 20 N (mm) | 1.12 | 0.45 | 0.19 |

## Documents
- [Défauts ouverts](BUGS.md) · [Montage](MONTAGE.md) · [Liste de courses](ACHATS.md) · [Axes A et C : comparaison](AXES-AC.md) · [Essais et risques](ESSAIS.md)
- Maquette interactive : [maquette.html](maquette.html) (à télécharger puis ouvrir).
- Reproduire : `python3 verif.py && python3 test_verif.py && python3 export.py && python3 bom.py && python3 maquette.py && node images.js`.

![vue éclatée](images/eclatee.png)
