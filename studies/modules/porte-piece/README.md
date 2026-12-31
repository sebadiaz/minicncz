# Module porte-pièce : broche C, indexage, serrage, inclinaison Bp

Date : 2026-12-30, corrigé après [revue indépendante](revue.md). **Calcul et simulation sur hypothèses ; rien n'est mesuré ; aucun
article validé ; aucune certification de sécurité.** Verdict : calcul des principes PASS (contrôles internes) ; **classement BLOCKED**
(bague arrière, fiches, corrections non relues) ; tenue, précision et sécurité physiques **NOT RUN**.
[solutions.csv](solutions.csv) (erreur = jeu seul : radial pour la broche et Bp, tangentiel à r = 15 pour C, excentration à la reprise pour
le serrage), [erreurs_totales.csv](erreurs_totales.csv) (total radial par contribution), [erreurs_axiales.csv](erreurs_axiales.csv) (faces),
[sortie.txt](sortie.txt), [ef_berceau.csv](ef_berceau.csv), [sortie_encombrement.txt](sortie_encombrement.txt).

```
python3 -B modele.py            # quelques secondes ; code 1 si un contrôle échoue ou si un CSV diffère du calcul
python3 -B ef_berceau.py        # 3 min, ccx ; berceau PLA
python3 -B encombrement_cao.py  # 3 min ; distances sur la CAO L10
```

## Entrées et modèle
- Point de coupe à la face finie T2 (+25 du pivot) ; palier avant à −59,5 : porte-à-faux 84,5 mm, imposé par mandrin et pièce.
- **Total à la pièce** = roulements (bille par bille : Hertz, jeu, ressort, perte de contact) + berceau PLA entier (EF) + arbre + jeu
  d'ajustement de la bague arrière + basculement dans les mors. Hors module : table, montants, chariots, outil.
- Jeux communs : [hypotheses.py](../../conventions/hypotheses.py) (radial 3/10/30 µm). Autres **hypothèses** : précharge 200/100/50 N, billes du
  6806 16 × 3,969, autres géométries internes sans source, E PLA 3 500/2 300/700, frottement 0,15, tension C 2T0 = 40 N, marge 3.
- EF : C3D10, E 2 300 MPa, ν 0,35, plein, isotrope ; bague rigide liée au demi-logement comprimé ; tourillons Bp bloqués. Trois mailles
  (6,5 / 5 / 4 mm) à moins de 2 % ; retrouve l'EF du relecteur (8,5 et 7,4 µm). Non modélisés : fluage, couches, remplissage,
  défauts de portée, vibrations.

## Broche : effort radial à la face, µm (favorable / central / défavorable)
| Solution | Jeu seul | 5 N avant mors | **5 N total** | 10 N / 20 N centraux | Statut |
|---|---|---|---|---|---|
| PB0 L10, 2 × 6806, L 25, sans précharge | 12 / 39 / 116 | 25 / 56 / 145 | 26 / 59 / 157 | 75 / 104 | ÉCARTÉE |
| PB1 L 25, ressort | 0 / 2,5 / 22 | 6 / 11,8 / 51 | 7 / 15 / 63 | 27 / 52 | CANDIDATE |
| PB2 L 47, sans précharge | 7 / 23 / 69 | 16 / 35 / 97 | 16 / 38 / 109 | 51 / 74 | ÉCARTÉE |
| **PB3 L 47, ressort, nez-arbre acier sous-traité** | 0 / 1,3 / 12 | 5 / 9,1 / 36 | 6 / 12 / 49 | 23 / 45 | CANDIDATE |
| PB3T L 47, arbre du commerce taraudé aux deux bouts | comme PB3 si l'assemblage est rigide | | | | BLOCKED |
| PB3M moyeu 15 + bague fendue 15 du commerce, L 25 | 0 / 3,0 / 26 | 8 / 14,3 / 61 | 8 / 17 / 73 | 32 / 60 | ÉCARTÉE |
| PB4 6005 ; PB5 7005 ; PB6 32005 (L 40, 40, 37), ressort | 0 / 1,6–1,8 / 14–16 | 5 / 9,0–9,2 / 38 | 6 / 12 / 50 | 22–23 / 43–44 | CANDIDATES |
| PB9 71806 oblique, L 47, ressort | 0 / 1,3 / 12 | 5 / 9,1 / 36 | 6 / 12 / 49 | 23 / 45 | CANDIDATE |
| PB10 rouleaux croisés RB3010, palier unique, jeu commun | 8 / 25 / 76 | 13 / 34 / 100 | 14 / 37 / 112 | 48 / 69 | BLOCKED |
| PB10 livré **sans jeu** (classe à prouver) | 0 | 7,4 | 10,5 | | BLOCKED |

