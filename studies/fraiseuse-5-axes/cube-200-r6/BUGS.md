# Défauts ouverts r6

## Trouvés le 01-01-2027 ([module A](../module-a/README.md))

- **bloquant** : éléments finis, le palier gauche est un bloc plein ; l'arbre y est soudé et le berceau tenu des deux côtés (r4 et r5 aussi). « Structure côté pièce » et premier mode (74 Hz) optimistes ; les résultats r6 n'ont **pas** été recalculés.
- **majeur** : A à 33 Hz avec le brut de 200 (éléments finis corrigés), pas 35.
- mineur : l'empreinte « pièce » des éléments finis inclut des modules calibrés par maillage ; elle a changé une fois sans changement de géométrie (refus à tort : relancer).
- corrigé : balayage accepté sans ses poses de raffinement ; distances et plusieurs grandeurs arrondies avant comparaison au seuil.

## Revue indépendante du 01-01-2027 : **FAIL** sur la première version r6
| Constat | Suite |
|---|---|
| étrier de A sans mécanisme de serrage | redessiné et relu ; raideur du support recalculée à la hauteur des patins ; serrage à la clé (une molette ne donnait que 20 à 40 N·m) |
| pesanteur combinée en quadratique malgré le commentaire ; mouvement perdu divisé par 4 en 3+2 | corrigés (somme linéaire ; facteur 1) |
| résultats « à jour » acceptés à tort | éléments finis liés à l'empreinte des solides maillés ; recalculés |
| frottement du vérin omis | ajouté, à toutes les révisions |
| goupille trop courte | allongée, guidée ; trous non dessinés |
| manivelle et potence non constructibles | manivelle pincée, poteau en tube 60×60 |
| gain 3+2 dû à l'hypothèse de serrage | isolé dans la sensibilité de [RESULTATS](RESULTATS.md) |
| vérin absent avec 200, précharge, marge de bride C | affichés ; **non résolus** |

## Ouverts
| Gravité | Défaut |
|---|---|
| bloquant | précision : **aucune cible atteinte**, même 0,10 mm, dans les deux modes et pour les trois bruts |
| bloquant | pas de source d'achat conforme pour plaques et tubes ; alésages, disque Ø320, plateau Ø200 : tour nécessaire |
| bloquant | retenue Z en cas de rupture de vis absente |
| bloquant | brut de 200 sans vérin : 24,5 N·m, le frein secours (16 N·m au mieux) ne tient pas |
| majeur | 5 axes, brut de 200 : résonance de A à 35 Hz ; pas de gain sur r5, r4 plus rigide |
| majeur | à +110° l'outil n'atteint aucune face (coulant Z) : débattement utile −110 à +90° |
| majeur | vérin oublié avec un petit brut : environ 30 N·m, au-delà du frein secours ; pas de détrompeur |
| majeur | pose et dépose du vérin : précharge, glissière de détente non conçue |
| majeur | frein à ressort : rien trouvé en Ø ≤ 100 ; piste Ø102 de longueur non vérifiée ; pas de clavette dessinée |
| majeur | couple transmis par la flasque-support pincée de l'arbre gauche (environ 25 à 40 N·m) non vérifié |
| majeur | bride C : 2 kN radiaux sur la sortie du réducteur, capacité non vérifiée |
| majeur | câbles, fins de course, arrêt d'urgence, enceinte non dessinés ; porte-outil réduit à un écrou |
| majeur | bruts de 50 et 100 : fixation sur la rehausse non conçue |
| majeur | perçages et colonnettes non dessinés : contours, pas des plans de fabrication |
| majeur | serrage de A : 2 kN supposés à la clé, ni vis ni chape calculées ; 5 mm de guidage restant pour la goupille engagée |
| mineur | comparaison de pesanteur r4 / r6 : l'ordre dépend du signe du frottement du vérin |
| mineur | couloir de clé testé sur 60 mm (à 150 mm il bute sur le banc à A = +90°) ; main non modélisée |
| mineur | porte-à-faux de la manivelle (charge du vérin) non inclus dans la pesanteur |
