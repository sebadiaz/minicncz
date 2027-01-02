# SPDX-License-Identifier: GPL-3.0-only
"""Poutre X (2 poutres de 2 tasseaux collés), chariot X et coulant Z. Repère : x le long des poutres, y vers l'arrière, z vers le haut ;
y = 0 face avant des poutres, z = 0 dessous de la poutre basse. python3 xz.py : contrôle et écrit xz.svg, percages.md. NON fabriqué."""
import itertools
import chariot_y as c
from chariot_y import box, cyl

bois, quinc = c.bois, c.quinc
bois.clear()
quinc.clear()
trous = []      # (pièce, coordonnées, diamètre)
vis = {}        # boulon -> (axe, centre, face d'appui de la tête, sens, longueur, face d'appui de l'écrou)
origine = {}    # boîte de chaque pièce de bois avant perçage
POUTRES = (18.0, 162.0)                    # hauteur des centres
XV, XH = 65.0, 25.0                        # galets avant/arrière ; galets dessus/dessous
GY = (-11.0, 83.0)                         # axes verticaux : devant et derrière les poutres


def boulon(nom, axe, centre, depart, sens, L, appui_ecrou):
    c.boulon(nom, axe, centre, depart, sens, L)
    vis[nom] = (axe, centre, depart, sens, L, appui_ecrou)


def percer(piece, axe, centre, d=8.5):
    origine.setdefault(piece, bois[piece].bounding_box())
    bois[piece] = bois[piece]-cyl(axe, centre, -999, 999, d)
    trous.append((piece, axe, centre, d))


for n, z in zip(("basse", "haute"), POUTRES):
    bois["poutre "+n] = box(-295, 295, 0, 72, z-18, z+18)
# deux flasques et, sur chacune, quatre liteaux qui portent les axes verticaux
for face, y0, y1, ly0, ly1 in (("avant", -56, -38, -38, -2), ("arrière", 110, 128, 74, 110)):
    bois["flasque "+face] = box(-120, 120, y0, y1, -35, 215)
    for z in POUTRES:
        for m, dz in (("dessous", -26), ("dessus", 26)):
            bois["liteau %s %d %s" % (face, z, m)] = box(-90, 90, ly0, ly1, z+dz-18, z+dz+18)
# galets avant et arrière : boulon M8 x 100 tenu par les deux liteaux
for face, yg in zip(("avant", "arrière"), GY):
    for z in POUTRES:
        for x in (-XV, XV):
            k = "%s %d %+d" % (face, z, x)
            for m in ("dessous", "dessus"):
                percer("liteau %s %d %s" % (face, z, m), 2, (x, yg, 0), 10)        # 10 : jeu de réglage du galet
            h = 1 if z > 90 else -1                                                # côté de la tête : vers l'extérieur
            boulon("boulon vertical "+k, 2, (x, yg, 0), z+h*45.5, -h, 100, z-h*44)
            c.ecrou("écrou vertical "+k, 2, (x, yg, 0), z-h*44-(1.5 if h > 0 else -1.5), -h)
            quinc["rondelles basses "+k] = cyl(2, (x, yg, 0), z-8, z-3.5, 12)-cyl(2, (x, yg, 0), -999, 999, 8)
            quinc["rondelles hautes "+k] = cyl(2, (x, yg, 0), z+3.5, z+8, 12)-cyl(2, (x, yg, 0), -999, 999, 8)
            c.galet("galet "+k, 2, (x, yg, z))
# galets dessus et dessous : tiges filetées qui relient les deux flasques
for m, z in (("dessus", 180+11), ("dessous", -11)):
    for x in (-XH, XH):
        k = "%s %+d" % (m, x)
        p = (x, 0, z)
        for piece in [n for n in bois if n.startswith(("flasque", "liteau"))]:
            if (bois[piece] ^ cyl(1, p, -999, 999, 8)).volume() > 1:
                percer(piece, 1, p)
        quinc["tige "+k] = cyl(1, p, -68, 140, 8)
        c.galet("galet "+k, 1, (x, 36, z))
        quinc["entretoise avant "+k] = cyl(1, p, -38 if m == "dessous" and False else -2, 32.5, 12)-cyl(1, p, -999, 999, 8)
        quinc["entretoise arrière "+k] = cyl(1, p, 39.5, 74, 12)-cyl(1, p, -999, 999, 8)
        c.ecrou("écrou tige avant "+k, 1, p, -56, -1)
        c.ecrou("écrou tige arrière "+k, 1, p, 128, 1)
