# Machine simple : un axe d'abord

Machine manuelle, imprimée, qui pourra évoluer. **Dessin et calcul seulement : rien n'a été imprimé, monté ni mesuré.** [Décision](../../decisions/ADR-006-maquette-pla-un-axe.md).

![machine en fraisage](images/fraisage.png)

## Par où commencer
1. [Vérifier la Tronxy](imprimante.md), imprimer la pièce de réglage en PLA.
2. Ouvrir à la main les fiches de la [liste du premier axe](achats/README.md).
3. Imprimer et [monter un axe](guide-axe.md).
4. Faire valider puis passer le [banc de contrôle](banc/README.md).

Tout est repris pas à pas dans la **[check-list](checklist.md)**. État de chaque contrôle : **[PASS / FAIL / BLOCKED / NOT RUN](etat.md)**.

**S'arrêter là** et corriger le dessin avant d'imprimer le reste.

## Le reste, un sujet par fiche
| Sujet | Fiche |
|---|---|
| Quelle matière pour quelle pièce | [materiaux](materiaux.md) |
| Colonne en deux tronçons : raideur, serrage, vibrations | [colonne](colonne.md) |
| Axe Z : double retenue acier, à la main seulement, **à faire relire** | [axe-z](axe-z.md) |
| Bruts Ø25 et Ø30 | [mandrin](mandrin.md) |
| Ce que l'ordinateur vérifie, et ce qu'il ne vérifie pas | [controles](controles.md) |

## Ce qu'il faut savoir
- 21 pièces imprimées, 12 modèles, toutes ≤ 140 mm ([tailles](pieces.csv)). Le même axe trois fois.
- La pièce (0 à 90°) et l'outil (−45 à 45°) s'inclinent **indépendamment**, par crans de 15° ou librement.
- Deux modes dans le dessin : `mode = "fraisage"` ou `"tournage"` (barreau 8 × 8). Tout se règle en tête de [simple.scad](simple.scad) ; STL prêts dans [stl](stl/).
- Calcul : 0,03 à 0,11 mm de flexion sous 5 N, **sans les jeux**. ±0,2 mm n'est **pas démontré**.
- **Aucun moteur, aucune broche qui tourne, aucune coupe avant revue qualifiée.** Pince, axe et bagues sont en acier du commerce, mais leur support est imprimé.
