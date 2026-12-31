# Banc de contrôle de l'axe manuel

**À faire valider par une personne qualifiée avant exécution. Rien n'a été mesuré.** Aucun moteur, aucune coupe, 2 kg suspendus au plus.

Validation avant exécution : nom ____________ date ________ réserves ____________________

## Il faut
Comparateur 0,01 mm, support magnétique, plaque d'acier plate, équerre à 90°, balance, bouteille d'eau, ficelle, deux serre-joints, un plat acier ou alu
de 200 × 30 × 5 à 10 mm percé de deux trous Ø8,5 à 30 mm d'écart, 2 vis M8×50. Références : [liste de courses](../achats/README.md).

## Avant
1. Axe vissé sur sa planche, planche serrée à une table qui ne bouge pas. Lunettes. Rien sous la charge, pas de pied dessous.
2. Noter température, matière, réglages d'impression et version du dessin (`git log -1 --format=%h`).
3. Attendre 24 h après serrage (le plastique se détend), resserrer une fois.
4. **Contrôler le comparateur** : toucher 10 fois un point fixe. Si l'écart dépasse 10 µm, corriger le support avant de continuer.

![les cinq montages](../images/banc.svg)

**Charge :** bouteille accrochée à **50 mm au plus** au-dessus d'un bac, posée et retirée à deux mains. **Perçage du plat :** le brider, avant-trou de 3 mm, pas de gants ni manches larges.

**À noter aussi**, sans seuil : jeu en long de la vis (comparateur au bout) ; trait de peinture entre chaque bague et la vis, intact à la fin ou non ; la molette tourne-t-elle au doigt ?

## Mesures : remplir [fiche.csv](fiche.csv), en µm. Position 0 = chariot contre le bout moteur, puis 1 tour = 2 mm
| Essai | Geste | Résultat |
|---|---|---|
| jeu | palpeur contre la face avant du chariot. Arriver à 20, 58 et 97 mm **en tournant dans un sens**, lire ; dépasser de 4 mm, revenir au même repère de molette, lire ; 5 fois | **pire** écart entre les deux sens, sans moyenne ; et dispersion des 5 écarts |
| répétabilité | reculer de 10 mm, revenir à 58 mm par le même sens, 10 fois | étendue |
| déplacement | comparateur contre le chariot, à 10, 50 et 90 mm : avancer d'exactement 1, 2, 3 puis 4 tours, **toujours dans le même sens**, lire à chaque tour | écart à 2 mm par tour |
| rectitude | équerre posée à plat, grand bord le long de la course ; palper ce bord tous les 10 mm | écart à la droite. Contient le défaut de l'équerre |
| équerrage | comparateur **porté par le chariot**, contre le bord dressé de l'équerre, à 0 et 60 mm ; **retourner l'équerre**, recommencer | défaut de l'axe, celui de l'équerre s'annule |
| rigidité | plat vissé en travers du chariot, charge suspendue à 100 mm de l'axe : 0, 0,5, 1, 2, 1, 0,5, 0 kg ; palper le bord du chariot ; 3 fois | flèche à 2 kg, et retour à zéro |

Équerrage : sur un seul axe, on contrôle la face du chariot par rapport à la course. L'équerrage X/Y/Z demande les trois axes.

## Résultat
`python3 banc/analyse.py banc/fiche.csv` donne PASS, FAIL ou INDÉTERMINÉ. Seuils **proposés**, pour décider si l'on imprime la suite : jeu 50 (pire des 15 paires), dispersion du jeu 50, répétabilité 50, déplacement 50, rectitude 100,
équerrage 100 (pour 100 mm), rigidité 60, retour 20 µm. Le [calcul](../../../studies/validation-mecanique-simple/README.md) attend 20 à 100 µm en rigidité à 2 kg, 30 avec les hypothèses nominales : un comparateur à 10 µm dit « bon ou mauvais », pas la valeur exacte.
**Un PASS ne démontre ni ±0,2 mm sur une pièce, ni l'aptitude à usiner.**

| Défaut trouvé | Première correction |
|---|---|
| jeu | ressort plus fort, second écrou qui coince dans ses guides |
| jeu qui varie le long de la course | vis tordue ou bouts mal alignés : desserrer un bout, faire coulisser, resserrer |
| déplacement faux, toujours du même rapport | mauvaise vis : avance 8 au lieu de 2, ou filets multiples |
| déplacement faux, variable | vis tordue, molette qui glisse |
| rigidité faible, retour lent | serrer les 4 M4 des douilles, plus de parois, puis une autre matière |
| équerrage | cale sous un bout |
