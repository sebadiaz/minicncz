# SPDX-License-Identifier: GPL-3.0-only
"""Chariot Y en tasseaux 36 x 36, contreplaqué 18, boulons M8 et roulements 608. Aucune pièce de structure imprimée.
python3 chariot_y.py : contrôle les interférences (têtes et écrous compris) et écrit plan.svg. NON fabriqué."""
import itertools
import manifold3d as mf

TRAIT = "#333"
bois, quinc = {}, {}


def box(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])


def cyl(axe, c, a0, a1, d, seg=48):
    m = mf.Manifold.cylinder(a1-a0, d/2, d/2, seg)
    if axe == 0:
        m = m.rotate([0, 90, 0])
    if axe == 1:
        m = m.rotate([-90, 0, 0])
    p = list(c)
    p[axe] = a0
    return m.translate(p)


def boulon(nom, axe, c, depart, sens, L):
    """Tête posée en 'depart' (rondelle comprise), tige vers 'sens' ; renvoie la coordonnée du bout."""
    t0, bout = sorted((depart-sens*7, depart)), depart+sens*L
    s = cyl(axe, c, *sorted((depart, bout)), 8)+cyl(axe, c, t0[0], t0[1], 15, 6)
    quinc[nom] = s
    return bout


def ecrou(nom, axe, c, a0, sens):
    quinc[nom] = cyl(axe, c, *sorted((a0, a0+sens*8)), 15, 6)-cyl(axe, c, -999, 999, 8)


def galet(nom, axe, c):
    quinc[nom] = cyl(axe, c, c[axe]-3.5, c[axe]+3.5, 22)-cyl(axe, c, c[axe]-4, c[axe]+4, 8)


# ---- base et rails
bois["base contreplaqué"] = box(-170, 170, -300, 300, -18, 0)
for s, n in ((-1, "g"), (1, "d")):
    bois["rail "+n] = box(100*s-18, 100*s+18, -300, 300, 0, 36)
plateau = box(-150, 150, -100, 100, 66, 84)
percages = []
for s, n in ((-1, "g"), (1, "d")):
    joue = box(min(43*s, 79*s), max(43*s, 79*s), -100, 100, 30, 66)
    for y in (-30, 30):                                            # joue boulonnée sous le plateau
        c = (61*s, y, 0)
        plateau -= cyl(2, c, 60, 90, 8.5)
        joue -= cyl(2, c, 20, 70, 8.5)
        boulon("boulon joue %s %d" % (n, y), 2, c, 85.5, -1, 70)
        ecrou("écrou joue %s %d" % (n, y), 2, c, 28.5, -1)
        percages.append(("plateau + joue", 61*s, y))
    for y in (-75, 75):                                            # galet de dessus : axe horizontal dans la joue
        c = (0, y, 47)
        joue -= cyl(0, c, min(30*s, 90*s), max(30*s, 90*s), 8.5)
        boulon("boulon dessus %s %d" % (n, y), 0, c, 41.5*s, s, 80)
        quinc["entretoise dessus %s %d" % (n, y)] = cyl(0, c, *sorted((79*s, 96.5*s)), 14)-cyl(0, c, -999, 999, 8)
        galet("galet dessus %s %d" % (n, y), 0, (100*s, y, 47))
        ecrou("écrou dessus %s %d" % (n, y), 0, c, 103.5*s, s)
    for y in (-45, 45):                                            # galet latéral : axe vertical sous le plateau
        c = (129*s, y, 0)
        plateau -= cyl(2, c, 60, 90, 8.5)
        boulon("boulon côté %s %d" % (n, y), 2, c, 85.5, -1, 80)
        quinc["entretoise côté %s %d" % (n, y)] = cyl(2, c, 31.5, 66, 14)-cyl(2, c, -999, 999, 8)
        galet("galet côté %s %d" % (n, y), 2, (129*s, y, 28))
        ecrou("écrou côté %s %d" % (n, y), 2, c, 24.5, -1)
        percages.append(("plateau", 129*s, y))
    bois["joue "+n] = joue
bois["plateau"] = plateau


