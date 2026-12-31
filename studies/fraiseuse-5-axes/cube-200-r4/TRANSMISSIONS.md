# Transmissions A et C

31-12-2026. [calc/transmissions.js](calc/transmissions.js) → [resultats/transmissions.json](resultats/transmissions.json) ; données : [sources.md](sources.md). **Aucune fiche abordable ne publie raideur ni hystérésis.**

## Choix
**Réducteur harmonique taille 32, rapport 100, en direct sur A et sur C**, roulement de sortie utilisé comme palier. Raisons, dans l'ordre : basculement du plateau C (première source de flèche en r3), jeu, suppression des courroies, des trois tendeurs, de l'arbre relais, du RB 8016 et de la paire 7008. La taille 25 suffit en couple, pas en raideur.

| | A | C |
|---|---|---|
| moteur | 23HS22-2804D-B200 (avec frein) | 23HS30-2804S |
| vitesse de sortie | 10 tr/min | 10 tr/min (contre 20 en r3 : moteur à 1000 tr/min) |
| couple de service / disponible | 15,5 / 29,3 N·m (**53 %, au-delà du critère**) | 8,8 / 39 N·m (23 %) |
| raideur supposée | 33 500 N·m/rad | 33 500 |
| mouvement perdu au coin, 1′ supposé | 50 µm | 41 µm |

Le mouvement perdu **dépasse le seuil du jalon (40 µm) sur A et le touche sur C** : un réducteur harmonique ne suffit pas pour 0,10 mm en 5 axes continu.

## Comparaison
Tableau complet dans `resultats/transmissions.json` (clé `comparaison`). Cycloïdal : rien de publié trouvé. Vis sans fin abordable : jeu non publié. Plateau creux 18:1 : 20 N·m et 3′, insuffisant. Planétaires : 15 à 45′, exclus. Hybride courroie + harmonique : inutile ici, la vitesse moteur est déjà le facteur limitant.

## Équilibrage et retenue
Vérin à traction de 355 N (525 en r3) : couple de gravité résiduel 3,4 N·m sur 27. Sans vérin, A serait à 134 % du disponible. Retenue hors énergie par le frein du moteur à travers le réducteur.

## Limites
Alésage d'entrée (moteurs Ø8), perçages, masse et rendement du HHT non lus. Un codeur en sortie corrigerait l'erreur de transmission, **pas** le mouvement perdu à l'inversion ni l'élasticité.
