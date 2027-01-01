# Module A : résultats (générés par `python3 analyse.py`, ne pas éditer)

Calculs et simulations sur **hypothèses** de raideur, masses supposées, contacts collés. **Aucune mesure.**

## Décomposition à la pire pose (brut 200, 50 N, 5 axes, un réducteur taille 32)

| Source | µm |
|---|---|
| basculement du roulement de sortie (éléments finis, au coin) | 11.8 |
| torsion du réducteur | 112.3 |
| torsion du berceau (éléments finis) | 12.7 |
| support du stator (éléments finis) | 2.2 |
| moteur maintenu, ramené par le réducteur | 2.7 |
| joints vissés du chemin de A (calcul r6) | 0.6 |
| mouvement perdu 1 arcmin (effort alterné) | 80 |
| pesanteur : torsion sous le couple restant | 46.5 |

Bras : 274 mm. Sous environ 18 N d'effort, la pesanteur non équilibrée maintient le jeu d'un seul côté. Les torsions s'ajoutent en série (pas d'autre interaction étudiée).

## Architectures, brut de 200

| Architecture | K, kN·m/rad | 1ᵉʳ mode côté pièce, Hz (éléments finis) | 5 axes µm/N | 3+2 µm/N | jeu A µm | pesanteur µm | 50 N 5 axes µm |
|---|---|---|---|---|---|---|---|
| 1 x taille 32 (r6) | 29.0 | 32.7 | 3.6791889131750573 | 1.7734909942323345 | 80 | 89.04307604059083 | 184 |
| 2 x taille 32 | 55.9 | 42.6 | 2.726797682472425 | 1.6618425475937928 | 0 | 77.23493305037323 | 136 |
| 1 x taille 40 (pessimiste) | 49.9 | 41.8 | 2.8457830508733535 | 1.6830442599861708 | 80 | 78.76550076256619 | 142 |
| 1 x taille 40 (fabricant) | 80.9 | 51.2 | 2.4210003929760697 | 1.5916510081960813 | 80 | 73.30161254975127 | 121 |
| 2 x taille 40 (pessimiste) | 93.7 | 51.9 | 2.327377198748458 | 1.5691933760085384 | 0 | 72.0974767952972 | 116 |
| 2 x taille 40 (fabricant) | 146.6 | 60.1 | 2.1149908725780513 | 1.502443010664586 | 0 | 69.36604467537772 | 106 |
| câbles sur secteur R160, tambour Ø40, NEMA34 | 18.3 | non calculé | 5.153021927294364 | 1.8332396391604284 | 0 | 114.74722850817172 | 258 |
| taille 32 + courroie 3:1 | 19.3 | non calculé | 4.93364348507765 | 1.8267833369642934 | 27 | 110.89373233399601 | 247 |

**Les colonnes µm/N, µm et pesanteur reposent sur la structure r6, palier gauche soudé** (optimiste : 0,48 au lieu de 0,53 µm/N au point testé, torsion du berceau en partie comptée deux fois). Seuls les modes et le tableau d’éléments finis plus bas sont corrigés.

Deux réducteurs : jeu supposé **nul** s'ils sont préchargés l'un contre l'autre (non démontré).

## Efforts, flexion en µm (5 axes / 3+2)

**1 x taille 32 (r6)**

| Brut | 10 N | 20 N | 50 N | 100 N | fréquence de A seule, Hz |
|---|---|---|---|---|---|
| 50 | 17 / 14 | 33 / 28 | 84 / 71 | 167 / 142 | 67.5 |
| 100 | 21 / 14 | 42 / 28 | 106 / 69 | 211 / 138 | 61.5 |
| 200 | 37 / 18 | 74 / 35 | 184 / 89 | 368 / 177 | 32.5 |

**2 x taille 32**

| Brut | 10 N | 20 N | 50 N | 100 N | fréquence de A seule, Hz |
|---|---|---|---|---|---|
| 50 | 14 / 14 | 29 / 28 | 72 / 71 | 143 / 142 | 93.7 |
| 100 | 17 / 14 | 34 / 27 | 84 / 68 | 169 / 137 | 85.5 |
| 200 | 27 / 17 | 55 / 33 | 136 / 83 | 273 / 166 | 45.2 |

**1 x taille 40 (fabricant)**

