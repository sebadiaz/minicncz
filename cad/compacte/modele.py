#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Machine compacte a 6 axes positionnes (X, Y, Z, Bp, Bo, C) + 1 moteur de broche. Unites mm.
Repere : x gauche-droite, y vers l'arriere, z vers le haut ; dessus de l'embase z=0.
Cotes des composants du commerce = HYPOTHESES a verifier sur pieces recues."""
import numpy as np
import gmsh

occ = gmsh.model.occ
ZP, ZO, LO = 175.0, 255.0, 80.0          # pivot piece, pivot tete (neutre), pivot tete -> pointe outil


def box(x0, y0, z0, x1, y1, z1):
    return (3, occ.addBox(x0, y0, z0, x1-x0, y1-y0, z1-z0))


def cyl(p, axe, L, r):
    d = {"x": (L, 0, 0), "y": (0, L, 0), "z": (0, 0, L)}[axe]
    return (3, occ.addCylinder(*p, *d, r))


def U(*o):
    o = [s for x in o for s in (x if isinstance(x, list) else [x])]
    return occ.fuse(o[:1], o[1:])[0] if len(o) > 1 else o


def D(a, *b):
    return occ.cut(a if isinstance(a, list) else [a], [s for x in b for s in (x if isinstance(x, list) else [x])])[0]


def nema(c, axe, sens):
    """NEMA17 42x42x40 : face d'appui centree en c, corps vers -sens, arbre Ø5 x 22 vers +sens."""
    i = "xyz".index(axe); lo = np.array(c, float)-21; hi = np.array(c, float)+21
    lo[i], hi[i] = sorted([c[i], c[i]-40*sens])
    p = list(c); p[i] = c[i] if sens > 0 else c[i]-22
    return U(box(*lo, *hi), cyl(p, axe, 22, 2.5))


def anneau(p, axe, L, re, ri):
    return D(cyl(p, axe, L, re), cyl(p, axe, L, ri))


# ---------------- pieces ----------------
def rail(axe, c, L):
    """MGN12 : 12 x 8, pose en c (milieu de la face de pose)."""
    x, y, z = c
    if axe == "x":
        return [box(x-L/2, y-6, z, x+L/2, y+6, z+8)]
    if axe == "y":
        return [box(x-6, y-L/2, z, x+6, y+L/2, z+8)]
    return [box(x-6, y-8, z-L/2, x+6, y, z+L/2)]                # rail z : face de pose en +y


def patin(axe, c):
    """MGN12H : 45 x 27, hauteur totale 13 depuis la pose du rail."""
    x, y, z = c
    if axe == "x":
        return D(box(x-22.5, y-13.5, z+3, x+22.5, y+13.5, z+13), rail("x", c, 60))
    if axe == "y":
        return D(box(x-13.5, y-22.5, z+3, x+13.5, y+22.5, z+13), rail("y", c, 60))
    return D(box(x-13.5, y-13, z-22.5, x+13.5, y-3, z+22.5), rail("z", c, 60))


def palier(p, axe):
    """Roulement 6001 (12 x 28 x 8), jeu de modelisation 0,1."""
    return anneau(p, axe, 8, 13.95, 6.1)


def grand_palier(p):
    """Roulement 6806 (30 x 42 x 7) des deux axes d'inclinaison, axe y."""
    return anneau(p, "y", 7, 20.95, 15.1)


def tourillon(y0, y1, z, sieges):
    """Arbre Ø30 imprime le long de y ; portees de roulement distinctes, Ø29 ailleurs."""
    corps = [cyl((0, y0, z), "y", y1-y0, 14.5)] + [cyl((0, a, z), "y", 7, 15) for a in sieges]
    return U(*corps)


def table_x():
    corps = U(box(-55, -70, 33, 55, 70, 43), box(-35, -70, 43, 35, -48, 61), box(-35, 48, 43, 35, 70, 61), *[box(x-22.5, y-13.5, 23, x+22.5, y+13.5, 33) for x in (-30, 30) for y in (-35, 35)],
              box(-12, -13, 11, 12, 13, 33))
    return D(corps, cyl((-20, 0, 22), "x", 40, 5.2))


