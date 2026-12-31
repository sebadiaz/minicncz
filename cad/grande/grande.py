#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Variante plus grande de la machine a deux berceaux : piece Ø60 x 40. Seules les pieces qui changent
sont redefinies ; le reste vient de cad/compacte/modele.py. mm."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parents[1]/"compacte"))
import modele as M  # noqa: E402
import numpy as np  # noqa: E402
sys.path.insert(0, str(Path(__file__).parent))
import visserie  # noqa: E402

RAYON, HAUT = 30.0, 40.0          # piece : rayon, hauteur ; sa base est 7,5 sous le pivot
BAS = -7.5
XM = 165.0                        # face du moteur X (130 sur la petite machine)

box, cyl, U, D, occ = M.box, M.cyl, M.U, M.D, M.occ
_petite = M.pieces
_table_x = M.table_x
_montant = M.montant


# ---------- corrections issues de la revue L8 ----------
def portee(y0, y1, z, r=15):
    return cyl((0, y0, z), "y", y1-y0, r)


def montant(s):
    """Portee de roulement ouverte vers l'interieur ; le blocage Bp est fait par deux vis-freins (visserie.py)."""
    if s < 0:
        return _montant(-1)
    z = M.ZP
    return D(box(-35, 48, 61, 35, 70, z+25), portee(48, 55, z, 21.15), portee(55, 70, z, 14.65))


def tourillon_avant():
    """Flasque logee dans le bras, arbre Ø29 ; 2 vis mises depuis l'interieur du berceau."""
    z = M.ZP
    return U(box(-18, -47, z-18, 18, -40, z+18), portee(-83, -47, z, 14.5), portee(-54.5, -47.5, z))


def berceau():
    z = M.ZP
    arriere = [portee(46, 70, z, 14.5), portee(48, 55, z), portee(46, 48, z, 18)]
    corps = U(box(-26, -46, z-75, 26, 46, z-45), box(-18, -46, z-75, 18, -34, z+18), box(-18, 34, z-75, 18, 46, z+18),
              *arriere, box(24, -23, z-99, 74, 23, z-95), box(24, -23, z-99, 28.6, 23, z-60))
    return D(corps, cyl((0, 0, z-100), "z", 71, 20.15), cyl((50, 0, z-100), "z", 6, 12),
             box(-18.1, -46, z-18.1, 18.1, -40, z+18.1))


def chariot_z():
    """Tete enfilee par l'avant : roulement avant 6806 en portee avant, roulement arriere 6805 en portee arriere."""
    z = M.ZO
    corps = U(box(-50, 92, z-47, 66, 102, z+93), box(-28, 48, z-28, 28, 92, z+28),
              box(-24, 52, z+47, 24, 56, z+93), box(-24, 56, z+91, 24, 92, z+93), box(47, 102, z-12, 75, 126, z+12))
    return D(corps, portee(47, 55, z, 21.15), portee(55, 60, z, 16.5), portee(60, 80, z, 14.65),
             portee(80, 85, z, 16.5), portee(85, 103, z, 18.65),
             cyl((62, 115, z-13), "z", 26, 5.2), box(-21.3, 91, z+48.7, 21.3, 103, z+91), cyl((0, 51, z+70), "y", 6, 12))


def tete():
    z = M.ZO
    corps = U(box(-28, -28, z-25, 28, 34, z+35), portee(34, 85, z, 14.5), portee(47.5, 54.5, z), portee(85, 92, z, 12.5),
              box(26, -23, z+37, 76, 23, z+41), box(26, 14, z-25, 30.6, 23, z+41))
    return D(corps, cyl((0, 0, z-26), "z", 62, 20.15), cyl((52, 0, z+36), "z", 6, 9))


def table_x():
    pads = [box(x-22.5, y-13.5, 23, x+22.5, y+13.5, 33) for x in (-30, 30) for y in (-35, 35)]
    corps = U(box(-55, -70, 33, 55, 70, 43), box(-35, -70, 43, 35, -48, 61), box(-35, 48, 43, 35, 70, 61), *pads,
              box(43, -13, 18, 55, 13, 33))
    return D(corps, cyl((-55, 0, 30), "x", 110, 5.2))


