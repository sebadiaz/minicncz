# Protocole et sécurité

À relire par une personne qualifiée avant tout montage.

## Montage

1. Relever les perçages d'entrée et de sortie sur la pièce reçue ; vérifier vis, profondeurs et couple admissible de la notice. Ne rien percer dans le réducteur.
2. Joue (2 × 18 mm collés et vissés) sur semelle, équerres ; semelle tenue par 4 serre-joints sur une table lourde et stable.
3. Stator vissé sur la joue, axe à environ 306 mm de la table.
4. **Butées sous les deux extrémités du bras avant de poser le bras**, jeu 10 mm au plus, fixées à la semelle ou à la table.
5. Bloquer l'arbre d'entrée **dans les deux sens** : bague serrée sur l'arbre, levier de 100 mm pris dans une **fourche** (deux butées vissées, serrées sur le levier sans jeu). Couple à tenir : environ 0,4 N·m ; visé : raideur de blocage au moins 800 N·m/rad.
6. Second comparateur (témoin) au bout de ce levier, **mis à zéro une fois, sans charge, avant le rodage**, puis jamais retouché : plus de 0,05 mm de mouvement et la série est refusée.
7. Bras de charge horizontal sur la sortie ; points d'accrochage à 300 mm, **mesurés**.
8. Bras de mesure sur la sortie, vers le bas, jamais chargé ; comparateur au 0,001 mm à 250 mm, porté par un support fixé sous les vis du stator.

## Mesure

- Cinq récipients d'eau pesés, ajoutés un à un sur le même crochet pour totaliser 1,70 ; 3,40 ; 6,80 ; 9,00 ; 13,60 kg (environ 5 à 40 N·m), puis retirés dans l'ordre inverse. **Ne jamais repasser par zéro entre deux paliers.**
- Un cycle : 0, montée côté +, descente, 0, montée côté −, descente, 0 (21 lignes, le 0 de départ puis 10 par côté). **Trois cycles.** Avant le premier, un chargement de rodage à 40 N·m de chaque côté, en finissant par −.
- Noter la masse totale, le côté (+1, −1, 0 si rien), le comparateur et le témoin d'entrée après 30 s. Le comparateur doit **croître** du côté +. **Ne jamais le remettre à zéro pendant l'essai.**
- Dépouiller avec les rayons mesurés : `python3 depouillement.py mesures.csv 0.300 250`.
- Témoin avant mesure : butées en place, entrée bloquée, secouer légèrement sans masse ; retour à moins de 0,005 mm.
- Fin : **retirer toutes les masses avant de débloquer l'entrée.**

## Risques

| Risque | Mesure |
|---|---|
| chute d'une masse (13,6 kg) | masses à quelques centimètres du sol ou sur butées, chaussures fermées, pieds hors de l'aplomb |
| le blocage d'entrée lâche : le bras tourne brusquement | butées en place avant toute charge ; ne jamais mettre la main entre bras et butée |
| basculement du banc | 4 serre-joints vérifiés ; table qui supporte 40 kg sans bouger |
| pincement au comparateur et à la bague | mains hors du bras pendant la pose des masses |
| surcharge du réducteur | 40 N·m maximum ; le couple nominal lu (137 N·m) vient d'un extrait |

**Arrêt :** bruit, point dur, bois qui fissure, ou comparateur qui dérive de plus de 0,01 mm en 30 s, témoin d'entrée qui bouge.
