# SPDX-License-Identifier: GPL-3.0-only
"""MiniCNCZ éco : modèle unique des pièces imprimées, des pièces achetées et de leurs positions.
Repère machine : x gauche-droite, y avant-arrière (la table se déplace en y), z vertical, z = 0 dessus du panneau.
Portique fixe en y = 0. Chaque trou est creusé par la visserie elle-même : les interfaces sont définies une fois.
NON fabriqué, NON monté : cotes à vérifier sur les composants reçus."""
import math
import numpy as np
import manifold3d as mf

T = 25.0                                   # tube carré acier 25 x 25 x 1,5 (seule section vérifiée en vente directe)
H = 250.0                                  # hauteur de l'axe A
TOOL_Y = -180.0                            # axe de broche, devant les tubes du coulant Z
LIM = dict(xc=(-120, 120), yc=(-282, 62), tip=(345, 498), A=(-10, 90))
PLATEAU_D, PLATEAU_H = 240, 15
DESSUS = 39.5                              # dessus du plateau C au-dessus de l'axe A
JEU = .35
R_SERRAGE, SERRAGE = 102.0, 9.0           # vis de serrage du plateau C : rayon et phase (deg)
AXE_Y_Z = 38.5                             # centre des rails Y
BEAM_Z = (565.0, 635.0)
BEAM_Y = -45.0
ZT_Y = -114.0                              # centre des tubes du coulant Z


def box(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])


def cyl(p, q, d, seg=48):
    p, q = np.array(p, float), np.array(q, float)
    v = q-p
    L = float(np.linalg.norm(v))
    m = mf.Manifold.cylinder(L, d/2, d/2, seg)
    u = v/L
    ry = math.degrees(math.acos(max(-1, min(1, u[2]))))
    rz = math.degrees(math.atan2(u[1], u[0]))
    return m.rotate([0, ry, 0]).rotate([0, 0, rz]).translate(p.tolist())


def tube(p, q):
    """Tube carré acier entre deux centres de face, suivant un axe principal."""
    p, q = list(p), list(q)
    ax = next(i for i in range(3) if p[i] != q[i])
    lo, hi = [p[i]-T/2 for i in range(3)], [p[i]+T/2 for i in range(3)]
    lo[ax], hi[ax] = min(p[ax], q[ax]), max(p[ax], q[ax])
    a = box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
    for i in range(3):
        if i != ax:
            lo[i] += 1.5
            hi[i] -= 1.5
    return a-box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])


# --------------------------------------------------------------------------------------------- pièces achetées
achats = []      # (groupe, nom, article, quantité ou longueur, solide)


def achat(g, nom, article, solide, long=None):
    achats.append(dict(g=g, nom=nom, art=article, s=solide, long=long))
    return solide


def barre(g, nom, p, q):
    return achat(g, nom, "tube 25x25x1,5", tube(p, q), long=abs(sum(q)-sum(p)))


def tige(g, nom, p, q, d=8):
    return achat(g, nom, "tige filetée M%d" % d, cyl(p, q, d), long=math.dist(p, q))


def galet(g, nom, c, axe):
    """Roulement 608 utilisé comme galet : Ø22 x 7, alésage 8."""
    a, b = list(c), list(c)
    a[axe] -= 3.5
    b[axe] += 3.5
    return achat(g, nom, "roulement 608ZZ", cyl(a, b, 22)-cyl(a, b, 8))


def palier_10(g, nom, c, axe, ecrous=False):
    """Roulement 6000 d'une vis M10 ; 'ecrous' : les deux écrous qui arrêtent la vis axialement."""
    def le_long(a0, a1, d):
        a, b = list(c), list(c)
        a[axe] += a0
        b[axe] += a1
        return cyl(a, b, d)
    achat(g, "roulement "+nom, "roulement 6000", le_long(-4, 4, 26)-le_long(-5, 5, 10))
    if ecrous:
        for k, a0 in enumerate((-12, 4)):
            achat(g, "écrou %s %d" % (nom, k), "écrou M10", le_long(a0, a0+8, 19.6)-le_long(a0-1, a0+9, 10))


def roulement(g, nom, c, axe):
    a, b = list(c), list(c)
    a[axe] -= 4
    b[axe] += 4
    return achat(g, nom, "roulement 6001", cyl(a, b, 28)-cyl(a, b, 12))


