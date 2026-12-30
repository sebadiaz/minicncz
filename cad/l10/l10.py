#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""L10 : L9 + broche porte-piece compacte (2 x 6806), mandrin a mors, porte-outil de tournage, courroies,
enveloppes de cables. N'ecrit pas dans L9 : redefinit en memoire. mm. Cotes du commerce = HYPOTHESES.
Parametres par variables d'environnement : L10_MANDRIN (50 ou 63), L10_PIECE (T1, T2), L10_MODE (fraisage, tournage)."""
import os, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parents[1]/"grande"))
import grande as G                      # noqa: E402
from visserie import Vis                # noqa: E402

M = G.M
box, cyl, U, D, occ = M.box, M.cyl, M.U, M.D, M.occ
Z, ZO = M.ZP, M.ZO
D_MANDRIN = float(os.environ.get("L10_MANDRIN", "50"))
PIECE = os.environ.get("L10_PIECE", "T2")
MODE = os.environ.get("L10_MODE", "fraisage")
# piece temoin dans le repere piece (origine au pivot Bp) : face d'appui des mors a -5
MORS = -5.0
TEMOINS = {"T1": dict(brut=(28, 32), prise=10, fini=(25, 15), alesage=6),
           "T2": dict(brut=(32, 43), prise=12, fini=(30, 25), alesage=8)}
T = TEMOINS[PIECE]
BAS_BRUT = MORS - T["prise"]
HAUT_BRUT = BAS_BRUT + T["brut"][1]
FACE = HAUT_BRUT - 1.0                  # face finie apres 1 mm de dressage
XMOT = 60.0                             # entraxe moteur C / broche : courroie GT2 200 mm, 60/16 dents (calcul)
R60, R16 = 19.1, 5.1                    # rayons primitifs 60 et 16 dents GT2


def berceau():
    z = Z
    arriere = [G.portee(46, 70, z, 14.5), G.portee(48, 55, z), G.portee(46, 48, z, 18)]
    corps = U(box(-26, -46, z-88, 26, 46, z-56), box(-18, -46, z-88, 18, -34, z+18), box(-18, 34, z-88, 18, 46, z+18),
              *arriere, box(24, -23, z-88, 84, 23, z-84), box(24, -23, z-88, 28, 23, z-60))
    return D(corps, cyl((0, 0, z-63), "z", 7, 21.15), cyl((0, 0, z-88), "z", 7, 21.15), cyl((0, 0, z-81), "z", 18, 17.6),
             cyl((XMOT, 0, z-89), "z", 6, 12), cyl((0, 0, z-57), "z", 2, 25), box(-18.1, -46, z-18.1, 18.1, -40, z+18.1))


def nez():
    """Nez de broche : flasque du mandrin + arbre Ø30 dans deux 6806 (acier ou alu : exception a l'impression)."""
    z = Z
    return D(U(cyl((0, 0, z-55), "z", 5, 24), cyl((0, 0, z-56), "z", 1, 16), cyl((0, 0, z-63), "z", 7, 15), cyl((0, 0, z-88), "z", 25, 15),
               cyl((0, 0, z-101), "z", 13, 10),
               cyl((0, 0, z-108), "z", 7, 9.9)), cyl((0, 0, z-110), "z", 68, 6))


def mandrin():
    """Enveloppe d'un 3 mors : corps puis 3 mors serrant le brut (hypothese : corps 30, mors 15)."""
    z = Z; r = D_MANDRIN/2; rb = T["brut"][0]/2
    corps = D(cyl((0, 0, z-50), "z", 30, r), cyl((0, 0, z-32), "z", 13, rb+0.0))
    mors = []
    for a in (0, 120, 240):
        m = box(rb, -5, z-20, r, 5, z+MORS+0)
        occ.rotate([m], 0, 0, 0, 0, 0, 1, np.radians(a+60))
        mors.append(m)
    return U(corps, *mors)


def brut():
    rb = T["brut"][0]/2
    return [cyl((0, 0, Z+BAS_BRUT), "z", T["brut"][1], rb)]


