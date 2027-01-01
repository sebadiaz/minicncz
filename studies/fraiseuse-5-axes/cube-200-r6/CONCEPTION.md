# Conception r6

Pivot conservé 20 mm sous le dessus du plateau. Chiffres : [RESULTATS](RESULTATS.md).

| Défaut r5 | Réponse r6 | État |
|---|---|---|
| pesanteur sans torsion de A | vecteur structure + rotation de A, par coin | corrigé dans le calcul |
| comparaison à périmètre inégal | une seule convention de serrage et d'entraînement pour r3 à r6 | corrigé |
| bride C sous le cube | patin radial sur le chant, vis horizontale à l'avant ; couloir de clé testé à 5 angles et 3 bruts | corrigé dans le modèle |
| moteur Ø8 / réducteur Ø19 | douille 8 vers 19 des deux côtés, passages dans le palier, le pont et le flasque | dessiné, références à trouver |
| arbre gauche / joue | flasque-support boulonné sur la joue, arbre creux Ø40 × 5, joue percée | dessiné |
| rappel non constructible | vérin à gaz en **compression** par le haut (course utile 74 mm), pièce de catalogue | fiche lue, non achetable en un clic |
| serrage A sur petit disque | disque Ø320, étrier flottant à vis axiale au rayon 137, disque boulonné sur le moyeu | dessiné, détails à concevoir |
| aucune retenue automatique | frein à ressort sur l'arbre gauche + goupille d'indexage | frein non référencé aux cotes |
| écrou de broche absent | nez Ø34 (ER16) | modèle |
| câbles bouchés par la manivelle | manivelle en bride fendue autour de l'arbre, bout de l'arbre libre | modèle et éléments finis |

## Équilibrage : un réglage par brut
200 : vérin 350 N. 50 et 100 : vérin retiré (leur centre de gravité est près de l'axe). Contrepoids : exact mais environ 25 kg, sans place. Ressort de torsion : proche du vérin mais sur mesure. Moteur plus gros : ne change ni la torsion ni la chute.

## Ce que disent les résultats
- **3+2** : la r6 est la plus rigide des quatre, **grâce au grand disque** : au rayon de serrage de r4 et r5 l'avantage disparaît (RESULTATS, sensibilité). Serrée au rayon 62, la r6 serait moins rigide que r4 et r5 en 3+2. Le portique et le berceau dominent ensuite.
- **Pesanteur** : mieux que r3 et r5, **pas mieux que r4**.
- **5 axes** : aucun gain sur r5, et la r4 reste plus rigide. La cause est la raideur du réducteur (la moitié de l'erreur) ; seul un réducteur plus raide ou une transmission différente y changera quelque chose. **Recommandation : construire et qualifier en 3+2 d'abord.**
- Les assemblages boulonnés calculés pèsent quelques µm ; l'hypothèse de contact n'est pas vérifiée.
