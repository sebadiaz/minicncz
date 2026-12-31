# SPDX-License-Identifier: GPL-3.0-only
"""Que gagne-t-on si un groupe devient 100 fois plus raide ?  python3 sensibilite.py <dossier> -> ../resultats/sensibilite_<nom>.json"""
import json
import sys
from pathlib import Path
import machine as M

dossier = Path(sys.argv[1]).resolve()
GROUPES = dict(outil=dict(banc="^banc|^semelle Y", patins="^patin", rails="^rail", montants="montant", traverse="traverse|plaque rails",
                          coulant="coulant", broche="broche|nez|fraise|collier|equerre"),
               piece=dict(roulements_A="roulement A|^reducteur A", joint_C="RB joint|^reducteur C", joues="^joue", fond="^fond|^pont|^aile",
                          paliers="palier A|semelle A|support reducteur", plateau="plateau C|interface|palette|bride|tirant", arbres="^arbre|flasque"))
res = {}
for cote, groupes in GROUPES.items():
    pts = [(100, 100, 430)]
    ref = M.norme(M.souplesse(cote, dossier, pts, 20)[0][0])
    res[cote] = dict(reference=round(ref, 3))
    for nom, motif in groupes.items():
        res[cote][nom] = round(M.norme(M.souplesse(cote, dossier, pts, 20, durcit=motif)[0][0]), 3)
        print(cote, nom, res[cote][nom], "ref", res[cote]["reference"], flush=True)
(M.ICI.parent/"resultats").mkdir(exist_ok=True)
(M.ICI.parent/f"resultats/sensibilite_{dossier.name}.json").write_text(json.dumps(res, indent=1)+"\n")
