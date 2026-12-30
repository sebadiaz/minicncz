# Validation mécanique de la machine simple

**Calcul seulement. Rien n'a été imprimé, monté ni mesuré.** Dessin étudié : `cad/simple` au commit df7818b, non modifié. [Critères](criteres.md) écrits avant les calculs ; [hypothèses](hypotheses.csv) ; [relecture indépendante](revue.md).

## Réponse courte
| Question | Réponse par le calcul |
|---|---|
| Tient-elle debout, bouge-t-elle comme prévu ? | **Oui.** 16 états de liaison sur 16 conformes. Seule la planche n'est retenue par rien |
| Va-t-elle casser sous 20 N ? | **Pas de rupture prévue par le calcul** : 1,4 MPa dans les pièces (6,4 en un point), pour 15 admis. Hors zones de vis, fluage et défauts d'impression |
| Est-elle assez raide ? | **Non pour ±0,05 mm. Pas démontré pour ±0,2 mm.** 100 à 155 µm sous 5 N (jeu nominal ; 66 à 424 selon les hypothèses), plus 95 à 280 µm à chaque inversion |
| Peut-elle vibrer ? | **Oui.** Premier mode vers 10 à 22 Hz, et une vingtaine de modes dans la plage de la mini-perceuse |
| Ce qui lâche en premier | **Le serrage dans le plastique**, pas les pièces |

**Opérations plausibles aujourd'hui** : déplacements et réglages à la main, contrôle au comparateur. **Gravure et perçage légers : BLOCKED**, l'effort de coupe est inconnu et la mini-perceuse échoue en vibration. **Pas plausible** : acier, passes franches, finition à ±0,05 mm.

L'ancienne estimation est corrigée : 26 à 96 µm devient **71 à 111 µm** à la même pose, jeux raide et nominal, 263 à 280 µm avec le jeu souple. Les trois guidages (tiges, douilles et leurs supports imprimés) font **36 à 53 %** de la flexion, pas 85 %.

## 1. Qui tient quoi
![vue éclatée](images/eclate_annote.png)

**Les tiges « suspendues » sont les deux barres rouges** : la retenue de sécurité du Z. Elles pendent de deux plats posés sur les tirants, au-dessus de la colonne. Leur bas est libre exprès : fixé, il ferait un guidage de trop. Elles ne portent rien en marche.

| Rôle | Éléments | Efforts |
|---|---|---|
| Guidage (bleu) | 6 tiges Ø12, 12 douilles | en travers seulement |
| Entraînement (orange) | 3 vis, écrous, bagues | en long seulement ; **la vis Z porte seule la tête** |
| Retenue du Z (rouge) | plats, barres, butées, cornières | rien, sauf en cas de chute |

Chaque tige, sa fixation et ses efforts : [liaisons.csv](resultats/liaisons.csv). [Mobilités](resultats/mobilites.csv), [contacts](resultats/contacts.csv), [réactions](resultats/reactions.csv). [Animation des mouvements](images/mouvements.mp4).

| Vis Z | Barre de retenue | Porte-pièce |
|---|---|---|
| ![](images/coupe_z.png) | ![](images/coupe_retenue.png) | ![](images/coupe_x.png) |

## 2. Résultats par scénario
Valeurs *raide / nominal / souple*. Détail : [scenarios.csv](resultats/scenarios.csv). Un FAIL dit que le critère n'est pas tenu avec toutes les hypothèses.