# ---- coulant Z : deux tasseaux collés côte à côte, 72 x 36
bois["coulant Z"] = box(-36, 36, -116, -80, -130, 320)
for s, n in ((-1, "g"), (1, "d")):
    bois["joue Z "+n] = box(min(62*s, 80*s), max(62*s, 80*s), -145, -56, -20, 200)
    bois["tasseau de joue "+n] = box(min(80*s, 116*s), max(80*s, 116*s), -92, -56, -20, 200)
for z in (40.0, 160.0):
    for yg, m in ((-69.0, "arrière"), (-127.0, "avant")):
        k = "%s %d" % (m, z)
        p = (0, yg, z)
        bout = 116 if m == "arrière" else 80
        for n in ("g", "d"):
            percer("joue Z "+n, 0, p, 9)
            if m == "arrière":
                percer("tasseau de joue "+n, 0, p, 9)
        quinc["tige Z "+k] = cyl(0, p, -bout-10, bout+10, 8)
        for s in (-1, 1):
            c.galet("galet Z %s %+d" % (k, 20*s), 0, (20*s, yg, z))
            quinc["entretoise Z %s %+d" % (k, s)] = cyl(0, p, *sorted((23.5*s, 62*s)), 12)-cyl(0, p, -999, 999, 8)
            c.ecrou("écrou tige Z %s %+d" % (k, s), 0, p, bout*s, s)
        quinc["entretoise Z %s milieu" % k] = cyl(0, p, -16.5, 16.5, 12)-cyl(0, p, -999, 999, 8)
for s_, n in ((-1, "g"), (1, "d")):                        # tasseau de joue boulonné sur la flasque avant
    for z in (90.0, 130.0):
        p = (98.0*s_, 0, z)
        percer("flasque avant", 1, p)
        percer("tasseau de joue "+n, 1, p)
        k = "%s %d" % (n, z)
        boulon("boulon joue "+k, 1, p, -38, -1, 70, -92)
        c.ecrou("écrou joue "+k, 1, p, -92, -1)
for x in (-47.0, 47.0):
    for z in (-3.0, 185.0):
        k = "%+d %d" % (x, z)
        p = (x, 0, z)
        percer("flasque avant", 1, p, 10)
        for piece in [n for n in bois if n.startswith("liteau avant")]:
            if (bois[piece] ^ cyl(1, p, -40, -30, 15)).volume() > 1:
                percer(piece, 1, p, 18)                      # passage de la tête de boulon et de la clé
        boulon("boulon côté Z "+k, 1, p, -38, -1, 80, -101.5)
        quinc["entretoise côté "+k] = cyl(1, p, -94.5, -56, 12)-cyl(1, p, -999, 999, 8)
        c.galet("galet côté Z "+k, 1, (x, -98, z))
        c.ecrou("écrou côté Z "+k, 1, p, -101.5, -1)
# flasques de bout : tiennent l'entraxe des poutres (collées et vissées en attendant le portique)
for s_, n in ((-1, "g"), (1, "d")):
    bois["flasque de bout "+n] = box(min(295*s_, 313*s_), max(295*s_, 313*s_), 0, 72, -18, 180)


def controle():
    tout = list(bois.items())+list(quinc.items())
    heurts = [(a, b, round((x ^ y).volume())) for (a, x), (b, y) in itertools.combinations(tout, 2) if (x ^ y).volume() > 1]
    touche = lambda mobiles, fixes, v: any((quinc[m].translate(v) ^ bois[f]).volume() > 1 for m in mobiles for f in fixes)
    chariot = [n for n in quinc if n.startswith("galet ") and not n.startswith(("galet Z", "galet côté"))]
    coulant = [n for n in quinc if n.startswith(("galet Z", "galet côté"))]
    libres = []
    for nom, g, f, axes in (("chariot X", chariot, ("poutre basse", "poutre haute"), (1, 2)), ("coulant Z", coulant, ("coulant Z",), (0, 1))):
        for ax in axes:
            for s in (-1, 1):
                v = [0, 0, 0]
                v[ax] = s
                if not touche(g, f, v):
                    libres.append((nom, "xyz"[ax], s))
    montage = []
    mobiles = ("poutre", "coulant", "flasque de bout")
    for nom, (axe, centre, depart, sens, L, appui) in vis.items():
        # couloir d'insertion : le boulon recule de sa longueur, à l'établi, sans poutres ni coulant
        couloir = cyl(axe, centre, *sorted((depart, depart-sens*(L+7))), 8)
        gene = [n for n, q in tout if n != nom and not n.startswith(mobiles) and (couloir ^ q).volume() > 1]
        if gene:
            montage.append((nom, "insertion", gene[:3]))
        prise = abs(appui-depart)
        if not (L-22 <= prise and prise+6.5 <= L):           # filetage supposé de 22 mm, écrou de 6,5
            montage.append((nom, "filetage", round(prise, 1), L))
    for piece, axe, p, d in trous:
        b = origine[piece]
        for i in range(3):
            if i != axe and not (b[i]+4 <= p[i] <= b[i+3]-4):
                montage.append((piece, "trou hors du bois", p))
    return heurts, libres, montage


