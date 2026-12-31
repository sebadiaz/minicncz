# Sources et limites

- Chen et al., comparaison des mécanismes Sprint Z3 et A3 : https://doi.org/10.5772/57458 — cinématique 1T2R, transmission d'efforts.
- Revue de machines à cinématique parallèle : https://ira.lib.polyu.edu.hk/bitstream/10397/104025/1/1-s2.0-S089069552400004X-main.pdf — état de l'art, pas validation MiniCNCZ.
- Double-sided milling dual collaborative PKMs : https://www.sciencedirect.com/science/article/pii/S0924013621003551 — deux machines collaboratives, pas un tour-fraiseur identique.
- Optimisation de la rigidité et redondance : https://doi.org/10.1016/j.rcim.2018.07.001 — orientation/posture.
- Starrag Ecospeed F/Sprint Z3 : https://www.starrag.com/fr-fr/frontend/machine-series/view?machine_series_id=3 — précédent industriel ±45°, fabricant ; non transposable sans calcul.
- Mazak INTEGREX : https://www.mazak.com/fr-fr/produits/integrex-i-500/ — tournage-fraisage conventionnel.
- Modulathe V2 : https://github.com/kachurovskiy/modulathe/blob/master/v2/README.md — bâti et fabrication, pas un axe C prouvé ; moule de 800 mm à redécouper pour X1.
- AC Rotary Table : https://github.com/mallemann/ac-rotary-table — précédent ouvert, prototype sans précision chiffrée certifiée.
- LinuxCNC : https://linuxcnc.org/docs/html/motion/5-axis-kinematics.html ; https://linuxcnc.org/docs/stable/html/gcode/m-code.html#mcode:m19 — cinématique et orientation broche ; M19 n'est pas une interpolation C.
- FreeCAD : https://www.freecad.org/releases/26-3/#cam-goes-multi-axis — 3+2 indexé, pas preuve d'une chaîne FAO complète tour-fraisage.
- Claude Code : https://code.claude.com/docs/en/sub-agents — agents de projet.

## Ajouts L1 (consultés le 2026-12-28)

Les sites d'éditeurs étaient bloqués : sauf mention « lu », seuls des extraits de moteur de recherche ont été vus. Aucun chiffre n'est à reprendre sans lecture du texte. Licences non vérifiées sauf mention.

- Li, Hervé, 2010, « 1T2R parallel mechanisms without parasitic motion », IEEE T-RO 26(3):401-410, https://doi.org/10.1109/TRO.2010.2047528 — géométries sans parasite ; théorique.
- Nigatu, 2024, comparaison des têtes Z3 et A3, prépublication, https://arxiv.org/abs/2404.18575 — modèle, non généralisable.
- Nigatu et al., 2024, rigidité d'un 3-PRS dans les espaces parasite et d'orientation, https://arxiv.org/abs/2405.08418 — modèle.
- Fan et al., 2003, sensibilité d'une plateforme 3-PRS, IJMTM 43:1561-1569, https://www.sciencedirect.com/science/article/abs/pii/S0890695503002025 — calibration d'un prototype.
- Woodard et al., 2025, fraiseuse de bureau open source, Manufacturing Letters 44:1589-1596, https://doi.org/10.1016/j.mfglet.2025.06.178 — précision annoncée à vérifier ; structure imprimée non établie.
- Tejada Martinez et al., 2024, « Hybrid FFF/CNC », HardwareX, https://doi.org/10.1016/j.ohx.2024.e00536 — rugosité, pas précision dimensionnelle.

Compléments sur la liste ci-dessus :
- Revue PolyU : Russo et al., 2024, IJMTM 196:104118, https://doi.org/10.1016/j.ijmachtools.2024.104118 (extrait).
- « Optimisation de la rigidité et redondance » (rcim.2018.07.001) : **à vérifier**, le titre trouvé concerne un robot industriel sériel et non une machine parallèle.
- Modulathe V2 (README lu) : MIT, aucune précision mesurée publiée ; banc de 800 mm par défaut.
- AC Rotary Table (lu) : CERN-OHL-S-2.0 (matériel), CC BY-SA 4.0 (documentation).

Toute nouvelle source : auteur, titre, année, DOI/URL, date de consultation, résultats pertinents, limites, licence. Distinguer littérature, fabricant, hypothèse personnelle et mesure. Ne pas copier des plans propriétaires.
