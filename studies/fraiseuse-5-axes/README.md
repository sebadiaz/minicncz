# MiniCNCZ — fraiseuse conventionnelle XYZAC

**31 décembre 2026 : nouvelle direction du mainteneur. Avant-projet géométrique, non constructible en l'état.** Voir [ADR-008](../../decisions/ADR-008-fraiseuse-5-axes.md). L'ancienne machine face à face à six coordonnées est archivée comme étude, et ne doit plus guider le développement.

![Fraiseuse 5 axes, vue neutre](vue-neutre.png)
![Bascule A vers 90°](vue-radiale.png)

[Maquette interactive autonome](maquette.html) · [OpenSCAD paramétrique](maquette.scad) · [résultats](results.json) · [source du modèle](model.js). Le lecteur hébergé privé a été mis à jour avec cette même maquette.

## Cas dimensionnant actuel (31-12-2026)

**[Cube réel 200 : portique XYZ, berceau AC fixe](cube-200/README.md)**. La correction répond au constat du mainteneur : les variantes ci-dessous limitaient la rotation ou les extrémités usinables du cube. La géométrie candidate est désormais testée sur les cinq faces, rotation et coins. Les choix mécaniques restent ouverts.

## Variantes d'encombrement à comparer (31-12-2026)

- [Courses XYZ 200 mm, plateau Ø70](variante-200/README.md) : 700 × 520 × 560 mm ; petit brut initial conservé.
- [Courses XYZ 200 mm, plateau Ø200](plateau-200/README.md) : 820 × 620 × 610 mm ; brut 160 × 160 × 80 et disque Ø200 × 30 étudiés ; cube 200 non accessible. Variante candidate, pas de choix final ni de qualification mécanique.

## 1. Architecture retenue pour l'étude

Fraiseuse soustractive **5 axes** : trois translations et deux orientations du brut. Broche verticale ; portique fixe, pas de tête orientable et pas de tournage. La rotation de coupe de la fraise (S) n'est pas un axe de position.

| Axe | Fonction réelle | Hypothèse de course |
|---|---|---:|
| X | table transversale | 160 mm |
| Y | chariot longitudinal | 150 mm |
| Z | tête verticale | 160 mm |
| A | inclinaison autour du X, deux tourillons portés à gauche et à droite | ±110° |
| C | plateau circulaire indexable/rotatif, axe Z local du berceau | 360° |

Enveloppe de banc : 600 x 460 mm ; montant/vis et motorisation Z jusqu'à environ 491 mm ; protection et débattements externes non compris. Plateau C Ø70 mm retenu pour l'étude des petites pièces ; porte-pièce de référence à 30 mm au-dessus du pivot, pas de pièce de fabrication cotée. L'autre configuration testée utilise un plateau Ø90 et 22 mm de déport. Les moteurs, guides, vis, patins et fixations visibles ne sont pas des références commerciales ni des pièces qualifiées.

