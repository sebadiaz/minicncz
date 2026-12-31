# MiniCNCZ — Poupées face à face : architecture basse six axes

**Statut : planche initiale d’avant-projet.** La [V2 paramétrique](v2/README.md) contient les premiers contrôles cinématiques et le comparatif de déports, sans validation physique. Direction choisie le 30 décembre 2026, voir [ADR-007](../../decisions/ADR-007-face-a-face.md). Le dessin est explicatif, pas une CAO de fabrication. Aucune mesure, aucun maillage structurel et aucune qualification ne sont établis pour cette nouvelle géométrie.

![Vue de principe et inclinaison du mandrin](schema.png)

[Planche vectorielle SVG](schema.svg) · [générateur du dessin](dessin.py) (Python, NumPy et Matplotlib ; sortie dans le dossier du script). Les volumes de la planche sont symboliques : formes, épaisseurs, paliers, fixations, protections et amplitudes devront être redessinés en CAO paramétrique.

## 1. Intention du mainteneur et alternatives

| Principe étudié dans les échanges | Décision |
|---|---|
| Grande cage à colonne mobile et rail haut | Abandonnée comme direction actuelle (étude [agrandissement](../agrandissement/README.md) conservée, inachevée) |
| Broche verticale fixe, table XYZ et deux berceaux | Non retenu |
| Broche verticale fixe, plateau parallèle à tripode | Non retenu dans sa forme dessinée |
| Banc horizontal et bloc de positionnement opposé | Principe à approfondir |
| Mini-centre de transfert en U, plusieurs postes fixes | Non retenu par le mainteneur pour ce projet |
| **Deux poupées face à face, broche horizontale fixe et plateau mobile motorisé** | Nouvelle référence de conception, pas de validation mécanique |

