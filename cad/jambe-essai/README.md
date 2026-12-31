# Jambe d'essai en triangle

Date : 2026-12-29. **Éprouvette de mesure**, pas une pièce de la machine : aucune énergie, aucun organe tournant. Non relue ; cotes du commerce supposées.

![Aperçu](apercu.png)

Deux tiges M8 en triangle entre une rotule (haut) et un pivot à deux roulements (bas). Raison : sous 30 N de côté, une barre PLA pleine de 20 × 20 mm fléchirait d'environ 330 µm ; le triangle, environ 3 µm **hors liaisons** ([calcul](sortie_calcul.txt)). Les tiges métalliques sont l'exception à l'impression, justifiée par la rigidité.

> **Ne pas acheter ni imprimer pour l'instant.** La [simulation](../../studies/L6-simulation/README.md) donne environ 77 µm de flèche latérale sous 30 N (et non 3 µm). Ce dessin est à remplacer.

## 1. Acheter (sources : [règles](../../bom/approvisionnement.md))
| Qté | Article | Où |
|---|---|---|
| 1 | Tige filetée M8, 1 m : 2 × 55 mm (tiges) + environ 150 mm (axe) | [Castorama](https://www.castorama.fr/tige-filetee-en-acier-inoxydable-a2-diametre-8-mm-x-1-m/3663602754527_CAFR.prd) |
| 14 | Écrous M8, et 8 rondelles M8 Ø16 | Castorama |
| 1 | Vis M6 × 30 avec écrou et rondelles ; 2 écrous M6 | Castorama |
| 2 | Équerres acier, une planche épaisse, 2 serre-joints | Castorama |
| 2 | Roulements 608 | Amazon, expédié par Amazon |
| 1 | Rotule à tige mâle M6, type SA6 T/K (filetage à droite) | [Amazon](https://www.amazon.fr/OTOTEC-Roulements-M6x1-0mm-Hydraulique-Amortisseur/dp/B08LVMC7M5), expédition à vérifier |
| 1 | Comparateur au **0,001 mm** avec support magnétique (plaque acier) | Amazon, expédié par Amazon |

## 2. Mesurer avant d'imprimer
Sur la rotule reçue : distance du **centre de la bille à la face d'appui de la tête, écrou posé**. Supposée 20 mm (`OEIL` dans [jambe.py](jambe.py)). Vérifier aussi les écrous M8 (13 sur plats) et les roulements (22 × 7).

## 3. Imprimer
[pied.stl](pied.stl) (84 × 54 × 28 mm) et [tete.stl](tete.stl) (46 × 42 × 20 mm), PLA, posées à plat sur la grande face. Départ supposé : 6 périmètres, remplissage 60 %. Supports dans les logements de roulements si besoin.

## 4. Monter
1. Pousser les roulements dans le pied (ajustement `JEU_AJUST` à régler si nécessaire).
2. Glisser les écrous et rondelles dans les fenêtres, visser les deux tiges, serrer de part et d'autre de chaque semelle (quatre écrous par tige), sans écraser le plastique.
3. Placer un écrou M6 dans la fente de la tête, visser la rotule, bloquer avec le second écrou.
4. Passer l'axe M8 dans les deux roulements ; un écrou de chaque côté contre la bague intérieure, serrés doucement jusqu'à supprimer le jeu **en gardant une rotation libre**. Fixer l'axe aux équerres (un écrou de chaque côté de chaque équerre).

## 5. Mesurer
Charges : bouteilles d'eau (0,5 / 1 / 2 / 3 L ≈ 5 / 10 / 20 / 30 N), suspendues par une ficelle. Garder les pieds hors de la zone de chute.

| Essai | Position | Charge | Lecture |
|---|---|---|---|
| A, latéral (le plus important) | planche verticale, **axe vertical**, jambe horizontale, rotule libre | à la rotule, vers le bas | sous la tête |
| B, traction | rotule fixée en haut par la vis M6, jambe pendante | à l'axe du pied, réparti des deux côtés | sous le pied |

Pour chaque essai : 0 → 5 → 10 → 20 → 30 → 0 N, trois fois. Noter **toutes** les lectures, la température et le retour à zéro. En A, mesurer aussi le déplacement du pied, et le soustraire en tenant compte du bras de levier (à défaut, noter les deux valeurs brutes).

## 6. Décider (seuils d'étude proposés)
Raideur = charge / déplacement, en N/µm.

| Résultat latéral | Suite |
|---|---|
| ≥ 8 | hypothèse de [L3](../../studies/L3-double-tripode/README.md) à peu près tenue : passer au tripode |
| 1 à 8 | renforcer les liaisons et recommencer |
| < 1 | liaisons imprimées insuffisantes : revoir la conception |

Jeu (écart au retour à zéro) visé : 10 µm au plus. Envoyez-moi les lectures brutes : je recalcule la machine avec.

Générer les fichiers : `python3 cad/jambe-essai/jambe.py` ([dépendances](requirements.txt)). Le script contrôle les interférences avec tiges, écrous et rondelles, pas avec les clés ni la rotule réelle.
