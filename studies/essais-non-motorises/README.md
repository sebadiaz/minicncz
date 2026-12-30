# Cinq essais non motorisés, pour revue qualifiée

Date : 2026-12-30. Lot L8 des [lots](../../docs/13-lots.md) ; critères repris de la [matrice des modules](../modules/README.md).
**Tous les essais : NOT RUN.** Rien n'est commandé, imprimé ni mesuré. Ce dossier n'autorise rien : il faut d'abord une revue qualifiée
([sécurité](../../docs/05-securite.md)) et l'accord d'achat. Aucun essai ne demande de tour, de CNC ni de moteur.

| Ordre | Essai | Seuil, µm | U permise (quart) | U sans levier | U retenue bas / central / haut | Résultat attendu (calcul) |
|---|---|---|---|---|---|---|
| 1 | [GT-T2](protocoles/GT-T2.md) écrou, hystérésis | 10 | 2,5 | 4,5 | 0,5 / 1,1 / 2,45 | PASS |
| | saut avant 36 N | 10 (proposé) | 2,5 | 7,0 | 0,7 / 1,5 / **3,3** | PASS |
| 2 | [GT-T1](protocoles/GT-T1.md) patins, retour | 10 | 2,5 | 4,5 | 0,5 / 1,1 / 2,45 | dépend de la précharge reçue |
| | raideur 4 N/µm, soit ±50 N | 25 | 6,25 | 4,6 | 0,7 / 1,2 / 2,5 | idem |
| 3 | [GT-T4](protocoles/GT-T4-T5.md) glissement en 24 h | 5 | 1,25 | 7,0 | 0,3 / 0,4 / 0,7 | INCONNU |
| | décalage au serrage | 10 | 2,5 | 9,0 | 0,9 / 1,9 / **4,0** | INCONNU |
| | [GT-T5](protocoles/GT-T4-T5.md) goupille | 10 | 2,5 | 7,0 | 0,7 / 1,5 / **3,3** | INCONNU |
| 4 | [E1](protocoles/E1.md) repose | 20 | 5 | 7,0 | 0,8 / 1,6 / 3,3 | 21 µm : zone grise |
| 5 | [PP-T1](protocoles/PP-T1.md) broche | 5 | 1,25 | 2,3 | 0,2 / 0,55 / 1,24 | 6,8 µm : **FAIL avec PB1** |

U élargie, k = 2, **calculée sur hypothèses** (composantes du [module métrologie](../modules/metrologie/README.md), plus le pivot du levier ;
colonne « sans levier » : valeur centrale). En gras : quart dépassé au cas haut ; l'essai à blanc décidera.

**Un comparateur au 0,001 mm posé directement ne suffit pas** : il dépasse le quart du seuil partout, sauf pour la raideur des patins. Les seuils restent ; la mesure est amplifiée.

## Règles communes
**Levier ×5** ([schéma](schemas/levier.svg)) : bras de 20 et 100 mm, plat métallique, pivot fait d'une lame de clinquant de 0,1 mm, sans jeu.
Un contrepoids ramène l'effort de touche sous 0,3 N : sinon le ressort du comparateur, multiplié par 5, pousserait la pièce et fermerait le jeu.
Pour une mesure horizontale, levier coudé, axe du pivot horizontal. Le glissement de 24 h ajoute un bras de 400 mm : ×25.

**Trois preuves dans chaque fiche, avant l'essai**
1. *Rapport* : cale d'épaisseur connue sous la touche, 5 fois. Le script calcule l'amplification ; personne ne la saisit à la main.
2. *Essai à blanc* : mêmes charges, mais accrochées à côté, ou relecture sans rien toucher. Il mesure la souplesse du support et la dérive.
3. *Instrument* : référence, étalonnage, erreur maximale. Sans eux, pas de PASS.

**Souplesse du support** : le comparateur est porté par la pièce qui sert de référence (la vis, les rails, le socle, le bloc-palier), jamais par la table ; et il lit un bras non chargé.

**Charges** : masse pesée à 5 g, F = m × 9,81. Mesurer d'abord la masse qui fait démarrer la poulie : ≤ 1 % de la charge. Poser sans choc, lire après 30 s, commencer par un cycle non noté.
Température notée ; plus de 2 K d'écart dans une série interdit de conclure. Une seule personne pose et lit.