| # | Scénario | État | L'essentiel |
|---|---|---|---|
| SC01 | Liaisons | **PASS** | mais 51 liaisons surabondantes : l'alignement au montage compte |
| SC02 | Axe seul, 5 N | **PASS** | 1 / 2 / 6 µm sur le chariot ; 12 / 18 / 50 µm au bout d'un bras de 92 mm, de justesse |
| SC03 | Poids propre | **PASS** | 0,4 MPa ; flèche de 55 à 464 µm, à reprendre au réglage |
| SC04 | Bâti seul, 5 N | **FAIL** | 49 / 79 / 221 µm en haut de colonne |
| SC05 | Porte-pièce, 5 N | **FAIL** | 45 µm couché, 79 µm debout (nominal) |
| SC06 | Tête, 5 N | **FAIL** | 25 / 30 / 49 µm en fraisage, PASS, mais la fraise Ø3 s'incline de 1,4 mrad ; 31 / 46 / 105 µm en tournage |
| SC07 | Machine entière, 5 / 10 / 20 N | **FAIL** en raideur, **PASS** en résistance | fraisage au pire 155 / 311 / 621 µm (nominal) |
| SC08 | Tourner la molette Z | **PASS** | 0,14 N·m au plus |
| SC09 | Inversion de sens | **FAIL** | 96 à 122 µm à ±5 N ; 277 à 282 µm à ±20 N ; 188 à 198 µm au pire empilement. Avec 10 µm de jeu par douille, valeur supposée |
| SC10 | La tête reste-t-elle en place seule ? | **FAIL** | il faut un frottement de 0,088 ; un filet gras peut faire moins |
| SC11 | Tenue des inclinaisons, 20 N | **FAIL** (souple) | tient si les vis restent serrées ; glisse à 30 % de serrage |
| SC12 | Contacts dégradés | **FAIL** | +17 à +19 % |
| SC13 | 20 N de côté | **FAIL** (souple) | reste 86 % de précharge ; 49 % si les tirants sont à 150 N |
| SC14 | Perte de serrage | **FAIL** | douilles lâches : +80 % |
| SC15 | PLA, PETG, ABS | **FAIL** pour les trois | 108 / 146 / 140 µm : le PLA est le plus raide |
| SC16 | Vibrations | **FAIL** mini-perceuse, **PASS** broche à 300 tr/min | le calcul ne donne pas l'amplitude |
| SC17 | Vis ou écrou Z rompu | **PASS** seulement si le vide est de **1 mm au plus** | descente 2,0 à 3,5 mm. À 3 mm de vide : 6,3 mm, FAIL |
| SC18 | Bout ou chariot Z cassé | idem ; **FAIL** si une butée est oubliée | 2,2 à 3,8 mm. À 2 mm de vide : 5,3 mm ; une seule butée : 5,2 mm, FAIL |
| SC19 | Collier d'outil cassé | **FAIL** | câble de la mini-perceuse : 756 N avec 3 mm de mou, 1037 N avec 10 mm, pour une rupture à 940. **Pas une protection** |
| SC20 | Serrage des vis | **FAIL** | 12 à 16 MPa sous les petites têtes : le PLA va fluer |
| - | Effort de coupe réel, broutage | **BLOCKED** | pas de mesure |
| - | Fluage du PLA dans le temps | **BLOCKED** | aucune valeur ouverte vérifiable |
| - | Essais physiques | **NOT RUN** | revue qualifiée d'abord |

![déformée](images/deformee_fraisage.png)
Autres images : [tournage](images/deformee_tournage.png), [pièce debout](images/deformee_debout.png), modes [1](images/mode1.png), [2](images/mode2.png), [3](images/mode3.png).

**La retenue du Z n'a pas de seconde voie.** Elle passe toute par la colonne, le chariot Y et le support d'outil, imprimés. Si l'un casse, ou si l'on oublie de déplacer les butées, la tête tombe. Le vide de 1 mm est à refaire **après chaque déplacement de Z**. La cale de bois reste obligatoire.

## 3. Où ça plie
Part de la flexion, jeu nominal, moyenne des poses utiles ([contributions.csv](resultats/contributions.csv)) :

| | Axe X | Axe Y | Axe Z | Colonne | Berceau | Outil et serrage | Reste |
|---|---|---|---|---|---|---|---|
| Fraisage | 17 % | 26 % | 10 % | 14 % | 9 % | 19 % | 6 % |
| Tournage | 11 % | 17 % | 12 % | 9 % | 7 % | 36 % | 7 % |

**Ce qui change le plus le résultat** ([sensibilite.csv](resultats/sensibilite.csv)) : des douilles lâches dans leur fente, puis le module du plastique, puis le bord de contact des articulations.

## 4. Corrections minimales proposées, non dessinées
1. **Fixer la planche à la table** : rien ne la retient aujourd'hui.
2. **Rondelles larges** sous les vis M4, M5 et à bois (Ø12 sous M4, Ø15 sous M5 et vis à bois) : la pression passe de 12 à 16 MPa à moins de 5. Les logements dessinés font Ø8 à Ø11 : **il faut les agrandir**.
3. **Berceau** : 5 mm de plastique sous les têtes M8 au lieu de **2 mm**, et 0,2 mm de vide par côté au lieu de 1 mm. Moins de vide, moins d'effort dans les joues (4,1 MPa aujourd'hui) ; l'effet de l'épaisseur sur la solidité n'est **pas calculé**, et la raideur n'y gagne presque rien.
4. **Fraise sortie de 12 mm au lieu de 20, barreau de 30 au lieu de 43** : −10 %, à vérifier contre les collisions.
5. **Goupilles ajustées** (alésage à Ø5) : le jeu actuel donne jusqu'à 0,26 mm au bout du barreau.
6. **Mesurer le jeu des douilles sur le premier axe.** C'est la donnée qui décide de tout le reste.

