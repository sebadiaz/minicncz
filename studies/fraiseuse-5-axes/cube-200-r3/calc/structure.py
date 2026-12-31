#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Déplacement relatif outil/pièce de toute la machine (poutres d'Euler-Bernoulli + ressorts, N et mm).
Sections, raideurs de patins, vis, broche et roulements : HYPOTHÈSES en trois jeux (souple, nominal, raide).
    python3 calc/structure.py  ->  resultats/structure.json"""
import itertools
import json
import sys
from pathlib import Path
import numpy as np
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1]/"modules/berceau-ac"))
from poutres import Treillis, rectangle, rond, caisson  # noqa: E402

TRM = json.loads((ICI.parent/"resultats/transmissions.json").read_text())
P, TIP = 330.0, 420.0                                           # pivot A et pointe d'outil à Z = 0 (params.js)
ALU = (70000, .33)
ACIER = (210000, .3)
JEUX = dict(   # N/mm ; N.mm/rad
    souple=dict(patin=5e4, vis=2e4, broche=1e4, radA=1e5, bascC=2e7, freinA=1e7, brideC=1e7, ea=0),
    nominal=dict(patin=1.5e5, vis=6e4, broche=2e4, radA=2e5, bascC=6e7, freinA=5e7, brideC=5e7, ea=1),
    raide=dict(patin=4e5, vis=1.5e5, broche=5e4, radA=4e5, bascC=2e8, freinA=2e8, brideC=2e8, ea=2))
FIXE = 1e10


def rigide(T, a, b):
    T.poutre(a, b, *rond(150), *ACIER, y=(1, 0, 0) if abs(T.X[T.n[b]][1]-T.X[T.n[a]][1]) > 1e-6 else (0, 1, 0))


def lien(T, a, b):
    """Liaison quasi rigide, quelle que soit la direction."""
    d = T.X[T.n[b]]-T.X[T.n[a]]
    y = (1, 0, 0) if abs(d[0]) < abs(d[1])+abs(d[2]) else (0, 1, 0)
    T.poutre(a, b, *rond(150), *ACIER, y=y)


def outil(X, Z, k):
    """Banc (rigide) -> patins Y -> portique -> patins X -> chariot -> patins Z -> coulant -> broche -> pointe. Y = 0."""
    T = Treillis()
    n = T.noeud
    for s, c in ((-1, "g"), (1, "d")):
        n("pied"+c, (s*350, 120, 47))
        for t in (-1, 1):
            n(f"pat{c}{t}", (s*350, 120+65*t, 25))
            lien(T, "pied"+c, f"pat{c}{t}")
            T.ressort(f"pat{c}{t}", None, [k["patin"], k["vis"]/2, k["patin"], 0, 0, 0])
        n("tete"+c, (s*350, 180, 700))
        T.poutre("pied"+c, "tete"+c, *caisson(60, 112, 6), *ALU, y=(1, 0, 0))     # montant : tube 60 x 112 x 6
    n("trav", (X, 180, 700))
    trav = caisson(100, 150, 8)                                                  # traverse : tube 100 x 150 x 8
    T.poutre("teteg", "trav", *trav, *ALU, y=(0, 1, 0))
    T.poutre("trav", "teted", *trav, *ALU, y=(0, 1, 0))
    z0 = TIP+Z
    n("chz", (X, 98, 700))
    for i, (sx, sz) in enumerate(itertools.product((-1, 1), (-1, 1))):
        a, b = (X+54*sx, 115, 700+38*sz), (X+46*sx, 87, 700+50*sz)
        n(f"xa{i}", a)
        n(f"xb{i}", a)
        lien(T, "trav", f"xa{i}")
        T.ressort(f"xa{i}", f"xb{i}", [0, k["patin"], k["patin"], 0, 0, 0])
        lien(T, "chz", f"xb{i}")
        n(f"za{i}", b)
        n(f"zb{i}", b)
        lien(T, "chz", f"za{i}")
        T.ressort(f"za{i}", f"zb{i}", [k["patin"], k["patin"], 0, 0, 0, 0])
    n("vxa", (X, 111, 700))
    n("vxb", (X, 111, 700))
    lien(T, "trav", "vxa")
    lien(T, "chz", "vxb")
    T.ressort("vxa", "vxb", [k["vis"], 0, 0, 0, 0, 0])
    # coulant : tube 102 x 46 x 6, axe y = 60, de z0+55 à z0+513 ; nœuds aux patins (z 650 et 750 bornés au coulant)
    zs = sorted({z0+70, z0+128, min(max(650, z0+60), z0+505), min(max(750, z0+65), z0+513), min(max(700, z0+62), z0+509)})
    for i, z in enumerate(zs):
        n(f"r{i}", (X, 60, z))
        if i:
            T.poutre(f"r{i-1}", f"r{i}", *caisson(102, 46, 6), *ALU, y=(1, 0, 0))
    idx = lambda z: f"r{min(range(len(zs)), key=lambda i: abs(zs[i]-z))}"
    for i, (sx, sz) in enumerate(itertools.product((-1, 1), (-1, 1))):
        lien(T, idx(700+50*sz), f"zb{i}")
    n("vza", (X, 87, 700))
    n("vzb", (X, 87, 700))
    lien(T, "chz", "vza")
    lien(T, idx(700), "vzb")
    T.ressort("vza", "vzb", [0, 0, k["vis"], 0, 0, 0])
    n("br", (X, 0, z0+98))
    lien(T, idx(z0+70), "br")
    lien(T, idx(z0+128), "br")
    n("nezA", (X, 0, z0+25))
    n("nezB", (X, 0, z0+25))
    lien(T, "br", "nezA")
    T.ressort("nezA", "nezB", [k["broche"], k["broche"], 5*k["broche"], FIXE, FIXE, FIXE])   # broche, pince et fraise
    n("tip", (X, 0, z0))
    lien(T, "nezB", "tip")
    return T


PART_J_DECOUPE = dict(souple=.1, nominal=.2, raide=.4)   # torsion conservée au droit de la découpe : HYPOTHÈSE (éléments finis à faire)


def section_traverse():
    """Caisson fermé : pont 240 x 10, deux ailes 10 x 40, fond 240 x 8."""
    parts = [(240, 10, 0.0), (10, 40, -25.0), (10, 40, -25.0), (240, 8, -51.0)]        # (b, h, z du centre)
    A = sum(b*h for b, h, _ in parts)
    zg = sum(b*h*z for b, h, z in parts)/A
    Iy = sum(b*h**3/12+b*h*(z-zg)**2 for b, h, z in parts)
    Iz = 240**3*10/12+2*48*10*115**2
    Am, t = 230*51, [(230, 10), (51, 10), (230, 8), (51, 10)]                      # Bredt, ligne moyenne
    J = 4*Am**2/sum(l/e for l, e in t)
    return A, Iy, Iz, J


def frein_A(k):
    """Étrier supposé (k['freinA']) EN SÉRIE avec son support dessiné : plaque alu 28 x 120, console de P - 86 mm, bras 62 mm."""
    support = 3*ALU[0]*(28*120**3/12)/(P-86)**3*62**2          # N.mm/rad
    return 1/(1/k["freinA"]+1/support)


def piece(A_deg, C_deg, point, k, continu):
    """Banc -> supports -> paliers A -> joues -> traverse -> RB 8016 -> plateau -> point de la pièce. Repère du berceau."""
    T = Treillis()
    n = T.noeud
    EA = [2000, 5000, 8000][k["ea"]]/5000
    el = next(e for e in TRM["elasticite"] if e["EA_N_par_mm_largeur"] == 5000)
    kA = el["A_Nm_rad"]*1000*EA if continu else frein_A(k)
    kC = el["C_Nm_rad"]*1000*EA if continu else k["brideC"]
    for s, c in ((-1, "g"), (1, "d")):
        n("sol"+c, (s*230, 0, -330))
        n("app"+c, (s*230, 0, 0))
        n("pal"+c, (s*230, 0, 0))
        T.poutre("sol"+c, "app"+c, *rectangle(60, 132), *ALU, y=(1, 0, 0))
        T.ressort("sol"+c, None, [FIXE, FIXE, FIXE, 1e13, 1e13, 1e13])
        n("haut"+c, (s*181, 0, 0))
        n("bas"+c, (s*181, 0, -198))
        T.poutre("pal"+c, "haut"+c, *rond(40), *ACIER)
        T.poutre("haut"+c, "bas"+c, *caisson(36, 140, 8), *ALU, y=(1, 0, 0))
    r = k["radA"]
    # frein à gauche (indexé) ; courroies à droite (continu). Paire 7008 (position axiale) à droite.
    T.ressort("palg", "appg", [0, r/2, r/2, 0 if continu else kA, 0, 0])
    T.ressort("pald", "appd", [r, r, r, kA if continu else 0, 0, 0])
    n("mil", (0, 0, -198))
    A, Iy, Iz, J = section_traverse()
    T.poutre("basg", "mil", A, Iy, Iz, J, *ALU, y=(0, 1, 0))
    n("d1", (90, 0, -198))
    n("d2", (163, 0, -198))
    T.poutre("mil", "d1", A, Iy, Iz, J, *ALU, y=(0, 1, 0))
    T.poutre("d1", "d2", A, Iy, Iz, J*PART_J_DECOUPE[[n_ for n_, v in JEUX.items() if v is k][0]], *ALU, y=(0, 1, 0))
    T.poutre("d2", "basd", A, Iy, Iz, J, *ALU, y=(0, 1, 0))
    n("sous", (0, 0, -181))
    n("sur", (0, 0, -181))
    lien(T, "mil", "sous")
    T.ressort("sous", "sur", [FIXE, FIXE, FIXE, k["bascC"], k["bascC"], kC])
    c, s = np.cos(np.radians(C_deg)), np.sin(np.radians(C_deg))
    p = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])@np.array(point, float)
    n("pt", p)
    lien(T, "sur", "pt")
    return T


def rx(a):
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def souplesse(T, noeud):
    """Matrice 3x3 (mm/N) au nœud."""
    i = 6*T.n[noeud]
    F = np.zeros((6*len(T.X), 3))
    F[i:i+3] = np.eye(3)
    return np.linalg.solve(T.K(), F)[i:i+3]


def controle():
    T = Treillis()
    T.noeud("a", (0, 0, 0))
    T.noeud("b", (0, 0, 300))
    T.poutre("a", "b", *rond(20), *ACIER, y=(1, 0, 0))
    T.ressort("a", None, [1e14]*3+[1e18]*3)
    assert abs(souplesse(T, "b")[0, 0]/(300**3/(3*210000*np.pi*20**4/64))-1) < 1e-3
    for M in (souplesse(outil(100, -150, JEUX["nominal"]), "tip"), souplesse(piece(45, 30, (100, 100, 100), JEUX["nominal"], False), "pt")):
        assert np.allclose(M, M.T, rtol=1e-4, atol=1e-9) and np.all(np.linalg.eigvalsh(M) > 0), "souplesse non symétrique positive"
    return "console analytique, symétrie et positivité : vérifiées"


POINTS = [p for p in itertools.product((-100, 0, 100), repeat=3) if sum(map(bool, p)) in (1, 3) and p != (0, 0, -100)]


def etude(jeu, continu):
    k = JEUX[jeu]
    outils = [(X, Z, souplesse(outil(X, Z, k), "tip")) for X in (-200, 0, 200) for Z in (-150, 0, 150)]
    pieces = []
    for A in (-90, -45, 0, 45, 90):
        for C in (0, 45, 90, 135, 180, 270):
            for p in POINTS:
                R = rx(A)
                pieces.append((A, C, p, R@souplesse(piece(A, C, p, k, continu), "pt")@R.T))
    def norme(M):
        return max(np.linalg.norm(M[:, d]) for d in range(3))*1000            # µm par newton, pire direction d'effort X, Y ou Z
    to = max(outils, key=lambda o: norme(o[2]))
    pi = max(pieces, key=lambda o: norme(o[3]))
    total = max((norme(o[2]+q[3]), o, q) for o in outils for q in pieces)
    par_Z = {Z: round(max(norme(o[2]) for o in outils if o[1] == Z), 2) for Z in (-150, 0, 150)}
    return dict(um_par_N=round(total[0], 2), outil_seul_um_par_N=round(norme(to[2]), 2), piece_seule_um_par_N=round(norme(pi[3]), 2),
                outil_par_course_Z_um_par_N=par_Z,
                pire_cas=dict(X=total[1][0], Z=total[1][1], A=total[2][0], C=total[2][1], point=list(total[2][2])),
                deplacement_um={F: round(total[0]*F) for F in (10, 20, 50, 100)})


def main():
    res = dict(controle=controle(), statut="CALCUL sur HYPOTHÈSES ; jeux mécaniques, banc, contacts vissés et vibrations NON inclus")
    for continu, nom in ((False, "indexe_freine"), (True, "continu_courroies")):
        res[nom] = {j: etude(j, continu) for j in JEUX}
    ref, sens = res["indexe_freine"]["nominal"]["um_par_N"], {}
    for cle in ("patin", "vis", "broche", "radA", "bascC", "freinA", "brideC"):      # que gagne-t-on si cet organe devient parfait ?
        garde = JEUX["nominal"][cle]
        JEUX["nominal"][cle] = garde*1e4
        sens[cle] = round(etude("nominal", False)["um_par_N"], 2)
        JEUX["nominal"][cle] = garde
    res["sensibilite_indexe_um_par_N_si_parfait"] = dict(reference=ref, **sens)
    (ICI.parent/"resultats/structure.json").write_text(json.dumps(res, indent=1)+"\n")
    print(json.dumps(res))


if __name__ == "__main__":
    main()
