# SPDX-License-Identifier: GPL-3.0-only
"""Lecture des groupes OpenSCAD en solides manifold3d."""
import subprocess
import sys
from pathlib import Path
import manifold3d as mf
import numpy as np
import trimesh
ICI = Path(__file__).resolve().parent
CAD = ICI.parents[1]/"cad"/"face-a-face"
CACHE = ICI/"cache"


def stl(nom, fichier, **v):
    CACHE.mkdir(exist_ok=True)
    out = CACHE/f"{nom}.stl"
    d = [x for k, w in v.items() for x in ("-D", f'{k}="{w}"' if isinstance(w, str) else f"{k}={w}")]
    r = subprocess.run(["openscad", "-q", "-o", str(out), *d, str(CAD/fichier)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"openscad {nom} : {r.stderr[-400:]}")
    return out


def solide(p):
    m = trimesh.load(p)
    return mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))


def T(R=np.eye(3), t=(0, 0, 0)):
    return np.c_[R, np.array(t, float)]


def Rx(a):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def Ry(a):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def Rz(a):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
