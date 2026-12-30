# Module porte-pièce : broche C, indexage, serrage, inclinaison Bp

Date : 2026-12-30. **Calcul et simulation sur hypothèses ; rien n'est mesuré ; aucun article validé ; aucune certification
de sécurité.** Verdict : comparaison des principes PASS (contrôles internes du calcul) ; tenue, précision et sécurité
physiques **NOT RUN** ; choix du mandrin et du frein **BLOCKED** (fiches, essais).
[solutions.csv](solutions.csv) (erreur radiale ; tangentielle à r = 15 pour C ; excentration à la reprise pour le serrage),
[erreurs_axiales.csv](erreurs_axiales.csv) (faces), [sortie.txt](sortie.txt), [sortie_encombrement.txt](sortie_encombrement.txt).

```
python3 -B modele.py            # 7 s ; code 1 si un contrôle échoue ou si un CSV diffère du calcul
python3 -B encombrement_cao.py  # 3 min ; distances sur la CAO L10
```

## Entrées et modèle
- Point de coupe à la face finie T2 (+25 du pivot) ; palier avant à −59,5 : porte-à-faux 84,5 mm, imposé par mandrin et pièce.
- Arbre rigide sur deux roulements, équilibre bille par bille (Hertz, jeu, ressort à effort constant, perte de contact) ;
  arbre en poutre ; portée PLA en série. Cas : favorable / central / défavorable.
- **Hypothèses** : jeu radial 5/10/20 µm (extrait non vérifié) ; précharge 200/100/50 N ; billes du 6806 16 × 3,969 (cohérent
  avec C0 3 650 N, extrait) ; autres géométries internes sans source ; E PLA 3 500/2 300/700 ; frottement 0,15 ; marge 3.
- Portée PLA : k = E·largeur, **estimation dimensionnelle**, pas un EF. C'est le terme dominant des solutions préchargées ;
  l'EF de L10 (berceau entier : environ 5 µm sous 5 N) la suggère pessimiste d'un facteur 2.
- Non modélisés : flexion du berceau, défauts de forme et d'alignement des portées, fluage, vibrations.

## Broche : effort radial à la face, µm
| Solution | Jeu seul | Total 5 N | 10 N | 20 N (centraux) | 1re bille déchargée, N | Face : jeu axial |
|---|---|---|---|---|---|---|
| PB0 L10, 2 × 6806, L 25, sans précharge | 19 / 39 / 78 | 34 / 57 / 114 | 70 | 96 | jamais préchargé | ±28 / 40 / 56 |
| PB1 L 25, ressort | 0 / 2,5 / 22 | 7 / 13 / 54 | 23 | 44 | 133 / 62 / 26 | 0 |
| PB2 L 47, sans précharge | 12 / 23 / 46 | 18 / 31 / 62 | 37 | 47 | jamais préchargé | ±28 / 40 / 56 |
| **PB3 6806, L 47, ressort** | 0 / 1,3 / 12 | 2,6 / 5,2 / 24 | 9 | 17 | 183 / 84 / 34 | 0 |
| PB4 6005, L 40, ressort | 0 / 1,6 / 14 | 2,4 / 5,0 / 24 | 8 | 15 | 194 / 92 / 38 | 0 |
| PB5 7005 oblique, L 40, ressort | 0 / 1,6 / 14 | 2,3 / 5,0 / 24 | 8 | 15 | 104 / 53 / 27 | 0 |
| PB6 32005 conique, L 37, ressort | 0 / 1,8 / 16 | 1,9 / 4,6 / 24 | 7 | 13 | 133 / 66 / 33 | 0 |

Un diamètre compte double. PB0 : le jeu seul fait ±78 µm sur un diamètre (cible ±50).
- **La précharge prime sur le type de roulement.** Roulements préchargés : 0,1 à 0,5 µm sous 5 N à entraxe large ; la portée
  PLA en fait 2,5 à 3,4. Oblique ou conique gagnent moins de 1 µm sous 5 N.
- **Décollement radial** : 5, 10 et 20 N restent sous le seuil dans les trois cas (26 N au pire). À Bp = 90°, le poids du
  mandrin et du brut en consomme l'équivalent de 4,7 N : la marge de PB1 défavorable à 20 N tombe à environ 1 N.
