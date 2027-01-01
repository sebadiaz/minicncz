# SPDX-License-Identifier: GPL-3.0-only
"""Qui plie côté outil ? On raidit 100 fois un groupe à la fois.  python3 causes.py -> ../resultats/causes_outil.json"""
import json
import re
from pathlib import Path
import numpy as np
import fem
import machine as M

GROUPES = {"référence": None, "patins Y": "^patin Y", "patins X": "^patin X", "patins Z": "^patin Z", "montants": "^montant|^pied",
           "traverses et plaque": "^traverse|^plaque", "chariot X": "^chariot", "coulant et rails Z": "^coulant|^rail Z",
           "fixation de broche": "^collier|^equerre|^support haut", "banc": "^banc|^semelle Y|^rail Y"}


def souplesse(regex, X=0, Y=0, Z=0, h=20):
    D = M.ICI.parent
    s, mats = M.outil(D, Z, X, h, Y=Y)
    mats = dict(fem.ISO, **mats)
    if regex:
        for p in s:
            if re.search(regex, p["nom"]):
                m = mats[p["mat"]]
                mats["dur_"+p["mat"]] = (m[0]*100, m[1], m[2])
                p["mat"] = "dur_"+p["mat"]
    m = fem.Modele(s, h, materiaux=mats)
    return M.norme(M.flexion(m, M.fixer_banc(m), m.proche((X, Y, M.pointe0(str(D))+Z), 3.1, "^fraise")))


if __name__ == "__main__":
    ref, out = None, {}
    for nom, r in GROUPES.items():
        v = souplesse(r)
        ref = ref or v
        out[nom] = dict(um_par_N=round(v, 3), part_pct=round(100*(ref-v)/ref))
        print(nom, out[nom], flush=True)
    Path(__file__).resolve().parents[1].joinpath("resultats/causes_outil.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)+"\n")