def poulie(cx, z0, r, ri, h=10):
    return D(cyl((cx, 0, z0), "z", h, r), cyl((cx, 0, z0), "z", h, ri))


def courroie(c1, r1, c2, r2, axe, debut, large=6.0, ep=1.4):
    """Courroie : enveloppe convexe des deux poulies, epaisseur ep, sur la largeur, le long de l'axe donne."""
    def stade(e):
        i = "xyz".index(axe); j, k = [a for a in range(3) if a != i]
        a, b = np.array(c1, float), np.array(c2, float)
        d = (b-a)/np.linalg.norm(b-a)
        t = np.arccos((r1-r2)/np.linalg.norm(b-a))
        n = np.zeros(3); n[j], n[k] = -d[k], d[j]
        pts = []
        for c, r, sens in ((a, r1+e, -1), (b, r2+e, 1)):
            for s in (-1, 1):
                q = c + r*(d*np.cos(t) + s*n*np.sin(t)); q[i] = debut; pts.append(q)
        p = [occ.addPoint(*q) for q in (pts[0], pts[1], pts[3], pts[2])]
        ca, cb = a.copy(), b.copy(); ca[i] = cb[i] = debut
        m1 = ca - d*(r1+e); m2 = cb + d*(r2+e); m1[i] = m2[i] = debut
        l = [occ.addCircleArc(p[0], occ.addPoint(*m1), p[1], center=False), occ.addLine(p[1], p[2]),
             occ.addCircleArc(p[2], occ.addPoint(*m2), p[3], center=False), occ.addLine(p[3], p[0])]
        s = occ.addPlaneSurface([occ.addCurveLoop(l)])
        v = [0, 0, 0]; v[i] = large
        return [o for o in occ.extrude([(2, s)], *v) if o[0] == 3]
    return D(stade(ep), stade(0.05))


def cable(p, axe, sens):
    """Enveloppe de sortie de cable au dos d'un moteur : connecteur + rayon de courbure (HYPOTHESE Ø8 x 25)."""
    i = "xyz".index(axe); q = list(p); q[i] = p[i] - (25 if sens < 0 else 0)
    return [cyl(tuple(q), axe, 25, 4)]


def porte_outil(logement):
    """Cartouche de tournage : corps Ø40, nez, logement de l'outil (a commander avec le bon logement)."""
    return D(U(cyl((0, 0, ZO-25), "z", 60, 20), cyl((0, 0, ZO-28), "z", 3, 23), cyl((0, 0, ZO-52), "z", 24, 15)), logement())


def barreau():
    return [box(-8, -8, ZO-80, 0, 0, ZO-37)]          # face de coupe y = 0 (hauteur de pointe), pointe a ZO-80


def barre_alesage():
    return [cyl((0, 0, ZO-80), "z", 43, 2)]           # 28 mm hors du nez


# ---------- assemblage ----------
RETIRES_VIS = ("plateau", "cart_piece", "bague_c0", "bague_c1", "poulie_c", "poulie_c_moteur", "piece0", "piece1",
               "mc0", "mc1", "mc2", "mc3")
M.berceau = berceau
G.berceau = berceau
vis = [v for v in G.VIS if v.nom not in RETIRES_VIS]
for k, (i, j) in enumerate([(i, j) for i in (-1, 1) for j in (-1, 1)]):
    vis.append(Vis(f"mc{k}", (XMOT+15.5*i, 15.5*j, Z-88), (0, 0, 1), 3, 8, "berceau", "moteur_c", None, ("*",), ()))
vis += [Vis("ecrou_nez", (-14, 0, Z-104), (1, 0, 0), 3, 4.1, None, "ecrou_nez", "nez", (), ()),
        Vis("poulie_c", (-19.1, 0, Z-96), (1, 0, 0), 3, 9.6, None, "poulie_c", "nez", (), ()),
        Vis("poulie_c_moteur", (XMOT, R16, Z-96), (0, -1, 0), 3, 2.6, None, "poulie_c_moteur", "moteur_c", (), ()),
        # frein C : porte sur l'entretoise, serree entre les bagues et solidaire de la broche (couple de freinage NON calcule)
        Vis("frein_c", (-26.5, 0, Z-72), (1, 0, 0), 5, 10, None, "berceau", "entretoise_c", (), ())]