- **Décollement axial** : à l'effort du ressort (50 N au pire). Pousser la coupe vers l'épaulement fixe.
- **Limite réelle** : la bague intérieure arrière coulisse sur l'arbre. Le frottement du ressort la tient jusqu'à 8 N à la face
  (PB3 central ; 4 N défavorable, 17 favorable), donc pas à 10 ni 20 N. Son jeu d'ajustement, compté dans le tableau, est alors variable.
- **Axial (faces)** : jeu radial 0,010 → axial 0,079 mm. Sans précharge, seul le poids tournant (9,4 N) le plaque, à Bp = 0 seulement.
- **Montage en O obligatoire**, ressort côté bagues **intérieures** : le coulissement se fait acier sur acier, pas dans le PLA.
  Le montage L10 (entretoise serrée entre bagues intérieures) interdit cette précharge.
- **Précharge par cote rigide exclue sur corps PLA** : 100 N deviennent 690 N à +10 K, 0 à −10 K (dilatation, calcul).
- Logement L10 Ø42,3 pour une bague Ø42 : sans collage ni serrage, 0,30 mm de jeu, soit **1,16 mm** à la face. À corriger.
- Tension de courroie seule (2T0 = 40 N) : ne plaque le jeu radial que jusqu'à 3,7 N (L10) ou 7,1 N (PB2). Insuffisant.

**Chaleur** : billes ≤ 1,2 W à 1 300 tr/min ; joints frottants 0,7 à 14 W (hypothèse), près du PLA : préférer ZZ. Vitesse et couple
moteur : BLOCKED (aucune courbe).

**Encombrement** (CAO, Bp 0 à 90°) : fond possible à −120 (garde 9,6 mm en R25, 7,8 en R32), contact à −130. Entraxe maximal : 47 mm (6806)
poulie **entre** les paliers. Le moteur C monte alors d'environ 20 mm et le corps reçoit une fenêtre de courroie : NOT RUN.

**Sans usinage** : arbre rectifié h6 du commerce, bagues d'arrêt fendues au lieu d'un filetage, moyeu à bride standard percé sous
gabarit imprimé. Mais 15 mm de moyeu sous le mandrin ramènent l'entraxe à 32 : 3,8 → **8,9 µm** sous 5 N (hors ajustement). Un axe
rotatif du commerce (PB7) éviterait tout usinage : BLOCKED sans plan coté. Tenue du moyeu : revue qualifiée obligatoire.

**Remontage** : palier avant et arbre par le haut ; poulie, courroie, frein ; palier arrière, rondelle, bague d'arrêt serrée à la hauteur de
rondelle voulue. Changer la courroie oblige à sortir l'arbre, donc à refaire la précharge et l'origine.

## Entraînement et indexage de C, erreur tangentielle à r = 15
| Solution | Jeu, µm | Torsion 5 / 10 / 20 N, µm | Constat |
|---|---|---|---|
| PC0 L10, sans tendeur | 20 / 39 / 98 | 16 / 31 / 63 | écartée |
| PC1 moteur sur lumières, 20 N par brin | 0 jusqu'à 19 N à la pièce | 16 / 31 / 63 | tournage oui ; seule, insuffisante en indexage |
| PC2 14:1 à demeure | INCONNU | INCONNU | 7 000 à 18 000 tr/min moteur : écartée |
| PC3 bague fendue + lame, PC4 disque pincé | INCONNU au serrage | < 1,2 à 20 N (raideur H) | BLOCKED, essai T3 |
| PC5 doigt d'indexage r 35 | 2 / 4 / 11 | INCONNU | sécurité positive, angles discrets |

Freiner 20 N à r = 15 avec marge 3 : 0,9 N·m. La vis latérale L10 demande 364 N et **déplace la face de 10 µm** ; un frein équilibré
demande 86 N (disque r 35) ou 200 N par demi-bague Ø30, sans effort net.

## Serrage : quel faux-rond compte
- **Même serrage** : le diamètre naît autour de l'axe de C. Le faux-rond du mandrin est sans effet sur diamètre, coaxialité et
  méplats usinés sans desserrer. Seules comptent les erreurs de broche (jeu, flèche).
- **Reprise** (face arrière) : l'excentration vaut FIM/2 et passe entière dans la coaxialité et les positions ; pas dans un diamètre
  entièrement tourné après reprise. L'appui axial compte pour la longueur (INCONNU).

