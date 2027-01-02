# Défauts ouverts (revues indépendantes du 2027-01-02 : FAIL)

Deux relectures (calculs et sécurité ; montage). La seconde passe après corrections **n'a pas été faite**.

## Corrigés, non relus
- Chariot X sans guidage avant-arrière ; coulant Z sans guidage latéral : galets ajoutés, test à ±1 mm.
- Vis sans butée axiale, M10 dans des roulements d'alésage 8 : roulements 6000 et deux écrous d'arrêt.
- Paliers de vis X sans appui sur les poutres : recouvrement de 14 mm.
- Flexion des poutres X absente du calcul de rigidité.

## Bloquants ouverts
1. Chariot X immontable : vis à x = ±34 au travers de la vis X ; têtes et écrous sous les cages Z sans lamage ; vis de cage sans écrou.
2. Bloc écrou Y : écrous M10 impossibles à insérer.
3. Plateau : têtes de vis sans lamage entre platine et plateau ; vis de serrage de C sous un brut de 200.
4. Blocage de A et haubans : ni œil, ni chape, ni axe ; la longueur de bielle varie d'environ 60 à 180 mm.
5. Aucune retenue indépendante de A ni de Z ; aucune butée de fin de course.
6. Axes de galets M8 sans place pour écrous ni entretoises ; galets bas Y en porte-à-faux.
7. Rails Y non fixés aux lattes.
8. Pivots A trop courts pour leurs écrous ; écrou du pivot C dans le brut ; roulement C non retenu.

## Limites des contrôles
`verif.py` ne modélise ni têtes ni écrous (sauf arrêts de vis), ne vérifie ni insertion ni filetage, et n'échantillonne que des poses. À ajouter : axes de vis contre pièces, fin de chaque vis, balayage d'insertion, enveloppes de clés.

## Non dessiné
Supports de moteurs, carter, aspiration, chaîne électrique, V3.