| Brut | 10 N | 20 N | 50 N | 100 N | fréquence de A seule, Hz |
|---|---|---|---|---|---|
| 50 | 14 / 14 | 28 / 28 | 71 / 71 | 142 / 142 | 112.8 |
| 100 | 15 / 14 | 31 / 27 | 77 / 68 | 155 / 136 | 102.8 |
| 200 | 24 / 16 | 48 / 32 | 121 / 80 | 242 / 159 | 54.3 |

**2 x taille 40 (fabricant)**

| Brut | 10 N | 20 N | 50 N | 100 N | fréquence de A seule, Hz |
|---|---|---|---|---|---|
| 50 | 14 / 14 | 28 / 28 | 71 / 71 | 142 / 141 | 151.9 |
| 100 | 14 / 14 | 28 / 27 | 70 / 68 | 141 / 136 | 138.4 |
| 200 | 21 / 15 | 42 / 30 | 106 / 75 | 211 / 150 | 73.2 |

## Sensibilité (brut 200)

| Cas | 5 axes µm/N | pesanteur µm | fréquence de A seule, Hz |
|---|---|---|---|
| réducteur x0.5 | 5.857042061677008 | 127.11270107790789 | 23.8 |
| réducteur x1 | 3.6791889131750573 | 89.04307604059083 | 32.5 |
| réducteur x2 | 2.8204226805256702 | 78.43927256149259 | 43.2 |

Mouvement perdu au bras de la décomposition : 0.33′ → 26 µm, 1.0′ → 80 µm, 2.0′ → 160 µm.

## Éléments finis : structure et vérifications

Raideurs en torsion (kN·m/rad), maille fine : berceau tenu d'un côté 295.4, des deux côtés 428.6, support de stator 1746.9.

| Cas (A = 0) | 1ᵉʳ mode Hz | µm/N au coin |
|---|---|---|
| A rigide | 71.3 | 0.531 |
| 1 x taille 32, hypothèse r6 (33,5) | 32.7 | 2.319 |
| 1 x taille 32, K1 fabricant (67) | 42.2 | 1.429 |
| 1 x taille 40, moitié du K1 (65) | 41.8 | 1.457 |
| 1 x taille 40, K1 fabricant (130) | 51.2 | 0.996 |
| 2 x taille 32 (33,5) | 42.6 | 1.397 |
| 2 x taille 32 (67) | 52.3 | 0.948 |
| 2 x taille 40 (65) | 51.9 | 0.962 |
| 2 x taille 40 (130) | 60.1 | 0.728 |
| défaut r6 (palier plein) : A rigide | 74.4 | 0.484 |
| défaut r6 (palier plein) : 1 x taille 32, hypothèse r6 (33,5) | 63.8 | 0.639 |
| maille 16 : 1 x taille 32, hypothèse r6 (33,5) | 32.7 | 2.33 |
| maille 16 : 2 x taille 40 (130) | 59.8 | 0.738 |
| A rigide, raideur ×100 : nominal | 71.3 | 0.531 |
| A rigide, raideur ×100 : palier_gauche | 71.6 | 0.53 |
| A rigide, raideur ×100 : basculement_sortie_reducteur | 94.0 | 0.296 |

## Équilibrage passif, couple restant (N·m)

| Brut | aucun | vérin r6 | ressort de longueur nulle (ancrage mm) | contrepoids à 100 mm (kg) |
|---|---|---|---|---|
| 50 | 3.6 | 3.6 (0 N) | 3.6 (décroché) | 3.6 |
| 100 | 1.1 | 1.1 (0 N) | 1.1 (décroché) | 1.1 |
| 200 | 24.5 | 4.9 (350 N) | 2.5 (198) | 24.9 |

Brut de 200 de masse réduite, réglage inchangé : 100 % → 2.5 N·m, 50 % → 16.7 N·m, 75 % → 9.5 N·m.

## Pannes : couple à retenir

| Situation | N·m |
|---|---|
| équilibrage réglé, brut 200 | 2.5 |
| équilibrage absent, brut 200 | 24.5 |
| un des deux demi-ressorts rompu, brut 200 | 13.5 |
| réglage 200 resté avec le brut de 50 | 30.4 |
| réglage 50 resté avec le brut de 200 | 24.5 |
| vérin r6 absent, brut 200 | 24.5 |
| vérin r6 réglé 200 avec le brut de 50 | 30.2 |

Chute libre sans retenue, brut 200 : 35 J à la butée, 10 rad/s. Pion dans des trous tous les 15° : choc d'environ 620 N·m (écarté).
