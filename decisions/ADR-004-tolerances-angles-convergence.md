# ADR-004 : tolérances provisoires, orientations évolutives, architecture par compromis

Date : 2026-12-30. Statut : **accepté par le mainteneur**. Point de départ : commit 6d1e9bf.

| Sujet | Décision | Ce que cela n'autorise pas |
|---|---|---|
| Tolérances | objectifs **provisoires** : ±0,05 mm sur les cotes finies, coaxialité Ø0,05, angle ±0,3°, alésages **appairés** ; passes de correction après mesure admises | déclarer une performance |
| Jalon du premier prototype | ±0,10 mm sur les diamètres | conformité finale : entre 0,05 et 0,10 la pièce reste non conforme |
| Ajustement | une fonction d'assemblage se juge avec la pièce appariée ; ±0,05 ne dit rien du jeu | confondre tolérance de cote et ajustement |
| Nez de broche en acier sous-traité | **à étudier**, seulement si infaisable proprement avec les moyens du mainteneur ; solution standard préférée, sans tour ni CNC | commander |
| Angles indexés 0, 45, 90, ±30° | premier mode de fonctionnement | figer l'architecture : pièce et outil restent orientables indépendamment ; angles libres et mouvements combinés viennent ensuite |
| Architecture | choisie sur un front coût, précision, fabricabilité, complexité, volume utile | choisir sur une seule flèche ; écarter J et K sans comparaison équilibrée |
| Achats | six familles prioritaires ; un besoin n'est pas un achat obligatoire | panier contenant une référence non vérifiée |
| Vocabulaire | une somme quadratique n'est pas « probable » sans distributions ni corrélations justifiées | |

Inchangé : L10 figée ; ni version complète nouvelle, ni achat, ni fabrication critique, ni mise sous tension, ni fusion sans accord.
