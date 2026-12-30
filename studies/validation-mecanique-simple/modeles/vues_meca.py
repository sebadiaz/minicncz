#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Vue eclatee annotee, coupes et animation des mouvements, depuis les solides de cad/simple/cache (lancer cad/simple/controle.py avant).
    python3 vues_meca.py eclate coupes film"""
import subprocess
import sys
import textwrap
from pathlib import Path
import matplotlib
import numpy as np
import pyvista as pv
from PIL import Image, ImageDraw, ImageFont
ETUDE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ETUDE.parents[1]/"cad/simple"))
from controle import CACHE, OBJ, attendu  # noqa: E402
from trajectoires import GR, REPOS, pose  # noqa: E402
IM = ETUDE/"images"
pv.OFF_SCREEN = True
ROLE = {"imprime": ("#cfd6de", "pièce imprimée"), "guidage": ("#1f6fd6", "GUIDAGE : laisse filer dans un seul sens"), "entrainement": ("#f08a00", "ENTRAÎNEMENT : pousse, tire, tient la position"),
        "retenue": ("#d11f2f", "RETENUE du Z : ne porte rien en marche"), "assemblage": ("#4a4f57", "assemblage (vis, tirants)"), "bois": ("#dcc7a0", "planche, fixe")}


def role(o):
    if o == "planche":
        return "bois"
    if o.startswith(("retenue", "cable")):
        return "retenue"
    if o.split("_")[-1] in ("tiges", "douilles") or o.startswith("roulements"):
        return "guidage"
    if o[:2] in ("x_", "y_", "z_") and o[2:].split("_")[0] in ("vis", "ecrous", "ressort", "bagues", "roulements", "molette"):
        return "entrainement"
    if any(k in o for k in ("vis", "tirant", "goupille", "bague_c", "inox", "ecrou")):
        return "assemblage"
    return "imprime"


def solides(cfg="fraisage"):
    d = {}
    for o in OBJ:
        f = CACHE/cfg/f"{o}.stl"
        f = f if f.exists() else CACHE/"fraisage"/f"{o}.stl"
        if attendu(o, cfg) and f.exists():
            d[o] = pv.read(f)
    return d


def scene(taille):
    p = pv.Plotter(off_screen=True, window_size=taille)
    p.set_background("white")
    p.enable_parallel_projection()
    p.enable_anti_aliasing("ssaa")
    return p


def police(n):
    return ImageFont.truetype(str(Path(matplotlib.get_data_path())/"fonts/ttf/DejaVuSans.ttf"), n)


def legende(d, x, y, n=26):
    for c, t in ROLE.values():
        d.rectangle((x, y+4, x+n, y+4+n), fill=c, outline="#333")
        d.text((x+n+12, y+2), t, fill="black", font=police(n))
        y += n+12


def pose_objets(p, S, M=None, eclat=None, coupe=None):
    A = {}
    for o, m in S.items():
        c = ROLE[role(o)][0]
        if M is not None:
            m = m.transform(M[GR.get(o, "fixe")], inplace=False)
        if eclat:
            m = m.translate(eclat(o), inplace=False)
        if coupe:
            m = m.clip_closed_surface(normal=coupe[0], origin=coupe[1]) if m.is_manifold else m.clip(coupe[0], origin=coupe[1], invert=False)
            if m.n_points == 0:
                continue
        A[o] = p.add_mesh(m, color=c, smooth_shading=False, specular=.15, silhouette=False)
    return A


def note(p, pts, fichier, marge=640, titre=""):
    """Etiquettes en marge gauche et droite, reliees par un trait au point 3D vise."""
    from vtkmodules.vtkRenderingCore import vtkCoordinate
    p.show(auto_close=False)
    im = Image.fromarray(p.screenshot(return_img=True))
    W, H = im.size
    b = Image.new("RGB", (W+2*marge, H+60), "white")
    b.paste(im, (marge, 60))
    d = ImageDraw.Draw(b)
    f = police(27)
    P = []
    for q, t in pts:
        c = vtkCoordinate()
        c.SetCoordinateSystemToWorld()
        c.SetValue(*map(float, q))
        x, y = c.GetComputedDisplayValue(p.renderer)
        P.append((x+marge, H-y+60, t))
    P.sort()
    n = len(P)//2
    for cote, L in (("g", P[:n]), ("d", P[n:])):
        L.sort(key=lambda a: a[1])
        y0 = 330 if cote == "g" else 90
        pas = (H-y0-40)/max(1, len(L))
        for i, (x, y, t) in enumerate(L):
            Y = y0+pas*(i+.5)
            l = textwrap.wrap(t, 34)
            X = 20 if cote == "g" else W+marge+20
            for k, m in enumerate(l):
                d.text((X, Y+32*(k-len(l)/2)), m, fill="black", font=f)
            bord = marge-40 if cote == "g" else W+marge+10
            d.line((bord, Y, x, y), fill="#222", width=2)
            d.ellipse((x-7, y-7, x+7, y+7), fill="#ffd400", outline="#222", width=2)
    legende(d, 20, 70)
    d.text((20, 12), titre, fill="black", font=police(34))
    b.save(fichier, optimize=True)


def decale(o):
    """Ecarts de la vue eclatee : chaque module s'eloigne de celui qui le porte."""
    g = GR.get(o, "fixe")
    s = o[2:] if o[:2] in ("x_", "y_", "z_") else ""
    if s:
        k = "xyz".index(o[0])
        base = np.array([[-330., -60, 60], [160., 330, 40], [260., 300, 330]][k])
        long = [np.array([1., 0, 0]), np.array([0, 1., 0]), np.array([0, 0, 1.])][k]
        haut = [np.array([0, 0, 1.]), np.array([0, 0, 1.]), np.array([0, -1., 0])][k]
        t = s.split("_")[0]
        d = {"tiges": 110, "douilles": 110, "vis": 190, "ecrous": 190, "ressort": 190, "roulements": 190, "bagues": 190, "molette": 190}.get(t, 0)
        if s == "chariot":
            d = 270
        return tuple(base+haut*d+long*0)
    if o == "planche":
        return (0, 0, -170)
    if g == "X" or g == "Bp":
        return {"berceau": (-330, -190, 380)}.get(o, (-330, -190, 380) if "berceau" in o else (-330, -190, 620))
    if o.startswith("retenue_fixe"):
        return (600, 300, 420)
    if o.startswith(("retenue", "cable")):
        return (600, 180, 330)
    if g == "Y":
        return (160, 330, 360) if o != "tirants" else (380, 430, 360)
    return (260, -40, 330)


