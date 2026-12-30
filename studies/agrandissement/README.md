# Courses 200 × 200 × 200, avec ou sans cage

**Demande** : garder le dessin de référence, avec 200 mm de course sur X, Y et Z. **Calcul seulement, non relu. Rien n'est dessiné ni mesuré.**

**Réponse** : faisable sur le papier **avec une cage qui guide le haut de la colonne**. Sans cage, la machine devient jusqu'à trois fois plus souple.

## Flexion sous 5 N (µm), 27 positions de X, Y, Z
Valeurs *raide / nominal / souple*. [Tout](resultats.csv), [script](calc.py).

| | Médiane, fraisage | Pire, fraisage | Pire, tournage | Premier mode, au plus bas (Hz) |
|---|---|---|---|---|
| Actuelle (111 × 61 × 102) | 67 / 101 / 229 | 82 / 124 / 282 | 77 / 122 / 287 | 21 / 16 / 10 |
| 200, sans cage | 96 / 143 / 362 | 242 / 347 / 930 | 202 / 296 / 792 | 8 / 7 / 4 |
| **200, avec cage** | 73 / 108 / 255 | 111 / 169 / 416 | 107 / 167 / 425 | 17 / 13 / 8 |
| 200, cage parfaite (borne) | 65 / 94 / 210 | 87 / 122 / 291 | 91 / 135 / 339 | 26 / 21 / 14 |

## La machine agrandie
| | Aujourd'hui | 200 |
|---|---|---|
| Partie libre des tiges X / Y / Z | 200 / 150 / 200 | 280 (tiges d'environ 330) |
| Vis Tr8 | 240 à 300 | environ 400 |
| Colonne | 2 tronçons | 3 tronçons |
| Encombrement approximatif | planche 400 × 420 | planche 450 × 550, hauteur 550 |
| Pièces imprimées nouvelles | | aucune sur les axes ; les pièces de la cage, à dessiner |

**La cage** : un cadre fixé à la planche, qui porte en haut un troisième rail parallèle à Y. Le haut de la colonne y coulisse : il est tenu en X et Z, libre en Y.

## Limites
- **200 mm de course n'est pas une pièce de 200 mm** : le porte-pièce actuel serre un brut de Ø20 (ER32) et le berceau fait 104 mm de large.
- En Y, la colonne ne fait que **reculer** (−10 à +190) : vers l'avant, le guidage Z toucherait le porte-pièce.
- Raideur du rail haut et de la cage **supposée** : 1500 / 800 / 300 N/mm. La cage n'est pas dessinée ; c'est l'objectif à atteindre.
- Sans la planche (sol rigide), pattes hautes de Z placées à 27 mm près.
- **Non fait** : interférences, mobilités, alignement du rail haut (un rail mal parallèle coince l'axe Y), retenue du Z allongée et plus lourde, serrages, résistance, vibration de la vis longue.

`OMP_NUM_THREADS=1 python3 studies/agrandissement/calc.py` (2 min, après les modules de la validation).
