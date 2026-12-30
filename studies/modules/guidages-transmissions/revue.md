# Revue du module guidages et transmissions

Date : 2026-12-30. Revue indépendante de la première version : **FAIL**. Corrections faites par l'auteur, **non relues**.

| Défaut | Correction | Reste ouvert |
|---|---|---|
| D5 : B1 et B3 à 0,0 µm sans donnée | Jeu et erreur INCONNU, statut BLOCKED ; le contrôle refuse une CANDIDATE à valeur inconnue | T4, T5 |
| D6 : G2 candidate sans preuve de précharge | G1, G2, G3 : jeu INCONNU, BLOCKED ; V6 (vis à billes et rappel 40 N) ajoutée, même traitement que V4 | T1 ou fiche ; V2, V4 et V6 restent CANDIDATES sur un effort posé, à confirmer par T2 |
| D7 : 608 au lieu de 688 | `axial()` et jeux communs importés ; V0 = écrou + 688 ; paire de paliers à 40 N, pour 31 N requis à 23 N | charge axiale admise et raideur du 688 |
| D9 : disque R55 et secteur R65 dans le moteur | Rayon paramétrique et garde vérifiée : R43 (Bo), R53 (Bp) ; couple et raideur recalculés | autres obstacles NOT RUN |
| D9 : G2 en Y contre la table X | Recouvrement sur une cote publié : 10 mm à Y = −10, 25 mm à Y = −25 | collision 3D NOT RUN ; disposition à trouver |
| D10 : irréversibilité affirmée | « Non démontrée » : seuil de frottement 0,088 ; retenue de Z chiffrée sans frottement | choix du dispositif, revue qualifiée |
| D11 : 23 et 74 N présentés comme des cas | 5 N seul cas admis, le reste en sensibilité ; poussée importée du module tête | coefficients de perçage non sourcés |
| D14 : pas de raideur de chaîne | Tableau en série, par direction : 0,85 N/µm en x au central | maillons des autres modules exclus |
| D15 : T3 calculée à 90 mm | Entraxe réel de Bo, 69 mm | dégagement du secteur NOT RUN |
| D16 : longueurs de courroie | C 200, Bp 260, Bo 240, broche 180 | formats à vérifier sur fiche |

## Écarts aux hypothèses communes
Absents de `hypotheses.py`, donc propres à cette étude : jeux de douille à billes, de glissière à lardon, de vis à billes, de
goupille et de vis sans fin. T3 compte la moitié du jeu de courroie commun (un seul engrenement ; partage égal supposé).

## Dépendance
`sortie.txt`, tableau (e), lit la raideur de TPO-5 et TPO-0 dans `solutions.csv` du module tête : à régénérer si elle change.
