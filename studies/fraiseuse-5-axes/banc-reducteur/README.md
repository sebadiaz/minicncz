# Banc réducteur : mesurer avant de choisir l'axe A

**Dossier à relire. Rien n'est acheté ni construit ; aucune commande sans accord et validation qualifiée.**

## Pourquoi

Le [module A](../module-a/README.md) montre que l'architecture de l'axe A dépend de deux nombres inconnus du réducteur : sa **raideur en torsion** et son **mouvement perdu**. Ce banc les mesure, sans alimentation ni moteur.

## Décision attendue

Table de première lecture (éléments finis du module A, brut de 200, contacts collés) :

| Raideur mesurée, kN·m/rad | un réducteur | deux réducteurs |
|---|---|---|
| 33,5 (hypothèse r6) | 33 Hz | 43 Hz |
| 67 (K1 taille 32, extrait) | 42 Hz | 52 Hz |
| 130 | non calculé ainsi en taille 32 | 60 Hz |

- Aucune ligne « un réducteur taille 32 » n'atteint 50 Hz. La mesure sert à savoir si **deux taille 32 suffisent** ou s'il faut passer en taille 40 ; elle **ne mesure pas** un taille 40.
- Jeu (écart des deux droites à couple nul) ≤ 0,33′ (26 µm au bras de 274 mm) : un seul côté reste envisageable. Au-delà : précharge à deux côtés ou serrage.
- Avec un seul exemplaire, la dispersion entre pièces reste inconnue.

## Dossier

[Plan](plan.svg) (généré par `plan.py`), [liste d'achats](LISTE.md), [protocole et sécurité](PROTOCOLE.md), [dépouillement](depouillement.py) testé sur données fabriquées, frottement compris (`python3 test_depouillement.py`), [feuille de mesure](mesures_modele.csv).

## Précision attendue (calcul sur hypothèses)

La raideur est ajustée de 5 à 26,5 N·m : le comparateur parcourt environ 0,16 mm à 33,5 kN·m/rad, 0,08 mm à 67, 0,04 mm à 130. **Comparateur au 0,001 mm obligatoire** (au 0,01 mm le seuil de jeu est indécidable). En supposant son erreur sur une course de 0,004 mm : raideur à environ ±3 % (33,5), ±6 % (67), ±11 % (130) ; jeu à environ ±0,06′.

La ligne « 130 » de la table vient d'un modèle à deux tailles 40 : elle ne décrit pas une taille 32 plus raide mesurée, à recalculer dans ce cas.

## Non fait

Perçages du réducteur (plan fabricant inaccessible), références et prix de la visserie et des bois, essai réel.