# --------------------------------------------------------------------------------------------- pièces imprimées
pieces = []      # (groupe, nom, modèle, solide, direction d'impression : axe vertical sur le plateau)


def piece(g, nom, modele, solide, haut=2, mat="PETG"):
    pieces.append(dict(g=g, nom=nom, mod=modele, s=solide, haut=haut, mat=mat))


def percer(solide, *trous):
    for t in trous:
        solide = solide-t
    return solide


def vis(p, q, d=5):
    """Trou de passage d'une vis (aussi compté comme vis à acheter)."""
    return cyl(p, q, d+JEU)


def construire():
    achats.clear()
    pieces.clear()
    # ---- base : deux panneaux en T
    achat("F", "panneau A", "contreplaqué 18 mm 81 x 40,5", box(-202.5, 202.5, -405, 405, -18, 0))
    achat("F", "panneau B", "contreplaqué 18 mm 81 x 40,5", box(-405, 405, -202.5, 202.5, -36, -18))

    # ---- axe Y : rails sur lattes imprimées (la lèvre laissée de chaque côté reçoit les galets anti-soulèvement)
    for s, n in ((-1, "g"), (1, "d")):
        x = 100*s
        barre("F", "rail Y "+n, (x, -372, AXE_Y_Z), (x, 152, AXE_Y_Z))
        for i in range(5):
            y0 = -372+104.8*i
            y1 = y0+104.8
            lat = box(x-4, x+4, y0, y1, 0, AXE_Y_Z-T/2)
            lat += box(x-14, x+14, y0, y0+14, 0, 3.5)+box(x-14, x+14, y1-14, y1, 0, 3.5)
            piece("F", "latte %s%d" % (n, i+1), "latte_rail", percer(lat, vis((x, y0+30, -18), (x, y0+30, 14)), vis((x, y0+75, -18), (x, y0+75, 14))))
        for j, dy in enumerate((-55, 55)):
            nom = "chariot Y %s%s" % (n, "av" if dy < 0 else "ar")
            corps = box(x-44, x-36, dy-25, dy+25, 5, 81)+box(x+36, x+44, dy-25, dy+25, 5, 81)+box(x-44, x+44, dy-25, dy+25, 74, 81)
            for u in (-1, 1):                                   # pattes des galets latéraux
                for z0, z1 in ((AXE_Y_Z-8.5, AXE_Y_Z-4), (AXE_Y_Z+4, AXE_Y_Z+8.5)):
                    corps += box(min(x+u*15, x+u*37), max(x+u*15, x+u*37), dy-12, dy+12, z0, z1)
            axes = []
            for u in (-1, 1):
                c = (x+u*23.5, dy, AXE_Y_Z)
                galet("Y", "%s latéral %d" % (nom, u), c, 2)
                axes.append(vis((c[0], dy, AXE_Y_Z-12), (c[0], dy, AXE_Y_Z+12), 8))
                tige("Y", "axe latéral %s %d" % (nom, u), (c[0], dy, AXE_Y_Z-12), (c[0], dy, AXE_Y_Z+12))
                c = (x+u*8.5, dy, AXE_Y_Z-T/2-11)
                galet("Y", "%s dessous %d" % (nom, u), c, 0)
                tige("Y", "axe dessous %s %d" % (nom, u), (x+u*44, dy, c[2]), (x+u*5, dy, c[2]))
                axes.append(vis((x+u*46, dy, c[2]), (x+u*5, dy, c[2]), 8))
            ct = (x, dy, AXE_Y_Z+T/2+11)
            galet("Y", nom+" dessus", ct, 0)
            tige("Y", "axe dessus "+nom, (x-44, dy, ct[2]), (x+44, dy, ct[2]))
            axes.append(vis((x-46, dy, ct[2]), (x+46, dy, ct[2]), 8))
            corps -= box(x-13, x+13, dy-26, dy+26, AXE_Y_Z-T/2-.5, AXE_Y_Z+T/2+.5)     # passage du rail
            corps -= cyl((x-4, dy, ct[2]), (x+4, dy, ct[2]), 25)
            corps = percer(corps, *axes, vis((x, dy-16, 62), (x, dy-16, 87)), vis((x, dy+16, 62), (x, dy+16, 87)))
            piece("Y", nom, "chariot_Y", corps, haut=1)
    # traverses de table, ancrages et poteaux du basculement
    for dy, n in ((-55, "avant"), (55, "arrière")):
        barre("Y", "traverse table "+n, (-180, dy, 93.5), (180, dy, 93.5))
    # ---- vis Y (M10) : molette en V1, moteur en V2
    tige("F", "vis Y", (0, -414, AXE_Y_Z), (0, 175, AXE_Y_Z), 10)
    for i, y in enumerate((-376, 166)):
        p = box(-22, 22, y-9, y+9, 0, 55)-cyl((0, y-10, AXE_Y_Z), (0, y+10, AXE_Y_Z), 20.5)
        p -= cyl((0, y-4.2, AXE_Y_Z), (0, y+4.2, AXE_Y_Z), 26+JEU)
        p -= box(-13.2, 13.2, y-4.2, y+4.2, AXE_Y_Z, 60)             # roulement posé par le haut
        p -= box(-10.25, 10.25, y-10, y+10, AXE_Y_Z, 60)             # écrous et tige posés par le haut
        palier_10("F", "vis Y %d" % i, (0, y, AXE_Y_Z), 1, ecrous=i == 0)
        piece("F", "palier vis Y %d" % i, "palier_vis_Y", percer(p, vis((-16, y, -18), (-16, y, 60)), vis((16, y, -18), (16, y, 60))))
    ecrou = box(-23, 23, -20, 20, 22, 81)-cyl((0, -22, AXE_Y_Z), (0, 22, AXE_Y_Z), 11)
    for y in (-11, 11):
        h = mf.Manifold.cylinder(9, 17/math.cos(math.pi/6)/2+.2, 17/math.cos(math.pi/6)/2+.2, 6).rotate([90, 0, 0]).translate([0, y+4.5, AXE_Y_Z])
        ecrou -= h+box(-8.7, 8.7, y-4.5, y+4.5, AXE_Y_Z, 60)
    ecrou += box(-23, 23, -45, 45, 74, 81)
    # l'écrou s'accroche sous les deux traverses par deux oreilles
    for dy in (-55, 55):
        ecrou += box(-23, 23, dy-14, dy+14, 74, 81)+box(-23, 23, min(dy, 0), max(dy, 0), 74, 81)
    piece("Y", "bloc écrou Y", "bloc_ecrou_Y", percer(ecrou, vis((0, -55, 66), (0, -55, 109)), vis((0, 55, 66), (0, 55, 109))), haut=1)

    # ---- basculement A : poteaux, paliers, berceau
    for s, n in ((-1, "g"), (1, "d")):
        xp = 160*s
        barre("Y", "poteau A "+n, (xp, 0, 106), (xp, 0, 232))
        pied = box(xp-16, xp+16, -69, 69, 106, 116)+box(xp-18, xp+18, -18, 18, 106, 156)-tube((xp, 0, 106), (xp, 0, 232)).hull()
        trous = [vis((xp, y, 72), (xp, y, 121)) for y in (-55, 55)]+[vis((xp-22, 0, 136), (xp+22, 0, 136), 8)]
        piece("Y", "pied poteau "+n, "pied_poteau", percer(pied, *trous))
        tete = box(xp-12, xp+12, -20, 20, 205, H+24)-tube((xp, 0, 106), (xp, 0, 232)).hull()
        tete -= cyl((xp-13, 0, H), (xp+13, 0, H), 15)
        tete -= cyl((xp-12, 0, H), (xp-3.9, 0, H), 28+JEU)
        tete -= vis((xp-22, 0, 220), (xp+22, 0, 220), 8)
        roulement("Y", "roulement A "+n, (xp-8, 0, H), 0)
        piece("Y", "palier A "+n, "palier_A", tete)
    for s, n in ((-1, "g"), (1, "d")):
        xa = 120*s
        bras = box(xa-8, xa+8, -62, 62, H-14, H+22)+box(xa-8, xa+8, -16, 16, H-95, H)
        bras -= cyl((xa-9, 0, H), (xa+9, 0, H), 12+JEU)
        bras -= vis((xa-12, 0, H-80), (xa+12, 0, H-80), 10)
        bras -= box(xa-8, xa+8, 0, 0.01, H, H)
        for y in (-45, 45):
            bras -= box(xa-9, xa+9, y-T/2-JEU, y+T/2+JEU, H-T/2-JEU, H+T/2+JEU)
        bras = percer(bras, *[vis((xa, y, H-20), (xa, y, H+26)) for y in (-45, 45)])
        piece("A", "bras berceau "+n, "bras_berceau", bras, haut=0)
        tige("A", "pivot A "+n, (s*112, 0, H), (s*174, 0, H), 12)
    for y, n in ((-45, "avant"), (45, "arrière")):
        barre("A", "traverse berceau "+n, (-128, y, H), (128, y, H))
    # platine fixe de C (4 quarts) et plateau tournant (4 quarts)
    zt = H+T/2
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        q = box(min(0, sx*110), max(0, sx*110), min(0, sy*110), max(0, sy*110), zt, zt+12)
        q -= cyl((0, 0, zt-1), (0, 0, zt+13), 13)
        q -= cyl((0, 0, zt-1), (0, 0, zt+8.2), 28+JEU)
        trous = [vis((sx*80, sy*45, H-20), (sx*80, sy*45, zt+13)), vis((sx*40, sy*45, H-20), (sx*40, sy*45, zt+13))]
        a0 = math.radians(SERRAGE+90*i)
        trous.append(vis((R_SERRAGE*math.cos(a0), R_SERRAGE*math.sin(a0), zt-1), (R_SERRAGE*math.cos(a0), R_SERRAGE*math.sin(a0), zt+13), 6))
        piece("A", "platine C %d" % (i+1), "platine_quart", percer(q, *trous))
        zp = zt+12
        q = mf.Manifold.cylinder(PLATEAU_H, PLATEAU_D/2, PLATEAU_D/2, 160).translate([0, 0, zp])
        q = q ^ box(min(0, sx*130), max(0, sx*130), min(0, sy*130), max(0, sy*130), zp, zp+PLATEAU_H)
        q -= cyl((0, 0, zp-1), (0, 0, zp+20), 13)
        q -= cyl((0, 0, zp+7), (0, 0, zp+20), 110+JEU)            # logement du moyeu de liaison
        for k in range(8):                                        # serrage sur la platine, un trou tous les 45 deg
            a1 = math.radians(SERRAGE+45*k)
            c = (R_SERRAGE*math.cos(a1), R_SERRAGE*math.sin(a1))
            q -= cyl((c[0], c[1], zp-1), (c[0], c[1], zp+20), 6+JEU)
        for r in (40, 75, 88):                                    # bridage du brut (et moyeu à r = 40)
            for a in (25, 65):
                c = (sx*r*math.cos(math.radians(a)), sy*r*math.sin(math.radians(a)))
                q -= cyl((c[0], c[1], zp-1), (c[0], c[1], zp+20), 6+JEU)
                q -= cyl((c[0], c[1], zp-1), (c[0], c[1], zp+5), 11.9, 6)
        piece("C", "plateau C %d" % (i+1), "plateau_quart", q)
    zp = zt+12
    moyeu = cyl((0, 0, zp+7), (0, 0, zp+PLATEAU_H), 110, 120)-cyl((0, 0, zp), (0, 0, zp+20), 12+JEU)
    moyeu -= cyl((0, 0, zp+9), (0, 0, zp+20), 24)
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        for a in (25, 65):
            c = (sx*40*math.cos(math.radians(a)), sy*40*math.sin(math.radians(a)))
            moyeu -= cyl((c[0], c[1], zp), (c[0], c[1], zp+20), 6+JEU)
    piece("C", "moyeu plateau", "moyeu_plateau", moyeu)
    roulement("A", "roulement C", (0, 0, zt+4.1), 2)
    tige("C", "pivot C", (0, 0, H-6), (0, 0, zt+12+PLATEAU_H-1), 12)
    # ancrages des bielles de blocage de A, sur la traverse avant
    for s, n in ((-1, "g"), (1, "d")):
        x = 126*s
        a = box(x-4, x+4, -69, -41, 106, 139)+box(x-14, x+4, -69, -41, 106, 112) if s > 0 else box(x-4, x+4, -69, -41, 106, 139)+box(x-4, x+14, -69, -41, 106, 112)
        a -= cyl((x-8, -55, 126), (x+8, -55, 126), 10+JEU)
        piece("Y", "ancrage bielle "+n, "ancrage_bielle", percer(a, vis((x-9*s, -55, 76), (x-9*s, -55, 113))), haut=0)
        tige("Y", "pivot bielle "+n, (126*s-4*s, -55, 126), (142*s, -55, 126), 10)

    # ---- portique fixe
    for s, n in ((-1, "g"), (1, "d")):
        x = 215*s
        barre("F", "montant "+n, (x, 0, -18), (x, 0, 690))
        pied = box(x-35, x+35, -45, 45, -18, -8)+box(x-20, x+20, -20, 20, -18, 45)-tube((x, 0, -18), (x, 0, 690)).hull()
        pied -= box(-202.5, 202.5, -500, 500, -18.01, 0.01)       # laisse la place du panneau A
        trous = [vis((x+s*26, y, -36), (x+s*26, y, 0), 6) for y in (-33, 33)]+[vis((x-26, 0, 30), (x+26, 0, 30), 8)]
        piece("F", "pied montant "+n, "pied_montant", percer(pied, *trous))
        for k, z in enumerate(BEAM_Z):
            col = box(x-20, x+20, BEAM_Y-T/2-6, 20, z-20, z+20)
            col -= tube((x, 0, -18), (x, 0, 690)).hull()
            col -= tube((-240, BEAM_Y, z), (240, BEAM_Y, z)).hull()
            col = percer(col, vis((x, -70, z), (x, 24, z), 8))
            piece("F", "collier %s%d" % (n, k+1), "collier_poutre", col, haut=0)
        tete = box(x-20, x+20, -20, 20, 662, 715)-tube((x, 0, -18), (x, 0, 690.5)).hull()
        tete = percer(tete, vis((x-26, 0, 676), (x+26, 0, 676), 8), vis((x-26, 0, 702), (x+26, 0, 702), 10))
        piece("F", "tête montant "+n, "tete_montant", tete)
        # haubans M10 : arrière (effort Y, tendu ou comprimé) et latéral (effort X)
        tige("F", "hauban arrière "+n, (x+s*26, 0, 702), (x+s*26, 190, -6), 10)
        tige("F", "hauban latéral "+n, (x+s*38, 0, 702), (s*390, 0, -6), 10)
        tige("F", "pivot hauban "+n, (x-s*22, 0, 702), (x+s*44, 0, 702), 10)
        for m, p, depart in (("arrière", (x+s*26, 190), (x+s*26, 0, 702)), ("latéral", (s*390, 0), (x+s*38, 0, 702))):
            bout = np.array([p[0], p[1], -6.0])
            axe_t = (bout-np.array(depart))/np.linalg.norm(bout-np.array(depart))
            a = box(p[0]-14, p[0]+14, p[1]-14, p[1]+14, -18, 4)-cyl((bout-30*axe_t).tolist(), (bout+5*axe_t).tolist(), 10+JEU)
            a -= box(-202.5, 202.5, -500, 500, -18.01, 0.01)
            piece("F", "ancrage hauban %s %s" % (m, n), "ancrage_hauban", percer(a, vis((p[0]-8, p[1]-8, -40), (p[0]-8, p[1]-8, 8)), vis((p[0]+8, p[1]+8, -40), (p[0]+8, p[1]+8, 8))))
    for k, z in enumerate(BEAM_Z):
        barre("F", "poutre X %d" % (k+1), (-250, BEAM_Y, z), (250, BEAM_Y, z))

    # ---- chariot X : deux flasques et dix galets
    zlo, zhi = BEAM_Z[0]-T/2-11, BEAM_Z[1]+T/2+11
    avant = box(-70, 70, -76, -68, zlo-9, zhi+9)
    arriere = box(-70, 70, -22, -14, zlo-9, zhi+9)
    axes = []
    for x in (-52, 52):
        for z in (zlo, zhi):
            galet("X", "galet poutre %d %d" % (x, z), (x, BEAM_Y, z), 1)
            tige("X", "axe poutre %d %d" % (x, z), (x, -76, z), (x, -14, z))
            axes.append(vis((x, -80, z), (x, -10, z), 8))
    # galets d'axe vertical sur les faces avant et arrière des poutres : tiennent le chariot en y et en rotation
    for x in (-30, 30):
        for z in BEAM_Z:
            for nom, v, plaque in (("avant", -1, avant), ("arrière", 1, arriere)):
                yg = BEAM_Y+v*(T/2+11)
                plaque += box(x-9, x+9, min(yg-v*0.5, yg-v*6), max(yg-v*0.5, yg-v*6), z-15, z+15) if False else mf.Manifold()
                plaque += box(x-9, x+9, -68, -62, z-15, z+15) if v < 0 else box(x-9, x+9, -28, -22, z-15, z+15)
                plaque -= box(x-12.5, x+12.5, yg-12.5, yg+12.5, z-4, z+4)
                plaque -= vis((x, yg, z-17), (x, yg, z+17), 8)
                if v < 0:
                    avant = plaque
                else:
                    arriere = plaque
                galet("X", "galet %s %d %d" % (nom, x, z), (x, yg, z), 2)
                tige("X", "axe %s %d %d" % (nom, x, z), (x, yg, z-15), (x, yg, z+15))
    zm = sum(BEAM_Z)/2
    entre = []
    for x in (-52, 52):
        bloc = box(x-9, x+9, -68, -22, zm-14, zm+14)-cyl((x-10, BEAM_Y, zm), (x+10, BEAM_Y, zm), 11.5)
        entre.append((x, bloc))
    avant = percer(avant, *axes, *[vis((x, -82, zm+dz), (x, -8, zm+dz)) for x in (-52, 52) for dz in (-9, 9)])
    arriere = percer(arriere, *axes, *[vis((x, -82, zm+dz), (x, -8, zm+dz)) for x in (-52, 52) for dz in (-9, 9)])
    zg = (590.0, 665.0)
    # trous de fixation des guides Z et du support moteur Z, dans le flasque avant
    fix = [vis((x, -82, z), (x, -60, z)) for z in zg for x in (-14, 14)]
    avant = percer(avant, *fix)
    arriere = percer(arriere, *[cyl((x, -24, z), (x, -12, z), 11) for z in zg for x in (-14, 14)])
    piece("X", "flasque X avant", "flasque_X_avant", avant, haut=1)
    piece("X", "flasque X arrière", "flasque_X_arriere", arriere, haut=1)
    for i, (x, bloc) in enumerate(entre):
        bloc = percer(bloc, *[vis((x, -82, zm+dz), (x, -8, zm+dz)) for dz in (-9, 9)])
        piece("X", "entretoise X %d" % (i+1), "entretoise_X", bloc, haut=1)
    # ---- guides Z (deux cages sur le flasque avant) et coulant Z à deux tubes
    for k, z in enumerate(zg):
        cage = box(-29, 29, ZT_Y-26, -76, z-16, z+16)+box(-69, 69, -84, -76, z-16, z+16)
        for u in (-1, 1):
            cage += box(min(u*61, u*69), max(u*61, u*69), ZT_Y-26, -76, z-16, z+16)
        axes = []
        for u in (-1, 1):
            xt = 45*u
            cage -= box(xt-13, xt+13, ZT_Y-13, ZT_Y+13, z-20, z+20)
            for v in (-1, 1):
                c = (xt, ZT_Y+v*(T/2+11), z)
                galet("X", "galet Z %d %d %d" % (k, u, v), c, 0)
                tige("X", "axe Z %d %d %d" % (k, u, v), (u*24, c[1], z), (u*69, c[1], z))
                axes.append(vis((u*20, c[1], z), (u*72, c[1], z), 8))
                cage -= cyl((xt-4, c[1], z), (xt+4, c[1], z), 24)
        trous = [vis((x, -90, z), (x, -66, z)) for x in (-14, 14)]
        if k:                                               # palier de la vis Z sur la cage haute
            cage += box(-20, 20, -108, -76, z+16, z+40)
            trous += [cyl((0, -94, z-20), (0, -94, z+45), 12), cyl((0, -94, z+16), (0, -94, z+45), 20.5), cyl((0, -94, z+28), (0, -94, z+45), 26+JEU)]
            palier_10("X", "vis Z", (0, -94, z+32), 2, ecrous=True)
        else:
            trous.append(cyl((0, -94, z-20), (0, -94, z+20), 14))
        zs = z+(24 if k == 0 else -24)
        cage = percer(cage, *axes, *trous)
        for u in (-1, 1):
            xs = u*(45-T/2-11)
            for y0, y1 in ((ZT_Y-12, ZT_Y-4), (ZT_Y+4, ZT_Y+12)):
                cage += box(-29, 29, y0, y1, zs-9, zs+9)
        cage += box(-8, 8, ZT_Y-12, ZT_Y+12, min(z, zs)-2, max(z, zs)+2)
        for u in (-1, 1):
            xs = u*(45-T/2-11)
            cage -= cyl((xs, ZT_Y-4, zs), (xs, ZT_Y+4, zs), 24)
            cage -= vis((xs, ZT_Y-14, zs), (xs, ZT_Y+14, zs), 8)
            galet("X", "galet latéral Z %d %d" % (k, u), (xs, ZT_Y, zs), 1)
            tige("X", "axe latéral Z %d %d" % (k, u), (xs, ZT_Y-12, zs), (xs, ZT_Y+12, zs))
        cage -= cyl((0, -94, z-45), (0, -94, z+31), 12)
        piece("X", "cage guide Z %d" % (k+1), "cage_Z", cage)
    for u in (-1, 1):
        barre("Z", "tube Z %s" % ("g" if u < 0 else "d"), (45*u, ZT_Y, 370), (45*u, ZT_Y, 770))
    pb = box(-62, 62, ZT_Y-18, ZT_Y+18, 370, 412)+box(-36, 36, TOOL_Y-34, ZT_Y-14, 370, 412)
    pb -= tube((-45, ZT_Y, 300), (-45, ZT_Y, 800)).hull()+tube((45, ZT_Y, 300), (45, ZT_Y, 800)).hull()
    pb -= cyl((0, TOOL_Y, 360), (0, TOOL_Y, 420), 52+JEU)
    pb -= box(-1.5, 1.5, TOOL_Y-40, TOOL_Y, 360, 420)
    pb = percer(pb, vis((-66, ZT_Y, 391), (-28, ZT_Y, 391)), vis((28, ZT_Y, 391), (66, ZT_Y, 391)), vis((-40, TOOL_Y-29, 391), (40, TOOL_Y-29, 391)))
    piece("Z", "porte-broche", "porte_broche", pb)
    haut = box(-62, 62, ZT_Y-18, -82, 745, 775)-tube((-45, ZT_Y, 300), (-45, ZT_Y, 800)).hull()-tube((45, ZT_Y, 300), (45, ZT_Y, 800)).hull()
    haut -= cyl((0, -94, 730), (0, -94, 790), 11)
    h = mf.Manifold.cylinder(9, 17/math.cos(math.pi/6)/2+.2, 17/math.cos(math.pi/6)/2+.2, 6)
    haut -= h.translate([0, -94, 745])+h.translate([0, -94, 766])
    haut = percer(haut, vis((-66, ZT_Y, 760), (-28, ZT_Y, 760)), vis((28, ZT_Y, 760), (66, ZT_Y, 760)))
    piece("Z", "tête coulant Z", "tete_Z", haut)
    tige("X", "vis Z", (0, -94, 681), (0, -94, 960), 10)
    # ---- vis X (M10) entre les deux poutres, écrou porté par les entretoises
    tige("F", "vis X", (-285, BEAM_Y, zm), (255, BEAM_Y, zm), 10)
    ex = box(-42.9, 42.9, -68, -22, zm-13, zm+13)-cyl((-45, BEAM_Y, zm), (45, BEAM_Y, zm), 11)
    for x in (-20, 20):
        h = mf.Manifold.cylinder(9, 17/math.cos(math.pi/6)/2+.2, 17/math.cos(math.pi/6)/2+.2, 6).rotate([0, 90, 0]).translate([x-4.5, BEAM_Y, zm])
        ex -= h+box(x-4.5, x+4.5, BEAM_Y-8.7, BEAM_Y+8.7, zm, zm+15)
    ex = percer(ex, *[vis((x, -82, zm), (x, -8, zm)) for x in (-34, 34)])
    piece("X", "bloc écrou X", "bloc_ecrou_X", ex, haut=0)
    for s, n in ((-1, "g"), (1, "d")):
        x = 248*s
        p = box(x-12, x+12, BEAM_Y-20, BEAM_Y+20, BEAM_Z[0]-T/2, BEAM_Z[1]+T/2)-cyl((x-13, BEAM_Y, zm), (x+13, BEAM_Y, zm), 20.5)
        p -= cyl((x-4.2, BEAM_Y, zm), (x+4.2, BEAM_Y, zm), 26+JEU)
        p -= box(x-4.2, x+4.2, BEAM_Y-13.2, BEAM_Y+13.2, zm, zm+60)
        p -= box(x-13, x+13, BEAM_Y-10.25, BEAM_Y+10.25, zm, zm+60)
        for z in BEAM_Z:
            p -= tube((-250, BEAM_Y, z), (250, BEAM_Y, z)).hull()
            p -= vis((x-6*s, BEAM_Y-22, z), (x-6*s, BEAM_Y+22, z), 6)
        palier_10("F", "vis X "+n, (x, BEAM_Y, zm), 0, ecrous=s < 0)
        piece("F", "palier vis X "+n, "palier_vis_X", p, haut=0)
    # ---- commande à la main (V1) : une molette par vis
    for g, nom, p, axe in (("F", "Y", (0, -402, AXE_Y_Z), 1), ("F", "X", (-275, BEAM_Y, zm), 0), ("X", "Z", (0, -94, 950), 2)):
        m = mf.Manifold.cylinder(14, 20, 20, 12).translate([0, 0, -7])
        m -= mf.Manifold.cylinder(20, 5+JEU/2, 5+JEU/2).translate([0, 0, -10])
        m -= mf.Manifold.cylinder(9, 17/math.cos(math.pi/6)/2+.2, 17/math.cos(math.pi/6)/2+.2, 6).translate([0, 0, -1])
        m = m.rotate([90, 0, 0] if axe == 1 else [0, 90, 0] if axe == 0 else [0, 0, 0]).translate(list(p))
        piece(g, "molette "+nom, "molette", m, haut=axe)
    return pieces, achats


