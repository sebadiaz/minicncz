#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""STL/STEP des pieces imprimees NOUVELLES ou modifiees par L10 (les autres : cad/grande/stl)."""
import sys
from pathlib import Path
import gmsh
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import l10   # noqa: E402

occ = gmsh.model.occ
(Path(__file__).parent/"stl").mkdir(exist_ok=True)
for nom in ("berceau", "table_y", "chariot_z", "montant_arriere", "poulie_bo"):
    gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 0); gmsh.option.setNumber("Mesh.Binary", 1)
    l10.pieces(tetes=False)[nom][2](); occ.synchronize()
    b = gmsh.model.getBoundingBox(3, gmsh.model.getEntities(3)[0][1])
    d = [b[i+3]-b[i] for i in range(3)]
    assert len(gmsh.model.getEntities(3)) == 1 and max(d) <= 140.01, (nom, d)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 3); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 48)
    gmsh.write(str(Path(__file__).parent/"stl"/f"{nom}.step"))
    gmsh.model.mesh.generate(2); gmsh.write(str(Path(__file__).parent/"stl"/f"{nom}.stl"))
    gmsh.finalize()
    print(f"{nom} : {d[0]:.0f} x {d[1]:.0f} x {d[2]:.0f} mm")