def table_y():
    pads = [box(x-13.5, y-22.5, 13, x+13.5, y+22.5, 23) for x in (-55, 55) for y in (113.5, 161.5)]
    corps = U(box(-70, 90, 23, 70, 185, 35), *pads, box(-12, 90, 7, 12, 102, 23), box(-48, 107, 35, 48, 163, 65))
    return D(corps, cyl((0, 90, 19), "y", 70, 5.2), cyl((0, 165, 19), "y", 40, 11), box(-40.15, 114.85, 35, 40.15, 155.15, 66))


def plateau():
    """Porte-piece : la piece est vissee par dessous (2 M3), le moyeu est arrete sur le nez de broche par une vis pointeau M3."""
    z = M.ZP
    return D(U(cyl((0, 0, z+BAS-6), "z", 6, 25), cyl((0, 0, z-26), "z", 12.5, 14.5)), cyl((0, 0, z-26), "z", 12.5, 9.55))


M.montant, M.berceau, M.tourillon_avant, M.chariot_z, M.tete = montant, berceau, tourillon_avant, chariot_z, tete
M.table_x, M.table_y = table_x, table_y
M.DZ_PATIN, M.R_AR_BO, M.R_AR_TETE = (-28, 35), 18.65, 12.5      # lus par raideur.py
VIS = visserie.liste(M.ZP, M.ZO, XM, BAS)


def percee(nom, f):
    """Applique a la piece les trous de toutes les vis qui la concernent."""
    def g():
        trous = []
        for v in VIS:
            p, d = np.array(v.p, float), np.array(v.d, float)
            axe = "xyz"[int(np.argmax(np.abs(d)))]

            def fut(debut, fin, r):
                q = p + d*(debut if d.sum() > 0 else fin)
                return cyl(tuple(q), axe, fin-debut, r)
            if nom == v.a:
                trous.append(fut(0, v.L, 0.55*v.m))
            if nom == v.b:
                trous.append(fut(0, v.L + (0.5 if v.a is None else 0), 0.41*v.m))   # debouche, sans tangence
            if nom in v.perce:
                trous.append(fut(-45, 0, 0.95*v.m))
        return D(f(), *trous) if trous else f()
    return g


def arbre(axe, base, s):
    """Point a la cote s le long de l'axe de la vis passant par base."""
    p = list(base); p["xyz".index(axe)] = s
    return tuple(p)


def bague_vis(axe, base, face, sens):
    """Bague d'arret de vis T8 : nez Ø10 (bague interieure du 688) depuis face, puis corps Ø14 x 6."""
    def f(nez):
        a, b = sorted([face, face+sens*nez]); c, d = sorted([face+sens*nez, face+sens*(nez+6)])
        return D(U(cyl(arbre(axe, base, a), axe, b-a, 5), cyl(arbre(axe, base, c), axe, d-c, 7)),
                 cyl(arbre(axe, base, min(a, c)), axe, nez+6, 4.02))
    return f


def ecrou(axe, base, face, sens):
    """Ecrou T8 a flasque (cotes HYPOTHESE) : flasque Ø22 x 3,5 cote sens, fut Ø10,2 x 10 dans le support."""
    def f():
        a, b = sorted([face, face+sens*3.5]); c, d = sorted([face, face-sens*10])
        return D(U(cyl(arbre(axe, base, a), axe, b-a, 11), cyl(arbre(axe, base, c), axe, d-c, 5.1)),
                 cyl(arbre(axe, base, min(a, c)), axe, 13.5, 4.02))
    return f


