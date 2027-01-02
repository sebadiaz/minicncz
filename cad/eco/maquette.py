# SPDX-License-Identifier: GPL-3.0-only
"""Écrit maquette.html (autonome) : maillages du modèle, curseurs X Y Z A C, vue éclatée. python3 maquette.py"""
import base64
import json
import os
import numpy as np
import modele as M

ICI = os.path.dirname(os.path.abspath(__file__))


def main():
    pieces, achats = M.construire()
    objets = []
    def ajout(nom, g, s, imprime):
        m = s.to_mesh()
        v = np.array(m.vert_properties, dtype=np.float32)[:, :3]
        t = v[np.array(m.tri_verts).ravel()].ravel()
        objets.append(dict(n=nom, g=g, i=imprime, v=base64.b64encode((t*10).round().astype(np.int16).tobytes()).decode()))
    for p in pieces:
        ajout(p["nom"], p["g"], p["s"], 1)
    for a in achats:
        ajout(a["nom"], a["g"], a["s"], 0)
    q0 = dict(xc=0, yc=0, tip=M.LIM["tip"][0], A=0, C=0)
    ajout("broche (enveloppe) et outil", "Z", M.outil(q0), 0)
    ajout("brut de 200", "C", M.box(-100, 100, -100, 100, M.H+M.DESSUS, M.H+M.DESSUS+200), 2)
    data = json.dumps(dict(o=objets, H=M.H, lim=M.LIM, tip0=M.LIM["tip"][0], toolY=M.TOOL_Y))
    html = open(os.path.join(ICI, "maquette.tpl.html")).read().replace("/*DATA*/", data)
    open(os.path.join(ICI, "maquette.html"), "w").write(html)
    print(len(objets), "objets", len(html)//1024, "Ko")


if __name__ == "__main__":
    main()