# --------------------------------------------------------------------------------------------- mouvement
def transfo(s, g, q, A=None):
    """Place un solide du groupe g dans la pose q = (xc, yc, tip, A, C)."""
    if g == "F":
        return s
    if g == "X":
        return s.translate([q["xc"], 0, 0])
    if g == "Z":
        return s.translate([q["xc"], 0, q["tip"]-340])
    if g == "C":
        s = s.rotate([0, 0, q["C"]])
        g = "A"
    if g == "A":
        s = s.translate([0, 0, -H]).rotate([q["A"], 0, 0]).translate([0, 0, H])
    return s.translate([0, q["yc"], 0])


def bielles(q):
    """Deux bielles M10 : de l'ancrage sur la traverse au trou bas des bras du berceau."""
    a = math.radians(q["A"])
    trou = (q["yc"]+80*math.sin(a), H-80*math.cos(a))
    anc = (q["yc"]-55, 126)
    return [(s, (136*s, anc[0], anc[1]), (136*s, trou[0], trou[1])) for s in (-1, 1)]


def local(p_berceau, q):
    """Point du plateau (repère C, z depuis l'axe A) -> repère machine sans translation y de la table."""
    x, y, z = p_berceau
    c, a = math.radians(q["C"]), math.radians(q["A"])
    x, y = x*math.cos(c)-y*math.sin(c), x*math.sin(c)+y*math.cos(c)
    return x, y*math.cos(a)-z*math.sin(a), H+y*math.sin(a)+z*math.cos(a)


def viser(p_berceau, A, C):
    """Consigne qui place la pointe de l'outil sur un point du brut."""
    x, y, z = local(p_berceau, dict(A=A, C=C))
    return dict(xc=x, yc=TOOL_Y-y, tip=z, A=A, C=C)


def dans_courses(q):
    return all(LIM[k][0]-1e-6 <= q[k] <= LIM[k][1]+1e-6 for k in LIM)


def outil(q):
    """Broche (enveloppe Ø52, à acheter) et outil Ø6 ; en V1 : un stylet imprimé ou une tige."""
    z = q["tip"]
    b = cyl((q["xc"], TOOL_Y, z+30), (q["xc"], TOOL_Y, z+230), 52)
    return b+cyl((q["xc"], TOOL_Y, z), (q["xc"], TOOL_Y, z+30), 6)