Architecture de type table/table : la pièce est entraînée par X/Y, puis A et C ; la broche est entraînée par Z seulement. Cette organisation est classique en usinage 5 axes : [manuel Haas UMC (XYZBC, autre convention de bascule)](https://www.haascnc.com/service/online-manuals/umc-series/introduction.html), [LinuxCNC : cinématique 5 axes](https://www.linuxcnc.org/docs/html/motion/5-axis-kinematics.html), [Pocket NC V2-10, exemple compact](https://pocketnc.com/products/pocket-nc-v2). Il ne s'agit pas de reproduire une machine commerciale, de reprendre ses performances ni de valider la commande.

Deux étapes : d'abord 3+2 indexé (angles positionnés et verrouillés avant la coupe), puis 5 axes véritablement interpolés avec contrôle du point outil, postprocesseur, limites et repli éprouvés. Usiner plusieurs faces en **un seul serrage** est l'objectif, pas une promesse de tout usiner en une passe ou d'atteindre les zones cachées par les mors. La face de serrage peut nécessiter un autre montage.

## 2. Repère et contrôles numériques

La transformation de la pièce est translation (X,Y,140), rotation autour de X par A, puis rotation C autour de Z local. La pointe vaut (0,0,195+Z). Les signes représentent les déplacements physiques de table et outil, pas une convention de commande G-code. L'inverse pour un point donné détermine X/Y/Z qui coïncident avec la pointe ; le chemin coordonné garde artificiellement la pointe à 15 mm au-dessus d'un point de la pièce. Aucun G-code émis, aucun enlèvement de matière, vitesse ou accélération validés.

- 19 tests : transformations, SAT, collision volontaire, indépendance de XYZ/A/C, positionnement inverse (TCP géométrique), continuité volumique à deux poses, contre-dépouille visible/inaccessible.
- 9 000 poses échantillonnées de la grille XYZAC : 7 280 sans intersection détectée, 1 720 avec intersection, pour le modèle nominal. Ce rapport n'est pas un taux de volume usinable ; les poses ne sont pas des trajectoires continues.
- 121 points d'une trajectoire géométrique coordonnée sur les cinq axes : 121 libres dans le modèle à la garde verticale de 15 mm. Ce n'est pas une validation d'interpolation machine ni de coupe.
- Deux pièces témoins T1/T2 : 5 des 7 approches orientées testées par pièce passent dans la géométrie nominale (face supérieure et quatre accès radiaux). Les approches obliques testées à 45° causent une intersection fraise/brut avant l'arrivée ; l'angle 110° sur ces cylindres échoue aussi. La position terminale seule peut sembler valide, le trajet ne l'est pas.
- À Ø70 et déport de 22 mm, T1 ne passe que 1/7 ; à 30 mm, 5/7. T2 passe 5/7 avec les deux déports. Ø90 donne la même comparaison sur ces sept cas. Les avantages de Ø70 pour la collerette restent à discuter mécaniquement.

### Cas de contre-dépouille distinct

Une pièce fictive de contrôle composée d'un pied Ø20, d'un col Ø14 et d'une collerette Ø30. La face **inférieure de la collerette** a pour normale locale -Z ; à A ≤ 90°, elle n'est pas orientée vers la broche. À A=110°, le point à r=14 mm (proche du bord) possède une approche verticale libre, mais r=12 mm échoue avant le contact avec la fraise. Un échantillonnage de 95 à 110° montre la même distinction sur plusieurs poses ; ces résultats ne démontrent ni l'usinage d'une gorge entière ni la compatibilité avec un outil commercial.

![Position de contrôle sous la collerette](vue-contredepouille.png)

Les tests utilisent des boîtes orientées conservatrices pour tous les corps, même cylindriques. SAT sur 15 axes ; contact tangent non pénétrant autorisé. Les approches verticales sont échantillonnées à environ 1 mm, le contact prévu avec le brut seulement est autorisé à l'arrivée, l'outil reste immobile en XY pendant chaque approche. Les paires de guidage intentionnelles et certaines interfaces internes sont exclues ; voir collision() dans model.js. Les intervalles entre poses, le vrai solide de la fraise, l'enlèvement de matière, le parcours FAO complet, les mors, le montage réel, câbles et protecteurs ne sont pas validés. Une continuité volumique à 0,25 mm ne prouve pas une liaison mécanique.

## 3. Reproduction

```sh
node analyse.js
node export.js
openscad -o maquette.csg maquette.scad
openscad -o inclinee.csg -D 'A=90' -D 'C=45' maquette.scad
# Contrôle du lecteur en DOM minimal + Canvas natif (package optionnel)
# npm install @napi-rs/canvas
node check_viewer.js
```

OpenSCAD a accepté neutre, incliné et collerette (CSG, pas des fichiers de fabrication). Le lecteur a effectivement répondu aux commandes, cas radial, collerette et démo dans un environnement Canvas natif ; la version privée hébergée a été publiée, mais le contrôle navigateur distant a demandé une connexion ChatGPT et n'a pas pu tester la page privée. Le modèle a généré les PNG du dossier. Les CSV compressés sont régénérés par analyse.js.

## 4. Suite prioritaire

1. **Module berceau A + plateau C** : détailler mécanisme de transmission, deux paliers, reprise de charge, frein/verrouillage, passage des câbles, jeu et maintien du brut. Comparer les cotes fonctionnelles à l'assemblage réel. Pas de plateau imprimé déclaré apte à l'usinage sur un dessin.
2. **Module linéaire et portique** : choisir guidages supportés, vis, précharge, attaches et structure réelle ; calculer flèches et rotations relatives pièce/outil à positions extrêmes sous 5/10/20 N hypothétiques, gravité et masse réelle. Revue indépendante, analyse modale, écarts de trajectoire et budget par cote. La cible historique de ±0,05 mm sur pièce finie n'est pas démontrée.
3. **Réduire les collisions** : modèles CAO exacts broche/porte-outil/fraise/bridage ; vérifier dégagements, angles obliques, trajectoires de repli, contraintes autour des mors et contre-dépouilles ; évaluer séparément 3+2 et interpolation sur cinq axes.
4. **Fabrication** : conserver la priorité d'une petite Tronxy X1 (gabarits, supports et pièces spécifiques fractionnables, pas d'ABS imposé). Les exceptions métalliques et composants de sécurité sont à justifier ; les propriétés FDM sont à mesurer ; aucune commande, liste commerciale validée ni fabrication risquée à ce stade. Les bancs de mesure des études antérieures restent réutilisables s'ils sont pertinents pour les nouvelles interfaces.
5. **Matières** : cire et bois en premiers objectifs d'étude, puis laiton pour horlogerie et aluminium pour RC, en fonction de la rigidité mesurée. Titane seulement éventuel et hors premier prototype : aucune capacité annoncée.
6. **Sécurité** : faire revoir par personne qualifiée les retenues, confinement, arrêt indépendant, sécurisation des mouvements Z/A, câblage, maintien de pièce, outil, vitesse et limites. Pas de motorisation ni de coupe avant qualification.

| État | Verdict |
|---|---|
| Modèle cinématique et tests unitaires | PASS numérique |
| Accès cinq faces T1/T2 | PASS géométrique échantillonné |
| Contre-dépouilles | PARTIEL : bord accessible, point plus profond bloqué |
| Toutes les poses et trajectoires | FAIL : interférences existantes, périmètre incomplet |
| Raideur, résistance, jeu, vitesse, fabrication et sécurité | BLOCKED / NOT RUN |
