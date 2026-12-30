# Revue des achats Amazon : corrections (2026-12-30)

Revue indépendante : **FAIL**. Corrections ci-dessous **non relues** ; aucune fiche Amazon importée, aucun achat autorisé.

| Constat | Correction | Contrôle |
|---|---|---|
| B4 fraudes validées (titre, texte, capture, date, norme, statut forcé) | Texte comparé au titre, prix, vendeur et expéditeur ; vraie image ou PDF ; relevé de 30 jours au plus ; grille complète du vérificateur ; empreintes | un autotest par fraude |
| B5 ligne Amazon VERIFIEE sans fiche | `liste_courses.py` exige une fiche relue, intacte, identique et expédiée par Amazon | autotest |
| m1 avertissement de coût | Toujours affiché ; totaux machine et hors machine séparés | autotest |
| M4 cotes | A003, A008, A014, A015, A020, A032, A051, A092 corrigés ; A120 à A123 créés | relecture à faire |
| M5 variantes rejetées par leurs cotes | Chaque variante porte ses cotes, ou renvoie à un article | autotest |
| Relecture finale : huit fraudes nouvelles | Nom d'expéditeur et de vendeur entier ; prix libellé si plusieurs montants ; C-3, C 3, lettres non latines ; image unie ; produit ou preuve réutilisés ; cote ≤ 0 ; indisponible | un autotest par cas |

Limites : noms déclaratifs ; contenu des captures non lu par le script (PDF blanc ou image sans rapport non décelés) ; falsification complète non décelable. Lignes
SECURITE jamais validables. Cotes normalisées de mémoire (DIN 433, MGN, BK/BF, RB) : à confirmer sur fiche fabricant.
