#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Extraction unique des souplesses L10 (pose par pose, element par element) vers souplesses_l10.json.
RELANCE CalculiX (un seul fil) sur la geometrie L10, car L10 n'a pas conserve ces matrices. N'ecrit rien dans L10 :
execute le texte de raideur_l10.py jusqu'a sa section d'affichage. A relancer seulement si les entrees changent
(empreintes SHA-256 enregistrees)."""
import json, sys, time
from pathlib import Path
import numpy as np

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from empreintes import RACINE, empreintes, versions  # noqa: E402
ETUDES = ICI.parent
SRC = ETUDES/"L10-tour-fraiseuse"/"raideur_l10.py"
t0 = time.time()
code = SRC.read_text().split('print(f"\\nFleche sous')[0]
g = {"__file__": str(SRC), "__name__": "l10"}
exec(compile(code, str(SRC), "exec"), g)
v = g["VARIANTES"]["L10 C 60/16 + frein indexe"]
v0 = g["VARIANTES"]["L10 (6806, mandrin, C 14/8)"]
A, M = g["A"], g["M"]
res = {}
v2 = g["VARIANTES"]["V2 montants + bras de berceau epaissis (EF)"]
for cle, var in (("indexe_6016", v), ("L10_148", v0), ("V2", v2)):
    res[cle] = {}
    for n in g["NIVEAUX"]:
        poses = []
        for mode, nom, e, p in g["POSES"]:
            x, y, z, bp, bo, c = e
            P = np.array([x, 0, M.ZP]) + A.Ry(bp) @ (A.Rz(c) @ p)
            nq = A.Ry(e[3]) @ A.Rz(e[5]) @ g["normale"](mode, nom, p)
            poses.append(dict(mode=mode, op=nom, e=list(map(float, e)), P=P.tolist(), n=nq.tolist(),
                              el=[[nm, C.tolist()] for nm, C in g["chaine"](var, n, mode, e, p)]))
        res[cle][n] = poses
importes = sorted({str(Path(m.__file__).resolve().relative_to(RACINE)) for m in list(sys.modules.values())
                   if getattr(m, "__file__", None) and Path(m.__file__).resolve().is_relative_to(RACINE)})
(ICI/"souplesses_l10.json").write_text(json.dumps(dict(unite="mm/N", importes=importes, versions=versions(),
                                                      empreintes=empreintes(importes), variantes=res)))
print("modules du depot importes :", importes)
print(f"ecrit en {time.time()-t0:.0f} s")
