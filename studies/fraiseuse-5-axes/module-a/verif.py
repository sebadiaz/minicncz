# SPDX-License-Identifier: GPL-3.0-only
"""Empreinte du module A : ses scripts, ses paramètres et la géométrie r6 qu'il maille."""
import hashlib
import json
import subprocess
from pathlib import Path

ICI = Path(__file__).resolve().parent
R6 = ICI.parent/"cube-200-r6"
FEM = ["commun.py", "../cube-200-r6/fem/machine.py", "../cube-200-r6/fem/fem.py"]
SOURCES = {"structure": ["structure.py"]+FEM, "modes": ["modes.py", "params.json"]+FEM,
           "equilibrage": ["equilibrage.js", "params.json", "../cube-200-r6/calc/masses.js", "../cube-200-r6/calc/equilibrage.js"]}


def empreinte(nom):
    """Empreinte d'UN résultat : ses sources et les solides de la géométrie r6."""
    h = hashlib.sha256()
    for n in SOURCES[nom]:
        h.update((ICI/n).read_bytes())
    h.update(subprocess.run(["node", str(R6/"fem/solides.js"), str(R6), '{"A":0,"C":0,"brut":200}'], capture_output=True, check=True).stdout)
    return h.hexdigest()[:16]
