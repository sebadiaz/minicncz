# Revue indépendante et suites

Date : 2026-12-30. Revue en lecture seule de la première version ([sortie-v1.txt](sortie-v1.txt)), par un agent distinct de l'auteur.
Verdict : solveur et optimiseur **PASS** (jacobienne indépendante à 3,5e-4 ; optimiseur vérifié sur A, B, D, H) ; « tripodes dominés » **FAIL** ;
« architecture BLOCKED » PASS. Les corrections ci-dessous **ne sont pas relues** par un tiers.

| Défaut | Suite |
|---|---|
| Jambe de 110 jamais remise en cause ; 80 suffit à changer le verdict | balayage de 60 dessins, J et K ajoutées |
| Tourillon de A et C en PLA dans la classe tube | tube Ø29 à paroi 2 ; contrôle : aucun membre droit en PLA dans cette classe |
| « Volume égal » faux en tube | « gabarit » ; matière réelle des membres et du bâti publiée |
| Base d'outil des tripodes à hauteur variable selon la pose | hauteur fixe, contrôlée |
| Portique loin de la base inclinée | rapproché |
| « Le jeu disparaît si les vis sont préchargées » | faux : l'écart passe de ×3 à ×2,1–2,5 (calcul du relecteur) |
| « ×4 » entre F et A à la première comparaison | ×5,1 |
| « 9 à 12 N par patin » | vrai de A à E ; 18 à 26 N sur X et Y des tripodes |
| Réouverture plus dure que l'élimination | condition supprimée |
| `k_pied` posé : le classement A, B, D en dépend | non levé ; essai non motorisé proposé au backlog |

Non faits : cotes de A à E non balayées ; optimiseur non revérifié pour C, E, F, J, K ; collisions, résistance, fluage, modes propres NOT RUN.
