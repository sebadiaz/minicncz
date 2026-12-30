# Tenir les pièces témoins Ø25 et Ø30

**Conclusion : le mandrin Ø50 n'est PAS confirmé.** Aucun axe Ø20 du commerce portant directement un petit mandrin n'a été trouvé. Le montage dessiné avant, avec flasque sur axe d'un seul
tenant, demandait une pièce tournée spéciale : **abandonné**. Détail des recherches : [mandrin-recherche.csv](achats/mandrin-recherche.csv), extraits de recherche seulement, aucune fiche ouverte.

| Solution | T1 laiton Ø25 | T2 alu Ø30 | Pièces | État |
|---|---|---|---|---|
| **A. Pince ER32 + arbre à vis** | oui, par l'alésage Ø6 | oui, par l'alésage Ø8 | standard | **solution proposée**, à essayer à la main |
| B. Pince ER40, queue Ø25 | oui | non : pinces limitées à 26 | porte-pince C25-ER40-100 trouvé | possible pour T1 ; `corps_broche` à réimprimer, 6005 |
| C. Mandrin Ø50 M14x1 sur queue Ø16 dans la pince ER32 | probable | probable | mandrin et queue du commerce | **non confirmé** : plages contradictoires, vitesse inconnue |
| D. Sherline 63,5 mm et son arbre | 2 à 30 mors directs | juste à la limite | même fabricant, prévus ensemble | mieux documenté, mais trop gros pour ce dessin |

## Solution A, sans mandrin
Percer le brut d'avance, hors machine : Ø6 pour T1, Ø8 pour T2. L'enfiler sur une **vis M6 ou M8 à tige lisse**, le serrer entre rondelles et écrou ; la tige de la vis est serrée dans la pince ER32.
Tout le tour et une face restent libres. Limites : **l'alésage n'est pas fait sur la machine**, la précision dépend du jeu entre vis et trou, et la face côté écrou reste cachée au centre.
Un perçage radial jusqu'à l'alésage toucherait la vis : l'arrêter avant.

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
Sur la solution A, l'écrou peut aussi se desserrer. À la main, tout cela convient pour vérifier les positions.
