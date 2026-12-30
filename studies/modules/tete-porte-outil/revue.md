# Module tête et porte-outil : revue et suites

Date : 2026-12-30. Revue indépendante de la première version : **classement FAIL**. Corrections **non relues**.

| Défaut | Correction | Reste ouvert |
|---|---|---|
| D1. Platines TPO-5 et TPO-3 dans le moteur 775 ; goupilles TPO-5 à 0,5 mm du bord ; goupilles TPO-3 sur le passage | Empreintes paramétriques, billes hors du côté moteur, goupilles TPO-5 en Y à 3,5 mm du bord, voile TPO-3 de 3,5 mm. Assertions de garde (≥ 1 mm) et de voile (≥ 2 mm) ; l'ancienne empreinte échoue. Contrôle CAO : `garde_cao.py` | Volumes = pavés ; trajets et changement d'outil NOT RUN ; longueur et recul du 775 supposés |
| « Passage Ø40,3 conservé » non prouvé | Phrase retirée ; voiles calculés en plan | Pas de CAO détaillée |
| D2. TPO-1 : deux états de contact contradictoires | Un seul état, collier fermé (21 N contre 1 547 N), assertion à chaque niveau : 10,3 µm et 32 N/µm | Dos de tête rigide non modélisé : essai E1 |
| D3. Dispersion de vis commune aux billes | Dispersion indépendante par vis, pour toutes les solutions ; chemin d'effort décrit, deux vis par bille, flexion du plateau en série | 9,5 (43) µm, plus que les 4 (20) de la revue : la flexion du plateau s'ajoute ; majorant |
| D4. Glissement et décollement confondus ; seuil de repose réservé à L10 | Les deux efforts publiés ; régimes « origine refaite » et « conservée », mêmes seuils pour tous ; L10 écartée pour sa marge de 0,1 | Seuils à arbitrer ; incertitude de palpage inconnue |
| D11. Pas d'effort de perçage commun | `percage.py`, fonction `effort_percage` ; > 5 N renvoie `SENSIBILITE` | Import par le module guidages à faire ; coefficients non sourcés |
| D12. Couple de frein sans balourd | 0,61 N·m à 5 N | Balourd de 0,21 N·m sur masses supposées |
| D13. Fraises pleines | Âme 0,8 d : Ø5 5,4 µm, Ø2 19 µm | Âme non sourcée ; trou radial Ø2,5 à 3 à finir à effort réduit |
| Jeux propres au module (Bo) | `hypotheses.py`, jeu axial des 6806 ajouté (39 µm au bec) | Précharge axiale Bo à concevoir |

Trouvé en corrigeant : deux des trois séries d'erreurs n'étaient pas rangées, l'optimiste pouvant donner plus que le central
(précharge plus forte, donc plus d'hystérésis). Le CSV publie le minimum, le central et le maximum.
