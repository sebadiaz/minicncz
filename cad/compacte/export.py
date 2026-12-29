#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Exporte les pieces imprimees en STL (versionnes) et STEP (non versionnes)."""
import sys
from pathlib import Path
import numpy as np
import gmsh
import trimesh
sys.dont_write_bytecode = True
import modele as M  # noqa: E402

ICI = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
(ICI/"stl").mkdir(exist_ok=True)
for nom, (_, mat, forme) in M.pieces().items():
    if mat != "pla":
        continue
    gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 0)
    forme(); M.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 6); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 24)
    gmsh.write(str(ICI/"stl"/f"{nom}.step"))
    gmsh.model.mesh.generate(2); gmsh.option.setNumber("Mesh.Binary", 1)
    gmsh.write(str(ICI/"stl"/f"{nom}.stl")); gmsh.finalize()
    m = trimesh.load(ICI/"stl"/f"{nom}.stl")
    assert m.is_watertight, nom
    print(f"{nom:18s} {m.extents[0]:5.0f} x {m.extents[1]:4.0f} x {m.extents[2]:4.0f} mm  {abs(m.volume)/1000:5.0f} cm3")
