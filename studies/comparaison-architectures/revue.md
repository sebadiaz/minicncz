# Revue contradictoire des livrables de convergence (commits c6aa998 et 0c4da7b)

Date : 2026-12-30. Agent `revue-independante`. Lecture et calculs hors dépôt ; aucun livrable examiné n'est modifié.
Aucune mesure : **précision physique et sécurité NOT RUN**. Cette revue ne certifie rien.

| Livrable | Statut | Portée |
|---|---|---|
| Comparaison : décision BLOCKED | PASS | Décision soutenue par le modèle, non validée physiquement |
| Comparaison : exclusion de E, F, G | FAIL | Ne doit pas être lue comme une exclusion |
| Comparaison : valeurs de jeu (81 µm) | BLOCKED | Convention non définie ; le signe de P2 (FAIL) tient |
| `cad/modules/interfaces.py` | FAIL | Cote de broche mal reprise de L10, rien ne la contrôle |
| Budget par cote | FAIL | Contrôle de complétude vide ; jeu incompatible avec la comparaison |
| `bom/besoins` | FAIL | Couverture L10 bonne, besoins manquants ; fiches commerciales NOT RUN |
| `scripts/essais*.py`, `test_essais.py` | FAIL | Au moins trois passages à vide ou faux positifs, cache incomplet |

## Comparaison d'architectures
1. **BLOCKED tient.** D1 : P(X/Y ≤ 0,75) ≤ 0,05 entre A à D (sortie.txt). Avec un seul palier axial (hors critères,
   200 tirages, A à D, même graine) : A bat B dans 91 %, D dans 75 %, sous les 95 %. Mais D/A médian passe de 1,17 à
   1,41 : le classement chiffré dépend fortement de cette convention.
2. **F, G : exclusion non soutenue.** Les tiges sont en PLA 20 x 16 alors que les variantes série ont des colonnes en tube
   alu (« mêmes sections » non tenu). Tiges alu, 100 tirages : F/A médian 1,07 (p5-p95 0,75-1,44), G/A 1,28 (0,87-1,72) ;
   A ne bat F que dans 6 % des tirages. Seul le jeu (704 contre 253 µm) reste nettement défavorable.
3. **E : fragile.** A, B, C ont un jeu central supérieur à E (253, 231, 223 contre 191) : au sens de criteres.md ils ne la
   dominent pas. Seul D le fait, à jeu égal, grâce à l'arrondi à 0,1 µm ajouté après exécution. Bras de 24 mm : 77 µm.
   La phrase « A à D font 25 % de mieux » ne vaut que pour la flèche.
4. **81 µm.** Recalcul : jeu 0,01 mm appliqué en ± à chaque roulement, point de coupe à 88 mm du palier haut, entraxe 25 :
   0,01 x (4,52 + 3,52) = 80 µm. Si 0,01 mm est le jeu interne **total**, la demi-largeur est deux fois moindre (~40 µm).
   Le budget L10 cité donne 10-60 µm pour les roulements **à la pièce**, et budget.py reprend 10-60 : le niveau central de
   la broche seule dépasse le haut de cette plage. P2 « 5 vis + 5 courroie + 5 roulements » ne correspond pas aux valeurs
   centrales codées (20, 100, 10). P2 reste FAIL même en divisant par deux (favorable 63-85 µm).
