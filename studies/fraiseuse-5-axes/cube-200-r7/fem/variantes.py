# SPDX-License-Identifier: GPL-3.0-only
"""Variantes côté outil, pose (0,0,0) et (141, 0, -80), mailles 20 : python3 variantes.py [noms...]
Résultats cumulés dans ../resultats/portique.json"""
import json
import os
import subprocess
import sys
from pathlib import Path

V = {"r6": {}, "jambes de force": {"jambes": True}, "patins X à ±95": {"ecartX": 95}, "patins Z à ±95": {"ecartZ": 95},
     "chariot X acier": {"chariot": "acier"}, "coulant tube acier ep 4": {"coulant": "acier"}, "patins 2 fois plus raides": {"patins": 2},
     "retenue": {"ecartX": 95, "ecartZ": 95, "chariot": "acier", "coulant": "acier"},
     "retenue + patins x2": {"ecartX": 95, "ecartZ": 95, "chariot": "acier", "coulant": "acier", "patins": 2},
     "proposition r7": {"jambes": True, "chariot": "acier", "coulant": "acier"}}
POSES = [(0, 0, 0), (141.42, 0, -80)]
SORTIE = Path(__file__).resolve().parents[1]/"resultats/portique.json"


def une():
    import machine as M
    D, out = M.ICI.parent, []
    for X, Y, Z in POSES:
        for h in (20, 19, 21.5):
            try:
                m, fix = M.modele("outil", D, h, X=X, Y=Y, Z=Z)
                p = m.proche((X, Y, M.pointe0(str(D))+Z), 3.1, "^fraise")
                out.append(round(M.norme(M.flexion(m, fix, p)), 3))
                break
            except AssertionError as e:
                if "jacobian" not in str(e) or h == 21.5:
                    raise
    print("RES", json.dumps(dict(um_par_N=out, modes_Hz=[round(x, 1) for x in m.frequences(fix, 2)], masse_kg=round(m.masse(), 1))))


if __name__ == "__main__":
    if sys.argv[1:] == ["une"]:
        une()
    else:
        res = json.loads(SORTIE.read_text()) if SORTIE.exists() else {}
        for nom in sys.argv[1:] or V:
            r = subprocess.run([sys.executable, __file__, "une"], env=dict(os.environ, R7_PORTIQUE=json.dumps(V[nom])),
                               capture_output=True, text=True)
            res[nom] = json.loads(r.stdout.split("RES ")[1]) if "RES " in r.stdout else dict(erreur=(r.stderr or r.stdout)[-400:])
            print(nom, res[nom], flush=True)
            SORTIE.write_text(json.dumps(res, indent=1, ensure_ascii=False)+"\n")
