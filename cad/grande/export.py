#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""STL/STEP des pieces imprimees de la grande variante (jeu complet, communes comprises)."""
import runpy, sys
from pathlib import Path
sys.dont_write_bytecode = True
import grande  # noqa: E402,F401

sys.argv = ["export.py", str(Path(__file__).parent)]
runpy.run_path(str(Path(__file__).parents[1]/"compacte"/"export.py"), run_name="__main__")