def eclate():
    p = scene((1900, 1900))
    S = solides()
    pose_objets(p, S, eclat=decale)

    def c(o, i=0):
        m = max(S[o].split_bodies(), key=lambda b: b.volume) if i == 0 else S[o]
        return np.array(m.points[len(m.points)//2])+decale(o)
    N = [("x_chariot", "Chariot X : mobile, serre 4 douilles"), ("x_tiges", "Tiges X : guidage, pincées dans les 2 bouts"), ("x_vis", "Vis X : entraînement, tenue en long par ses bagues"), ("x_bout_moteur", "Bouts X : fixes, vissés à la planche"),
         ("y_tiges", "Tiges Y : guidage, portent toute la colonne"), ("y_vis", "Vis Y : entraînement"), ("z_tiges", "Tiges Z : guidage, ne portent pas le poids"), ("z_vis", "Vis Z : entraînement, porte SEULE le poids de la tête"),
         ("colonne1", "Colonne : 2 tronçons, posés sur le chariot Y"), ("tirants", "4 tirants M8 : serrent la colonne ET portent les plats de retenue"), ("retenue_fixe", "Plats et barres M10 / M8 : retenue, bas des barres libre exprès"),
         ("retenue_corniere", "Cornières de la tête : retenue, descendent avec elle"), ("retenue_ecrous", "Butées caoutchouc et écrous-freins : attendent 1 mm plus bas"), ("berceau", "Berceau : vissé sur le chariot X"), ("corps_broche", "Corps de broche : pivote de 0 à 90°"),
         ("collier_outil", "Collier d'outil : pivote de ±45°"), ("support_outil", "Support d'outil : vissé sur le chariot Z"), ("planche", "Planche : fixe, posée sur la table")]
    p.camera_position = [(-1500, -2100, 1500), (90, 120, 330), (0, 0, 1)]
    p.camera.parallel_scale = 660
    note(p, [(c(o), t) for o, t in N], IM/"eclate_annote.png", titre="Vue éclatée : qui guide, qui entraîne, qui retient")


def coupes():
    S = solides()
    x0 = REPOS["px"]
    for nom, titre, n, o, h, foc, N in (
            ("coupe_z", "Coupe dans l'axe de la vis Z (x = 0)", (-1, 0, 0), (0, 0, 0), 270, (0, 110, 190),
             [((0, 95, 300), "Vis Z : entraînement. Pend de ses bagues, sur le 608 du haut"), ((0, 160, 200), "Colonne creuse"), ((0, 160, 30), "Chariot Y"), ((0, 160, 24), "Vis Y : entraînement"), ((0, 60, 200), "Chariot Z et support : la tête"),
              ((0, 95, 80), "Bout bas de Z : guide la vis, sans la retenir en long"), ((0, 0, 260), "Mini-perceuse"), ((0, 160, -10), "Planche")]),
            ("coupe_retenue", "Coupe dans l'axe de la barre de retenue droite (x = 58)", (-1, 0, 0), (58, 0, 0), 270, (58, 110, 190),
             [((58, 43.5, 320), "Barre M10 : pend du plat, bas LIBRE exprès. Ne guide rien, ne porte rien en marche"), ((58, 50, 361), "Plat 40 x 8 : porté par 2 tirants, au-dessus de la colonne"), ((58, 43.5, 146), "Butée caoutchouc et écrous-freins, à 1 mm sous la cornière"),
              ((58, 64, 215), "Cornières fixées à la tête, trous larges autour de la barre"), ((40, 200, 250), "Colonne"), ((58, 43.5, 70), "Bout de barre libre")]),
            ("coupe_x", "Coupe en travers du porte-pièce (axe de bascule)", (1, 0, 0), (x0, 0, 0), 140, (x0, 0, 105),
             [((x0, 32, 24), "Tige X : guidage, dans une douille à billes"), ((x0, 0, 24), "Vis X : entraînement"), ((x0, 29.5, 160), "Vide de 1 mm : le serrage M8 plie la joue du berceau"), ((x0, -52, 140), "Vis M8 du pivot, une par côté"),
              ((x0, -29.5, 100), "Même vide de l'autre côté"), ((x0, -37, 80), "Joue du berceau"), ((x0, 0, 2), "Dessous du chariot : 6 mm au-dessus de la planche")])):
        p = scene((1500, 1400))
        pose_objets(p, S, coupe=(n, o))
        f = np.array(foc, float)
        p.camera_position = [tuple(f-1500*np.array(n, float)), tuple(f), (0, 0, 1)]
        p.camera.parallel_scale = h
        note(p, N, IM/f"{nom}.png", titre=titre)


SEQ = [("X : la molette tourne la vis, le chariot suit les deux tiges", "px", (-90, -105, 6, -90)), ("Y : toute la colonne se déplace", "py", (0, -10, 51, 0)), ("Z : la tête monte et descend, les barres rouges ne bougent pas", "pz", (215, 280, 180, 215)),
       ("Pièce : 0 à 90°, puis goupille et vis", "bp", (0, 90, 0)), ("Outil : -45 à +45°, tête haute", "bo", (0, -45, 45, 0))]


def film():
    S = solides()
    p = scene((1100, 860))
    p.disable_anti_aliasing()
    p.add_legend([[v[1].split(" :")[0], v[0]] for v in ROLE.values()], size=(.2, .16), loc="upper left", face="rectangle")
    A = {}                                                        # un seul maillage par groupe et par role : rendu plus vite
    for g in {(GR.get(o, "fixe"), role(o)) for o in S}:
        A[g] = p.add_mesh(pv.merge([m for o, m in S.items() if (GR.get(o, "fixe"), role(o)) == g]), color=ROLE[g[1]][0], specular=.15)
    p.camera_position = [(-900, -1500, 900), (0, 110, 200), (0, 0, 1)]
    p.camera.parallel_scale = 370
    p.show(auto_close=False)                                      # sans cela, render() ne redessine rien
    d = CACHE/"film"
    d.mkdir(exist_ok=True)
    for f in d.glob("*.png"):
        f.unlink()
    n = 0
    for titre, k, v in SEQ:
        q0 = dict(REPOS, pz=280, px=-105) if k in ("bp", "bo") else dict(REPOS)
        p.add_text(titre, name="t", font_size=13, position="lower_left", color="black")
        for a, b in zip(v, v[1:]):
            for i in range(14):
                q = dict(q0, **{k: a+(b-a)*(.5-.5*np.cos(np.pi*i/13))})
                M = pose(q, REPOS)
                for o, x in A.items():
                    x.user_matrix = M[o[0]]
                p.render()
                p.screenshot(d/f"{n:04d}.png")
                n += 1
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "11", "-i", str(d/"%04d.png"), "-pix_fmt", "yuv420p", "-crf", "26", str(IM/"mouvements.mp4")], check=True)


if __name__ == "__main__":
    IM.mkdir(exist_ok=True)
    for a in sys.argv[1:] or ("eclate", "coupes", "film"):
        globals()[a]()
