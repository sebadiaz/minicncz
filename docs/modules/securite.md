# Module : sécurité

**Fonction** : empêcher éjection, écrasement, mouvement inattendu ; autoriser ou refuser toute fabrication et mise sous
tension.
**Interfaces** : tous les modules ; arrêt et isolement indépendants de la [commande](commande.md) ; confinement autour du
porte-pièce et de la broche.
**Exigences** : [règles de sécurité](../05-securite.md), [registre des risques](../09-registre-risques.md).
**Preuves** : [analyse préliminaire](../../studies/L10-tour-fraiseuse/risques.md) ; aucune revue qualifiée.
**Défauts ouverts** : confinement, interverrouillage et arrêt non conçus ; nez, mandrin et porte-outil sans calcul de
tenue. **C12 : BLOCKED.**
**Tests ciblés** : aucun test automatique ne peut lever ce blocage.
