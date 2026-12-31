# Face à face V2 — maquette volumique et étude d'accès

**Étude historique : direction rejetée le 31-12-2026. Reprendre [la fraiseuse conventionnelle XYZAC](../../fraiseuse-5-axes/README.md).**

**Avant-projet non constructible. Ne pas imprimer, commander, motoriser ni usiner sur cette base.** Le dessin précédent reste conservé et le brouillon Claude 88a111f n'est pas écrasé.

## Pourquoi reprendre la disposition

Le brouillon Claude empilait les axes et avait la pointe de fraise à 452 mm. Le modèle V2 reste un banc horizontal, avec poupée de fraisage entièrement fixe et pièce mobile. La hauteur de pointe est de 315 mm (137 mm plus bas, environ 30 %). Ce chiffre est une comparaison d'encombrement uniquement, pas de raideur. Une colonne haute de 380 mm environ subsiste derrière le porte-pièce à cause du moteur Z ; elle n'est pas un portique mobile de broche. Le banc est une enveloppe 680 × 540 mm, hors dégagements, protections, câbles et certains dépassements de chariots.

- X : deux rails modèles supportés sur le banc. Y : deux guides transversaux sur le chariot X. Z : deux montants latéraux chacun avec deux guides et patins, entretoises, vis centrale et noix, tablier ouvert avec bras. Les transmissions sont des enveloppes ; vis, écrous et moteurs sont représentés, mais aucune dimension de composant n'est validée.
- B : rotation autour de la verticale, A : bascule autour du Y local, sur deux tourillons, C : rotation longitudinale propre au mandrin. Le moteur C suit A et B, **pas** la rotation C. Le corps C est raccordé au berceau par les arbres A modélisés.
- Deux modes d'usinage envisagés : fraise fixe en position / outil tournant ; ou fraise retirée et broche arrêtée, barreau fixe à côté de la poupée. Pour ce mode, la pièce tourne et se déplace en X/Y/Z. L'outil de tournage n'est pas qualifié.
- Hypothèse de course 200 mm sur chacun des trois axes linéaires, A/B de -90° à +90°, C 360°. Les limites réellement sûres et utilisables restent à fixer. A = ±90° rend les axes B et C colinéaires : perte de rang, pas six mobilités d'orientation indépendantes en ces poses. En position indexée on peut néanmoins utiliser un angle fixe, sous réserve d'une validation ultérieure des verrouillages et de la commande.
- Pièce : le cylindre réel est remplacé par une boîte englobante de Ø25 × 15 (T1) ou Ø30 × 25 (T2) **en longueur exposée hypothétique**, sans mors ni engagement validés. Ce ne sont pas des dimensions de brut/serrage. Les boîtes sont volontairement simples et ne représentent pas des pièces imprimables sur la Tronxy X1.

### Modèle et vues

![Vue neutre](vue-neutre.png)
![Bascule](vue-inclinee.png)
![Tournage](vue-tournage.png)

[Maquette HTML autonome](maquette.html) à télécharger et ouvrir localement : curseurs des six coordonnées, déport du porte-pièce, deux pièces témoins et deux modes de travail, vues de côté/de dessus, rotation de caméra, alerte de collision. [OpenSCAD paramétrique](maquette.scad) : mêmes volumes, mêmes transformations, paramètres X/Y/Z/A/B/C, mode et déport. Aucun STL de fabrication n'est livré.

## Déport du pivot : correction ciblée, pas de refonte totale

Le premier modèle sans déport échoue sur les accès radiaux via B à ±90° : une joue du berceau et son tourillon viennent devant la broche. Déplacer en avant le corps C *par rapport à son propre pivot A*, sans déplacer l'axe des tourillons, dégage l'accès ; le corps reste raccordé aux arbres. La comparaison couvre 0, 20, 25, 30, 35, 40 et 45 mm. Les variantes 25 mm et 45 mm restent des hypothèses : il faut arbitrer accès, bras de levier et rigidité. Le modèle nominal retient 25 mm pour explorer les accès avec moins de déport, 45 mm pour explorer les deux sens de B. C permet d'indexer la pièce pour présenter successivement ses différentes faces ; ce n'est pas une preuve de tenue du mandrin.

## Reproduction et statut