for k, a in enumerate((0, 120, 240)):
    x, y = 19*np.cos(np.radians(a)), 19*np.sin(np.radians(a))
    vis.append(Vis(f"mandrin{k}", (round(x, 3), round(y, 3), Z-51.8), (0, 0, 1), 3, 8, "nez", "mandrin", None, ("*",), ("nez",)))
for k, zz in enumerate((ZO-48, ZO-41)):
    vis.append(Vis(f"barreau{k}", (-4, -15, zz), (0, 1, 0), 3, 7, None, "porte_outil", "barreau", ("piece", "brut", "mandrin"), ()))
    vis.append(Vis(f"barre{k}", (0, -15, zz), (0, 1, 0), 3, 13, None, "porte_outil", "barre", ("piece", "brut", "mandrin"), ()))
# porte-outil bloque dans la tete par deux vis sans tete (memes positions que la cartouche de broche pour la premiere)
_co = next(v for v in vis if v.nom == "cart_outil")
for k, dz in enumerate((0, 16)):
    vis.append(_co._replace(nom=f"cart_po{k}", p=(_co.p[0], _co.p[1], _co.p[2]+dz), presse="porte_outil"))
# ecrou Y encastre de 3,5 mm dans la table : ses tetes de vis frolaient la bague de vis (course Y)
vis = [v._replace(p=(v.p[0], 90.0, v.p[2])) if v.nom in ("ny0", "ny1") else v for v in vis]
G.VIS[:] = vis
_l9 = M.pieces
RETIRES = ("piece", "plateau_piece", "arbre_c", "bague_c0", "bague_c1", "cartouche_piece", "roulement_c0",
           "roulement_c1", "poulie_c", "poulie_c_moteur", "moteur_c", "H_")
OUTIL_FRAISE = ("cartouche_outil", "arbre_outil", "fraise", "bague_o0", "bague_o1", "poulie_broche",
                "roulement_o0", "roulement_o1", "H_cart_outil")


