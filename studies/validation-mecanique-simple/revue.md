# Relecture indépendante

Faite par l'agent `revue-independante`, qui a relu le code et refait des calculs. **Ce n'est pas la revue qualifiée** exigée avant tout essai motorisé ou usinage.

**Verdict au premier passage : FAIL.** Publiable après correction des constats 1 à 3, recalcul complet et réécriture des phrases 5 à 9. C'est fait ci-dessous ; **la version corrigée n'a pas été relue une seconde fois**.

| # | Constat | Suite |
|---|---|---|
| 1 | **Bloquant.** Tous les appuis au sol ramenés à l'origine du repère | corrigé (`machine.py`), test ajouté (`verif_sol.py`), tout recalculé. Les chiffres du relecteur sont retrouvés : 1,4 / 2,1 / 5,6 µm sur l'axe seul |
| 2 | **Bloquant.** Appui des joues du berceau calé sur cette erreur | recalé de 1000 à 20 mm² ; avant et après dans [semelle_contact.csv](resultats/semelle_contact.csv) |
| 3 | **Bloquant.** Q2 et Q4 non remplis ; Q2 échoue pièce par pièce | remplis, médiane et maximum donnés |
| 4 | Q4 valide la méthode, pas les réglages de la machine | écrit ; troisième cas ajouté dans [axe_contacts.csv](resultats/axe_contacts.csv) |
| 5 | « Gravure sous 1,5 à 2,5 N » sans base suffisante | retiré ; classé BLOCKED |
| 6 | « Elle ne casse pas » trop fort ; résistance jugée avec un seul jeu | réécrit ; trois jeux et maximum local calculés |
| 7 | Inversion de sens sous-annoncée | les trois valeurs sont affichées |
| 8 | Retenue du Z sans marge sur le réglage | vides de 1, 2 et 3 mm calculés ; PASS seulement à 1 mm |
| 9 | Câble de la mini-perceuse pire qu'annoncé : 1037 N avec 10 mm de mou | écrit dans SC19 et [liaisons.csv](resultats/liaisons.csv) |
| 10 | Corrections 2, 3 et 5 mal étayées | logements à agrandir, gain de solidité non calculé, goupille à 0,26 mm |
| 11 | Colonne 3 à 5 fois trop souple | **non corrigé** : prudent, écrit dans les limites |
| 12 | Erreurs dans le tableau des liaisons | corrigées d'après le dessin |
| 13 | Mobilités calculées sans la planche ni la retenue | écrit |
| 14 à 18 | Fourchettes, note sur la vitesse, banc, fiche imprimante, textes à mettre à jour | faits |

**Trouvé juste par le relecteur** : critères inchangés depuis leur écriture, placement des axes, douilles libres en long, masses, formules, ordre de grandeur du premier mode, banc, fiches de l'imprimante.

**Non vérifié par le relecteur** : le calcul 3D CalculiX lui-même, le maillage fin de la colonne, la grille complète, les corrections proposées, les images et la vidéo, `contacts.csv`, les sources sur les matières.
