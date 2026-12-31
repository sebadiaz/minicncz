# Couples, équilibrage, perte d'énergie

31-12-2026. [calc/transmissions.js](calc/transmissions.js) → [transmissions.json](resultats/transmissions.json). Masses par densités ; rendement 0,65 et couple moteur à 1 000 tr/min **supposés**.

## Axe A (disponible 29,3 N·m à 10 tr/min ; limite fixée : 50 %)
| Brut | gravité max | sans rappel | rappel unique 155 N | rappel réglé |
|---|---:|---:|---:|---:|
| 50 | 3,6 N·m | 36 % | 72 % | 36 % (sans) |
| 100 | 1,2 N·m | 35 % | 72 % | 35 % (sans) |
| 200 | 24,4 N·m | 138 % | 104 % | environ 68 % (335 N) |

- **Un seul rappel ne convient pas à toutes les tailles** : il surcompense les petits bruts. Il faut l'accrocher et le régler selon la masse, avec le risque d'erreur que cela crée.
- Même réglé, le brut de 200 dépasse le critère : la coupe à 50 N à 274 mm de l'axe vaut à elle seule 14 N·m. En r4 le bras était de 173 mm.
- Axe C : au plus 20 % du disponible.

## Perte d'énergie
- Le centre de gravité est **65 mm au-dessus** de l'axe avec le brut de 200 : équilibre instable.
- Le frein moteur, à travers le réducteur 100:1, tient 200 N·m pour 24 : suffisant **s'il serre et si le réducteur ne casse pas** ; non mesuré.
- Sans frein et sans rappel, le plateau bascule jusqu'en butée. Les butées ne sont pas dimensionnées pour ce choc.
- Il manque une seconde retenue indépendante (goupille d'indexation, frein sur le disque à manque de courant). Détail : [SAFETY](SAFETY.md).
