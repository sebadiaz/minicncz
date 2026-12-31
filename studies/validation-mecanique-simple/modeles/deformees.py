#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Images des deformees (statique) et des modes propres, amplifiees. Champs complets reconstruits sur les maillages des pieces.
    python3 deformees.py"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np  # noqa: E402
import pyvista as pv  # noqa: E402
import scipy.linalg as sl  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import machine as A  # noqa: E402
import modules as M  # noqa: E402
from vues_meca import IM, police, scene  # noqa: E402


def champ(m, nom, u):
    """Positions et deplacements (monde) des noeuds d'une piece : mouvement rigide + deformation."""
    piece, Q, t, E = m.corps[nom]
    r = np.load(A.CACHE/f"mod_{piece}_80.npz")
    X = r["X"]
    _, N, k, _ = next(e for e in m.el if e[0] == nom)
    T = sl.block_diag(*[A.T6(Q)]*len(N))
    v = u[m.ddl(N)]
    f = T.T@(k@v)
    q = np.linalg.lstsq(r["Rp"], T.T@v-r["S"]@f*1000/E, rcond=None)[0]
    d = (r["U"].astype(float)@f*1000/E+M.rigide(X, r["cg"])@q).reshape(-1, 3)
    return X@Q.T+t, d@Q.T, r["F"][:, :3]


def image(m, u, fichier, titre, amplification, unite="µm", cmax=None):
    p = scene((1500, 1500))
    S = []
    for n in m.corps:
        X, d, F = champ(m, n, u)
        g = pv.PolyData(X+amplification*d, np.c_[np.full(len(F), 3), F].ravel())
        g["d"] = np.linalg.norm(d, axis=1)*(1e3 if unite == "µm" else 1)
        S.append((g, True))
    for l, N, k, x in m.el:                                       # tiges, broche, outil
        if x is not None and isinstance(x[0], str):
            a, b = (m.pos(n)+amplification*u[6*m.nom[n]:6*m.nom[n]+3] for n in N)
            g = pv.Line(a, b).tube(radius=max(1.5, np.sqrt(x[3]/np.pi)))
            da, db = (np.linalg.norm(u[6*m.nom[n]:6*m.nom[n]+3])*(1e3 if unite == "µm" else 1) for n in N)
            s = np.linalg.norm(g.points-a, axis=1)/max(np.linalg.norm(b-a), 1e-9)
            g["d"] = da+(db-da)*np.clip(s, 0, 1)
            S.append((g, False))
    cmax = cmax or max(g["d"].max() for g, _ in S)
    for g, _ in S:
        p.add_mesh(g, scalars="d", cmap="viridis", clim=(0, cmax), show_scalar_bar=False, specular=.1)
    p.camera_position = [(-900, -1500, 900), (-60, 90, 165), (0, 0, 1)]
    p.camera.parallel_scale = 300
    p.show(auto_close=False)
    im = Image.fromarray(p.screenshot(return_img=True))
    p.close()
    b = Image.new("RGB", (im.width, im.height+130), "white")
    b.paste(im, (0, 130))
    d = ImageDraw.Draw(b)
    d.multiline_text((20, 14), titre, fill="black", font=police(27), spacing=8)
    import matplotlib
    c = matplotlib.colormaps["viridis"]
    for i in range(400):
        d.rectangle((1420, 1100-i*2, 1455, 1102-i*2), fill=tuple(int(255*v) for v in c(i/399)[:3]))
    for v in (0, .5, 1):
        d.text((1410, 1100-800*v), f"{cmax*v:.0f}" if unite == "µm" else f"{v:.1f}", fill="black", font=police(24), anchor="rm")
    d.text((1410, 1140), unite if unite == "µm" else "relatif", fill="black", font=police(24), anchor="ra")
    b.save(IM/fichier, optimize=True)


def main():
    P = A.parametres("nominal")
    for q, mode, nom, txt in ((dict(A.REPOS), "fraisage", "deformee_fraisage", "pièce couchée"), (dict(A.REPOS, px=-49, pz=247), "tournage", "deformee_tournage", "barreau"), (dict(px=-49, py=20, pz=280, bp=90, bo=0), "fraisage", "deformee_debout", "pièce debout, bp = 90")):
        m = A.machine(q, P, mode)
        o, p = A.points(q, mode)
        C, T, u, _ = A.souplesse(m, o, p)
        s, v = A.pire(C)
        image(m, 5*u@v, f"{nom}.png", f"{mode}, {txt} : 5 N entre outil et pièce, pire direction {np.round(v, 1)}\nécart outil-pièce {5e3*s:.0f} µm. Déformation dessinée x 300, paramètres nominaux (calcul, pas une mesure)", 300)
    m = A.machine(A.REPOS, P, "fraisage")
    f, V = m.modes(12)
    for i, quoi in enumerate(("", "", "")):
        x = V[:, i]/max(np.linalg.norm(V[6*j:6*j+3, i]) for j in range(len(m.x)))
        image(m, x, f"mode{i+1}.png", f"Mode {i+1} : {f[i]:.0f} Hz (paramètres nominaux)\nforme seule : l'amplitude réelle n'est pas connue", 30, "relatif", 1.)
    print(f.round(1))


if __name__ == "__main__":
    main()