Sources : model.js (transformations et contrôle des volumes), analyse.js (grille), compare_offsets.js (comparatif), operations.js (cas fonctionnels), structure.py (sensibilité), export.js (OpenSCAD/HTML), viewer-template.html, check_viewer.js. Sous Node.js : 

```sh
node analyse.js
node compare_offsets.js
node operations.js
python3 structure.py
node export.js
openscad -o maquette.csg maquette.scad
# Rendu de contrôle Canvas facultatif : npm install @napi-rs/canvas
node check_viewer.js
```

OpenSCAD a accepté le modèle neutre, incliné et en tournage (export CSG, pas un calcul mécanique). Le modèle et le lecteur ont passé les tests de transformations, de séparation de boîtes SAT, de contact non pénétrant, d'inversion de point, de collision volontaire, de continuité volumique à quatre poses et de singularité. La logique des commandes du lecteur a été testée avec un DOM minimal et un Canvas natif (1000 et 390 px), pas dans un navigateur complet : Chromium local se lançait sans son binaire. Les PNG proviennent du même modèle. Les scripts ne nécessitent aucun réseau à l'exécution à l'exception de l'installation facultative du package de rendu.

Les CSV volumineux sont archivés sous forme .csv.gz (gzip -d) ; les scripts les régénèrent en clair. Les résultats unitaires, la synthèse, les opérations et le comparatif de déports sont disponibles directement dans ce dossier.

## Méthode et limites des contrôles

- Grille pose : 5 positions X, 3 Y, 5 Z, 7 A, 7 B, 3 C. A et B sont dans {-90,-60,-30,0,30,60,90}. Chaque paire d'enveloppes contrôlée est testée par le théorème des axes séparateurs (axes de chacune des deux boîtes et 9 produits vectoriels). Une intersection signalée interdit la pose du modèle ; l'absence de signalement ne constitue pas un certificat de sécurité.
- Cas d'accès : point de face et de diamètre, inversions XYZ exactes, 49 couples A/B et quatre indices C. Approche rectiligne suivant X depuis X=60 mm, par 13 poses échantillonnées ; l'orientation est constante. Les déplacements vers cette position de repli, les intervalles entre échantillons, les orientations de normale hors cas orientés, les mors, la profondeur des alésages/méplats, les outils réels, la géométrie cylindrique exacte et les protecteurs ne sont **pas** vérifiés.
- Paires contrôlées : tête mobile / broche et support fixes / bâti / châssis Y-Z, tête mobile / fraise hors contact pièce, corps mobile A-C / berceau B, X-Y-Z / station fixe, tablier Z / montants et traverses. Des paires de guidage intentionnellement emboîtées sont exclues ; collisions internes exhaustives, vis, moteurs, jeux, assemblage des roulements, fixations, câbles et contacts sous charge restent à modéliser. Le contact géométrique entre volumes est testé à 0,2 mm pour rechercher des organes isolés ; cela ne prouve aucune transmission d'effort.
- Cas orientés : face, accès radial B ou A, oblique à 45° ; voir operations.json. Pour tournage : 3 stations axiales, 24 indices C chacune, orientation A=B=0, barreau représenté fixe. Contact outil/pièce est intentionnel et exclu ; coupe, avance, profondeur, tenue, puissance et même engagement dans les mors ne sont pas établis. Ce sont 72 positions discrètes, pas une rotation motorisée validée.
- Calcul analytique : deux montants Z idéalisés, en parallèle, et poupée fixe en série, sections rectangulaires pleines fictives. Pour chaque branche : compliance = (L³/3 + e L² + e² L)/(n E I). L et e sont des bras de levier du modèle, E une plage de sensibilité **non associée à un matériau identifié**. Les déformations de guidages, tablier, berceau, pivot, mandrin, jeu, torsion due au déport, ancrages, anisotropie, vibrations et fluage ne sont pas représentés. 90 cas. Le résultat ne prédit pas la rigidité effective de la machine, cela indique où poursuivre le calcul.

## Résultats numériques exécutés (30-12-2026)

**17 tests de logique réussis**. Grille nominale  déport 25 mm  portée hypothétique de fraise 25 mm  T1 : 11 025 poses  **9 635 sans intersection détectée**  1 390 avec intersection. Ce taux est un taux de poses de la grille  non un volume usinable.

