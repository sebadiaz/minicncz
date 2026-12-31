# Cinématique : pivot bas

31-12-2026. [calc/pivot.js](calc/pivot.js), [calc/hauteurs.js](calc/hauteurs.js), [calc/variantes.sh](calc/variantes.sh). Calculs géométriques sur boîtes et cylindres, aucune mesure.

XYZ sur l'outil (broche verticale), A horizontal (axe X), C sur A, 360°. A : ±110° conservés. `d` = profondeur de l'axe A sous le dessus du plateau.

## Deux architectures
- **Paliers latéraux bas** (retenue) : joues à x = ±170, hors du plateau ; `d` libre.
- **Berceau compact sous le plateau** : à ±110° le plateau passe sous l'axe et balaie les colonnes des paliers. Elles doivent donc rester hors de son rayon (joues ±124, pas moins), et `d` ≥ 105 mm à cause du réducteur Ø142. Le gain de largeur est faible et tout le reste se dégrade.

## Hauteur ([hauteurs.json](resultats/hauteurs.json))
| `d` | 20 | 40 | 60 | 100 | compact 105 |
|---|---:|---:|---:|---:|---:|
| gravité max, brut 200 (N·m) | 25 | 31 | 37 | 50 | 51 |
| inertie A (kg·m²) | 0,62 | 0,73 | 0,87 | 1,22 | 1,27 |
| garde sous le volume balayé (mm) | 37 | 30 | 23 | 9 | 8 |
| course Y nécessaire (mm) | ±250 | ±270 | ±290 | ±330 | ±335 |

Toutes passent rotations, cinq faces, huit sommets et parcours des coins. **Retenu : `d` = 20**, soit 5 mm sous la face inférieure du plateau : c'est le plus haut qui reste sous le plateau, et il gagne sur toutes les lignes.

## Ce que le pivot bas impose
| Problème trouvé | Réponse |
|---|---|
| arête basse des faces latérales : la broche (rayon 31) bute dans un plateau Ø300 placé 15 mm sous le brut | plateau **Ø200**, à l'intérieur de l'empreinte du cube ; bride C déplacée sur son bord |
| bruts de 50 et 100 : même arête, mais le plateau déborde du brut | rehausses de 40 et 25 mm |
| le brut balaie jusqu'à 274 mm de l'axe (173 en r4) | courses Y ±250, Z ±175 ; rails Y 760, coulant 530, banc 940 |
| centre de gravité au-dessus de l'axe | rappel sous l'axe, réglé selon le brut : [COUPLES](COUPLES.md) |

## Mouvements
3 240 orientations, 913 poses du parcours des coins, 121 positions simultanées : libres. Un seul signe de A couvre les 405 points des cinq faces. **Dissymétrie** : le coulant Z est derrière la broche (+Y) ; à +110° il heurte le brut là où −110° passe. En FAO 5 axes continus, préférer A ≤ 0.

![Profils](vues/profil.png)

[Maquette interactive](maquette.html) : axes, démonstrations de mouvement, collisions, coupe, bruts 50 / 100 / 200.
