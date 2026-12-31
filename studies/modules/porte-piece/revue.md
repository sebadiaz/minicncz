# Revue indépendante du module porte-pièce et suites

Date : 2026-12-30. Verdict du relecteur sur la première version : arithmétique PASS, **classement FAIL tel qu'écrit**. Relecture de modèle, pas une
revue qualifiée de sécurité. **Les corrections ci-dessous n'ont pas été relues.**

| Défaut | Correction | Reste ouvert |
|---|---|---|
| PB3 « sans usinage » ne tient pas dans −120 : moyeu 15 et bague fendue 15 ramènent l'entraxe à 25 | trois lignes : PB3 (nez-arbre sous-traité, retenue ≤ 8), PB3M (écartée, 14,3 µm avant mors), PB3T (bouts taraudés) | PB3T : fiche d'arbre, battement, anti-rotation de la vis centrale |
| Portées seules présentées comme un total | `ef_berceau.py` : berceau entier, 8,5 (L10) et 7,4 µm (PB3), trois mailles ; mors 3,1 µm (H) ; `erreurs_totales.csv` | PLA réel, fluage ; raideur des mors ; reste de la machine hors module |
| Gain ×2,4 de PB3 sur PB1 | ×1,3 avant mors (11,8 contre 9,1), ×1,2 après | |
| Bague arrière glissante sous 5 N ; roulage | seuils avec et sans courroie ; montages A, B, C comparés ; le collage redevient une précharge rigide | aucun montage acquis : essai T7, manchon acier ou PB10 |
| Poulie 60 dents : 3,1 mm de paroi, sans vis possible | poulie imprimée à moyeu fendu (PC6) ; repli nez étagé 30/20 | battement, fluage du serrage ; étagé non calculé |
| Principes omis | PB9 (71806) : aucun gain ; PB10 (RB3010) : 34 µm avec le jeu commun, 7,4 sans jeu, avant mors | géométries internes supposées ; EF de PB10 optimiste (bague collée sur toute sa portée) |
| Seuil de T1 (8 µm) incompatible avec 9,2 µm prédits | comparateur sur le berceau, 5 µm, raison écrite avant essai ; T1b contrôle le modèle | incertitude du comparateur |
| PC3 à une lame ; Bp avec Ø63 ; reprise ; place axiale ; moteur C | deux lames opposées ; 0,85 N·m ; 2e = FIM sur le diamètre, « à harmoniser » retiré ; 34 mm entre épaulements ; thermique BLOCKED | jeu de 2 mm seulement avec poulie et frein ; pertes du moteur |
| Jeux propres à l'étude (5/10/20 µm) | `studies/conventions/hypotheses.py` (3/10/30 µm) | aucun jeu mesuré ni lu sur une fiche |

Trouvé pendant la correction : la formule écrite pour le jeu des rouleaux croisés oubliait l'axial libre (20,2 au lieu de 25,2 µm) ; le contrôle
interne l'a refusée, la formule est corrigée.
