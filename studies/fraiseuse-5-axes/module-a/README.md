# Module A : l'axe de basculement

Étude de module sur la géométrie [r6](../cube-200-r6/README.md) : pivot bas, cube réel de 200, XYZAC. **Calculs et simulations sur hypothèses. Aucune mesure. Aucune fiche Harmonic Drive ouverte. Rien n'est validé ni constructible, et rien n'est intégré à la machine.**

Chiffres : [RESULTATS.md](RESULTATS.md).

## Ce que ça dit

1. **Le jeu et le réducteur dominent.** À 50 N sur le brut de 200 : torsion du réducteur environ 112 µm, mouvement perdu 1′ environ 80 µm, pesanteur 47 µm. Berceau 13 µm, moteur, support et vis environ 3 µm ou moins.
2. **33 Hz aujourd'hui** (éléments finis, brut de 200), au lieu des 35 Hz calculés en r6. 50 Hz n'est franchi qu'avec une raideur non démontrée : un taille 40 au K1 fabricant (51 Hz), deux taille 32 au K1 fabricant (52 Hz), deux taille 40 (52 à 60 Hz). Aux hypothèses basses, seul le double taille 40 passe, de 2 Hz.
3. **Câbles sur secteur et courroie après réducteur : écartés.** Moins raides que la solution actuelle, à cause du faible rapport (câbles) ou de la courroie.
4. Le roulement de sortie du réducteur pèse lourd : le rendre rigide fait passer la flexion A bloqué de 0,53 à 0,30 µm/N. Donnée à obtenir.
5. **Aucune cible de précision n'est atteinte** : à 50 N la flexion seule du meilleur cas (106 µm en 5 axes) dépasse déjà 0,10 mm.

## Défaut découvert dans r4, r5 et r6

Dans leurs éléments finis, le palier gauche est un bloc plein : l'arbre y est soudé et le berceau est tenu des deux côtés. Avec le défaut, un ressort de torsion au réducteur ne change presque rien (64 Hz) ; corrigé, on trouve 33 Hz, cohérent avec le calcul analytique. La torsion de A était ajoutée à part dans ces révisions, mais la « structure côté pièce » y est optimiste (à A bloqué au point testé : 0,48 au lieu de 0,53 µm/N, 74,5 au lieu de 71 Hz). Correction : [commun.py](commun.py). Les résultats historiques n'ont pas été modifiés.

## Deux côtés : ce que ça coûte

- Gain réel : raideur presque doublée et jeu annulable **si** les deux réducteurs sont préchargés l'un contre l'autre (non démontré ; usure, échauffement et accouplement des deux moteurs non étudiés).
- [geometrie.js](geometrie.js) : en reflétant le côté droit, disque en sandwich, la taille 32 n'ajoute aucune collision (boîtes et cylindres, 4 880 poses) ; la taille 40, au diamètre supposé, touche le portique.
- **Non placés** : équilibrage, frein de retenue, passage des câbles, fixations du disque. Ce n'est donc pas encore un module assemblable.
- Un taille 40 seul garde tout le côté gauche libre mais garde son jeu.

## Équilibrage et retenue

- Vérin r6 : 4,9 N·m restants, réglé par brut. Ressort de longueur nulle à ancrage réglable (câble, poulie, ressort) : 2,5 N·m sur le papier, mais environ 460 N et 230 mm d'allongement de ressort (course 88 mm), encombrement non résolu.
- Oubli du réglage ou ressort absent : 24 à 30 N·m. Aucun réglage passif unique ne couvre l'erreur humaine.
- Retenue proposée (non dessinée) : **deux demi-ressorts indépendants** (13,5 N·m si l'un casse), **frein à ressort sur le berceau d'au moins 61 N·m** (deux fois le pire cas, 30,4 N·m : réglage 200 resté avec le brut de 50), amortisseur de chute, goupille de maintenance. 49 N·m suffiraient seulement avec un détrompeur démontré, qui n'est pas conçu. Un frein à manque de courant ne s'enclenche pas seul quand un ressort casse sous tension : il faut une détection. Le frein piste de la r6 (16 N·m) est très insuffisant ; la KEB 05 (50 N·m, fiche ouverte) n'accepte que 30 mm d'alésage ; avec deux entraînements il n'y a plus d'arbre libre pour la monter.
- Z (9,2 kg) : **un** ressort à force constante de 50 N sur deux ne retient pas. Proposé : écrou de sécurité sous l'écrou principal et frein directement sur la vis. Non dessiné.

## Limites signalées par la revue

Marge de 1 à 2 Hz seulement au-dessus de 50 Hz, contacts collés, C = 0, convergence vérifiée sur deux cas. Répétabilité du maillage : le cas actuel à A = −90° a donné 34,9 puis 32,8 Hz d'une exécution à l'autre ; une marge de 2 Hz n'est donc pas significative. Interactions réduites à des raideurs en série. Roulements essayés seulement rigidifiés ×100. Structure « deux côtés » bridée aux joues (2 × taille 40 optimiste de quelques pour cent).

## Recommandation

Ne rien intégrer. La décision dépend de deux nombres qu'aucun calcul ne donnera : **raideur en torsion et mouvement perdu du réducteur réellement acheté**. Banc de mesure : un réducteur taille 32 bloqué en entrée, bras de 300 mm, masses connues, comparateur ; 10 à 40 N·m dans les deux sens. Rien à acheter sans accord et revue qualifiée.

## Reproduire

`python3 structure.py && python3 modes.py && node equilibrage.js && python3 analyse.py && node geometrie.js` (environ 45 min).

## Non fait

Revue qualifiée, plans cotés, maquette, nomenclature chiffrée (rien à dessiner tant que l'architecture n'est pas choisie), précharge, thermique, fatigue, choc en butée, références de ressorts et de frein.