**Sécurité** : masses au plus à 30 mm au-dessus d'un bac garni, retenues par une sangle indépendante ; pieds et mains jamais dessous ; montage bridé ; lunettes pour ressorts et serrages dans le PLA ;
bagues, manches et cheveux loin des fils ; enfants et animaux dehors. **Arrêt immédiat** : craquement, fissure, fil abîmé, bridage qui bouge, masse qui balance, doute.
Décharger d'abord, regarder ensuite. La tenue des pièces imprimées des montages n'est pas calculée : point à traiter en revue.

## Décision
W = U, plus l'incertitude de la moyenne (95 %) quand on moyenne. **PASS** si valeur + W ≤ seuil ; **FAIL** si valeur − W > seuil ; sinon **INDÉTERMINÉ**.
U au-dessus du quart, lecture manquante ou étalonnage absent : INDÉTERMINÉ, jamais PASS. Aucune valeur surprenante n'est supprimée.
Une seule prolongation est permise, décidée d'avance : 10 cycles de plus pour les moyennes, aucune pose de plus pour les étendues. « Mieux au deuxième essai » n'est pas un PASS : garder les deux fiches.

```
python3 -B analyse.py                    # les cinq fiches ; --autotest : données SYNTHÉTIQUES ; --fiches : fiches vides
python3 -B analyse.py fiches/GT-T2.csv   # code 0 PASS, 1 FAIL, 2 INDÉTERMINÉ, 3 NOT RUN, 4 illisible
python3 -B dimensionnement.py            # incertitudes, répétitions, masses, prédictions -> sortie.txt
```
[analyse.py](analyse.py) n'a besoin que de Python. Les fiches de `fiches/` contiennent le plan (numéro, sens, charge prévue) et **aucune lecture**.
Remplir masse pesée, lecture brute en µm (celle du cadran), instrument, remarque ; la charge prévue n'est pas une mesure.

## Matériel : [materiel-minimal.csv](materiel-minimal.csv)
27 lignes, prix INCONNUS. Pour commencer par GT-T2 et GT-T1 : 19 lignes (`noyau_T2_T1`), dont **6 articles à décider** : comparateur au 0,001, clinquants,
vis Tr8x2 et 2 écrous, ressort, 2 rails, 4 patins. Les roulements 688, le PLA et la visserie complètent. **Le mainteneur ne possède aucun de ces outils** (2026-12-30) : les 27 lignes sont donc à se procurer.
Vis, écrous, rails et patins resservent sur la machine si l'essai passe. Sept lignes manquent dans la BOM.

## Points à trancher en revue
1. **GT-T2** : des paliers de 5 N ne montrent pas 36 N : palier ajouté. « Saut » n'était pas défini : 10 µm proposé.
2. **GT-T1** : le poids peut cacher le jeu ; le script refuse PASS si le jeu extrapolé dépasse 10 µm.
3. **PP-T1** : le modèle prévoit un échec avec PB1. Le lancer seulement pour vérifier le modèle, ou attendre PB3 : à choisir avant l'achat.
4. **E1 et GT-T5** : 10 poses ne couvrent 90 % des poses futures qu'avec 26 % de confiance, 20 poses avec 61 %. Un PASS restera une preuve faible.
5. Goupille : angles 0, 45 et 90° seulement ; ±30° à ajouter si le disque de Bo diffère.

## Verdict du lot et limites
Dossier : **prêt pour revue**. Incertitude ≤ quart du seuil : **PASS par le calcul au central** ; au cas haut, **NON TENU** pour 3 grandeurs sur 9. Essais physiques : **NOT RUN**.
- Pivot du levier, dispersion d'un cycle, frottement et coefficient de serrage des vis sont des hypothèses.
- Les montages n'existent qu'en schéma : ni CAO, ni STL, ni calcul de tenue, ni contrôle d'encombrement. Levier jamais construit.
- Un PASS vaut pour les pièces mesurées, à neuf, à température ambiante. Il ne valide ni la coupe, ni la sécurité.
- Relecture indépendante : non faite.
