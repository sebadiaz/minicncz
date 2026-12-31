#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Souplesse du berceau PLA autour d'une cartouche Ø57,15 x 76,2 (NB1), par l'EF du module porte-piece (importee, non recopiee).
Recalcule d'abord le cas RB3010 comme temoin. Cartouche rigide collee sur tout le logement : OPTIMISTE. ccx, 1 coeur, 2 min."""
import csv
import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path
sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location("ef_berceau", ICI.parent/"porte-piece/ef_berceau.py")
B = importlib.util.module_from_spec(s); s.loader.exec_module(B)
vrai = subprocess.run
B.subprocess.run = lambda *a, env=None, **k: vrai(*a, env=dict(os.environ, OMP_NUM_THREADS="1"), **k)
B.CAS["cartouche"] = (-55.0-76.2/2, None, 57.15/2, 76.2, 34)          # corps sous le plan -55 ; demi-largeur 34 comme RB3010
L = [["cas", "maille_mm", "noeuds", "face_um_5N_x", "face_um_5N_y"]]
with tempfile.TemporaryDirectory() as t:
    for cas, h in (("RB3010", 5.0), ("cartouche", 6.5), ("cartouche", 5.0), ("cartouche", 4.0)):
        n, r = B.calcule(cas, "bp", h, Path(t)); L.append([cas, h, n, *(f"{x:.2f}" for x in r)]); print(*L[-1], flush=True)
B.gmsh.finalize()
if abs(float(L[1][3])/6.55-1) > .01:
    sys.exit("temoin RB3010 non retrouve")
with open(ICI/"ef_cartouche.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f, lineterminator="\n").writerows(L)
