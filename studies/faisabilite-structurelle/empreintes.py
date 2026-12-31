#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Empreintes des entrees du cache : scripts, CAO, versions des outils. Partage par extraire.py et modele.py."""
import hashlib, subprocess
from pathlib import Path
import gmsh

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
DOSSIERS = ("cad/compacte", "cad/grande", "cad/l10", "studies/L8-compacte", "studies/L9-grande",
            "studies/L10-tour-fraiseuse")


def fichiers(importes=()):
    """Tous les .py des dossiers ci-dessus, extraire.py, empreintes.py et les modules du depot reellement importes."""
    s = {f for d in DOSSIERS for f in (RACINE/d).glob("*.py")}
    s |= {ICI/"extraire.py", ICI/"empreintes.py"} | {RACINE/f for f in importes}
    return sorted(str(f.relative_to(RACINE)) for f in s)


def empreintes(importes=()):
    return {f: hashlib.sha256((RACINE/f).read_bytes()).hexdigest() if (RACINE/f).exists() else "absent"
            for f in fichiers(importes)}


def versions():
    ccx = subprocess.run(["ccx", "-v"], capture_output=True, text=True).stdout.strip()
    return dict(ccx=ccx, gmsh=gmsh.__version__)