def montant(s):
    """Montant de berceau, epaisseur 30 (s=-1 avant avec support moteur, s=+1 arriere)."""
    y0, y1 = sorted([48*s, 70*s])
    corps = [box(-35, y0, 61, 35, y1, ZP+25)]
    if s < 0:
        corps += [box(-35, -88, ZP-103, 35, -84, ZP-57), box(-35, -84, ZP-103, -31, -70, ZP-57),
                  box(31, -84, ZP-103, 35, -70, ZP-57)]
    trous = [cyl((0, -55 if s < 0 else 48, ZP), "y", 7, 21.15), cyl((0, y0, ZP), "y", 22, 16.5)]
    if s < 0:
        trous += [cyl((0, -89, ZP-80), "y", 6, 12), cyl((0, -71, ZP-80), "y", 8, 4)]
        trous += [cyl((dx, -89, ZP-80+dz), "y", 6, 1.7) for dx in (-15.5, 15.5) for dz in (-15.5, 15.5)]
    else:
        trous.append(cyl((0, y0, ZP-35), "y", 22, 2.7))                 # vis de blocage du berceau
    return D(U(*corps), *trous)


def berceau():
    z = ZP
    corps = U(box(-26, -46, z-75, 26, 46, z-45), box(-18, -46, z-75, 18, -34, z+18), box(-18, 34, z-75, 18, 46, z+18),
              tourillon(46, 68, z, (48,)),
              box(24, -23, z-99, 74, 23, z-95), box(24, -23, z-99, 28.6, 23, z-60),
              box(-6, 46, z-42, 6, 47.5, z-28))                          # patte de blocage
    trous = [cyl((0, 0, z-100), "z", 71, 20.15), cyl((50, 0, z-100), "z", 6, 12),
             cyl((0, 34, z-35), "y", 14, 2.1)]
    trous += [cyl((dx, -46, z), "y", 14, 1.7) for dx in (-11, 11)]                    # fixation du tourillon avant
    trous.append(box(-18.1, -46, z-18.1, 18.1, -40, z+18.1))                               # logement de sa flasque
    trous += [cyl((50+dx, dy, z-100), "z", 6, 1.7) for dx in (-15.5, 15.5) for dy in (-15.5, 15.5)]
    return D(corps, *trous)


def tourillon_avant():
    """Piece separee (taille d'impression) : flasque + arbre Ø30, vissee sur le bras avant du berceau."""
    corps = U(box(-18, -47, ZP-18, 18, -40, ZP+18), tourillon(-83, -47, ZP, (-55,)))
    return D(corps, *[cyl((dx, -48, ZP), "y", 9, 1.7) for dx in (-11, 11)])


def cartouche(z0):
    """Corps de broche commun aux deux cotes : Ø40 x 60, deux roulements 6001."""
    return D(cyl((0, 0, z0), "z", 60, 20), cyl((0, 0, z0), "z", 8, 14.15), cyl((0, 0, z0+52), "z", 8, 14.15), cyl((0, 0, z0), "z", 60, 8))


def roulement(z0, i):
    return palier((0, 0, z0+52*i), "z")


def table_y():
    corps = U(box(-70, 90, 23, 70, 185, 35), *[box(x-13.5, y-22.5, 13, x+13.5, y+22.5, 23) for x in (-55, 55) for y in (113.5, 161.5)],
              box(-12, 125, 1, 12, 150, 23), box(-48, 107, 35, 48, 163, 65))       # fourreau de colonne
    return D(corps, cyl((0, 120, 12), "y", 40, 5.2), box(-40.15, 114.85, 35, 40.15, 155.15, 66))


def chariot_z():
    z = ZO
    corps = U(box(-50, 92, z-47, 66, 102, z+93), box(-28, 48, z-28, 28, 92, z+28),
              box(-24, 52, z+47, 24, 56, z+93), box(-24, 56, z+91, 24, 92, z+93),
              box(47, 102, z-12, 75, 122, z+12))
    trous = [cyl((0, 50, z), "y", 7, 21.15), cyl((0, 83, z), "y", 7, 21.15), cyl((0, 48, z), "y", 44, 16.5),
             cyl((62, 111, z-13), "z", 26, 5.2), box(-21.3, 91, z+48.7, 21.3, 97, z+91), cyl((0, 51, z+70), "y", 6, 12)]
    trous += [cyl((dx, 51, z+70+dz), "y", 6, 1.7) for dx in (-15.5, 15.5) for dz in (-15.5, 15.5)]
    return D(corps, *trous)