def dessin():
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="820" font-family="sans-serif" font-size="13">', '<rect width="1100" height="820" fill="#fff"/>']
    k = 1.25
    def vue(titre, axes, ox, oz, cache):
        o.append('<text x="%d" y="24" text-anchor="middle">%s</text>' % (ox, titre))
        h, prof, sens = axes
        pieces = sorted(list(bois.items())+list(quinc.items()), key=lambda p: -sens*p[1].bounding_box()[prof])
        for n, s in pieces:
            if cache(n):
                continue
            b = s.bounding_box()
            x0, x1 = b[h], b[h+3]
            if h == 0:
                x0, x1 = max(x0, -130), min(x1, 130)
            f = "#e8cf9a" if n in bois and "flasque" not in n and "joue" not in n else "#d9c08c" if n in bois else "#555" if "galet" in n else "#bbb"
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#333" stroke-width="0.6"/>' % (ox+k*x0, oz-k*b[5], k*(x1-x0), k*(b[5]-b[2]), f))
    vue("VUE DE CÔTÉ (avant à gauche)", (1, 0, -1), 300, 540, lambda n: n.startswith(("joue Z g", "tasseau de joue g", "flasque de bout")))
    vue("VUE DE FACE (poutres coupées à ±130)", (0, 1, 1), 820, 540, lambda n: False)
    for x, y, t in ((300, 775, "Deux poutres : 2 tasseaux collés chacune (36 haut × 72 profond), écart 144 d'axe en axe."),
                    (300, 797, "Le coulant Z (72 × 36) roule devant la flasque avant, entre deux joues de contreplaqué.")):
        o.append('<text x="%d" y="%d">%s</text>' % (x-250, y, t))
    o.append("</svg>")
    open("xz.svg", "w").write("\n".join(o))


def percages():
    out = ["# Perçages (générés par xz.py, mm)", "", "Cotes depuis les bords **de la pièce** : gauche (x min), avant (y min), bas (z min).",
           "Percer ensemble les liteaux qui se superposent. Trous de 10 : jeu de réglage d'un galet.", "",
           "| Pièce | Taille x × y × z | Foret selon | Cote 1 | Cote 2 | Ø |", "|---|---|---|---:|---:|---:|"]
    noms = ("x", "y", "z")
    for piece, axe, p, d in trous:
        bb = origine[piece]
        a, b = [i for i in range(3) if i != axe]
        taille = " × ".join("%g" % round(bb[i+3]-bb[i]) for i in range(3))
        out.append("| %s | %s | %s | %s = %g | %s = %g | %g |" % (piece, taille, noms[axe], noms[a], round(p[a]-bb[a], 1), noms[b], round(p[b]-bb[b], 1), d))
    open("percages.md", "w").write("\n".join(out)+"\n")


def souplesse():
    """µm/N à la pointe sous un effort en y, outil 200 mm sous la poutre basse : flexion des seules poutres, appuis simples."""
    ei = 10000*36*72**3/12
    d = 430.0**3/(48*ei)*1000
    bas, haut = (162+200)/144, (18+200)/144
    return d*(bas**2+haut**2)


if __name__ == "__main__":
    heurts, libres, montage = controle()
    dessin()
    percages()
    n = lambda p: sum(k.startswith(p) for k in quinc)
    print("M8x100 :", n("boulon vertical"), "· M8x80 :", n("boulon côté"), "· M8x70 :", n("boulon joue"), "· tiges :", n("tige"), "· 608 :", n("galet"), "· écrous :", n("écrou"), "· trous :", len(trous))
    print("flexion des poutres : %.1f µm/N" % souplesse())
    print("montage :", montage[:12] or "insertion, filetage et trous : rien à signaler")
    print("interférences (%d) :" % len(heurts), heurts[:20], "· libres :", libres or "aucun")
    raise SystemExit(1 if heurts or libres or montage else 0)
