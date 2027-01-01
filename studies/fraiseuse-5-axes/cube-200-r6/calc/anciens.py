# SPDX-License-Identifier: GPL-3.0-only
"""Rassemble les matrices d'éléments finis r3, r4, r5 (caches de leurs études) dans resultats/anciens.json.gz.
Regénérer les caches : FEM_CACHE=A python3 r4/fem/etude.py && ... r4/fem/accessible.py ; FEM_CACHE=B r5/fem/etude.py.
python3 anciens.py A B"""
import glob
import gzip
import json
import os
import re
import sys
from pathlib import Path

a, b = sys.argv[1:3]
sortie = {}
for rev in ("r3", "r4"):
    outil = {}
    for f in glob.glob(f"{a}/acc_{rev}_*.json"):
        outil[os.path.basename(f)[len(f"acc_{rev}_"):-5]] = json.load(open(f))
    piece = [v for f in sorted(glob.glob(f"{a}/piece_{rev}_*.json")) for v in json.load(open(f))]
    sortie[rev] = dict(outil=outil, piece=piece)
outil = {os.path.basename(f)[6:-8]: json.load(open(f))["M"] for f in glob.glob(f"{b}/outil_*_20.json")}
piece = []
for f in sorted(glob.glob(f"{b}/piece_200_*_1.0_30.json")):
    A, C = map(int, re.findall(r"piece_200_(-?\d+)_(\d+)_", f)[0])
    piece += [dict(A=A, C=C, point=i, pos=v["pos"], M=v["M"]) for i, v in enumerate(json.load(open(f))["coins"])]
poids = {f"r5_200_{A}_{C}": json.load(open(f"{b}/poids_200_{A}_{C}.json")) for A in (-90, -45, 0, 45, 90) for C in (0, 45)}
sortie["r5"] = dict(outil=outil, piece=piece, poids=poids)
for r, v in sortie.items():
    assert len(v["piece"]) == 80 and len(v["outil"]) >= 27, (r, len(v["piece"]), len(v["outil"]))
with gzip.open(Path(__file__).resolve().parents[1]/"resultats/anciens.json.gz", "wt") as h:
    json.dump(sortie, h)
print({r: (len(v["piece"]), len(v["outil"])) for r, v in sortie.items()})