def tete():
    z = ZO
    corps = U(box(-28, -28, z-25, 28, 34, z+35), tourillon(34, 90, z, (50, 83)),
              box(26, -23, z+37, 76, 23, z+41), box(26, 14, z-25, 30.6, 23, z+41))
    trous = [cyl((0, 0, z-26), "z", 62, 20.15), cyl((52, 0, z+36), "z", 6, 9)]
    trous += [cyl((52+dx, dy, z+36), "z", 6, 1.7) for dx in (-14.5, 14.5) for dy in (0.0,)]
    trous.append(box(-1, -29, z-26, 1, -19, z+36))                       # fente de serrage
    return D(corps, *trous)


def poulie(p, axe, L, r, ri):
    return anneau(p, axe, L, r, ri)


def pieces():
    """nom -> (corps mobile, matiere, fonction gmsh)"""
    z = ZP
    P = {}
    add = lambda n, c, m, f: P.__setitem__(n, (c, m, f))
    add("embase_tube_150x50", "bati", "alu", lambda: [box(-75, -80, -50, 75, 211, 0)])
    add("platine_x", "bati", "alu", lambda: [box(-130, -60, 0, 130, 60, 10)])
    for s, y in (("a", -35), ("b", 35)):
        add(f"rail_x{s}", "bati", "acier", lambda y=y: rail("x", (0, y, 10), 250))
        for t, x in (("g", -30), ("d", 30)):
            add(f"patin_x{s}{t}", "X", "acier", lambda x=x, y=y: patin("x", (x, y, 10)))
    for s, x in (("g", -55), ("d", 55)):
        add(f"rail_y{s}", "bati", "acier", lambda x=x: rail("y", (x, 137.5, 0), 150))
        for t, y in (("a", 113.5), ("b", 161.5)):
            add(f"patin_y{s}{t}", "Y", "acier", lambda x=x, y=y: patin("y", (x, y, 0)))
    add("vis_x", "bati", "acier", lambda: [cyl((-125, 0, 22), "x", 232, 4)])
    add("moteur_x", "bati", "moteur", lambda: nema((130, 0, 22), "x", -1))
    add("vis_y", "bati", "acier", lambda: [cyl((0, 65, 12), "y", 128, 4)])
    add("moteur_y", "bati", "moteur", lambda: nema((0, 215, 12), "y", -1))
    add("support_moteur_x", "bati", "pla", lambda: D(U(box(126, -23, 10, 130, 23, 44), box(105, -23, 10, 130, -12, 14),
                                                      box(105, 12, 10, 130, 23, 14)),
                                                    cyl((125, 0, 22), "x", 6, 11.5)))
    add("support_moteur_y", "bati", "pla", lambda: D(U(box(-23, 211, -30, 23, 215, 34), box(-23, 185, 0, -14, 211, 4),
                                                      box(14, 185, 0, 23, 211, 4)), cyl((0, 210, 12), "y", 6, 12)))
    add("table_x", "X", "pla", table_x)
    add("montant_avant", "X", "pla", lambda: montant(-1))
    add("montant_arriere", "X", "pla", lambda: montant(1))
    add("roulement_bp_av", "X", "acier", lambda: grand_palier((0, -55, z)))
    add("roulement_bp_ar", "X", "acier", lambda: grand_palier((0, 48, z)))
    add("moteur_bp", "X", "moteur", lambda: nema((0, -88, ZP-80), "y", 1))
    add("poulie_bp_moteur", "X", "pla", lambda: poulie((0, -82, ZP-80), "y", 10, 8, 2.6))
    add("poulie_bp", "berceau", "pla", lambda: poulie((0, -82, z), "y", 10, 26, 15.1))
    add("berceau", "berceau", "pla", berceau)
    add("tourillon_avant", "berceau", "pla", tourillon_avant)
    add("cartouche_piece", "berceau", "pla", lambda: cartouche(z-90))
    for i in (0, 1):
        add(f"roulement_c{i}", "berceau", "acier", lambda i=i: roulement(z-90, i))
    add("moteur_c", "berceau", "moteur", lambda: nema((50, 0, ZP-95), "z", -1))
    add("arbre_c", "C", "acier", lambda: U(cyl((0, 0, z-114), "z", 88, 6), cyl((0, 0, z-26), "z", 18.5, 9.5)))
    add("poulie_c", "C", "pla", lambda: poulie((0, 0, z-113), "z", 11, 14, 6.1))
    add("piece", "C", "laiton", lambda: D(cyl((0, 0, z-7.5), "z", 15, 12.5), box(9, -15, z-8, 15, 15, z+8)))
    add("tube_colonne_80x40", "Y", "alu", lambda: [box(-40, 115, 35, 40, 155, 385)])
    add("table_y", "Y", "pla", table_y)
    for s, x in (("g", -25), ("d", 25)):
        add(f"rail_z{s}", "Y", "acier", lambda x=x: rail("z", (x, 115, 260), 230))
        for t, dz in (("bas", -24), ("haut", 40)):
            add(f"patin_z{s}_{t}", "Z", "acier", lambda x=x, dz=dz: patin("z", (x, 115, ZO+dz)))
    add("vis_z", "Y", "acier", lambda: [cyl((62, 111, 152), "z", 210, 4)])
    add("moteur_z", "Y", "moteur", lambda: nema((62, 111, 130), "z", 1))
    add("palier_moteur_z", "Y", "pla", lambda: D(U(box(40, 90, 130, 84, 134, 134), box(40, 134, 100, 84, 155, 134)),
                                                 box(-40, 115, 35, 40, 155, 385), cyl((62, 111, 129), "z", 6, 12)))
    add("chariot_z", "Z", "pla", chariot_z)
    add("roulement_bo_av", "Z", "acier", lambda: grand_palier((0, 50, ZO)))
    add("roulement_bo_ar", "Z", "acier", lambda: grand_palier((0, 83, ZO)))
    add("moteur_bo", "Z", "moteur", lambda: nema((0, 56, ZO+70), "y", -1))
    add("poulie_bo_moteur", "Z", "pla", lambda: poulie((0, 37, ZO+70), "y", 10, 8, 2.6))
    add("poulie_bo", "tete", "pla", lambda: poulie((0, 37, ZO), "y", 10, 26, 15.1))
    add("tete", "tete", "pla", tete)
    add("cartouche_outil", "tete", "pla", lambda: cartouche(ZO-25))
    for i in (0, 1):
        add(f"roulement_o{i}", "tete", "acier", lambda i=i: roulement(ZO-25, i))
    add("moteur_broche_775", "tete", "moteur", lambda: U(cyl((52, 0, ZO-30), "z", 67, 21), cyl((52, 0, ZO+37), "z", 18, 2.5)))
    add("arbre_outil", "outil", "acier", lambda: U(cyl((0, 0, ZO-31), "z", 85, 6), cyl((0, 0, ZO-50), "z", 19, 9.5)))
    add("fraise", "outil", "acier", lambda: [cyl((0, 0, ZO-LO), "z", 30, 3)])
    add("poulie_broche", "outil", "pla", lambda: poulie((0, 0, ZO+43), "z", 11, 14, 6.1))
    add("poulie_775", "tete", "pla", lambda: poulie((52, 0, ZO+43), "z", 11, 10, 2.6))
    return P




def maille(f, taille=4.0, courbure=14):
    """Maillage de surface (sommets, triangles) d'une piece ; verifie qu'elle est d'un seul tenant."""
    gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 0)
    f(); occ.synchronize()
    n = len(gmsh.model.getEntities(3))
    gmsh.option.setNumber("Mesh.MeshSizeMax", taille); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", courbure)
    gmsh.model.mesh.generate(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    idx = np.zeros(int(tags.max())+1, int); idx[tags.astype(int)] = np.arange(len(tags))
    faces = []
    for d, s in gmsh.model.getEntities(2):
        ty, _, en = gmsh.model.mesh.getElements(2, s)
        for t, nd in zip(ty, en):
            faces.append(idx[nd.astype(int)].reshape(-1, 3))
    gmsh.finalize()
    return xyz.reshape(-1, 3), np.vstack(faces), n
