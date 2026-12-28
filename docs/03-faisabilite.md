# Faisabilité : premiers ordres de grandeur

Statut : calculs illustratifs, pas résultats de simulation ou essais. Le plateau cyclique est une inspiration pour l'orientation ; le rotor lui-même n'est pas à reproduire. Une architecture 1T2R nécessite une topologie de liaisons déterminée.

- Rigidité : une force hypothétique F = 100 N, erreur relative admissible 50 µm, impose une rigidité équivalente de 2 N/µm dans la direction de charge. Deux modules identiques en série, sans autres déformations, nécessiteraient chacun 4 N/µm. Bâti, serrage, outil et broches réduisent la marge. Une cible réaliste sera dérivée des efforts de coupe et du budget d'erreur.
- Jeu : à 100 mm du pivot, 0,05° produit environ 87 µm (r × theta en radians). Ne pas confondre résolution encodeur, répétabilité, exactitude ni jeu mécanique.
- Course : l'inclinaison d'un plateau ne donne pas directement sa course d'actionneur ; calculer le mécanisme fermé exact, les débattements d'articulations et le volume libre.
- Modes : mandrin en rotation de tournage, outil fixe ; mandrin immobilisé/indexé ou interpolé pour fraisage, broche outil en rotation. Les inclinaisons et orientations doivent avoir des plages et conditions de verrouillage distinctes.
- Double tripode : la flexibilité peut s'additionner. La redondance cinématique peut améliorer certaines postures mais aussi engendrer singularités, collision et fausse confiance. Mesurer la rigidité dans plusieurs configurations.
- Données manquantes : efforts réalistes pour pièces de référence, dimensions, faux-rond broches, jeu des articulations, fréquences propres, température, poids, budget. Pas de verdict numérique de fabricabilité à ce stade.

Prochaine étude : comparer A/B/C/D par modèles cinématiques et enveloppes de collision, avec un seul tripode comme premier sous-ensemble. Un modèle à blanc et une maquette non motorisée précèdent toute validation de coupe.