def controle():
    tout = list(bois.items())+list(quinc.items())
    heurts = [(a, b, round((x ^ y).volume())) for (a, x), (b, y) in itertools.combinations(tout, 2) if (x ^ y).volume() > 1]
    libres = []
    for ax, v in ((0, (1, 0, 0)), (0, (-1, 0, 0)), (2, (0, 0, -1))):   # +x, -x et vers le bas doivent buter sur un rail
        if not any((q.translate(list(v)) ^ bois[r]).volume() > 1 for n, q in quinc.items() if n.startswith("galet") for r in ("rail g", "rail d")):
            libres.append(v)
    return heurts, libres


def plan():
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="760" font-family="sans-serif" font-size="13">', '<rect width="1000" height="760" fill="#fff"/>']
    def R(x, y, w, h, f, extra=""):
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" %s/>' % (x, y, w, h, f, TRAIT, extra))
    def T(x, y, t, anc="middle"):
        o.append('<text x="%.1f" y="%.1f" text-anchor="%s">%s</text>' % (x, y, anc, t))
    k, X, Z = 2.6, 500, 300
    F = lambda x0, x1, z0, z1, f: R(X+k*x0, Z-k*z1, k*(x1-x0), k*(z1-z0), f)
    T(500, 24, "VUE DE FACE (les galets sont à des profondeurs différentes)")
    F(-170, 170, -18, 0, "#d9c08c")
    for s in (-1, 1):
        F(100*s-18, 100*s+18, 0, 36, "#e8cf9a")
        F(min(43*s, 79*s), max(43*s, 79*s), 30, 66, "#e8cf9a")
        F(min(79*s, 96.5*s), max(79*s, 96.5*s), 40, 54, "#999")
        F(100*s-3.5, 100*s+3.5, 36, 58, "#555")
        F(min(41.5*s, 121.5*s), max(41.5*s, 121.5*s), 43, 51, "#bbb")
        F(129*s-7, 129*s+7, 31.5, 66, "#999")
        F(129*s-11, 129*s+11, 24.5, 31.5, "#555")
        F(129*s-4, 129*s+4, 5.5, 85.5, "#bbb")
    F(-150, 150, 66, 84, "#d9c08c")
    for x, t in ((-100, "rail : tasseau 36 × 36"), (0, "plateau : contreplaqué 18, 300 × 200"), (100, "joue : tasseau 36 × 36")):
        T(X+k*x, {-100: 372, 0: 60, 100: 372}[x], t)
    T(500, 396, "entraxe des rails 200 · galet de dessus à 100 · galet de côté à 129 · joue de 43 à 79 (depuis l'axe)")
    # plan de perçage du plateau
    k, X, Y = 1.5, 500, 590
    T(500, 430, "PLATEAU VU DE DESSUS : six trous de 8,5 par côté ? non : quatre. Cotes en mm depuis le centre")
    R(X-150*k, Y-100*k, 300*k, 200*k, "#f4e7c8")
    for piece, x, y in percages:
        o.append('<circle cx="%.1f" cy="%.1f" r="6.4" fill="#fff" stroke="#000"/>' % (X+k*x, Y-k*y))
        T(X+k*x, Y-k*y-10, "%+d ; %+d" % (x, y))
    T(500, 752, "Axes horizontaux des galets de dessus : dans chaque joue, à 17 mm au-dessus de sa face basse, à 25 mm de chaque bout.")
    o.append("</svg>")
    open("plan.svg", "w").write("\n".join(o).replace("six trous de 8,5 par côté ? non : quatre.", "quatre trous de 8,5 de chaque côté."))


if __name__ == "__main__":
    heurts, libres = controle()
    plan()
    n = lambda p: sum(k.startswith(p) for k in quinc)
    print("boulons M8x70 :", n("boulon joue"), "· M8x80 :", n("boulon dessus")+n("boulon côté"), "· écrous :", n("écrou"), "· 608 :", n("galet"), "· entretoises :", n("entretoise"))
    print("interférences :", heurts or "aucune", "· mouvements non retenus :", libres or "aucun (x et vers le bas)")
    raise SystemExit(1 if heurts or libres else 0)
