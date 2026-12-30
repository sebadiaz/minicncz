# Check-list : de l'imprimante à l'axe monté

Cocher dans l'ordre. **Un échec arrête la suite.** Sans CNC, sans moteur, sans coupe. Seuils = propositions, à confirmer par la personne qui relit.

## A. Imprimante
Détail et réglages : [imprimante](imprimante.md).
- [ ] Câbles et prise sains ; elle s'arrête si la sonde de température est absente. **Sinon ne pas l'utiliser.**
- [ ] Courses réelles ≥ 142 mm ; cube de 20 à ± 0,2 ; diagonales de 100 mm à 0,3 près
- [ ] Pièce de réglage **imprimée debout** : jeu choisi = ______ mm, reporté dans `jeu`
- [ ] `bout_palier` plat, un 608 y entre à la main

*Trop serré :* augmenter `jeu` de 0,1. *Trop lâche :* le baisser. *Ovale ou penché :* courroies et équerrage de l'imprimante.

## B. Achats
[Liste](achats/README.md), à ouvrir à la main. **Rien avant A.**
- [ ] Vis Tr8x2 : 10 tours avancent l'écrou de **20 mm**. *80 mm : c'est une avance 8, à rendre.*
- [ ] Tige Ø12 : 11,98 à 12,00 au pied à coulisse, roule sans sauter sur une vitre
- [ ] Douilles 12 × 21 × 30 ; bride d'écrou Ø22, 4 trous
- [ ] Têtes des vis à bois et leurs rondelles ≤ 10 mm

## C. Pièces imprimées
- [ ] Pas de fissure, pas de couche décollée, pièce plate sur une vitre à une feuille de papier près
- [ ] Voiles de la fente du chariot sciés
- [ ] Seuls les trous du [guide](guide-axe.md) repassés au foret

## D. Montage
![vue éclatée](images/eclate.png)

| | Étape | Bon si |
|---|---|---|
| ☐ | ![1](images/etape1.png) | douilles à fond ; la rondelle ne touche pas la tige |
| ☐ | ![3](images/etape3.png) | bride de l'écrou mobile à 1,5 mm sous la face ; il revient quand on le pousse |
| ☐ | ![4](images/etape4.png) | les tiges glissent sans point dur, aucune bille tombée |
| ☐ | ![5](images/etape5.png) | vis : tourne au doigt, **aucun mouvement en long** |
| ☐ | ![6](images/etape6.png) | molette à 2 mm du palier |
| ☐ | ![7](images/etape7.png) | 113 mm de course à la molette, effort égal partout |

*Point dur à un bout :* desserrer ce bout, y amener le chariot, resserrer. *Dur partout :* desserrer les 4 M4×35 d'un quart de tour.

## E. Mesures
**Faire relire le [mode opératoire](banc/README.md) par une personne qualifiée avant.** Nom : ____________ Date : ________

![les montages](images/banc.svg)

| | Mesure | Question | Accepté | Sinon |
|---|---|---|---|---|
| ☐ | **Jeu** | la molette tourne-t-elle à vide au changement de sens ? | ≤ 0,05 mm | bagues d'arrêt, puis ressorts plus forts |
| ☐ | **Répétabilité** | revient-il au même endroit, par le même sens ? | ≤ 0,05 mm sur 10 | écrou mobile qui coince ; tiges mal bloquées |
| ☐ | **Déplacement** | un tour fait-il bien 2 mm ? | écart ≤ 0,05 mm sur 4 tours | vis tordue, molette qui glisse, mauvaise avance |
| ☐ | **Rectitude** | va-t-il droit ? | ≤ 0,10 mm sur 100 | planche voilée ; desserrer, laisser s'aligner |
| ☐ | **Équerrage** | sa face est-elle d'équerre ? | ≤ 0,10 mm pour 100 | cale sous un bout |
| ☐ | **Rigidité** | plie-t-il sous 2 kg à 100 mm ? | ≤ 0,06 mm, retour ≤ 0,02 | M4 des douilles, puis plus de parois |

Jeu et répétabilité sont **deux choses** : un axe peut avoir du jeu et revenir toujours au même point si on arrive du même côté. Un bon déplacement ne dit rien de la rigidité.

- [ ] `python3 banc/analyse.py banc/fiche.csv` : résultat ____________
- [ ] Mêmes mesures de rigidité et de jeu après 7 jours serrés

## F. Décision
- [ ] Tout accepté : imprimer le deuxième axe
- [ ] Un échec corrigé : refaire **toutes** les mesures touchées
- [ ] Deux corrections sans effet : s'arrêter, envoyer la fiche et des photos

**Un axe accepté n'autorise ni moteur, ni broche, ni coupe.**