| Serrage | Excentration à la reprise, µm (H) | Limite |
|---|---|---|
| 3 mors centré | 25 / 38 / 50 | capacité Ø32 inconnue ; faux-plateau tourné |
| 4 mors réglé, ou 3 mors sur bride réglé | 5 / 10 / 15 | Ø ≤ 63 ; réglage long |
| Pince ER40 | 5 / 8 / 10 | ≤ 26 : **FAIL T2** ; T1 seulement si brut ≤ 26 |
| Mors doux usinés en place | 5 / 10 / 15 | existence en 50–63 inconnue ; demande une machine qui tourne déjà |

Effort total de mors requis à 20 N, marge 3 : 375 N (couple), 270 N (basculement). Aucune capacité sourcée. Basculement dans
les mors (raideur H de L10) : 3 / 6 / 12 µm à 5 / 10 / 20 N, **autant que la broche préchargée**.

## Inclinaison Bp
- Jeu radial ±5 µm, mais **axial ±40 µm** suivant y (28 à 56) : un côté à deux roulements préchargés, l'autre libre axialement. Précharger à
  travers les bras est exclu : 50 N les ouvrent de 0,25 mm.
- Poids basculé 1,6 kg (estimé) : jusqu'à 0,72 N·m, plus que les 0,58 N·m de 20 N de coupe. Courroie seule : 166 µm de fléchissement.
- Vis latérale L10 : 1 080 à 1 630 N nécessaires dans du PLA : à écarter. Pince des deux côtés sur r 40 : 217 à 326 N.
- Doigt à 0/45/90° : 4 / 7 / 18 µm, blocage positif, sans mouvement combiné.

## Classement proposé (décision au coordinateur)
Broche : 1. PB3 (PB4 si l'arbre de 25 est plus facile à trouver) ; 2. PB5, PB6 ; 3. PB1 (repli dans l'encombrement L10) ; écartées PB0, PB2, PB8.
C : PC1 + frein équilibré, doigt en complément. Serrage : 4 mors ≤ 63 ou 3 mors sur bride réglée. Bp : palier fixe double + pince symétrique.

**Le renverserait** : une fiche PB7 avec jeux, vitesse et longueur ≤ 64 mm sous le mandrin ; des portées métalliques, qui rendraient
visible le gain des coniques ; un collage de la bague arrière impossible à démonter ou un jeu d'ajustement > 13 µm ; un moteur C impossible à relever.

## Essais NON MOTORISÉS à faire valider avant exécution
Hors énergie, masses ≤ 2 kg retenues, sans outil coupant. Comparateur au 0,001 mm, incertitude à établir (≤ 1 µm visée).

| ID | Montage et mesure | Critère proposé |
|---|---|---|
| T1 | Broche montée, tige rigide à +25 ; 0,5 / 1 / 2 kg par fil et poulie, deux sens, 10 fois | ±5 N : ≤ 8 µm ; flèche 20 N / 5 N entre 3,5 et 4,5 (calcul : 4,0 préchargé, 1,7 pour L10) |
| T2 | Idem, axial, deux sens | ±20 N : ≤ 5 µm |
| T3 | Frein : déplacement de la face au serrage, puis levier 100 mm + 0,92 kg | ≤ 3 µm au serrage ; aucun glissement sous 0,9 N·m |
| T4 | Mandrin tourné à la main, barreau rectifié, 10 desserrages | FIM réglé ≤ 0,02 mm ; dispersion ≤ 0,02 mm |
| T5 | Bp : masse équivalente 1,3 N·m, à 0, 45, 90° | glissement ≤ 5 µm à r 40 en 1 h |
| T6 | Hauteur de rondelle à 0, 24, 168 h, température notée | perte de précharge ≤ 20 % |

## Limites et décisions ouvertes
- [serrage-tournage.md](../../L10-tour-fraiseuse/serrage-tournage.md) dit que le faux-rond 0,05–0,1 « dépasse à lui seul » ±0,05 : avec les
  conventions, l'excentration est de 25 à 50 µm, elle **atteint** la limite. Le budget compte 50–100 µm : à harmoniser.
- Moyeu à bride (sans usinage) ou nez sous-traité (deux fois plus raide au calcul) : décision du mainteneur.
- Fiches manquantes : mandrin (capacité Ø32, centrage, vitesse), rondelle élastique 30, moyeu à bride, bagues fendues, roulements (jeu).
- Revue indépendante du modèle : NOT RUN. Rotation, éjection, balourd : revue de sécurité qualifiée.