| Déport A-C (mm) | T1, approches /392 | T2, approches /392 | Radial B=-90° (T1/T2) | Radial B=+90° (T1/T2) |
|---:|---:|---:|---|---|
| 0 | 136 | 158 | non/non | non/non |
| 20 | 151 | 207 | non/oui | non/non |
| 25 | 154 | 208 | oui/oui | non/non |
| 30 | 155 | 215 | oui/oui | non/non |
| 35 | 158 | 213 | oui/oui | non/non |
| 40 | 164 | 214 | oui/oui | non/oui |
| 45 | 161 | 197 | oui/oui | oui/oui |

Le déport 25 mm débloque B=-90° sur les deux pièces sans singularité A. Celui de 45 mm débloque les deux directions mais ne maximise pas le nombre total de poses : 40 mm offre davantage d’approches sur cette grille. Il n’existe pas un seul meilleur déport sans définir les opérations prioritaires. À 0,1° de rotation parasite, le déplacement tangentiel calculé sur le seul bras axial de T2 passe d’environ 64 µm (déport 0) à 107 µm (25) et 142 µm (45). Aucun de ces chiffres n’est une mesure de jeu.

| Portée supposée fraise (mm) | T1 (déport 25) | T2 (déport 25) |
|---:|---:|---:|
| 15 | 84/392 | 73/392 |
| 25 | 154/392 | 208/392 |
| 35 | 237/392 | 247/392 |

Allonger la fraise améliore la géométrie mais peut aggraver la flexion ; ne pas choisir la portée sur ce seul tableau. Tournage : 72/72 poses de contrôle par pièce à la portée nominale, en mode barreau fixe et sur trois stations (intersection seule). Entrée d’alésage et deux angles obliques passent également les contrôles d’approche pour T1/T2. Le perçage radial via A=±90° est géométriquement accessible mais singulier ; préférer étudier la variante B=-90° avec A=0.

### Sensibilité mécanique séparée

Pour Z haut et effort Y de 5 N, sur les deux structures pleines idéalisées (sans liaisons), la somme des flèches calculées est 181 µm pour E effectif hypothétique 1 GPa, 60 µm pour 3 GPa, 18 µm pour 10 GPa, 2,6 µm pour 70 GPa. Ces chiffres sont des scénarios, pas des propriétés de PLA, aluminium ou acier ni un résultat EF. Les autres liaisons en série peuvent dominer ; la rigidité complète demeure BLOCKED.

| Contrôle | Statut |
|---|---|
| Transformations, SAT, continuité volumique contrôlée | PASS (simulation) |
| Toutes orientations et approches nominales | FAIL, restrictions explicites |
| Accès radial B=-90° à déport 25 | PASS (point et chemin discret) |
| Montage, tenue, budgets de cote et structure réelle | BLOCKED |
| EF complet, modes, mesures, sécurité | NOT RUN / BLOCKED |

## Priorités suivantes (sans achats)

1. Construire le module A/B/C en CAO d'interfaces détaillée, avec deux variantes 25 et 45 mm et un modèle mécanique indépendant. Comparer les erreurs angulaires et la flèche sous charges aux limites, corriger la joue/moteur qui reste devant l'outil. Ne pas rallonger arbitrairement la fraise pour gagner tous les accès.
2. Choisir la section réelle des deux montants Z, modéliser guidages, appuis, vis, fixation, déformation du tablier, gravité et retenue hors énergie. Refaire le budget relatif outil/pièce aux extrêmes, 5/10/20 N hypothétiques, puis modes de vibration et validation qualifiée. Une flèche cible de 15 µm à 5 N nécessite au minimum 333 N/mm pour la chaîne relative entière (hors budget des autres erreurs) ; aucun seuil n'est démontré.
3. Détail CAO et contrôle d'assemblabilité de chaque module : enveloppe de la Tronxy réelle mesurée, pièces spécifiques fractionnées, PLA pour maquette non motorisée après vérification, pas d'ABS imposé, composants critiques achetés uniquement après preuve de compatibilité. Nomenclature et prix Amazon/Castorama à renseigner, ne pas recycler les prix des autres variantes.
4. Mettre au point un banc manuel indépendant pour chaque axe puis le berceau ; validation qualifiée de la tenue, pertes d'énergie, protections et arrêt d'urgence avant toute opération motorisée. Aucun plan, aucune liste d'achat ni cible de précision ±0,05 mm ne sont validés ici.