Un diamètre compte double : la demi-tolérance radiale est 25 µm pour toute la machine. **Au cas défavorable, aucune solution ne tient,
même à 5 N** ; 10 et 20 N sont des sensibilités.
- **La précharge fait l'essentiel** (59 → 15). Écarter les paliers gagne ensuite ×1,3 avant mors (11,8 → 9,1), ×1,2 après, pas ×2,4.
- **Le berceau PLA domine** : 7,3 des 9,1 µm de PB3, dont 1,7 dans les portées ; le reste est la flexion des bras. PB3, PB4, PB5, PB6 et PB9 sont
  **indiscernables** (écart 0,2 µm) : le type de roulement ne se justifie pas par la raideur.
- **Décollement radial** (première bille) : PB3 197 / 84 / 29 N, PB1 142 / 62 / 22 N, moins 4,7 N de poids à Bp = 90°. Au-dessus de 5 et 10 N ; à 20 N,
  PB1 défavorable n'a plus de marge. **Axial** : décolle à l'effort du ressort (50 N au pire).
- **Axial (faces)** : jeu radial 0,010 → axial 0,079 mm, soit ±40 µm (22 à 67) sans précharge ; 0 avec. Rouleaux croisés : ±5 (axial = radial).
- **Montage en O obligatoire**. Précharge par cote rigide exclue sur corps PLA : 100 N deviennent 690 N à +10 K, 0 à −10 K.
- Logement L10 Ø42,3 pour une bague Ø42 : sans collage ni serrage, 0,30 mm de jeu, soit 1,16 mm à la face.

### Bague arrière : non résolu
Le ressort demande une bague coulissante. Sur l'arbre, elle glisse dès 9 / **4,4** / 2,2 N (PB1) ou 17 / 8,3 / **4,2** N (PB3) à la face : sous 5 N dans
certains cas. La tension de courroie (20 N sur ce palier dans PB3) la tient déjà plaquée d'un côté ; la coupe ne l'inverse qu'à 28 / 20 / 15 N
(PB3) ou 25 / 21 / 19 N (PB1), **si** la tension est constante. Mais la bague intérieure tourne sous charge fixe : ajustement glissant = roulage et usure.

| Montage | Ajustement à la face, µm | Constat |
|---|---|---|
| A. ressort sur bague intérieure, arbre h6 | 0 / 1,3 / 12 | roulage ; maquette seulement, sauf jeu apparié mesuré (T7) |
| B. ressort sur bague extérieure, manchon métal H7 | 0 / 16 / 32 | bague fixe, pas de roulage ; jeu plus grand, manchon à aléser |
| C. bague intérieure collée après réglage | 0 | devient une précharge rigide : exclue dans le PLA ; 50 à 167 N pour ±10 K en manchon alu, stable en acier ; démontage difficile |

Piste la plus saine : C dans un manchon acier contenant les deux paliers (sous-traité), ou PB10 sans jeu, qui supprime la bague glissante.

### Sans usinage
- **Moyeu + bague fendue** (PB3M) : dans −120, l'entraxe retombe à 25 ; plus souple que PB1, et 12 mm entre épaulements ne logent ni poulie ni
  frein. Porter le fond à −127 ne laisse que 2,3 mm de garde (R27). Écartée.
- **Bout d'arbre taraudé** (PB3T) : arbre h6 Ø30 taraudé aux deux bouts, longueur environ 57. Arrière : rondelle élastique 2, plaque 4, tête de vis
  basse 3,3, soit 9,3 pour 10 disponibles ; précharge réglée par cales. Avant : disque acier 5 à 6 mm, vis centrale M8 **fraisée** ; le mandrin se
  visse sur le disque avant montage de l'arbre. À lever : existence de la longueur, battement du disque, **vis unique sans anti-rotation
  positive** sur un organe de maintien. BLOCKED, revue qualifiée obligatoire.
- Axe rotatif du commerce (PB7) : BLOCKED sans plan coté.

### Poulie C
60 dents : fond de dent Ø36,2, donc 3,1 mm de paroi sur un arbre de 30, sans place pour une vis de pression. Choix proposé : **poulie imprimée à
moyeu fendu** (PC6) : elle entraîne, elle ne retient ni pièce ni mandrin ; serrage 50 N par demi à 5 N, marge 3. Repli : nez étagé 30/20 (paroi 8,1 mm,
palier arrière plus petit, à recalculer). Réaléser une poulie du commerce à 30 : écarté. Entre épaulements de PB3 : 34 mm pour poulie 17 et frein 15.
PB4 (22 mm) et PB6 (16 mm) ne logent pas les deux.

