# Tenir les pièces témoins Ø25 et Ø30

**Conclusion : le mandrin Ø50 n'est PAS confirmé.** Aucun axe Ø20 du commerce portant directement un petit mandrin n'a été trouvé. Le montage dessiné avant, avec flasque sur axe d'un seul
tenant, demandait une pièce tournée spéciale : **abandonné**. Détail des recherches : [mandrin-recherche.csv](achats/mandrin-recherche.csv), extraits de recherche seulement, aucune fiche ouverte.

| Solution | T1 laiton Ø25 | T2 alu Ø30 | Pièces | État |
|---|---|---|---|---|
| **A. Pince ER32 + vis** | oui, par l'alésage Ø6 | oui, par l'alésage Ø8 | standard | **dessinée**, à essayer à la main |
| B. Pince ER40, queue Ø25 | oui | non : pinces limitées à 26 | porte-pince C25-ER40-100 trouvé | possible pour T1 ; `corps_broche` à réimprimer, 6005 |
| C. Mandrin Ø50 M14x1 sur queue Ø16 dans la pince ER32 | probable | probable | mandrin et queue du commerce | **non confirmé** : plages contradictoires, vitesse inconnue |
| D. Sherline 63,5 mm et son arbre | 2 à 30 mors directs | juste à la limite | même fabricant, prévus ensemble | mieux documenté, mais trop gros pour ce dessin |

## Solution A : le montage sur vis
![vue éclatée, T2](images/arbre_vis.png)
![en place, en tournage](images/arbre_vis_monte.png)

De gauche à droite : pince ER32, vis sans tête, entretoise, brut déjà percé, rondelle, écrou à frein. Dans [simple.scad](simple.scad) : `serrage = "arbreT1"` ou `"arbreT2"`.

| | T1, laiton Ø25 × 15 | T2, alu Ø30 × 25 |
|---|---|---|
| perçage d'avance | Ø6 | Ø8 |
| vis à **filetage partiel** | M6 × 80, 62 mm lisses, 18 filetés | M8 × 100, 78 lisses, 22 filetés |
| pince | ER32 de 6 | ER32 de 8 |
| sort de la pince | 39 mm | 52 mm |
| dans la pince | 41 mm | 48 mm |
| entretoise acier, 8 mm de long | Ø6 intérieur, Ø ≤ 14 | bague d'arrêt Ø8, comme sur l'axe |

0. **Mesurer la place derrière la pince** : la vis y entre de 41 à 48 mm, une pince fait environ 40. Raccourcir la vis si elle touche le fond, en gardant la pince pleine sur toute sa longueur.
1. Scier la tête, ébavurer. **Mesurer la partie lisse : 5,90 à 6,00 ou 7,90 à 8,00.** Plus petit : refuser, le brut serait décentré.
2. Serrer la partie lisse dans la pince, entretoise contre la face de la pince.
3. Enfiler le brut : il porte sur la partie lisse, le filet ne commence que 2 mm avant sa face. Rondelle, écrou à frein, serrer d'environ 0,5 N·m **en plus** de l'effort qu'il faut déjà pour tourner l'écrou : le nylon freine et fait croire que c'est serré.
4. **Ne plus desserrer** entre le tournage du diamètre et celui de l'épaulement : c'est ce qui les garde coaxiaux.

Calcul ([raideur.py](raideur.py)) : flexion 2 µm sous 5 N ; l'écrou entraîne 0,28 à 0,37 N·m pour 0,07 demandé. **Le défaut dominant est le jeu vis-trou** : 0,1 mm de jeu décentre l'alésage de 0,05 mm,
toute la tolérance. Prendre alors une **vis épaulée rectifiée** (ISO 7379), Ø6 à bout M5 ou Ø8 à bout M6 : même montage, meilleure portée.

**Accès vérifié sur ordinateur** : tournage de 0 à 15 mm sur T1 et de 0 à 25 mm sur T2, donc toute la longueur, avec les deux sens du porte-barreau. Fraisage des méplats de T2 possible outil à 0, −15, −30, −45°.
**Impossible ainsi :** dresser le centre des faces (caché par l'entretoise et la rondelle) ; percer l'alésage ; percer radialement jusqu'au bout, la vis est derrière : s'arrêter 1 mm avant et finir hors machine.

## Porte-pince ER32
Référence vue : **C20-ER32-100**, queue Ø20 × 100, tête Ø50 × 54 ([Accu](https://www.accu.co.uk/straight-shank-er-collet-chucks/457678-C20-ER32-100),
[CTC Tools](https://www.ctctools.biz/er32-20mm-x-100mm-straight-shank-collet-chuck-a78/), lus en extrait). Ces vendeurs ne sont **pas admis** (Castorama ou Amazon) :
chercher « C20 ER32 100L » sur Amazon et vérifier queue **20** (beaucoup sont en 32). La tête réelle est 10 mm plus longue que dans l'ancien dessin ; le modèle est corrigé.
C25-ER40-100 : [Accu](https://www.accu.co.uk/straight-shank-er-collet-chucks/457693-C25-ER40-100), même réserve.

## Si le mandrin est retenu un jour (solution C)
- Il ressort 45 mm plus loin : revisser l'axe X 45 mm plus loin sur la planche. Aucune pièce imprimée ne change.
- Tournage atteint ; **perçage en bout impossible**, fraisage très réduit. Voir [controles](controles.md).
- Un mandrin vissé **se dévisse** si la broche freine ou tourne à l'envers. Pas de rotation sans vitesse maximale écrite par le fabricant et verrouillage.

À lire sur la fiche : plage **mors directs** et mors retournés séparément, filetage, vitesse maximale, longueur, appui sur épaulement.

## Retenue de la pièce : revue de l'agent sécurité
**Aucune rotation permise.** Dans le dessin, l'axe n'est empêché de sortir vers l'avant que par le frottement d'**une bague fendue**, et les roulements s'appuient sur du plastique.
La poulie est imprimée. Avant toute rotation : retenue positive de l'axe, vitesse maximale écrite pour chaque organe, poulie non imprimée ou justifiée, carter verrouillé, revue qualifiée.
Sur la solution A, la vis n'est tenue que par le serrage de la pince. Avant toute rotation, il faudra une retenue positive : tête gardée derrière la pince, si la place existe ; l'écrou à frein limite le desserrage, il ne le supprime pas. À la main, tout cela convient pour vérifier les positions.