5. **Corrections après exécution.** Avec un seul palier axial, V3 vaut 87,1/65,8 = +32 %, donc FAIL ; il devient PASS
   après alignement sur la convention L8 (confirmée : L8 donne l'axial aux deux paliers Bp et Bo). V3 n'est donc pas un
   contrôle indépendant. Seuils inchangés ; mais criteres.md dit « Ajouts datés : Aucun » malgré les deux corrections et
   l'arrondi D2. L'antériorité des critères n'est pas vérifiable par git (un seul commit).
6. Encombrement non identique (déclaré) : la demande « à encombrement identique » reste non satisfaite.
7. c6aa998 contenait un sortie.txt tronqué avant D1 ; 0c4da7b le complète. Les chiffres D1 du README concordent.

## Interfaces
- `broche_paliers_z = (-63, -88)`, statut « S, L10 » : ce sont les **faces basses** des 6806 (`cad/l10/l10.py`, anneaux de
  7 mm à Z-63 et Z-88). Les centres sont -59,5 et -84,5 (`raideur_l10.py`). Effet faible (environ 3 µm sur 80), mais faux.
- Aucun essai n'exécute `interfaces.py` ni ne compare ses valeurs à la CAO. Il demande X ±50 ; les poses L10 contrôlées
  vont de -19 à 60 (repère L10) et les rails des besoins viennent de L10 : course ±50 non vérifiée.

## Budget par cote
1. **Complétude vide.** `cote()` remplit `so` avec tout terme absent ; « ni chiffré, ni inconnu, ni écarté » ne peut pas
   échouer. Essai : retirer `roul` de `TOUR` avant de construire la cote, `verifier` ne signale rien. L'autotest ne le voit
   pas car il mute après construction. Les raisons d'exclusion génériques ne sont pas des justifications.
2. **Verdicts « avec passe » non robustes.** Avec `roul` = 81 µm (valeur de la comparaison), T1, T2 (diamètres et
   longueurs) passent de BLOCKED à FAIL (plancher 162 µm au diamètre, 82 en longueur). Inversement, un jeu plaqué par un
   effort constant peut être répétable et corrigé par passe : « non corrigeable » doit être justifié.
3. Les verdicts affichés découlent bien des nombres du code, et le README concorde avec la sortie. Les FAIL reposent sur
   des valeurs basses qui sont des hypothèses (dont flèche 45 µm issue de L10) : FAIL conditionnel.
4. À justifier : `geo` absent de T2b-ANG ; `th_p` absent des méplats et positions ; hauteur de pointe doublée au
   diamètre alors que son effet est du second ordre.

## Besoins
- Vérifié : lignes 2 à 85 du fichier L10 toutes reprises ; 115 lignes, 88/21/6, 51 « absent » ; pas d'écart de quantité
  sur les correspondances une à une (besoins.md écrit « 2 à 84 »).
- Manquants : rondelles ; cales ou rondelles de précharge (la comparaison fait de la précharge de broche la priorité) ;
  outillage de fabrication (tarauds M3/M4/M5, forets, gabarits de perçage des tubes et plats).
- À vérifier sur fiche : B015 reprend des M3 pour le 775 (CAO) ; les 775 courants sont souvent en M4 (non sourcé ici).
- Rails 320 et 230 mm : longueurs probablement non standard ; prévoir coupe ou changement de CAO.

## Essais
Reproduits avec des scènes artificielles et un cache redirigé hors dépôt.
1. `essais.py integration securite` (ou `metrologie`, `commande`) : aucun essai, **code 0**. Contraire à « aucun test vide
   ne passe ».
2. `transmissions`, « moteur réglable » : support placé à 1 m des vis, **toutes les lignes PASS**. Il faut exiger la
   traversée du support par la vis (ou une matière présente autour).
3. `tete`, anti-rotation : la rotation se fait autour de l'axe Z global. Une cartouche **ronde** centrée à x = 50 passe les
   quatre assertions. `test_essais.py` ne teste que le cas centré. Deux vis à 180 degrés passent aussi « au moins 60 ».
4. Cache : `bati-guidages` rapide charge `studies/L8-compacte/assemblage.py`, `studies/L9-grande/montage.py` et
   `simule.py`, absents de ses `entrees` : un changement laisse un PASS périmé en cache.
5. `test_essais.py` : PASS (16 lignes), sans couvrir les cas 1 à 4. Les FAIL actuels sur L10 sont cohérents avec des
   défauts connus ; `bati-guidages` ne vérifie que les poses d'opération, pas les courses des interfaces.

## Modifications proposées (bloquantes avant d'utiliser ces résultats pour décider)
- essais.py : sélection vide = BLOCKED ; ajouter L8/L9 aux `entrees` ; tests injectés des cas 1 à 4.
- budget.py : exclusions écrites par cote, sans remplissage automatique ; autotest « terme omis à la définition ».
- Définir une fois le jeu (total ou demi-largeur, par roulement ou à la pièce, précharge) dans les deux études, relancer.
- README comparaison : « F, G, E non éliminées » ; dater les corrections dans criteres.md.
- interfaces.py : centres de paliers, et essai interfaces contre CAO.

## Décisions ouvertes
Tolérances et lecture de ±0,05 (mainteneur) ; convention de jeu (métrologue) ; sections des tiges de tripode à
comparaison équitable ; encombrement commun. Non relancé ici : le modèle complet, et E, F, G avec un seul palier axial.