def transmissions(P):
    """Vis T8 avance 2 mm, un filet (HYPOTHESE : a acheter ainsi, les T8 courantes avancent de 8 mm), ecrous,
    palier 688 (8 x 16 x 5, HYPOTHESE) serre par un couvercle a l'extremite libre, deux bagues."""
    z, zo = M.ZP, M.ZO
    bx, by, bz = (0, 0, 30), (0, 0, 19), (62, 115, 0)
    P["vis_x"] = ("bati", "acier", lambda: [cyl((-XM-2, 0, 30), "x", 2*XM-20, 4)])
    P["vis_y"] = ("bati", "acier", lambda: [cyl((0, 50, 19), "y", 143, 4)])
    P["vis_z"] = ("Y", "acier", lambda: [cyl((62, 115, 152), "z", 210, 4)])
    P["ecrou_x"] = ("X", "laiton", ecrou("x", bx, 55, 1))
    P["ecrou_y"] = ("Y", "laiton", ecrou("y", by, 90, -1))
    P["ecrou_z"] = ("Z", "laiton", ecrou("z", bz, zo-12, -1))          # sous le bossage : le poids comprime
    P["rlt_x"] = ("bati", "acier", lambda: M.anneau((-158, 0, 30), "x", 5, 7.95, 4.05))
    P["rlt_y"] = ("bati", "acier", lambda: M.anneau((0, 60, 19), "y", 5, 7.95, 4.05))
    P["rlt_z"] = ("Y", "acier", lambda: M.anneau((62, 115, 345), "z", 5, 7.95, 4.05))
    P["palier_x"] = ("bati", "pla", lambda: D(U(box(-158, -14, 10, -148, 14, 40), box(-158, -25, 10, -148, 25, 14)),
                                             cyl((-158, 0, 30), "x", 5, 8.05), cyl((-153, 0, 30), "x", 5, 6)))
    P["palier_y"] = ("bati", "pla", lambda: D(U(box(-14, 60, 0, 14, 67, 30), box(-25, 60, 0, 25, 67, 4)),
                                             cyl((0, 60, 19), "y", 5, 8.05), cyl((0, 65, 19), "y", 2, 6)))
    P["palier_vis_z"] = ("Y", "pla", lambda: D(U(box(40, 103, 342, 76, 127, 350), box(40, 127, 328, 56, 155, 350)),
                                              cyl((62, 115, 345), "z", 5, 8.05), cyl((62, 115, 342), "z", 3, 6)))
    P["couv_x"] = ("bati", "pla", lambda: D(box(-160, -14, 16, -158, 14, 40), cyl((-160, 0, 30), "x", 2, 6.5)))
    P["couv_y"] = ("bati", "pla", lambda: D(box(-14, 58, 10.5, 14, 60, 30), cyl((0, 58, 19), "y", 2, 6.5)))
    P["couv_z"] = ("Y", "pla", lambda: D(box(48, 104, 350, 76, 126, 352), cyl((62, 115, 350), "z", 2, 6.5)))
    for n, corps, axe, base, face, sens, nez in (("bv_x1", "bati", "x", bx, -158, -1, 2.5), ("bv_x2", "bati", "x", bx, -153, 1, 5.5),
                                                 ("bv_y1", "bati", "y", by, 60, -1, 2.5), ("bv_y2", "bati", "y", by, 65, 1, 2.2),
                                                 ("bv_z1", "Y", "z", bz, 350, 1, 2.5), ("bv_z2", "Y", "z", bz, 345, -1, 3.5)):
        g = bague_vis(axe, base, face, sens)
        P[n] = (corps, "acier", lambda g=g, nez=nez: g(nez))