def pieces(tetes=True, mode=None):
    mode = mode or MODE
    P = {n: p for n, p in _l9(tetes=False).items() if n not in RETIRES}
    neuf = {
        "berceau": ("berceau", "pla", berceau),
        "entretoise_c": ("C", "acier", lambda: M.anneau((0, 0, Z-81), "z", 18, 16.5, 15.1)),
        # deux plats a 24 sur plats pour une cle ; filetage et couple NON definis
        "ecrou_nez": ("C", "acier", lambda: D(cyl((0, 0, Z-107), "z", 6, 14), cyl((0, 0, Z-108), "z", 8, 9.9),
                                              box(-15, 12, Z-108, 15, 15, Z-100), box(-15, -15, Z-108, 15, -12, Z-100))),
        "nez": ("C", "acier", nez), "mandrin": ("C", "acier", mandrin), "brut": ("C", "laiton", brut),
        "roulement_c0": ("berceau", "acier", lambda: M.anneau((0, 0, Z-88), "z", 7, 20.95, 15.1)),
        "roulement_c1": ("berceau", "acier", lambda: M.anneau((0, 0, Z-63), "z", 7, 20.95, 15.1)),
        "poulie_c": ("C", "alu", lambda: D(U(poulie(0, Z-101, R60, 10.05), cyl((0, 0, Z-91), "z", 3, 16)),
                                          cyl((0, 0, Z-102), "z", 15, 10.05))),
        "moteur_c": ("berceau", "moteur", lambda: M.nema((XMOT, 0, Z-84), "z", -1)),
        "poulie_c_moteur": ("berceau", "alu", lambda: poulie(XMOT, Z-101, R16, 2.55)),
        "courroie_c": ("berceau", "caoutchouc", lambda: courroie((0, 0, 0), R60, (XMOT, 0, 0), R16, "z", Z-99)),
        "courroie_bp": ("X", "caoutchouc", lambda: courroie((0, 0, Z), 26, (0, 0, Z-80), 8, "y", -80)),
        "courroie_bo": ("Z", "caoutchouc", lambda: courroie((0, 0, ZO), 26, (0, 0, ZO+70), 8, "y", 39)),
        "cable_y": ("bati", "cable", lambda: cable((0, 255, 19), "y", 1)),
        "cable_z": ("Y", "cable", lambda: cable((62, 115, 90), "z", -1)),
        "cable_broche": ("tete", "cable", lambda: cable((52, 0, 225), "z", -1)),
        "cable_c": ("berceau", "cable", lambda: cable((XMOT, 0, Z-44), "z", 1)),
        "cable_x": ("bati", "cable", lambda: cable((G.XM+40, 0, 30), "x", 1)),
        "cable_bp": ("X", "cable", lambda: cable((0, -128, Z-80), "y", -1)),
        "cable_bo": ("Z", "cable", lambda: cable((21, 86, ZO+70), "x", 1)),     # sortie laterale : moteur a orienter ainsi
    }
    if mode == "fraisage":
        neuf["courroie_broche"] = ("tete", "caoutchouc", lambda: courroie((0, 0, 0), 14.0, (52, 0, 0), 10.0, "z", 300))
    if mode == "tournage":
        for n in OUTIL_FRAISE:
            P.pop(n, None)
        neuf["porte_outil"] = ("tete", "alu", lambda: porte_outil(barreau))
        neuf["barreau"] = ("tete", "acier", barreau)
    if mode == "alesage":
        for n in OUTIL_FRAISE:
            P.pop(n, None)
        neuf["porte_outil"] = ("tete", "alu", lambda: porte_outil(barre_alesage))
        neuf["barre"] = ("tete", "acier", barre_alesage)
    for n, (c, m, f) in neuf.items():
        P[n] = (c, m, G.percee(n, f))

    # corrections de frottements herites de L9, trouves par controle.py
    def evide(n, outil):
        c, m, f = P[n]
        P[n] = (c, m, lambda: D(f(), outil()))
    evide("table_y", lambda: cyl((0, 90, 19), "y", 76, 5.2))           # la vis Y frottait sous la table (y 160..165)
    evide("table_y", lambda: cyl((0, 90, 19), "y", 3.5, 11.3))         # logement de la flasque de l'ecrou Y
    c_, m_, f_ = P["table_y"]
    P["table_y"] = (c_, m_, lambda: D(U(f_(), box(-14.5, 90, 4.5, 14.5, 104, 23)), cyl((0, 90, 19), "y", 15, 5.2),
                                      cyl((0, 90, 19), "y", 3.5, 11.3), cyl((-8, 90, 19), "y", 11, 1.23),
                                      cyl((8, 90, 19), "y", 11, 1.23)))       # 3,2 mm autour de la flasque ; seulement 1,57 mm entre alesage de vis et trous ny0/ny1
    P["ecrou_y"] = ("Y", "laiton", G.percee("ecrou_y", G.ecrou("y", (0, 0, 19), 93.5, -1)))
    evide("montant_arriere", lambda: cyl((0, 55, Z), "y", 1.2, 16.5))  # le tourillon frottait l'epaulement
    evide("montant_arriere", lambda: cyl((0, 55, Z), "y", 16, 15.7))   # et 0,15 mm sur sa longueur
    evide("chariot_z", lambda: cyl((0, 60, ZO), "y", 20, 15.7))        # 0,15 mm autour du tourillon de tete
    P["poulie_bo"] = ("tete", P["poulie_bo"][1], G.percee("poulie_bo", lambda: U(
        M.anneau((0, 37, ZO), "y", 9, 26, 15.1), M.anneau((0, 46, ZO), "y", 1.5, 16.5, 15.1))))   # bague interieure seule
    if tetes:
        for v in G.VIS:
            if v.a and v.a in P:
                d = np.array(v.d, float); axe = "xyz"[int(np.argmax(np.abs(d)))]
                q = np.array(v.p, float) - (d*v.m if d.sum() > 0 else 0)
                P["H_"+v.nom] = (P[v.a][0], "acier", lambda q=q, axe=axe, v=v: [cyl(tuple(q), axe, v.m, 0.9*v.m)])
    return P


M.pieces = pieces
