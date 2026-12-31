# L10 — Analyse de risques préliminaire

Date : 2026-12-29. Source : agent `securite-machine` (lecture du dossier ; aucun calcul ni essai).
**Ceci n'est pas une revue de sécurité qualifiée** et n'autorise ni fabrication ni mise sous tension. **C12 : BLOCKED.**
Gravité (jugement a priori) : 1 mortelle ou irréversible ; 2 blessure sérieuse ; 3 légère ou dégât matériel.

| ID | Danger et scénario | G | Mesures exigées avant fabrication critique (F) ou mise sous tension (T) |
|---|---|---|---|
| R1 | Éjection : pièce, mors ou mandrin (prise 10–12 mm, clé oubliée) | 1 | F : vitesse maximale et effort de serrage justifiés. T : enceinte dimensionnée à l'énergie, clé retirée |
| R2 | Rupture ou fluage du PLA (berceau, tête, poulies), échauffement près des moteurs | 1 | F : aucune pièce imprimée critique sans justification professionnelle ; vis, inserts, fatigue, température |
| R3 | Balourd, roulement, arbre ou poulie desserrés | 1 | F : retenue axiale, équilibrage. T : survitesse empêchée indépendamment du logiciel |
| R4 | Basculement de Bp/Bo en rotation (frein insuffisant, coupure) | 1 | F : blocage positif. T : rotation impossible si axe non bloqué |
| R5 | Contact ou happement : mandrin, mors, courroies, fraise | 1–2 | T : carters, capot interverrouillé, accès après arrêt complet, ni gants ni vêtements flottants |
| R6 | Démarrage inattendu ; broche déposée mais moteur 775 alimentable | 1–2 | F : détrompage et détection de la tête montée. T : isolement consignable ; débrancher ne vaut pas isoler |
| R7 | Porte-outil ou barre carbure arrachés, collision | 2 | F : retenue positive de la cartouche (non démontrée), deux vis, dépassement limité |
| R8 | Écrasement entre axes, chute de la tête ou de la cartouche | 2 | T : butées, maintien hors énergie, support au démontage |
| R9 | Choc électrique, court-circuit, câbles arrachés ou pris en rotation | 1 | T : alimentations certifiées, protections, terre, cheminement des câbles |
| R10 | Incendie (PLA, moteurs, frottement de courroie, calage) | 1 | T : protections thermiques et de surintensité, présence, extincteur adapté |
| R11 | Copeaux, poussières, lubrifiants, bruit | 2–3 | T : écran, protection oculaire et auditive |
| R12 | Énergie résiduelle : inertie, condensateurs, gravité | 2 | T : temps d'arrêt mesuré, accès verrouillé tant que ça tourne |

**Arrêt d'urgence** : matériel, indépendant du logiciel, coupant les moteurs de coupe et les axes, sans redémarrage
automatique ; vérifier que la coupure ne libère ni axe ni pièce.

**Portes** : avant F, G0 à G3 avec preuves ([sécurité](../../docs/05-securite.md)) ; avant T, G4, protections validées,
puis G5 supervisé sans coupe.

## À faire examiner par une personne qualifiée
1. La pertinence même d'un mandrin tournant sur un berceau PLA inclinable.
2. Choix du mandrin (vitesse admise), prise, éjection.
3. Berceau, nez, roulements, freins, poulies, porte-outil, visserie.
4. Enceinte, carters, ancrage à l'établi.
5. Arrêt d'urgence, interverrouillages, isolement, niveau de fiabilité requis.
6. Électricité, thermique, incendie.
7. Modes opératoires : réglage, changement tournage/fraisage, maintenance.
8. Textes et normes applicables (dont ISO 23125, applicabilité non vérifiée).
