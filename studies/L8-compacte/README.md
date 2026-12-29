# L8 — Machine compacte à deux berceaux (6 axes)

Date : 2026-12-29. **Revue indépendante : FAIL. Ne rien acheter ni imprimer.**
Géométrie remplacée par [L9](../L9-grande/README.md). Constats : roulements de tête emprisonnés ; aucun blocage réel
des inclinaisons (la flèche annoncée le suppose) ; poulie du moteur C absente ; poulies lisses ; tourillon avant
invissable ; arbres, cartouches et pièce non retenus ; vis sans paliers ; courses non garanties hors des poses simulées.
Les interférences nulles sur les trajectoires sont confirmées. Une erreur de faces (table Y) est corrigée ci-dessous.
Statut de tous les chiffres : **simulation ou calcul** sur hypothèses ; aucune mesure.

[Vidéo de la simulation](machine.mp4) · [pièces](../../cad/compacte/README.md)

## Principe
- Pièce : table X → berceau inclinable **Bp** (0 à 90°) → broche **C**.
- Outil : chariot **Y** → colonne → chariot **Z** → tête inclinable **Bo** (±30°).
- Six axes positionnés et une broche outil. Les deux inclinaisons sont indépendantes (REQ-02).
- Les inclinaisons se bloquent à la main pour usiner : le mouvement simultané sous effort n'est pas traité.
- Tournage : berceau à 90°, la broche pièce tourne, l'outil est fixe.

## Résultats
- **Interférences** (`assemblage.py`) : aucune paire de solides ne se pénètre de plus de 1 mm³ sur 429 poses,
  seule la fraise contre la pièce étant exclue. Visserie, courroies, accouplements et câbles non modélisés.
- **Courses** : X ±55, Y ±8, Z −23 à +15 mm.
- **Flèche** (`raideur.py`, `sortie_raideur.txt`), pire pose : 30 N → 0,24 mm (0,15 à 0,44) ;
  10 N → 0,080 mm ; 5 N → 0,040 mm (0,026 à 0,072). Jeux non comptés.
- **Contributions** : voir `sortie_raideur.txt`.
- Convergence de maillage de la tête : 85,0 → 84,7 µm (`sortie_convergence.txt`).

Comparaison avec [L7](../L7-hexapode/README.md) (12 moteurs) : 0,42 mm sous 30 N. Les deux modèles partagent les
hypothèses de broche, roulements, vis et patins, mais pas la même méthode pour la structure.

## Hypothèses (bas / moyen / haut)
Patin MGN12H 20 / 50 / 100 N/µm ; vis T8 5 / 10 / 25 ; roulement 6806 8 / 20 / 40 ; broche (arbre, roulements, pince)
5 / 10 / 25 ; blocage d'inclinaison 4 / 12 / 30 kN·m/rad ; pied de colonne 20 / 50 / 200 kN·m/rad ;
PLA 1,6 / 2,5 / 3,5 GPa. Embase et colonne en tube d'aluminium. Porte-à-faux de l'outil non compté.

## Limites
Azimut de la pièce fixé à 0 ou 180° (la broche C l'amène) ; trajectoires vérifiées seulement aux images de la vidéo
et aux poses de la grille ; collages plateforme et tourillon supposés parfaits ; vibrations, chauffe, fluage, fatigue,
précision géométrique, commande et [sécurité](../../docs/05-securite.md) non traités.

## Reproduire
`assemblage.py`, `raideur.py` (≈ 5 min, CalculiX), `convergence.py`, `video.py machine.mp4` (≈ 5 min, Chromium et ffmpeg),
`../../cad/compacte/export.py`.