Objectifs civils : horlogerie et modèle réduit RC. L'utilisateur ne possède pas de CNC ; ne pas supposer qu'il peut usiner une pièce pour construire la machine. Respecter les [contraintes FDM](../../docs/10-impression-fdm.md) et les [règles d'approvisionnement](../../bom/approvisionnement.md).

## 2. Chaîne cinématique et fonction

Repère de projet : X longitudinal, parallèle à la broche fixe ; Y transversal horizontal ; Z vertical. Définir sans ambiguïté les transformations A et B à partir des axes locaux des pivots (les noms illustratifs ne constituent pas une convention ISO). C tourne continûment autour de l'axe propre du mandrin. À la position neutre, les deux broches sont coaxiales.

```
Bâti ── poupée fraisage fixe ── fraise
   └── X ── Y ── Z ── pivot B ── inclinaison A ── C (moteur) ── pièce
```

| Fonction | Principe candidat | Point à prouver |
|---|---|---|
| Bâti | banc bas fermé par traverses, appuis courants accessibles | rigidité relative, ancrages, assemblage |
| Broche de fraisage fixe | support court et rigide, axe horizontal constant | choix réel de broche, faux-rond, chaleur, maintien |
| X / Y | guidages soutenus autant que possible sur leur longueur, chariots larges | rectitude, jeux, course combinée et montage |
| Z | élévateur court, guidé des deux côtés, retenue indépendante | rigidité, charge, sûreté hors énergie |
| A / B | berceau compact à deux pivots, moteur et plateau solidaires de la rotation | débattement, interférences, verrouillage, déport des pivots |
| C | broche porte-pièce avec propre moteur, mandrin métallique qualifié ; rotation pour tourner, indexage et interpolation à étudier | retenue axiale, faux-rond, couple, vitesse admissible, câblage, sécurité |
| Tournage | barreau immobile sur support fixe du banc ; C tourne et la pièce se déplace | accès réel au diamètre, à la face, au voisinage des mors |
| Fraisage | fraise tourne sur broche immobile, pièce se déplace et s'oriente | trajectoires, efforts réels, accessibilité et collisions |

En tournage, pas de rotation simultanée d'un outil de fraisage non utilisé. Les variantes d'interface de barreau doivent garantir une position fixe et qualifiée. Pas de multiplication de postes ni de mécanisme de changement d'outil complexe pour la première maquette.

## 3. Amplitudes souhaitées, et non garanties

- X/Y/Z : cibles de course de 200 mm par axe, à vérifier **dans la zone réellement utilisable**. Le volume balayé de la machine n'est pas le volume usinable d'une pièce.
- A/B : examiner les deux directions jusqu'à ±90° comme objectif de recherche et conserver les positions intermédiaires ; vérifier les configurations combinées, non seulement les angles isolés. Définir l'origine et l'ordre des rotations, les limites réelles et les positions de repli.
- C : objectif de rotation continue 360° et fonction de tournage, avec indexage précis en fraisage. Ne pas confondre l'orientation du mandrin avec la rotation de coupe.
- Vérifier le rang du Jacobien sur le domaine utile et les singularités. Six coordonnées ne prouvent pas six degrés indépendants ni six axes simultanés réalisables. Traiter les câbles, les fixations, les outils, le moteur C, la pièce brute et les protections comme des solides dans le modèle.
- Priorité : maximiser le **volume usinable**, pas seulement les courses nominales. Rechercher une géométrie de berceau qui minimise porte-à-faux et collision du moteur avec banc, fraiseuse et protections.

Exemple de sensibilité géométrique : à 30 mm d'un pivot, 0,1° représente environ 52 µm de déplacement tangent ; à 80 mm, environ 140 µm. Il faut donc minimiser le déport, mais la configuration réelle et le budget par cote gouvernent l'exigence. La cible historique ±0,05 mm sur les cotes fonctionnelles finies reste un objectif ultérieur, distinct des tolérances de positionnement de chaque axe. Les jalons intermédiaires restent à définir/valider.

## 4. Travail ordonné à confier à Claude Code

1. **Cinématique** : établir matrice de transformations homogènes, mobilités, limites et plan paramétrique. Générer une animation des translations séparées puis combinées, inclinaisons et rotation C ; identifier tout appui involontairement flottant.
2. **Volume de travail** : établir cas aux limites, poses de repli et trajectoires complètes (entrée/retrait, changement de mode, repositionnement, accès outil). Mesurer les courses réellement libres sous charge géométrique, et calculer la carte du domaine accessible pour les pièces témoins [T1/T2](../../docs/11-pieces-temoins.md) en tournage et fraisage. Inclure les deux caps de chaque alésage si accessibles.
3. **Comparaison mécanique** : conserver les données anciennes ; comparer le même axe testable, guidages soutenus et compacité du porte-pièce. Éléments finis et modèles réduits : vrais contacts, jeux, précharges, fixations, gravité et charges hypothétiques 5/10/20 N dans les trois directions, aux extrêmes de course. Calculer déformation et rotation relatives outil/pièce, contraintes, réactions, convergences ; vérifier par calcul indépendant. Le rapport doit séparer effort supposé de l'effort réellement nécessaire à l'opération.
4. **Dynamique et tolérances** : analyse modale, influence du fluage, de l'anisotropie, du serrage et de la température. Construire un budget d'erreur par cote (diamètre, longueur, alésage, méplat, angle) ; jeu maximal par paire et dispersion, pas seulement moyenne. Un terme non renseigné est BLOCKED, jamais PASS.
5. **Fabrication** : découper modules indépendants, mesurer envelope réelle de la Tronxy X1 avant travaux ; maquette PLA non motorisée après vérification de l'imprimante. Proportion imprimable justifiée par références uniques et volume, composants standard pour exceptions critiques. Liste par module (Amazon expédié par Amazon / Castorama direct), avec références, prix, lots, cotes et preuve de compatibilité lorsque réellement vérifiés. Ne pas confondre l'ancienne nomenclature d'un axe avec un panier de cette architecture.
6. **Sécurité** : faire revoir tenue pièce, vitesse et organes tournants, protections, retenue Z, arrêt d'urgence, modes et pertes d'énergie. Ne jamais considérer un dessin et un calcul seuls comme qualification. Le contrôle de l'ancienne imprimante doit être non invasif : pas de débranchement de sonde de température ni chauffe si protection non confirmée.
7. **Livrables** : fichiers CAO paramétriques et vues éclatées, simulation et animation, matrice des scénarios, CSV bruts, revue contradictoire, nomenclature et critères PASS/FAIL/BLOCKED/NOT RUN. Tests rapides par module, intégration et global ; conserver les hypothèses, les sources et les résultats antérieurs. Revoir avant tout engagement physique.

## 5. État de validation

| Contrôle | Statut |
|---|---|
| Choix de principe de broche fixe horizontale et pièce mobile | CONVENU |
| Dessin conceptuel et vues | LIVRÉ, non dimensionnant |
| Mobilités et transformations | NOT RUN |
| Enveloppe usinable et trajectoires combinées | NOT RUN |
| Raideur, vibration, résistance, jeu et précision de la nouvelle géométrie | NOT RUN |
| Nomenclature et compatibilité commerciale | NOT RUN |
| Impression, montage, mesure | NOT RUN |
| Sécurité, motorisation, rotation et usinage | BLOCKED : revue qualifiée requise |

Les études [machine simple](../validation-mecanique-simple/README.md), [agrandissement](../agrandissement/README.md), [comparaison équitable](../comparaison-equitable/README.md) et L10 restent des références historiques. Aucun résultat de ces études, ni leurs sous-totaux d'achats, ne constitue une performance ou un coût de cette architecture.

## 6. Références externes (inspiration seulement)

- [EP1618987B1](https://patents.google.com/patent/EP1618987B1/en) : machine horizontale à broche fixe et porte-pièce mobile (architecture en U non retenue ici).
- [EP2310166A1](https://patents.google.com/patent/EP2310166A1/en) : plusieurs postes fixes ; piste étudiée puis écartée pour la version présente.
- [Russo et al. (2024), DOI 10.1016/j.ijmachtools.2024.104118](https://doi.org/10.1016/j.ijmachtools.2024.104118) : comparaison des cinématiques parallèles et hybrides, calibration, rigidité et domaine de travail.
