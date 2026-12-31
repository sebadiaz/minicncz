# Quelle matière, pour quelle pièce

**Première maquette manuelle : PLA.** Facile, sans enceinte, plateau froid possible. Elle sert à monter, régler et mesurer, **pas à usiner**.

## Comparaison
Ordres de grandeur. Tg : extraits de recherche non ouverts. Rigidité apparente : hypothèses de [raideur.py](raideur.py), **à mesurer**.

| | PLA | PETG | ABS / ASA | Métal |
|---|---|---|---|---|
| Rigidité apparente imprimée | 1,5–3 GPa | 0,9–1,8 | 1–2 | 70–200 |
| Ramollit vers (Tg) | 60 °C | 75–80 °C | 100–105 °C | sans objet |
| Serrage maintenu dans le temps (fluage) | mauvais, pire à chaud | discuté, sources contradictoires | meilleur | bon |
| Choc | casse net | plie | assez bon | bon |
| Sur une Tronxy X1 | oui | plateau chauffant souhaitable | plateau 90–110 °C et enceinte : douteux | sous-traité ou acheté |

## Par pièce
| Pièce | Ce qu'elle subit | Maquette | Pour couper un jour |
|---|---|---|---|
| molettes, pièce de réglage, bague de réduction | rien | PLA | même chose |
| bouts d'axe, chariots | serrage permanent, chocs faibles | PLA | à comparer au banc : PLA, PETG, ABS si possible |
| colonne | serrage des tirants, raideur | PLA | la plus raide **qui garde son serrage** ; rondelles larges |
| berceau, support et collier d'outil | bras de levier, vibrations | PLA | matière choisie après essai de raideur et de fluage, sinon plaque d'alu |
| corps de broche | chaleur des roulements, serrage, sécurité | PLA, à la main seulement | **aucun plastique admis à ce jour** ; bloc alu probable |
| nez, pince, mandrin, axe, bagues d'arrêt, vis | retiennent la pièce | acier du commerce | acier du commerce, jamais imprimé |

## Comment choisir, sans étude longue
Imprimer **deux fois `bout_palier` et `chariot`**, une par matière disponible ; les passer au [banc](banc/README.md) ; recommencer la rigidité après 7 jours serrés. Garder celle qui
bouge le moins **après** 7 jours. Ni le PLA ni le PETG ne sont déclarés bons pour l'usinage : aucune donnée ici ne le montre.

[Calcul comparé](../../studies/validation-mecanique-simple/README.md), 5 N, hypothèse nominale : PLA 108 µm, ABS 140, PETG 146. Le fluage n'y est pas : aucune valeur sûre trouvée.

Sources à ouvrir : [fluage du PLA imprimé](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7764475/), [Tg comparées](https://3dprintcalcs.net/guides/pla-vs-petg-vs-abs/),
[fluage](https://www.ryandynamics.com.au/insight/materialcreep/).