**Chaleur** : billes ≤ 1,2 W à 1 300 tr/min ; joints frottants 0,7 à 14 W (H), près du PLA : préférer ZZ. **Moteur C bridé sur le PLA :
BLOCKED**, ni pertes ni température de bride connues ; prévoir une platine métallique ou un écart, et l'essai T8. Couple-vitesse : BLOCKED.

**Encombrement** (CAO, Bp 0 à 90°) : fond possible à −120 (garde 9,1 mm en R27, 7,8 en R32), contact à −130. Le moteur C monte d'environ 20 mm
(garde 25,7 mm, CAO du relecteur) ; collision avec l'outil et corps à fenêtre de courroie : NOT RUN en CAO.

**Remontage** : palier avant et arbre par le haut ; poulie, courroie, frein ; palier arrière, rondelle, plaque ou écrou. Changer la courroie oblige à
sortir l'arbre, donc à refaire la précharge et l'origine.

## Entraînement et indexage de C, erreur tangentielle à r = 15
| Solution | Jeu, µm | Torsion 5 / 10 / 20 N, µm | Constat |
|---|---|---|---|
| PC0 L10, sans tendeur | 20 / 39 / 98 | 16 / 31 / 63 | écartée |
| PC1 moteur sur lumières, 20 N par brin | 0 jusqu'à 19 N à la pièce | 16 / 31 / 63 | tournage oui ; seule, insuffisante en indexage |
| PC2 14:1 à demeure | INCONNU | INCONNU | 7 000 à 18 000 tr/min moteur : écartée |
| PC3 bague fendue + deux lames opposées, PC4 disque pincé | INCONNU au serrage | < 1,2 à 20 N (raideur H) | BLOCKED, essai T3 |
| PC5 doigt d'indexage r 35 | 2 / 4 / 11 | INCONNU | sécurité positive, angles discrets |

Freiner 20 N à r = 15 avec marge 3 : 0,9 N·m. La vis latérale L10 demande 364 N et **déplace la face de 10 µm** ; un frein équilibré
demande 86 N (disque r 35) ou 200 N par demi-bague Ø30. Deux lames opposées transmettent un couple pur ; une seule
ajouterait 11 N latéraux à 20 N de coupe.

## Serrage : quel faux-rond compte
- **Même serrage** : le diamètre naît autour de l'axe de C. Le faux-rond du mandrin est sans effet sur diamètre, coaxialité et
  méplats usinés sans desserrer. Seules comptent les erreurs de broche (jeu, flèche).
- **Reprise** (face arrière) : l'excentration e = FIM/2 passe entière dans les positions et la coaxialité, et **2e = FIM (50 à 100 µm en
  3 mors)** dans l'écart sur un diamètre raccordé de part et d'autre de la reprise ; pas dans un diamètre entièrement tourné après elle. L'appui axial compte pour la longueur (INCONNU).

| Serrage | Excentration à la reprise, µm (H) | Limite |
|---|---|---|
| 3 mors centré | 25 / 38 / 50 | capacité Ø32 inconnue ; faux-plateau tourné |
| 4 mors réglé, ou 3 mors sur bride réglé | 5 / 10 / 15 | Ø ≤ 63 ; réglage long |
| Pince ER40 | 5 / 8 / 10 | ≤ 26 : **FAIL T2** ; T1 seulement si brut ≤ 26 |
| Mors doux usinés en place | 5 / 10 / 15 | existence en 50–63 inconnue ; demande une machine qui tourne déjà |

Effort total de mors requis à 20 N, marge 3 : 375 N (couple), 270 N (basculement). Aucune capacité sourcée. Basculement dans
les mors (raideur H de L10) : 3 / 6 / 12 µm à 5 / 10 / 20 N, déjà comptés dans le total.

## Inclinaison Bp
- Jeu radial ±5 µm, mais **axial ±40 µm** suivant y (22 à 67) : un côté à deux roulements préchargés, l'autre libre axialement. Précharger à
  travers les bras est exclu : 50 N les ouvrent de 0,25 mm.
- Poids basculé 1,6 kg (estimé) : jusqu'à 0,72 N·m, et 0,85 N·m avec un mandrin Ø63 (0,8 kg, H), plus que les 0,58 N·m de 20 N de coupe. Courroie seule : 166 µm de fléchissement.
- Vis latérale L10 : 1 080 à 1 630 N nécessaires dans du PLA : à écarter. Pince des deux côtés sur r 40 : 217 à 326 N ; 248 N à 5 N avec le Ø63.
- Doigt à 0/45/90° : 4 / 7 / 18 µm, blocage positif, sans mouvement combiné.

