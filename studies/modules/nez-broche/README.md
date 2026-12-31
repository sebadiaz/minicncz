# Lot L3 : nez de broche porte-pièce

Date : 2026-12-30. **Étude, ne pas commander.** Calculs et simulations sur [hypothèses](../../conventions/hypotheses.py) ; rien n'est mesuré ;
aucune certification de sécurité. Le modèle du [module porte-pièce](../porte-piece/README.md) est importé, pas refait.

| Critère (écrit d'avance, [lots](../../../docs/13-lots.md)) | Verdict |
|---|---|
| Erreur au cas défavorable ≤ 25 µm au rayon | **FAIL pour toutes** ; la moins mauvaise est PB10 sans jeu (34,6 ; 22,4 avant mors) |
| Faisabilité sans tour ni CNC | **BLOCKED** : PB3T et PB10T n'ont pas besoin de tour sur le papier ; l'arbre taraudé Ø30 × 57 n'est pas trouvé |
| Coût complet | **BLOCKED** : INCONNU pour toutes |
| Nécessité d'un nez sous-traité | **non démontrée** : pas de plan dessiné |
| Sécurité, tenue réelle | **NOT RUN** ; revue qualifiée obligatoire |

**Accès aux pages : aucune n'a pu être ouverte.** Le réseau de la session a refusé THK, SKF, NSK, Hiwin, RS, 123bearing, Lily Bearing et plusieurs
hébergeurs de catalogues IKO et THK ; les autres sites n'ont pas été essayés. Tout ce qui suit et vient du commerce est un **extrait de
moteur de recherche** (X), avec adresse et date dans [sources.csv](sources.csv). Rien n'est donc vérifié sur source fabricant.

```
python3 -B modele.py             # 10 s ; code 1 si un contrôle échoue ou si un CSV diffère ; sortie.txt
python3 -B modele.py --defauts   # 7 défauts injectés, tous refusés
python3 -B ef_cartouche.py       # 2 min, ccx ; berceau autour d'une cartouche
```

## Erreur radiale à la face sous 5 N, µm (bas / central / haut)
| Solution | Avant mors | Total | Tour nécessaire | État |
|---|---|---|---|---|
| PB1, 2 × 6806, entraxe 25 | 6,2 / 11,8 / 50,9 | 7,0 / 14,9 / 63,1 | oui (nez) | repli |
| PB3, entraxe 47, nez sous-traité | 5,2 / 9,1 / 36,4 | 6,0 / 12,2 / 48,6 | oui, chez un tourneur | dernier recours |
| PB3T, arbre taraudé **h6** | comme PB3 si la liaison est rigide | | non | BLOCKED |
| PB3T, arbre **g6** | 5,2 / 15,4 / 42,7 | 6,0 / 18,5 / 54,9 | non | BLOCKED |
| **PB10, classe sans jeu −8/0 (X)** | 4,6 / 6,8 / 22,4 | **5,3 / 9,9 / 34,6** | non, en version PB10T | BLOCKED |
| PB10, jeu ordinaire 0/15 (X) | 5,2 / 27,3 / 61,3 | 5,9 / 30,4 / 73,6 | | écartée |
| PB10, jeu ordinaire 0/24 (X) | 5,2 / 38,7 / 84,3 | 5,9 / 41,8 / 96,5 | | écartée |
| NB1, cartouche du commerce | 7,3 / 12,6 / 32,9 | 8,0 / 15,7 / 45,2 | non | écartée ici |

Le reste vient surtout du berceau PLA et des mors (24 et 12 µm au cas haut) : aucun nez ne peut, seul, passer sous 25. Battement des roulements
(12 µm annoncés en P0, X), vibrations et fluage ne sont pas comptés. Détail : [erreurs.csv](erreurs.csv).

## Ce que devient PB10 avec un vrai jeu de catalogue
- Classe sans jeu : −8 à 0 µm, lue pour deux marques (GMT GSRB3010-UU-S1, donné équivalent au RB3010UUCC0 ; RB3010UUCC0 chez un revendeur).
  La page GMT porte la mention **rupture de stock**. THK confirme le code CC0, ses valeurs n'ont pas été lues ; chez IKO, le code est T1, sans valeur lue.
- Classe ordinaire : 0 à 24 µm (GMT) ; 0 à 15 µm dans un catalogue chinois, mais pour un autre diamètre que le RB3010.
- PB10 n'égale PB3 que si le jeu reste sous **0,6 µm** ; il tient 25 µm au total central jusqu'à 5,4 µm. **Le code « sans jeu » est donc la
  caractéristique qui décide** ; un RB3010 vendu sans code est à refuser.
- La courroie (40 N, H) plaquerait ce jeu dans son plan, pas en travers : ce n'est pas une solution.
- Vitesse : limite à la graisse 1 930 tr/min (X, D·N 80 000) pour 1 300 demandés ; l'effet de la précharge est inconnu.
- Le calcul suppose la bague extérieure tenue sur toute la face. Si ce bridage perd son avantage : 28,9 avant mors au cas haut, encore sous PB3.

## Ensembles standard
| Ensemble | Constat |
|---|---|
| **NB1**, cartouche Sherline Ø57,15 × 76,2, roulements préchargés en usine (X) | bon principe, aucun ajustement glissant. Mais fond à −146 pour −120 : **26 mm de trop** (cotes de nez et de poulie H). Commandes **suspendues** depuis le 19/10/2026 (X). Mandrin vissé 3/4-16 : aucun blocage positif |
| Unité à arbre creux (Oriental Motor DG60) | 200 tr/min (X) pour 500 à 1 300 : écartée pour le tournage |
| Axe rotatif à mandrin 65 | rapport annoncé 4:1 ou 6:1 : 2 000 à 7 800 tr/min au moteur. Ni jeu ni plan : BLOCKED |
| Poupée de mini-tour (Sieg C0, Unimat, Proxxon) | aucun plan ni prix trouvé : BLOCKED |
| Porte-pince ER40 à queue cylindrique | capacité 26 pour des bruts de 28 et 32 : écartée au module |
| Faux-plateau ou moyeu Ø30 du commerce | l'entraxe retombe à 25 et la poulie n'a plus de place (PB3M) : écarté au module |

Une architecture dont le pivot Bp est environ 35 mm plus haut rouvrirait NB1 : information pour le lot L6.

## Deux montages sans tour, avec le même arbre
Pièces communes : arbre rectifié Ø30 × 57 taraudé aux deux bouts, disque acier Ø48 × 5, plaque arrière. **Le choix du roulement n'engage donc pas l'arbre.**
[pieces.csv](pieces.csv) dit pour chaque pièce qui la fait, pourquoi elle n'est pas imprimée, et le repère de prix. [Empilement](empilements.csv) :
fond à −119,3 dans les deux cas, soit 0,7 mm de reste.

**PB3T, ordre** : visser le disque sur l'arbre (M8 fraisée, deux goupilles Ø4 percées ensemble) ; visser le mandrin par l'arrière du disque ; bague
de calage ; 6806 avant ; descendre par le haut en enfilant poulie, courroie, frein ; 6806 arrière ; rondelle élastique ; plaque et vis M6.
Précharge : cales sous la plaque, lue à la hauteur de rondelle. Démontage : ordre inverse ; changer la courroie oblige à refaire précharge et origine.

**PB10T, ordre** : même tête ; bague de calage ; roulement ; bague fendue poussée contre la bague intérieure puis serrée (elle sert aussi de disque de
frein) ; brider la bague extérieure par une pièce **acier** ; poulie, courroie ; plaque de secours. Aucune précharge à régler, aucune bague
glissante. Serrage axial à garder sur la bague intérieure : environ 750 N à 20 N de coupe, marge 3.

Points trouvés pendant ce lot :
1. **Bague de calage manquante** dans PB3T au module : sans elle, le disque Ø48 frotte sur la bague extérieure. Format 30/34 × 1 à trouver.
2. **h6 ou g6** : l'extrait Misumi montre g6, qui porte le jeu maximal de 13 à 20 µm et fait perdre l'avantage de PB3 (15,4 contre 11,8 pour PB1 h6). Exiger h6 ou h5.
3. **Longueur** : la règle lue (3,5·M + 4 par bout) refuse M8/M8 dans 57 mm (64) ; M8/M6 passe tout juste (57), M6/M6 passe (50).
4. **Anti-rotation** : les goupilles lèvent l'objection de principe du module. Percer à la main le bout d'un arbre traité n'est pas prouvé.
5. **Retenue du mandrin** : une M8 à 8 000 N (H) décolle à 30 N·m pour 1,8 N·m à 20 N de coupe. Calcul statique : ni choc, ni blocage, ni
   desserrage, ni fatigue. Une fois le mandrin monté, sa face arrière retient la tête de vis si elle couvre l'axe (à vérifier : passage central).
6. **Mandrins filetés** (M14×1, 3/4-16) : la coupe agit dans les deux sens, donc desserrage possible. Préférer trois vis arrière.

## Compatibilité et ajustements
- Alésage 30 et poulie imprimée 60 dents : oui pour PB1, PB3, PB3T, PB10. Bride de mandrin Ø50 ou 63 : BLOCKED, aucun entraxe de vis lu.
- Passage central : aucun en PB3T et PB10T (arbre plein) ; 10 mm sur NB1. L'alésage Ø12 de L10 disparaît : les bruts ne traversent plus.
- 6806 (alésage 0/−10, H) sur h6 (0/−13) : jeu 0 à 13 µm ; sur h5 : 0 à 9. Bague avant sans jeu à obtenir par choix de pièces mesurées.
- Logements PLA Ø42 ou Ø55 : jamais au jeu dessiné de L10 (0,30 mm) ; demi-chapeau serré ou bride. Tenue dans le temps : NOT RUN.
- Perpendicularité du bout d'arbre 0,03 (X) : 80 µm à la face, mais seulement à la **reprise** ; la régler au comparateur.

## Coût
**INCONNU partout.** Repères non vérifiés, à ne pas additionner (devises et taxes différentes) : roulement sans jeu 79,49 € HT ou 146,64 £ TTC ;
6806 15 € ; écrou M30 9,02 € HT ; cartouche 267,17 £ TTC. Arbre Ø30, disque, ressort, mandrin, port, outillage et nez sous-traité : aucun chiffre. Un prix de
nez demande l'envoi d'un plan à une plateforme : non fait. Le plat Castorama trouvé (35 mm) est trop étroit pour le disque.
**Règle d'achat** : aucune de ces sources n'est Castorama ni Amazon ([REQ-11](../../../bom/approvisionnement.md)). Une plateforme d'usinage, Misumi ou HPC demandent la même dérogation.

## Ordre de choix conditionnel
1. **Si** une fiche ouverte donne un jeu ≤ 0 sur un 30 × 55 × 10 en stock, **et si** l'arbre taraudé existe en Ø30 h6 × 57 : **PB10T**.
2. **Si** l'arbre existe mais pas le roulement sans jeu : **PB3T**, après l'essai PP-T7 de la bague arrière. En g6 seulement : revenir à la question du nez.
3. **Si** l'arbre n'existe pas, ou si l'anti-rotation est refusée en revue : le nez sous-traité devient **nécessaire**. Le dessiner alors, pour PB10 si le
   roulement est prouvé, sinon pour PB3, et demander un devis.
4. **Si** l'architecture retenue relève le pivot Bp et si une cartouche équivalente est en vente : rouvrir NB1.
5. PB1 reste le repli d'encombrement ; il demande un nez tourné sans être meilleur.

Dans tous les cas : fiche de mandrin d'abord, puis revue de sécurité qualifiée. **Non relu par un second agent.**