[Effet calculé](resultats/corrections.csv) : 108 µm devient 95 µm avec tout. **Aucune petite correction ne descend à 50 µm.** Les défauts sont répartis partout.

## 5. Peut-on croire ce calcul ?
| Contrôle | Résultat |
|---|---|
| Q1 équilibre | PASS, écart 0,0001 % |
| Q2 maillage | **PASS** sur la machine entière (0,6 %) ; **FAIL** pièce par pièce : 20 % d'écart médian sur la bague de réduction, 56 % au pire point du support d'outil. Le critère ne disait pas « médian » : les deux sont donnés |
| Q3 CalculiX contre notre calcul | PASS, 0,02 % ([verif_solveurs.csv](resultats/verif_solveurs.csv)) |
| Q4 axe complet en 3D avec contacts glissants | **PASS** : 0 % en Y, −4 % en Z. Il valide la méthode, avec une douille rigide et des joints serrés. Avec la douille nominale de la machine, plus souple par prudence, l'écart est de +64 % ([axe_contacts.csv](resultats/axe_contacts.csv)) |
| Q5 mobilités | PASS, 16 sur 16 ; les axes y sont tenus au sol, sans la planche ni la retenue |
| Bloc sur quatre appuis, contre la formule à la main | PASS, 0,05 % (`verif_sol.py`, ajouté après la revue) |

**Quatre erreurs trouvées et corrigées en route**, critères inchangés :
- Q4 échouait en Y (+50 %) : tiges trop longues dans le modèle, et défauts de facettes dans le calcul 3D. L'effort est passé à ±200 N et ces défauts (27 µm) sont retirés par différence ;
- la **longueur tenue par la douille** a été ajoutée après cet échec : 15 mm dans Q4, 5 mm par prudence dans la machine. Sans elle, Q4 échoue (+65 %) ;
- le berceau ne tenait que sous ses 4 vis : ses joues appuient aussi. [Recalé sur le vrai contact](resultats/semelle_contact.csv) : 26,6 contre 27,4 µm ;
- **la relecture a trouvé que les appuis au sol étaient tous ramenés à un seul point.** Corrigé, tout a été recalculé : la machine entière bouge de 3 à 6 %, l'axe seul passe de FAIL à PASS.

La colonne ne tient encore que sous ses vis : elle est sans doute **3 à 5 fois trop souple** dans ce calcul. C'est prudent, mais sa part de flexion est surestimée.

**Matières.** Aucune page de source n'a pu être ouverte ; seuls des extraits de recherche ont été lus. Ils donnent un PLA à 3,5 GPa imprimé sur chant et environ 40 % de moins debout, et une résistance debout très inférieure ([Springer 2020](https://link.springer.com/article/10.1007/s00170-020-06138-4)). Nos 1,5 / 2,3 / 3,0 GPa sont donc des **hypothèses prudentes**. Remplissage et parois : compris dans cette fourchette, non modélisés.

## 6. Ce qui ne se saura qu'en mesurant
Jeu et raideur réels des douilles. Module et fluage du PLA imprimé sur la Tronxy. Précharge après 24 h et 7 jours. Amortissement. Efforts de coupe. État des surfaces de joint. Dureté des butées.

## Refaire les calculs
```
cd modeles
python3 modules.py && python3 modules.py --convergence   # 30 min, remplit cache/
python3 scenarios.py [SC07 ...]                          # un seul ou tous
python3 mobilites.py ; python3 contacts.py ; python3 semelle_contact.py
python3 axe_contacts.py y ; python3 axe_contacts.py z     # CalculiX, 20 min chacun ; « modules » refait la seule comparaison
python3 verif_sol.py
python3 corrections.py mailler && python3 corrections.py
xvfb-run -a python3 vues_meca.py ; xvfb-run -a python3 deformees.py
```
Demande gmsh, pypardiso, pyvista, OpenSCAD, CalculiX, et `cad/simple/controle.py` lancé avant.
