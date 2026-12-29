# L10 — Serrage des pièces et tournage : comparaison

Date : 2026-12-29. Sources : rapports des agents `ingenieur-usinage` et `verifieur-composants`.
Cotes du commerce : **hypothèses ou extraits de recherche, aucune fiche ouverte**. Rien de mesuré.

## Serrages sans trou préalable

| Solution | Encombrement Ø × L | Ø25 / Ø30 | Faux-rond (H) | Constat |
|---|---|---|---|---|
| A. 3 mors Ø50 | 50 × 45 | à confirmer | 0,05–0,1 | Le plus compact ; capacité Ø30 non sourcée |
| B. 3 mors Ø63 | 63 × 55 | probable | 0,05–0,1 | Berceau ≥ 80 mm intérieur, ≈ 0,8 kg |
| C. 3 mors Ø80 | 80 × 65 | oui | 0,05–0,1 | Ne passe pas dans le berceau |
| D. 4 mors indépendants Ø63–80 | 63–80 × 55 | oui | ≈ 0,02 après réglage | Réglage long |
| F. Pince ER40 | 63 × 25 (écrou) | oui / **non** (≤ 26) | 0,01–0,02 | FAIL pour Ø30 |
| G. ER32 + talon | 50 | talon Ø20 | 0,01–0,02 | Le talon demande un tour |
| H. Expansible dans l'alésage | — | reprise seule | 0,02–0,05 | Seconde face |

Le faux-rond d'un 3 mors (0,05–0,1, H) **dépasse à lui seul** la cible ±0,05 en reprise. Sur une face usinée dans le même
serrage il ne compte pas ; il compte pour la coaxialité de la face arrière.

Brut à approvisionner (H) : T1 laiton Ø28 × 32, T2 aluminium Ø32 × 43 ; séparation à la scie, hors machine.
La face arrière impose un **second serrage**.

## Tournage : porte-outil distinct
Cartouche porte-outil Ø40 remplaçant la cartouche de broche dans la tête, pointe à 80 mm sous le pivot Bo comme la
fraise. Barreau 8 × 8 (dressage, chariotage, épaulement) ; barre d'alésage carbure Ø4 (Ø6) ou Ø5 (Ø8).
Méplat de détrompage et deux vis.

Changement : arrêt et isolement → Bp = Bo = 0, freins serrés → dégager 100 mm → ôter la courroie et débrancher le
moteur de broche (il ne doit pas pouvoir être alimenté) → sortir la cartouche par le bas → poser le porte-outil →
refaire l'origine outil. La pièce reste serrée.

## Opérations au même serrage (face avant)

| Opération | Bp / C | Outil | Même serrage | Limite |
|---|---|---|---|---|
| Dressage | 0 / tourne | barreau | oui | |
| Chariotage, épaulement | 0 / tourne | barreau | oui, à 3 mm des mors | |
| Alésage | 0 / tourne | barre Ø4–5 | oui, **si avant-trou** | avant-trou impossible à 5 N au foret |
| Méplats | 90 / indexé | fraise Ø6 | oui | maintien de C |
| Perçage radial | 90 / indexé | foret | géométriquement | **FAIL à 5 N** au-delà de Ø1,5 environ |
| Perçage 45° | 45 / indexé | foret ou fraise | géométriquement | idem ; dresser un méplat d'abord |

La poussée de perçage ([L4](../L4-petits-efforts/README.md) : 20 à 69 N pour Ø2 à Ø7) contredit l'[ADR-002](../../decisions/ADR-002-effort-5N.md).
Solutions à arbitrer : fraisage en interpolation (trou ≥ Ø3 avec fraise Ø2), perçage hors machine, ou dérogation
d'effort axial.

## Axe C en broche de tournage : non démontré
500 à 1300 tr/min demandent 900 à 2200 tr/min au moteur à travers 14/8. Couple de coupe faible (≈ 0,05 N·m), mais
**aucune courbe couple-vitesse** n'est disponible : BLOCKED. L'arbre Ø12 sur 6001 non préchargés plie et joue de
20 à 40 µm à la face de la pièce (H) : à remplacer. Un mandrin tournant sur un berceau PLA pose un risque d'éjection
et de balourd : **revue de sécurité qualifiée obligatoire**.