## Classement (aucune solution retenue ; CANDIDATE au mieux)
1. PB3, nez-arbre sous-traité : meilleur total sans donnée de fiche, et seul groupe avec PB9 qui loge poulie et frein. PB9 n'apporte rien de calculable.
2. PB1 : repli dans l'encombrement L10, ×1,3 plus souple avant mors. 3. PB4, PB5, PB6 : même total, place insuffisante pour le frein.
À débloquer en priorité : **PB10** (sans jeu : 7,4 avant mors, pas de bague glissante) et **PB3T** (sans tournage). Écartées : PB0, PB2, PB3M, PB8.
C : PC1, poulie PC6 et frein équilibré PC3 (BLOCKED). Serrage : BLOCKED faute de fiche ; 4 mors ≤ 63 ou bride réglée à examiner d'abord.

**Le renverserait** : une fiche RB3010 sans jeu à prix admissible (PB10 devant) ; un arbre taraudé avec anti-rotation (PB3T devant) ; un jeu
d'ajustement > 13 µm ou un roulage constaté (T7) ; un berceau raidi, qui rendrait visibles les écarts entre roulements ; une fiche PB7.

## Essais NON MOTORISÉS à faire valider avant exécution
Hors énergie, masses ≤ 2 kg retenues, sans outil coupant. Comparateur au 0,001 mm, incertitude à établir (≤ 1 µm visée).

| ID | Montage et mesure | Critère proposé |
|---|---|---|
| T1 | Broche montée, tige rigide à +25, **comparateur porté par le berceau** ; 0,5 / 1 / 2 kg par fil et poulie, deux sens, 10 fois | ±5 N : ≤ 5 µm ; rapport 20 N / 5 N entre 3,5 et 4,5 |
| T1b | Idem, comparateur porté par les montants, Bp bloqué, mandrin et barreau montés | pas de seuil d'acceptation : contrôle du modèle, prédit 12 µm ; hors de 6 à 24, les valeurs centrales sont rejetées |
| T2 | Idem, axial, deux sens | ±20 N : ≤ 5 µm |
| T3 | Frein : déplacement de la face au serrage, puis levier 100 mm + 0,92 kg | ≤ 3 µm au serrage ; aucun glissement sous 0,9 N·m |
| T4 | Mandrin tourné à la main, barreau rectifié, 10 desserrages | FIM réglé ≤ 0,02 mm ; dispersion ≤ 0,02 mm |
| T5 | Bp : **remplacé par l'essai T4 du [module guidages](../guidages-transmissions/README.md)**, plus sévère (2,6 N·m, 24 h) | un seul essai de frein pour Bp et Bo |
| T6 | Hauteur de rondelle à 0, 24, 168 h, température notée | perte de précharge ≤ 20 % |
| T7 | Arbre et bague arrière : diamètres mesurés, puis 200 tours à la main sous 20 N latéraux | jeu ≤ 3 µm ; aucun déplacement d'un repère bague / arbre, aucune trace |
| T8 | Température de bride du moteur C : fiche d'abord ; essai sous tension **non autorisé** à ce stade | BLOCKED ; seuil à fixer sous la température d'emploi du PLA retenu |

Seuil de T1 fixé avant essai : 5 µm = 20 % de la demi-tolérance radiale (25 µm). Prédit, mandrin exclu : PB3 1,5 / 3,5 / 18 µm, PB1 3 / 6,8 / 35 (échouerait
au central) ; L10 51 µm au central, rapport 1,4. L'ancien seuil de 8 µm ne disait pas où poser le comparateur ; hors berceau, le modèle prédit déjà 9,1 µm avant mors.

## Limites et décisions ouvertes
- Nez-arbre sous-traité, ou assemblage du commerce PB3T : décision du mainteneur, après fiches.
- Besoins BOM à aligner (non modifiés ici) : **A017** 6806 ZZ de préférence, jeu à relever, ajouter 71806 et RB3010 en variantes ; **A020**
  (bague extérieure Ø42) ne sert qu'au montage B, **A120** (bague intérieure Ø30) à PB1, PB3 et PB3T, une seule pièce par broche ;
  **A044** alésage 20 seulement avec nez étagé, sinon poulie imprimée.
- Fiches manquantes : mandrin (capacité Ø32, centrage, vitesse), rondelle élastique 30, moyeu à bride, bagues fendues, arbre taraudé, roulements (jeu).
- Corrections postérieures à la revue : **non relues**. Rotation, éjection, balourd : revue de sécurité qualifiée.
