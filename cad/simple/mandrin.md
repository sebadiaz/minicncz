# Tenir des bruts de Ø25 et Ø30

L'ER32 s'arrête à Ø20. L'interface qui évolue est **l'axe acier dans les deux roulements** ; le corps imprimé ne retient jamais la pièce. Changer `serrage` dans `simple.scad` :

| `serrage` | Brut | Roulements | Dans le dessin | État |
|---|---|---|---|---|
| `ER32` | ≤ Ø20 | 6004 | toutes les courses balayées | défaut |
| `ER40`, queue Ø25 | ≤ Ø26 : **Ø25** | 6005 (25 × 47 × 12) | balayé : simples mouvements libres | possible, `corps_broche` à réimprimer |
| `mandrin50`, axe Ø20 | Ø25 et **Ø30 à confirmer** par la plage des mors | 6004 | balayé : simples mouvements libres | **piste retenue** |
| `mandrin80`, axe Ø20 | Ø25, Ø30 | 6004 | touche l'outil dès que la pièce se redresse | **écarté** sur cette taille de machine |

Règles pour le mandrin : corps et mors acier du commerce, vitesse maximale gravée ou documentée, flasque acier vissé par toutes ses vis, axe acier d'un seul tenant, écrou de retenue **et**
bague derrière. Jamais de flasque imprimé ni de collage.

Encombrements du dessin = **hypothèses** (Ø50 × 54 avec flasque, Ø80 × 62) : les remplacer par la fiche du mandrin choisi, puis relancer les contrôles. Mandrin, axe et flasque ne sont
ni choisis ni qualifiés : c'est le point le plus important à faire relire avant toute rotation.