def pieces(tetes=True):
    P = _petite()

    def remplace(nom, f):
        P[nom] = (*P[nom][:2], f)
    z, zo = M.ZP, M.ZO
    remplace("platine_x", lambda: [box(-XM, -60, 0, XM-4, 60, 10)])
    for s, y in (("a", -35), ("b", 35)):
        remplace(f"rail_x{s}", lambda y=y: M.rail("x", (0, y, 10), 2*XM-10))
    remplace("vis_x", lambda: [cyl((-XM+5, 0, 30), "x", 2*XM-27, 4)])
    for s, y in (("g", -25), ("d", 25)):
        remplace(f"patin_z{s}_haut", lambda y=y: M.patin("z", (y, 115, zo+35)))
        remplace(f"patin_z{s}_bas", lambda y=y: M.patin("z", (y, 115, zo-28)))
    remplace("moteur_x", lambda: M.nema((XM, 0, 30), "x", -1))
    remplace("vis_y", lambda: [cyl((0, 65, 19), "y", 128, 4)])
    remplace("moteur_y", lambda: M.nema((0, 215, 19), "y", -1))
    remplace("support_moteur_x", lambda: D(U(box(XM-4, -23, 0, XM, 23, 52), box(XM-25, -28.5, 10, XM, -19, 14),
                                             box(XM-25, 19, 10, XM, 28.5, 14)), cyl((XM-6, 0, 30), "x", 12, 11.5)))
    remplace("support_moteur_y", lambda: D(U(box(-23, 211, -30, 23, 215, 40), box(-34, 185, 0, -22, 211, 4),
                                             box(22, 185, 0, 34, 211, 4)), cyl((0, 209, 19), "y", 12, 11.5)))
    remplace("palier_moteur_z", lambda: D(U(box(40, 94, 130, 84, 138, 134), box(40, 138, 100, 84, 155, 134)),
                                          box(-40, 115, 35, 40, 155, 385), cyl((62, 115, 129), "z", 6, 11.5)))
    remplace("moteur_z", lambda: M.nema((62, 115, 130), "z", 1))
    remplace("table_x", table_x)
    remplace("table_y", table_y)
    remplace("piece", lambda: D(cyl((0, 0, z+BAS), "z", HAUT, RAYON),
                                box(RAYON-4, -RAYON-1, z+BAS-1, RAYON+1, RAYON+1, z+BAS+HAUT+1)))
    remplace("roulement_bp_av", lambda: M.grand_palier((0, -54.5, z)))
    remplace("roulement_bo_av", lambda: M.grand_palier((0, 47.5, zo)))
    remplace("roulement_bo_ar", lambda: M.anneau((0, 85, zo), "y", 7, 18.45, 12.6))       # 6805
    remplace("poulie_bo", lambda: M.poulie((0, 37, zo), "y", 10.5, 26, 15.1))
    remplace("arbre_c", lambda: U(cyl((0, 0, z-114), "z", 88, 6), cyl((0, 0, z-26), "z", 12.5, 9.5)))
    P["plateau_piece"] = ("C", "pla", plateau)
    P["poulie_c_moteur"] = ("berceau", "pla", lambda: M.poulie((50, 0, z-113), "z", 11, 8, 2.6))
    for n, corps, zz, ep in (("bague_c0", "C", z-96, 6), ("bague_c1", "C", z-30, 4),
                             ("bague_o0", "outil", zo-31, 6), ("bague_o1", "outil", zo+35, 4)):
        P[n] = (corps, "acier", lambda zz=zz, ep=ep: M.anneau((0, 0, zz), "z", ep, 9, 6.05))
    P["rondelle_bo"] = ("tete", "pla", lambda: M.anneau((0, 92, zo), "y", 4, 14.5, 2.75))
    remplace("arbre_outil", lambda: D(U(cyl((0, 0, zo-31), "z", 85, 6), cyl((0, 0, zo-50), "z", 19, 9.5)),
                                      cyl((0, 0, zo-50), "z", 10, 3.05)))
    remplace("fraise", lambda: [cyl((0, 0, zo-M.LO), "z", 40, 3)])
    for n, corps, deb, axe, moteur_r in (("coupleur_x", "bati", (XM-32, 0, 30), "x", None),
                                         ("coupleur_y", "bati", (0, 183, 19), "y", None),
                                         ("coupleur_z", "Y", (62, 115, 142), "z", None)):
        i = "xyz".index(axe); d = np.eye(3)[i]
        cote_vis, cote_mot = (np.array(deb, float), np.array(deb, float)+10*d)
        if axe == "z":                                   # moteur sous la vis
            cote_mot, cote_vis = cote_vis, cote_mot
        P[n] = (corps, "alu", lambda deb=deb, axe=axe, a=tuple(cote_vis), b=tuple(cote_mot):
                D(cyl(deb, axe, 20, 9.5), cyl(a, axe, 10, 4.05), cyl(b, axe, 10, 2.55)))
    transmissions(P)
    P = {n: (c, m, percee(n, f)) for n, (c, m, f) in P.items()}
    if tetes:                                    # les tetes de vis participent au controle d'interferences
        for v in VIS:
            if v.a:
                d = np.array(v.d, float); axe = "xyz"[int(np.argmax(np.abs(d)))]
                q = np.array(v.p, float) - (d*v.m if d.sum() > 0 else 0)
                P["H_"+v.nom] = (P[v.a][0], "acier", lambda q=q, axe=axe, v=v: [cyl(tuple(q), axe, v.m, 0.9*v.m)])
    return P


M.pieces = pieces
