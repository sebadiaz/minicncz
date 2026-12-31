#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Module porte-piece : broche C, indexage de C, serrage, inclinaison Bp. SIMULATION sur HYPOTHESES, rien de mesure.
Unites : mm, N, rad ; sorties um. Conventions de jeu : studies/conventions/jeux.py.
  python3 -B modele.py            calcule, controle les invariants et compare solutions.csv (code 1 si defaut)
  python3 -B modele.py --ecrire   regenere solutions.csv
Broche : arbre rigide sur deux roulements, equilibre NON LINEAIRE bille par bille (contact de Hertz, jeu, precharge,
decollement), puis en serie : arbre en flexion, berceau PLA entier (EF, ef_berceau.csv) et basculement dans les mors.
Le TOTAL est une erreur a la piece ; restent hors module table, montants, chariots et outil."""
import csv
import io
import math
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parents[1]/"conventions"), str(ICI.parents[2]/"cad/modules")]
import jeux as J                # noqa: E402
import hypotheses as HY         # noqa: E402
import interfaces as I          # noqa: E402

# ------------------------------------------------------------------ entrees (H = hypothese, S = source du depot)
FACE = I.v("porte_piece", "face_finie_z")                 # S, +25 : point de coupe
C1, C0 = I.v("porte_piece", "broche_paliers_z")           # S, -59,5 / -84,5
EFFORTS = (I.v("commun", "effort_N"), 10.0, 20.0)         # E, puis cas demandes
R_PIECE = I.v("commun", "piece_d")/2                      # 15
FOND = -120.0          # calcul CAO (encombrement_cao.py) : garde 9,6 mm (R25) ; nulle a -130
JEU = HY.JEU["roulement_radial"]   # H commune : 0,003 / 0,010 / 0,030
T_COURROIE = 40.0              # H : 2.T0, effort radial de la courroie C sur l'arbre
FA = (50.0, 100.0, 200.0)      # H : effort de rondelle elastique, a remplacer par la fiche
E_PLA = (700.0, 2300.0, 3500.0)  # S (extraits non verifies)
E_AC, NU = 210e3, 0.3
MU = HY.FREIN["mu"]                      # H : acier gras / acier
SECU = HY.FREIN["marge"]                     # H : marge sur les couples a tenir, pas un coefficient reglementaire
K_MORS = (8e6, 2e6, 5e5)       # H (L10) : basculement de la piece dans les mors, N.mm/rad
JEU_AJUST = (0.0, 0.0015, 0.013)  # C : arbre h6 (0/-13 um) dans alesage (0/-10) ; tolerances de classe, H
# geometrie interne des roulements : H (Z et Dw non fournis par une fiche) ; dm = moyenne des diametres
BILLES = {"6806": dict(dm=36.0, D=3.969, Z=16, b=7.0), "6005": dict(dm=36.0, D=6.35, Z=10, b=12.0),
          "7005": dict(dm=36.0, D=6.35, Z=13, b=12.0, alpha=25.0),
          "71806": dict(dm=36.0, D=3.969, Z=16, b=7.0, alpha=15.0)}    # memes billes que 6806 : isole l'angle
ROULEAUX = {"32005": dict(dm=36.0, Z=17, l=10.0, alpha=16.0, b=15.0)}
CROISES = {"RB3010": dict(dm=42.5, Z=24, l=3.5, b=10.0)}       # 30 x 55 x 10 ; rouleaux alternes a 45 deg (H)


# ------------------------------------------------------------------ contact
def k_bille(D, dm, f=0.52):
    """Raideur de Hertz bague int. + ext., N/mm^1.5 (ellipse : approximations de Hamrock-Brewe)."""
    g, ep, s = D/dm, 2*(1-NU**2)/E_AC, 0.0
    for signe in (1, -1):
        rx = 1/(2/D + signe*2*g/(D*(1-signe*g)))         # sens de roulement
        ry = 1/(2/D - 1/(f*D))                            # gorge
        r = 1/(1/rx+1/ry)
        k = 1.0339*(ry/rx)**0.6360
        e, ff = 1.0003+0.5968*rx/ry, 1.5277+0.6023*math.log(ry/rx)
        s += ff*(9/(2*e*r)*(ep/(2*math.pi*k)*1.0)**2)**(1/3)
    return s**-1.5


class Rlt:
    """Efforts et energie d'un roulement ; ur, ua, th : deplacements bague int. / ext. au centre (mm, mm, rad)."""

    def __init__(s, nom, jeu=0.0, sens=0):
        s.rouleaux = nom in ROULEAUX
        d = (ROULEAUX if s.rouleaux else BILLES)[nom]
        s.dm, s.sens = d["dm"], sens
        # billes tournees d'un demi-pas : aucune exactement dans l'axe de l'effort
        psi = 2*np.pi*(np.arange(d["Z"])+0.5)/d["Z"]
        s.c = np.cos(psi)
        al = math.radians(d.get("alpha", 0.0))
        if s.rouleaux:
            s.n, s.K = 10/9, (d["l"]**0.8/(2*3.84e-5))**(1/0.9)      # Palmgren, contact lineique acier
            s.ca, s.sa = math.cos(al), math.sin(al)
        else:
            s.n, s.K, s.A = 1.5, k_bille(d["D"], d["dm"]), 0.04*d["D"]
            s.unilateral = "alpha" in d
            s.r0 = s.A*math.cos(al) if s.unilateral else s.A-jeu/2
            s.a0 = sens*s.A*math.sin(al)

    def jeu_axial(s):
        return 2*math.sqrt(s.A**2-s.r0**2)

    def bilan(s, ur, ua, th):
        """Energie, gradient et hessienne (ur, ua, th), charges par element."""
        dr = np.stack([s.c, 0*s.c, 0*s.c]); da = np.stack([0*s.c, 0*s.c+1, -s.dm/2*s.c])
        if s.rouleaux:
            B = s.ca*dr + s.sens*s.sa*da
            de, nn = B.T @ np.array([ur, ua, th]), None
        else:
            r = s.r0+ur*s.c
            a = s.a0+ua-th*s.dm/2*s.c
            S = np.hypot(r, a)
            de, B, nn = S-s.A, (r*dr+a*da)/S, (a*dr-r*da)/S
            if s.unilateral:
                de = np.where(a*s.sens > 0, de, 0.0)
        dp = np.maximum(de, 0.0)
        Q = s.K*dp**s.n
        kt = s.n*s.K*np.where(dp > 0, np.maximum(dp, 1e-12)**(s.n-1), 0.0)
        H = (B*kt) @ B.T
        if nn is not None:
            H = H+(nn*(Q/S)) @ nn.T
        return (s.K*dp**(s.n+1)).sum()/(s.n+1), B @ Q, H, Q


class NonEquilibre(RuntimeError):
    pass


def newton(en, q):
    """Minimise l'energie en(q) -> (u, gradient, hessienne, charges)."""
    for _ in range(3000):
        u, g, H, qs = en(q)
        if np.abs(g).max() < 1e-5:
            break
        w, V = np.linalg.eigh(H)
        pas = -V @ ((V.T @ g)/np.maximum(np.abs(w), 1e-3))
        m = np.abs(pas).max()
        pas *= min(1.0, 0.01/m)
        t = 1.0
        while t > 1e-9:                         # descente d'energie, ou baisse du residu pres de l'equilibre
            un, gn, _, _ = en(q+t*pas)
            if un <= u+1e-4*t*(g @ pas) or (abs(un-u) < 1e-9 and np.abs(gn).max() < np.abs(g).max()):
                break
            t *= 0.5
        else:
            if np.abs(g).max() < 1e-2:           # residu 0,01 N : arrondi numerique
                break
        q = q+t*pas
    else:
        raise NonEquilibre("aucun equilibre trouve")
    return q, qs


class Croise:
    """Un seul roulement a rouleaux croises : reprend le moment de basculement. jeu : jeu radial total."""
    fa = 0.0

    def __init__(s, nom, z1, jeu, Z=None):
        d = CROISES[nom]; s.z1, s.dm, s.jeu = z1, d["dm"], jeu
        Z = Z or d["Z"]
        psi = 2*np.pi*(np.arange(Z)+0.5)/Z
        sg, c, v = np.where(np.arange(Z) % 2, 1.0, -1.0), np.cos(psi), math.sqrt(0.5)
        s.B = np.stack([v*c, v*sg, -v*sg*d["dm"]/2*c/40.0])     # inconnues : x, z, 40.theta
        s.K, s.n = (d["l"]**0.8/(2*3.84e-5))**(1/0.9), 10/9

    def equilibre(s, charges, axial=0.0):
        f = np.array([sum(p for p, _ in charges), axial, sum(p*(z-s.z1) for p, z in charges)/40.0])

        def en(q):
            dp = np.maximum(s.B.T @ q-s.jeu/2*math.sqrt(0.5), 0.0); Q = s.K*dp**s.n
            kt = s.n*s.K*np.where(dp > 0, np.maximum(dp, 1e-12)**(s.n-1), 0.0)
            return (s.K*dp**(s.n+1)).sum()/(s.n+1)-f @ q+5e-4*q @ q, s.B @ Q-f+1e-3*q, (s.B*kt) @ s.B.T+1e-3*np.eye(3), [Q]
        q, qs = newton(en, np.zeros(3))
        return np.array([q[0], q[1], q[2]/40.0, q[1]]), qs


class Broche:
    """mode 'libre' : bagues int. solidaires de l'arbre, bagues ext. tenues (L10, favorable) ;
    'O' ou 'X' : ressort a effort constant fa sur la bague int. du palier arriere ; 'rigide' : cote imposee."""

    def __init__(s, rlt, z1, z0, jeu=0.0, mode="libre", fa=0.0, cale=0.0):
        s.z1, s.z0, s.mode, s.fa, s.cale = z1, z0, mode, fa, cale
        sg = -1 if mode in ("O", "rigide") else 1
        s.b = (Rlt(rlt, jeu, sg), Rlt(rlt, jeu, -sg)); s.sg = sg

    def equilibre(s, charges, axial=0.0):
        """charges : [(effort radial N, z mm)]. Retourne q = (x au palier 1, z, theta, w), charges des billes."""
        r = 40.0                                  # q3 = theta*r : inconnues homogenes (mm)
        f = np.array([sum(p for p, _ in charges), axial, sum(p*(z-s.z1) for p, z in charges)/r, 0.0])
        J1 = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1/r, 0]], float)
        J2 = np.array([[1, 0, (s.z0-s.z1)/r, 0], [0, 0, 0, 1], [0, 0, 1/r, 0]], float)
        c2 = np.zeros(3)
        if s.mode in ("O", "X"):
            f += np.array([0, s.sg*s.fa, 0, -s.sg*s.fa])
            f[3] = -s.sg*s.fa
        else:
            J2[1] = [0, 1, 0, 0]; c2[1] = -s.sg*s.cale
        eps = np.diag([1e-3, 1e-3, 1e-3, 1e-3])    # N/mm : leve l'indetermination dans le jeu

        def en(q):
            u, g, H, qs = -f @ q+0.5*q @ eps @ q, -f+eps @ q, eps.copy(), []
            for b, Ja, c in ((s.b[0], J1, np.zeros(3)), (s.b[1], J2, c2)):
                e, gb, hb, Q = b.bilan(*(Ja @ q+c))
                u, g, H = u+e, g+Ja.T @ gb, H+Ja.T @ hb @ Ja
                qs.append(Q)
            return u, g, H, qs
        q = np.zeros(4)
        q[1], q[3] = 0.01*np.sign(f[1]), 0.01*np.sign(f[3])
        q, qs = newton(en, q)
        return np.array([q[0], q[1], q[2]/r, q[3]]), qs

    # methodes communes a Croise
    def face(s, F, autres=(), z=FACE):
        q, _ = s.equilibre([(F, z), *autres])
        return 1000*(q[0]+q[2]*(z-s.z1))

    def ecart(s, F):
        """Demi-debattement (um) au point de coupe sous +/-F : jeu + deformation des roulements."""
        return (s.face(F)-s.face(-F))/2

    def axial(s, F):
        """Demi-debattement axial (um) sous +/-F suivant l'axe C : jeu + roulements."""
        return 500*(s.equilibre([(0.0, FACE)], F)[0][1]-s.equilibre([(0.0, FACE)], -F)[0][1])

    def seuil(s, fraction, fmax=400.0):
        """Plus petit effort radial a la face pour lequel un palier a moins de `fraction` d'elements charges."""
        def ok(F):
            try:
                qs = s.equilibre([(F, FACE)])[1]
            except NonEquilibre:                 # le ressort ne retient plus l'arbre : decolle
                return False
            return all((Q > 1e-6*max(1.0, Q.max())).mean() >= fraction-1e-9 for Q in qs)
        if not ok(0.0):
            return 0.0
        a, b = 0.0, fmax
        for _ in range(11):
            m = (a+b)/2
            a, b = (m, b) if ok(m) else (a, m)
        return a


Croise.face, Croise.ecart, Croise.axial, Croise.seuil = Broche.face, Broche.ecart, Broche.axial, Broche.seuil


def bras(z1, z0, z=FACE):
    a, L = z-z1, z1-z0
    return a, L, 1+a/L, a/L


with open(ICI/"ef_berceau.csv", encoding="utf-8") as _f:         # um a la face sous 5 N, E = 2300 ; pire de x et y
    EF = {(x["cas"], x["fixation"]): max(float(x["face_um_5N_x"]), float(x["face_um_5N_y"]))
          for x in csv.DictReader(_f) if x["maille_mm"] == "5.0"}


def berceau(cas, i, fix="bp"):
    """um/N a la face, berceau entier (portees comprises) ou portees seules (fix='local') ; lineaire en 1/E."""
    return EF[(cas, fix)]/5.0*2300.0/E_PLA[2-i]


def mors(i):
    return 1000*(FACE+10.0)**2/K_MORS[i]


def souplesse_arbre(z1, z0, d_arbre, d_int):
    """um/N a la face : arbre acier en poutre, raide au-dela du dos du mandrin (-50)."""
    a, L = FACE-z1, (z1-z0 if z0 else 0.0)
    EI = E_AC*math.pi*(d_arbre**4-d_int**4)/64
    return 1000*(a**2*L+a**3-(a-abs(-50.0-z1))**3)/(3*EI)


# ------------------------------------------------------------------ solutions de broche
Z6806 = FOND+8+2+7.0/2                   # retenue 8 (ecrou de nez tourne, ou plaque + vis en bout d'arbre), rondelle 2 (H)
Z47, Z47C = FOND+9+3+12.0/2, FOND+9+3+15.0/2      # retenue 9, rondelle 3 (H)
BAGUE = 15.0                             # H : largeur d'une bague d'arret fendue Ø30
SOL = {   # id : roulement, z1, z0, mode, d arbre, d interieur, cas EF
    "PB0": ("6806", C1, C0, "libre", 30.0, 12.0, "L10"), "PB1": ("6806", C1, C0, "O", 30.0, 12.0, "L10"),
    "PB2": ("6806", C1, Z6806, "libre", 30.0, 0.0, "6806 L47"), "PB3": ("6806", C1, Z6806, "O", 30.0, 0.0, "6806 L47"),
    "PB3M": ("6806", C1-15, FOND+BAGUE+2+3.5, "O", 30.0, 0.0, "6806 moyeu L25"),
    "PB4": ("6005", -62.0, Z47, "O", 25.0, 0.0, "47 L40"), "PB5": ("7005", -62.0, Z47, "O", 25.0, 0.0, "47 L40"),
    "PB6": ("32005", -63.5, Z47C, "O", 25.0, 0.0, "47 L37"), "PB9": ("71806", C1, Z6806, "O", 30.0, 0.0, "6806 L47"),
    "PB10": ("RB3010", -61.0, None, "libre", 30.0, 0.0, "RB3010")}


def broche(nom, i, fa=None):
    r, z1, z0, mode = SOL[nom][:4]
    if r in CROISES:
        return Croise(r, z1, JEU[i])
    return Broche(r, z1, z0, jeu=JEU[i], mode=mode, fa=0.0 if mode == "libre" else (FA[2-i] if fa is None else fa))


def bilan_broche(nom):
    """i = 0 favorable, 1 central, 2 defavorable (jeu haut, precharge basse, PLA mou, mors souples)."""
    r, z1, z0, mode, d, di, cas = SOL[nom]
    a, L = FACE-z1, (z1-z0 if z0 else 0.0)
    ar = souplesse_arbre(z1, z0, d, di)
    x = dict(L=L, a=a, jeu=[], err=[], F={}, k=[], crit=[], glisse=[])
    for i in range(3):
        b = broche(nom, i)
        if r in CROISES:                       # deux rangees a 45 deg : |x-+theta.dm/2| +- z <= J/2, z libre
            jeu = J.demi(JEU[i])*(1.0+2*a/CROISES[r]["dm"])
        else:                                  # precharge : reste le jeu de la bague arriere glissante sur l'arbre h6
            jeu = J.deux_paliers(JEU[i], L, a) if mode == "libre" else J.demi(JEU_AJUST[i])*a/L
        x["jeu"].append(JEU[i] if mode == "libre" else JEU_AJUST[i]); x["err"].append(jeu)
        aj = 0.0 if mode == "libre" else jeu
        for F in EFFORTS:
            e = b.ecart(F)
            t = (e, F*berceau(cas, i), F*ar, aj, F*mors(i))
            x["F"].setdefault(F, []).append(t)
            if F == EFFORTS[0]:
                x["k"].append(F/(sum(t)-jeu))
        x["crit"].append((b.seuil(1.0), b.seuil(0.5)) if mode != "libre" else (0.0, 0.0))
        if mode != "libre":                    # glissement de la bague arriere : sans puis avec la tension de courroie
            zp = -94.5 if nom == "PB1" else (z1+z0)/2
            x["glisse"].append((MU*b.fa*L/a, (MU*b.fa+T_COURROIE*(z1-zp)/L)*L/a))
    return x


# ------------------------------------------------------------------ poids (CAO L10 : volumes) et Bp
MASSES = {  # kg, x, z relatifs au pivot ; volumes releves en CAO x masse volumique usuelle (H) ; moteur 0,30 (H)
    "berceau": (199089*1.24e-6, 10.0, -45.0), "nez": (31860*7.85e-6, 0, -75.0), "mandrin": (53215*7.85e-6, 0, -33.0),
    "brut": (34583*8.5e-6, 0, 4.5), "moteur": (0.30, 60.0, -75.0), "poulie+entretoise+ecrou": (0.058, 0, -92.0),
    "roulements": (2*4638*5e-6, 0, -72.0)}
G9 = 9.81


def couple_poids(bp, masses=MASSES):
    """N.mm autour de Bp, charge excentree en rotation Ry(bp)."""
    c, s = math.cos(math.radians(bp)), math.sin(math.radians(bp))
    return sum(m*G9*(x*c+z*s) for m, x, z in masses.values())


def raideur_c(i, tendue=True):
    """N.mm/rad a la broche : moteur (H, L10) a travers 60/16 en serie avec deux brins de courroie."""
    r = I.v("transmissions", "c_rayon_poulie")
    m = (30e3, 61e3, 120e3)[i]*(I.v("transmissions", "c_rapport")/1.75)**2
    return 1/(1/m+1/((2 if tendue else 1)*(5e3, 7.5e3, 1e4)[i]/57.0*r**2))


def couple_glisse_courroie(t0, mu=0.3, entraxe=60.0, r1=19.1, r2=5.1):
    """Effort tangentiel transmis par frottement seul (Euler) avant que les dents ne traversent leur jeu, N."""
    q = math.exp(mu*(math.pi-2*math.asin((r1-r2)/entraxe)))
    return 2*t0*(q-1)/(q+1)


# ------------------------------------------------------------------ sorties
def f3(t, n=1):
    return " / ".join(f"{x:.{n}f}" for x in t)


def main():
    R = {n: bilan_broche(n) for n in SOL}
    print("== Broche : favorable / central / defavorable ; effort radial a la face ; total = erreur a la piece, um")
    for n, x in R.items():
        print(f"{n:5s}{SOL[n][0]:7s}{SOL[n][3]:6s} L {x['L']:.1f} a {x['a']:.1f} | jeu seul {f3(x['err'])} | raideur 5 N {f3(x['k'],2)} N/um")
        for F in EFFORTS:
            t = x["F"][F]; c = t[1]
            print(f"      {F:4.0f} N : avant mors {f3([sum(q[:4]) for q in t])} ; TOTAL {f3([sum(q) for q in t])} | central : roulements {c[0]:.1f}"
                  f" + berceau EF {c[1]:.1f} + arbre {c[2]:.2f} + ajustement {c[3]:.1f} + mors {c[4]:.1f}")
        if x["glisse"]:
            print(f"      1re bille dechargee {f3([q[0] for q in x['crit']])} N ; moitie {f3([q[1] for q in x['crit']])} N ;"
                  f" bague arriere : glisse {f3([q[0] for q in x['glisse']])} N, s'inverse contre la courroie {f3([q[1] for q in x['glisse']])} N")
    av = {n: sum(R[n]["F"][5.0][1][:4]) for n in R}; tot = {n: sum(R[n]["F"][5.0][1]) for n in R}
    print(f"   gain PB1 / PB3 a 5 N, central : avant mors {av['PB1']/av['PB3']:.2f}, avec mors {tot['PB1']/tot['PB3']:.2f}")
    b0 = Croise("RB3010", -61.0, 0.0); fx = berceau("RB3010", 1)
    print(f"   PB10 si livre SANS jeu (classe a prouver) : roulement {b0.ecart(5):.1f}, avant mors {b0.ecart(5)+5*fx+5*souplesse_arbre(-61.0, None, 30, 0):.1f} um a 5 N")

    print("\n== Place axiale entre epaulements de 3 mm, pour poulie (denture 10 + moyeu 7) et bague de frein (15)")
    for n in ("PB3", "PB3M", "PB4", "PB6"):
        q = SOL[n]; w = R[n]["L"]-(ROULEAUX | BILLES)[q[0]]["b"]-6
        print(f"   {n:5s} {w:.0f} mm : poulie {'oui' if w >= 17 else 'NON'}, poulie + frein {'oui' if w >= 32 else 'NON'}")
    fd = 60*2/math.pi-2*0.254-2*0.75
    print(f"   poulie 60 dents GT2 : fond de dent Ø{fd:.1f} ; paroi {(fd-30)/2:.1f} mm sur arbre 30, {(fd-25)/2:.1f} sur 25, {(fd-20)/2:.1f} sur 20")
    print(f"   moyeu imprime fendu Ø30, frottement {MU} : serrage {SECU*EFFORTS[0]*R_PIECE/(2*MU*15):.0f} N par demi a 5 N, {SECU*20*R_PIECE/(2*MU*15):.0f} N a 20 N (marge 3)")

    print("\n== Bague arriere de PB3 : jeu d'ajustement total mm -> um a la face (demi.a/L)")
    r2 = R["PB3"]["a"]/R["PB3"]["L"]
    for t, q in (("A ressort sur bague interieure, arbre h6", JEU_AJUST), ("B ressort sur bague exterieure, manchon metal H7 (0/+25, bague 0/-11)", (0.0, .018, .036)),
                 ("C collee apres reglage", (0.0, 0.0, 0.0))):
        print(f"   {t:72s} {f3([J.demi(y)*r2 for y in q])}")
    print("\n== PB3, balayage de precharge (jeu 10 um) : Fa ; 1re bille / moitie dechargees ; ecart roulements a 5, 10, 20 N")
    bal = {}
    for fa in (0.5, 25, 50, 100, 150, 200):
        b = broche("PB3", 1, fa); bal[fa] = b
        print(f"   {fa:5.1f} N : {b.seuil(1.0):5.1f} / {b.seuil(.5):5.1f} N ; " + " ".join(f"{b.ecart(F):5.1f}" for F in EFFORTS))
    print(f"== Logement L10 dessine Ø42,3 pour une bague Ø42 : jeu total 0,30 mm si la bague n'est pas serree -> {J.deux_paliers(0.30, C1-C0, FACE-C1):.0f} um a la face")
    print("== Predictions de l'essai T1, um : comparateur porte par le BERCEAU (portees EF locales), hors mandrin")
    for n in ("PB0", "PB1", "PB3"):
        lo = [[R[n]["F"][F][i][0]+R[n]["F"][F][i][2]+R[n]["F"][F][i][3]+F*berceau(SOL[n][6], i, "local") for i in range(3)] for F in EFFORTS]
        print(f"   {n:4s} 5 N {f3(lo[0])} ; 20 N {f3(lo[2])} ; rapport 20/5 hors ajustement {(lo[2][1]-R[n]['F'][20.0][1][3])/(lo[0][1]-R[n]['F'][5.0][1][3]):.1f}")
    W = [(m*G9, z) for k, (m, _, z) in MASSES.items() if k in ("mandrin", "brut")]
    we = sum(p*(z-Z6806)/(FACE-Z6806) for p, z in W)
    print(f"== Bp = 90 : mandrin + brut ({sum(p for p, _ in W):.1f} N) equivalent a {we:.1f} N a la face (moment autour du palier arriere PB3), a retrancher des seuils")
    b10 = Rlt("6806", JEU[1])
    axial = [J.axial_depuis_radial(x, BILLES["6806"]["D"]) for x in JEU]
    ax = [J.deux_paliers(x, C1-C0, FACE-C1, axial=True) for x in axial]
    print(f"\n== AXIAL (faces, longueurs), a part du radial : 6806 libre, jeu radial {f3(JEU,3)} mm -> jeu axial total {f3(axial,3)} mm")
    AX = {}
    for n in SOL:
        AX[n] = [[broche(n, i).axial(F) for i in range(3)] for F in EFFORTS]
        print(f"   {n:5s} jeu +/-{f3([J.demi(q) for q in JEU] if SOL[n][0] in CROISES else ax) if SOL[n][3] == 'libre' else '0 (precharge)'} um ; jeu + roulements a 5 | 10 | 20 N : " + " | ".join(f3(x) for x in AX[n]) + " um")
    tour = sum(MASSES[k][0] for k in ("mandrin", "brut", "nez"))*G9
    print(f"   ressort : decolle axialement a Fa = {f3(FA, 0)} N ; sans precharge, a Bp 0, seul le poids tournant ({tour:.1f} N) plaque le jeu axial ; a Bp 90 rien")

    # precharge rigide sur corps PLA : dilatation differentielle
    print("== Precharge par cote rigide (sans ressort), corps PLA entre bagues ext., PB3 : derive thermique")
    def fa_rigide(cale):
        _, qs = Broche("6806", C1, Z6806, JEU[1], "rigide", cale=cale).equilibre([(0.0, FACE)])
        b = Rlt("6806", JEU[1]); return axiale(b, qs[0])
    def axiale(b, Q):
        S = b.A+(Q/b.K)**(1/1.5); return float((Q*np.sqrt(S**2-b.r0**2)/S).sum())
    lo, hi = 0.0, 0.3
    for _ in range(40):
        m = (lo+hi)/2; lo, hi = (m, hi) if fa_rigide(m) < FA[1] else (lo, m)
    dil = {dt: (70e-6-12e-6)*(C1-Z6806)*dt for dt in (-10, -5, 5, 10, 20)}      # alpha PLA 70, acier 12 (H)
    rig = {dt: fa_rigide(lo+x) for dt, x in dil.items()}
    al = {dt: fa_rigide(lo+(23e-6-12e-6)*(C1-Z6806)*dt) for dt in (-10, 10)}
    print(f"   bague arriere collee = precharge rigide : manchon alu entre bagues ext., dT -10/+10 K -> {al[-10]:.0f} / {al[10]:.0f} N ; manchon acier : inchange")
    print("   100 N a froid ; " + " ; ".join(f"dT {dt:+d} K ({1000*dil[dt]:+.0f} um) -> {rig[dt]:.0f} N" for dt in dil))

    print("\n== Frottement et chaleur (M = 0,0015.P.d/2, formule usuelle non sourcee ; joints 5 a 50 N.mm, H)")
    for fa in FA:
        m = 0.0015*fa*30/2*2
        print(f"   Fa {fa:.0f} N : billes {m:.1f} N.mm ; a 1300 tr/min {m*136/1000:.1f} W, plus joints {5*136/1000:.1f} a {2*50*136/1000:.1f} W")

    print("\n== Plaquage du jeu par la seule tension de courroie (2T0 = 40 N, H), sans precharge : effort a la face qui decolle")
    plaq = {}
    for n, z1, z0, zp in (("L10, poulie sous les paliers", C1, C0, -94.5), ("PB2, poulie entre paliers", C1, Z6806, (C1+Z6806)/2)):
        a, L, r1, r2 = bras(z1, z0); x = (z1-zp)/L
        plaq[n] = (40*abs(1-x)/r1, 40*x/r2)
        print(f"   {n:32s} palier avant {plaq[n][0]:.1f} N, arriere {plaq[n][1]:.1f} N")

    # --- axe C
    rp = I.v("transmissions", "c_rayon_poulie")
    print("\n== Axe C : couple utile, erreur tangentielle a r = 15 mm")
    jc = (.05, .10, .25)                       # H, etude de comparaison : jeu total au rayon primitif
    ec = [J.angulaire(x, rp, R_PIECE) for x in jc]
    print(f"   PC0 sans tendeur : jeu {f3(ec)} um")
    kc = [raideur_c(i) for i in (2, 1, 0)]
    fl = {F: [1000*F*R_PIECE**2/k for k in kc] for F in EFFORTS}
    for F in EFFORTS:
        print(f"   {F:.0f} N : couple {F*R_PIECE/1000:.3f} N.m, brin {F*R_PIECE/rp:.1f} N ; courroie tendue, torsion {f3(fl[F])} um")
    t0 = 20.0
    dec = couple_glisse_courroie(t0)*rp/R_PIECE
    print(f"   T0 = {t0:.0f} N par brin (H) : frottement seul tient {couple_glisse_courroie(t0):.1f} N -> dents traversent leur jeu a {dec:.1f} N a la piece ; radial 2T0 = {2*t0:.0f} N")
    b0, b3 = broche("PB0", 1), broche("PB3", 1)
    frein = {}
    for F in EFFORTS:
        n1 = SECU*F*R_PIECE/(MU*16.5)
        d0 = abs(b0.face(1e-3, [(n1, -72.0)])); d3 = abs(b3.face(1e-3, [(n1, -83.0)]))
        n2 = SECU*F*R_PIECE/(2*MU*35.0); n3 = SECU*F*R_PIECE/(2*MU*15.0)
        frein[F] = (n1, d0, d3, n2, n3)
        print(f"   frein {F:.0f} N, marge {SECU:.0f} : vis laterale L10 {n1:.0f} N -> deplace la face de {d0:.0f} um (L10) ou {d3:.1f} (PB3) ; une seule lame a r 27 : {F*R_PIECE/27:.0f} N lateraux -> {abs(b3.face(1e-3, [(F*R_PIECE/27, -83.0)])):.2f} um, deux lames opposees : 0 ;"
              f" disque r 35 pince des deux cotes {n2:.0f} N, bague fendue Ø30 {n3:.0f} N par demi : 0 net si equilibre")
    kf = (3e7, 1.2e7, 4e6)
    print(f"   frein serre, torsion a 20 N {f3([1000*20*225/k for k in kf],2)} um (raideur H de L10)")
    gp = [J.angulaire(x, 35.0, R_PIECE) for x in (.01, .02, .05)]
    print(f"   doigt d'indexage r 35, jeu 10/20/50 um : {f3(gp)} um, couple par obstacle")
    print(f"   reduction 14:1 a demeure : 500 a 1300 tr/min broche = {500*3.75**2:.0f} a {1300*3.75**2:.0f} tr/min moteur")

    # --- serrage
    print("\n== Serrage : faux-rond total (FIM, H de serrage-tournage.md) -> excentration a la reprise")
    fim = {"PS0": (.05, .075, .10), "PS1": (.01, .02, .03), "PS2": (.01, .015, .02), "PS3": (.01, .02, .03), "PS4": (.01, .02, .03)}
    ex = {k: [J.demi(x) for x in v] for k, v in fim.items()}
    print("   ecart sur un diametre raccorde de part et d'autre de la reprise : 2e = FIM")
    for k, x in ex.items():
        print(f"   {k} : {f3(x)} um d'excentration ; diametre fini dans le meme serrage : 0 du au faux-rond de serrage")
    kr = K_MORS; h = FACE+10.0
    ks = [k/h**2/1000 for k in kr]
    print(f"   basculement dans les mors (H L10) : raideur {f3(ks,2)} N/um ; a 5/10/20 N central {f3([F/ks[1] for F in EFFORTS])} um")
    for F in EFFORTS:
        print(f"   {F:.0f} N, marge 3 : effort total de mors {SECU*F*R_PIECE/(MU*16):.0f} N (couple) ; {SECU*F*(FACE+11)/(12*2/3):.0f} N (basculement, prise 12, bras 2/3)")
    print("   balourd 0,5 kg excentre de 50 um : " + ", ".join(f"{n} tr/min {0.5*5e-5*(n*math.pi/30)**2:.2f} N" for n in (500, 1300, 3000)))

    # --- Bp
    print("\n== Inclinaison Bp")
    ent = 2*I.v("porte_piece", "bp_demi_entraxe")
    rad = [J.demi(x) for x in JEU]
    cp = [couple_poids(a) for a in range(0, 91)]
    mp = max(map(abs, cp)); d = math.hypot(FACE, R_PIECE)
    print(f"   PI0 6806 libres, entraxe {ent:.0f} : radial {f3(rad)} um, AXIAL (y) {f3(ax)} um")
    print(f"   masse basculee {sum(m[0] for m in MASSES.values()):.2f} kg ; couple de poids Bp 0/45/90 : {cp[0]:.0f}/{cp[45]:.0f}/{cp[90]:.0f} N.mm, extreme {mp:.0f}")
    lourd = dict(MASSES, mandrin=(0.8, 0, -33.0))
    m63 = max(abs(couple_poids(q, lourd)) for q in range(91))
    print(f"   avec mandrin Ø63 (0,8 kg, H) : couple de poids {m63:.0f} N.mm ; pince r 40 a 5 N de coupe, marge 3 : {SECU*(m63+5*d)/(2*MU*40):.0f} N")
    nb = {}
    for F in EFFORTS:
        c = mp+F*d; nb[F] = SECU*c/(MU*16)
        print(f"   {F:.0f} N : couple a tenir {c:.0f} N.mm ; vis de frein sur Ø32 {nb[F]:.0f} N ; pince des deux cotes sur r 40 : {SECU*c/(2*MU*40):.0f} N")
    kbp = [2*e/80.0*26**2 for e in (1e4, 7.5e3, 5e3)]
    print(f"   courroie Bp seule (r 26, brin 80 H) : poids seul {f3([1000*mp*d/k for k in kbp],0)} um a la face, REPETABLE a angle donne ; 5 N {f3([1000*5*d*d/k for k in kbp])} um")
    ind = [J.angulaire(x, 40.0, d) for x in (.01, .02, .05)]
    print(f"   doigt r 40, jeu 10/20/50 um : {f3(ind)} um")
    # precharge axiale des paliers Bp par ressort : critere complet 1,67.Fr.tan(alpha), alpha = angle libre du jeu central
    al = math.acos(b10.r0/b10.A)
    fr = {F: F*(0.5+FACE/ent) for F in EFFORTS}
    print("   Fa pour garder toutes les billes chargees (1,67.Fr.tan a) : " + ", ".join(f"{F:.0f} N -> {1.67*x*math.tan(al):.1f} N" for F, x in fr.items()) + " ; plus l'effort axial de coupe")
    Ib = 36*12**3/12; kbr = 3*2300*Ib/56**3/1000
    print(f"   raideur laterale d'un bras 36x12, porte-a-faux 56 : {kbr:.2f} N/um -> 50 N de precharge ouvrent un bras de {50/kbr/1000:.2f} mm (fluage)")

    controles(R, bal, b10)
    t = {"solutions.csv": tableau(R, ec, kc, ex, gp, rad, ind, kbp, d), "erreurs_axiales.csv": tableau_axial(AX, ax, axial),
         "erreurs_totales.csv": tableau_total(R)}
    for nom, texte in t.items():
        lignes = list(csv.reader(io.StringIO(texte)))
        assert all(len(x) == len(lignes[0]) and all(x) for x in lignes), f"{nom} : colonne vide ou manquante"
        if "--ecrire" in sys.argv:
            (ICI/nom).write_text(texte, encoding="utf-8")
        if not (ICI/nom).is_file() or (ICI/nom).read_text(encoding="utf-8") != texte:
            print(f"   NON {nom} differe du calcul : relancer avec --ecrire"); sys.exit(1)
        print(f"   ok  {nom} identique au calcul")


COLS = ("module,id,principe,jeu_total_mm_bas,jeu_total_mm_central,jeu_total_mm_haut,erreur_piece_um_bas,erreur_piece_um_central,"
        "erreur_piece_um_haut,part_variable,raideur_N_um_bas,raideur_N_um_central,raideur_N_um_haut,encombrement_mm,imprimable,"
        "non_imprimable_justifie,composants_standard,besoins_bom,cout_eur,statut_cout,fabrication,remontage,defaut_principal,statut,preuve").split(",")
INC, SO = ("INCONNU",)*3, ("SANS_OBJET",)*3


def tableau_axial(AX, ax, axial):
    """Erreur sur les FACES (jeu axial de C) et laterale y (jeu axial de Bp), separee de l'erreur radiale."""
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n")
    w.writerow(["id", "direction", *(f"jeu_axial_total_mm_{c}" for c in ("bas", "central", "haut")),
                *(f"erreur_face_um_{c}" for c in ("bas", "central", "haut")),
                *(f"jeu_plus_roulements_um_{F:.0f}N_central" for F in EFFORTS), "part_variable"])
    for n in AX:
        lib = SOL[n][3] == "libre"
        ja = JEU if SOL[n][0] in CROISES else axial          # contact a 45 deg : jeu axial = jeu radial
        w.writerow([n, "axe C", *(f"{x:.3f}" for x in (ja if lib else (0, 0, 0))), *(f"{x:.1f}" for x in ([J.demi(q) for q in ja] if lib else (0, 0, 0))),
                    *(f"{x[1]:.1f}" for x in AX[n]), "1.0"])
    for n in ("PB7", "PB8"):
        w.writerow([n, "axe C", *["INCONNU"]*9, "INCONNU"])
    w.writerow(["PI0", "axe Bp (y)", *(f"{x:.3f}" for x in axial), *(f"{x:.1f}" for x in ax), *["INCONNU"]*3, "1.0"])
    for n in ("PI1", "PI2", "PI3"):
        w.writerow([n, "axe Bp (y)", *["INCONNU"]*9, "INCONNU"])
    return out.getvalue()


def tableau_total(R):
    """Erreur radiale TOTALE a la piece, par effort et par contribution (um)."""
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n")
    w.writerow("id,effort_N,cas,roulements_jeu_compris,berceau_EF,arbre,ajustement_bague,mors_H,total_avant_mors,total".split(","))
    for n, x in R.items():
        for F in EFFORTS:
            for cas, t in zip(("favorable", "central", "defavorable"), x["F"][F]):
                w.writerow([n, f"{F:.0f}", cas, *(f"{q:.2f}" for q in t), f"{sum(t[:4]):.1f}", f"{sum(t):.1f}"])
    return out.getvalue()


def tableau(R, ec, kc, ex, gp, rad, ind, kbp, d):
    """Lignes de solutions.csv (erreur RADIALE ou tangentielle) : nombres issus du calcul, textes ici."""
    n = lambda t, k: tuple(f"{x:.{k}f}" for x in t)
    maint = "organe tournant de maintien : acier qualifie, jamais FDM"
    pb = lambda k: (n(R[k]["jeu"], 4), n(R[k]["err"], 1), "1.0", n(sorted(R[k]["k"]), 2))
    kt = n(sorted(k/R_PIECE**2/1000 for k in kc), 2)
    basc = n([k/(FACE+10)**2/1000 for k in (5e5, 2e6, 8e6)], 2)
    kf = n([k/R_PIECE**2/1000 for k in (4e6, 1.2e7, 3e7)], 0)
    kb = n(sorted(k/d**2/1000 for k in kbp), 2)
    calc = "calcul sur hypotheses (modele.py)"
    e2 = lambda k: f"{2*R[k]['err'][1]:.0f}"
    z2 = "fond a -120, garde CAO 7,8 a 9,6 ; moteur C releve de 20 : garde 25,7 (CAO relecteur), outil NOT RUN"
    elarg = z2+" ; berceau elargi a 60 (bague 47)"
    tot = lambda k: f"{calc} ; total central a 5 N {sum(R[k]['F'][5.0][1]):.1f} um dont mors 3,1 (H)"
    L = [
     ("PB0", "L10 : 2 x 6806 entraxe 25 sans precharge", *pb("PB0"), "fond a -108, garde CAO 23,6", "corps oui ; nez non", maint, "2 x 6806 ; GT2 60 dents", "B011;B016;B026", "nez et entretoise tournes", "nez par le haut ; ecrou et poulie par le bas", "jeu radial et axial variables ; logement dessine 0,30 mm trop grand", "ECARTEE", calc+f" : jeu seul {e2('PB0')} um sur un diametre (> 50)"),
     ("PB1", "2 x 6806 entraxe 25 en O, rondelle elastique sur bague interieure arriere", *pb("PB1"), "fond a -110 environ", "corps oui ; nez non", maint, "2 x 6806 ; rondelle elastique pour arbre 30", "B016;B026;B117", "nez tourne, sans l'entretoise interieure", "comme L10 ; precharge lue a la hauteur de rondelle", "bague arriere glissante sur arbre tournant (roulage) ; glisse a 4,4 N", "CANDIDATE", tot("PB1")),
     ("PB2", "2 x 6806 ecartes a 47, poulie entre paliers, sans precharge", *pb("PB2"), z2, "corps oui ; arbre non", maint, "2 x 6806 ; GT2 60 dents", "B016;B026", "arbre rectifie 30 h6 possible", "sortir l'arbre pour changer la courroie", "jeu encore variable ; jeu axial inchange", "ECARTEE", calc+f" : jeu seul {e2('PB2')} um sur un diametre et 40 um sur une face"),
     ("PB3", "2 x 6806 entraxe 47 en O a ressort ; nez-arbre acier SOUS-TRAITE (bride et retenue <= 8 mm integrees)", *pb("PB3"), z2, "corps oui ; nez-arbre non", maint, "2 x 6806 ; rondelle elastique pour arbre 30", "B016;B026;B117", "nez-arbre tourne et filete : sous-traitance", "sortir l'arbre pour changer la courroie", "souplesse du berceau ; bague arriere glissante sur arbre tournant (roulage)", "CANDIDATE", tot("PB3")),
     ("PB3T", "2 x 6806 entraxe 47 en O a ressort ; arbre du commerce taraude aux deux bouts, plaque et vis (<= 8 mm), disque avant 5 mm a vis centrale fraisee", *pb("PB3"), z2, "corps oui ; arbre, disque et plaque non", maint, "2 x 6806 ; arbre rectifie 30 h6 taraude ; rondelle plate ; vis fraisee ; rondelle elastique", "B016;B026;B117", "disque perce et fraise sous gabarit ; aucun tournage si l'arbre taraude existe a la longueur", "vis de bout ; hauteur calee", "vis centrale unique sans anti-rotation positive ; battement du disque", "BLOCKED", "manque : fiche d'arbre taraude (longueur d'environ 57) ; tenue ; anti-rotation ; battement ; valeurs = PB3 si l'assemblage est rigide"),
     ("PB3M", "2 x 6806 en O a ressort ; moyeu a bride 15 mm et bague fendue 15 mm du commerce : entraxe 25", *pb("PB3M"), "fond a -120 ; a -127 (entraxe 32) garde 2,2 (CAO relecteur)", "corps oui ; arbre et moyeu non", maint, "2 x 6806 ; arbre 30 h6 ; moyeu a bride 30 ; bague fendue 30", "B016;B026;B117", "aucun tournage", "bagues a desserrer", "plus souple que PB1 ; 12 mm entre epaulements : ni poulie ni frein", "ECARTEE", tot("PB3M")+" ; place insuffisante"),
     ("PB4", "2 x 6005 en O a ressort sur arbre 25, entraxe 40", *pb("PB4"), elarg, "corps oui ; arbre non", maint, "2 x 6005 ; arbre rectifie 25 h6 ; rondelle elastique", "B016;B026;B117", "arbre standard", "idem PB3", "berceau elargi ; 22 mm entre epaulements : frein a loger ailleurs", "CANDIDATE", tot("PB4")),
     ("PB5", "2 x 7005 a contact oblique en O a ressort, entraxe 40", *pb("PB5"), elarg, "corps oui ; arbre non", maint, "2 x 7005 ; arbre rectifie 25 h6", "B016;B026;B117", "sens de montage impose", "idem PB3 ; roulements ouverts : pollution", "gain nul sur PB4 a la piece ; etancheite a creer ; frein a loger ailleurs", "CANDIDATE", tot("PB5")),
     ("PB6", "2 x 32005 coniques en O a ressort, entraxe 37", *pb("PB6"), elarg, "corps oui ; arbre non", maint, "2 x 32005 ; arbre rectifie 25 h6", "B016;B026;B117", "sens de montage impose ; graissage", "bague exterieure separable", "gain noye dans le berceau ; frottement de collet non calcule ; 16 mm entre epaulements : poulie et frein a loger ailleurs", "CANDIDATE", tot("PB6")),
     ("PB7", "axe rotatif ou poupee du commerce avec mandrin", INC, INC, "INCONNU", INC, "INCONNU ; Bp 0-90 non verifie", "support oui ; poupee non", maint, "axe rotatif a mandrin 63 a 80 (format a confirmer)", "B013;B016;B026", "aucun usinage attendu", "echange complet", "aucune fiche", "BLOCKED", "manquent : plan cote (longueur <= 64) ; jeux radial et axial ; vitesse continue ; masse ; capacite Ø32"),
     ("PB9", "2 x 71806 a contact oblique 15 deg, entraxe 47 en O a ressort (memes billes supposees que 6806)", *pb("PB9"), z2, "corps oui ; nez-arbre non", maint, "2 x 71806 ; rondelle elastique", "B016;B026;B117", "comme PB3 ; sens de montage impose", "comme PB3", "aucun gain a la piece sur PB3 ; meme bague glissante", "CANDIDATE", tot("PB9")),
     ("PB10", "un seul roulement a rouleaux croises RB3010 (30 x 55 x 10)", *pb("PB10"), "Ø55 x 10 ; libere environ 35 mm de hauteur", "corps oui ; nez et brides de serrage non", maint, "RB3010 ; classe de jeu a exiger", "B016;B026", "bague exterieure bridee sur toute la face ; nez court", "un palier ; brides vissees", "avec le jeu commun : 34 um avant mors ; SANS jeu 7,4 um avant mors, sans bague glissante", "BLOCKED", "manque : fiche (classe de jeu, moment, prix) ; bridage dans le PLA ; EF optimiste (bague collee)"),
     ("PB8", "porte-pince ER40 a queue cylindrique 25 h6 servant d'arbre sur 2 x 6005 a ressort", INC, INC, "INCONNU", INC, "tete Ø63 : 2,5 par cote entre bras (±34)", "corps oui ; broche non", maint, "C25-ER40 ; 2 x 6005 ; bague fendue 25", "B013;B016;B026;B117", "aucun usinage", "idem PB4", "bruts Ø28 et Ø32 refuses", "ECARTEE", "capacite ER40 <= 26 (serrage-tournage.md, extrait) ; possible pour T1 si brut <= 26"),
     ("PC0", "L10 : courroie GT2 60/16 sans tendeur, vis de frein laterale", ("0.050", "0.100", "0.250"), n(ec, 1), "1.0", kt, "berceau L10", "supports oui ; courroie non", "courroie armee du commerce", "GT2 60 et 16 dents ; largeur 6", "B007;B018;B019;B060", "direct", "courroie en place", "jeu variable ; la vis pousse la broche", "ECARTEE", calc+" : 39 um a r 15"),
     ("PC1", "courroie GT2 60/16, moteur sur lumieres (T0 20 N par brin)", ("0.050", "0.100", "0.250"), ("0.0", "0.0", f"{ec[2]:.1f}"), "1.0", kt, "course de tension 2 a 3 (H)", "platine oui ; courroie non", "courroie armee du commerce", "GT2 200 mm ; 60 et 16 dents", "B007;B018;B019;B072", "platine imprimee a lumieres", "detendre le moteur", "torsion : insuffisante seule en indexage", "CANDIDATE", calc+" : jeu des dents non traverse sous 19 N a la piece si T0 tient ; haut = tension perdue"),
     ("PC2", "reduction 14:1 sans jeu a demeure", INC, INC, "INCONNU", INC, "INCONNU", "supports oui ; engrenage de precision non", "jeu et usure non qualifies en FDM", "INCONNU", "B007;B072", "INCONNU", "a debrayer pour tourner", "500 tr/min broche = 7000 tr/min moteur", "ECARTEE", "calcul de vitesse (modele.py) ; a rouvrir si debrayable"),
     ("PC3", "PC1 plus bague d'arbre fendue ancree au berceau par DEUX lames opposees, souples en radial (couple pur)", SO, INC, "INCONNU", kf, "Ø54 x 15 (H) ; tient dans les 34 mm de PB3 avec une poulie de 17 (reste 2)", "ancrages oui ; bague et lames non", "maintien en coupe ; fluage du PLA sous serrage", "bague d'arret fendue en deux parties 30", "B060;B072", "lames acier percees sous gabarit imprime", "quatre vis", "deplacement au serrage non calculable ; 2 mm de reste axial", "BLOCKED", "manque : essai T3 ; couple calcule ; raideur = hypothese L10"),
     ("PC6", "poulie 60 dents de C : imprimee, moyeu fendu serrant l'arbre de 30", SO, INC, "INCONNU", INC, "17 mm axial ; paroi 3,1 sous denture", "oui : entrainement seul, ne retient ni piece ni mandrin", "SANS_OBJET", "vis M3 ; ecrous", "B018", "FDM 0,12 a 0,16 ; battement a mesurer", "enfilee avec la courroie avant le palier arriere", "fluage du serrage ; battement ; dents", "CANDIDATE", "calcul : 50 N par demi a 5 N ; repli : nez etage 30/20 et poulie alesee 20 (fiche manquante)"),
     ("PC4", "PC1 plus disque Ø80 pince des deux cotes, etrier flottant", SO, INC, "INCONNU", INC, "Ø80 maxi entre montants (±48)", "etrier a qualifier ; disque et garnitures non", "frottement et maintien", "disque acier Ø80 (format a trouver)", "B060;B072", "etrier flottant", "etrier demontable", "pousse axialement si non flottant", "BLOCKED", "manque : disque et garnitures ; essai T3"),
     ("PC5", "PC1 plus doigt d'indexage dans un disque divise r 35", ("0.010", "0.020", "0.050"), n(gp, 1), "1.0", INC, "disque Ø80", "support oui ; doigt et canon non", "usure du trou", "doigt d'indexage M8 ; canons de percage", "B060", "percage sous gabarit imprime : justesse INCONNUE", "direct", "angles discrets ; justesse du percage", "CANDIDATE", calc+" : blocage positif en complement"),
     ("PS0", "mandrin 3 mors avec centrage", ("0.050", "0.075", "0.100"), n(ex["PS0"], 1), "INCONNU", basc, "Ø50 x 45 a Ø63 x 55", "non", maint, "mandrin 3 mors 50 ou 63", "B013;B016", "faux-plateau a centrage : tournage", "3 vis arriere", "excentration a la reprise ; capacite Ø32 inconnue", "BLOCKED", "manque : fiche (capacite, centrage, vitesse)"),
     ("PS1", "mandrin 4 mors independants regle au comparateur", ("0.010", "0.020", "0.030"), n(ex["PS1"], 1), "1.0", basc, "Ø63 ; Ø80 refuse dans le berceau", "non", maint, "mandrin 4 mors 63", "B013;B016;B093", "aucun centrage precis requis", "vis arriere", "reglage long ; equilibrage", "BLOCKED", "manque : fiche d'un 4 mors <= 63"),
     ("PS2", "pince ER40", ("0.010", "0.015", "0.020"), n(ex["PS2"], 1), "1.0", basc, "ecrou Ø63 x 25", "non", maint, "ER40", "B013;B016", "aucun", "ecrou et cle", "diametre <= 26 : T2 refuse", "ECARTEE", "capacite (serrage-tournage.md, extrait) : FAIL pour Ø30"),
     ("PS3", "3 mors a mors doux usines en place", ("0.010", "0.020", "0.030"), n(ex["PS3"], 1), "1.0", basc, "comme PS0", "non ; mors doux FDM exclus", maint, "mors doux aluminium ou acier", "B013;B016", "mors usines par la machine au diametre de reprise", "mors repris a chaque lot", "suppose une machine deja capable de tourner", "BLOCKED", "manque : mors doux en 50 a 63 ; repetabilite T4"),
     ("PS4", "3 mors sur moyeu a bride, jeu radial de fixation regle au comparateur", ("0.010", "0.020", "0.030"), n(ex["PS4"], 1), "1.0", basc, "PS0 plus moyeu d'environ 15 (H)", "non", maint, "moyeu a bride 30 ; mandrin 50 a 63", "B013;B016;B093", "trous de passage perces sous gabarit, pas de tournage", "regler puis serrer", "tenue par frottement des vis ; reglage par diametre", "BLOCKED", "manque : moyeu a bride ; tenue ; revue qualifiee"),
     ("PI0", "L10 : 2 x 6806 libres entraxe 103, courroie, vis de frein d'un cote", n(JEU, 3), n(rad, 1), "1.0", kb, "berceau L10", "corps et poulie oui", "roulements du commerce", "2 x 6806 ; GT2", "B006;B026;B061", "direct", "berceau entre montants", "jeu AXIAL ±40 um en y (22 a 67) ; vis de frein > 1000 N", "ECARTEE", calc+" ; erreurs_axiales.csv ; raideur = courroie seule"),
     ("PI1", "un cote a deux roulements precharges, l'autre libre axialement, pince des deux cotes sur secteur r 40", SO, INC, "INCONNU", INC, "secteur r 40 le long du bras (NOT RUN)", "secteur a qualifier ; pince non", "maintien d'orientation en coupe", "3 x 6806 ; rondelle elastique ; vis M6", "B026;B061;B111;B117", "direct", "berceau entre montants", "fluage sous serrage permanent", "BLOCKED", "manque : essai T5 ; couple calcule"),
     ("PI2", "PI1 plus doigt a 0/45/90 deg sur r 40", ("0.010", "0.020", "0.050"), n(ind, 1), "1.0", INC, "r 40", "support oui ; doigt et canon non", "usure et maintien", "doigt d'indexage ; canons de percage", "B111", "position des canons a mesurer", "direct", "trois angles ; mouvement combine exclu", "CANDIDATE", calc+" : blocage positif en complement"),
     ("PI3", "vis sans fin rattrapee par ressort", INC, INC, "INCONNU", INC, "INCONNU", "roue a qualifier", "maintien d'orientation", "INCONNU", "B111", "INCONNU", "INCONNU", "effort et jeu sans fiche", "BLOCKED", "manque : module ; jeu ; irreversibilite"),
    ]
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n"); w.writerow(COLS)
    for i, pr, jt, er, pv, k, enc, imp, just, comp, bom, fab, rem, df, st, pre in L:
        w.writerow(["porte-piece", i, pr, *jt, *er, pv, *k, enc, imp, just, comp, bom, "INCONNU", "AUCUNE_FICHE", fab, rem, df, st, pre])
    return out.getvalue()


def controles(R, bal, b10):
    ok = []
    def c(t, x):
        ok.append(x); print(f"   {'ok ' if x else 'NON'} {t}")
    print("\n== Controles internes (coherence du calcul, PAS validation physique)")
    J.autotest()
    # jeu : le modele bille par bille doit retrouver la convention quand l'effort tend vers 0
    x, y = broche("PB0", 1).ecart(0.01), J.deux_paliers(JEU[1], C1-C0, FACE-C1)
    c(f"jeu L10 bille par bille {x:.1f} um, convention {y:.1f} um (ecart < 10 %)", abs(x/y-1) < .10)
    # Stribeck : jeu nul, charge radiale pure -> Qmax = 4,37 Fr/Z
    b = Rlt("6806", 0.0); lo, hi = 0.0, 0.05
    for _ in range(60):
        m = (lo+hi)/2; lo, hi = (m, hi) if b.bilan(m, 0, 0)[1][0] < 100 else (lo, m)
    q = b.bilan(lo, 0, 0)[3].max()*16/100
    c(f"Stribeck Qmax.Z/Fr = {q:.2f} (4,37 theorique, demi-pas : tolerance 6 %)", abs(q/4.37-1) < .06)
    c("jeu axial : modele de roulement = conventions/jeux.py", abs(b10.jeu_axial()-J.axial_depuis_radial(JEU[1], 3.969)) < 1e-9)
    x, y = broche("PB0", 1).axial(0.01), J.demi(b10.jeu_axial())
    c(f"jeu axial L10 bille par bille {x:.1f} um, convention {y:.1f} um (ecart < 10 %)", abs(x/y-1) < .10)
    # gradient = derivee de l'energie
    b, u, h = Rlt("6806", .01), np.array([.012, .05, .0004]), 1e-7
    num = [(b.bilan(*(u+h*e))[0]-b.bilan(*(u-h*e))[0])/(2*h) for e in np.eye(3)]
    c("gradient des efforts = derivee de l'energie", np.allclose(num, b.bilan(*u)[1], rtol=1e-4, atol=1e-3))
    # C0 ISO 76 : f0.Z.D^2 (f0 ~ 14,5, H) contre 3650 N (extrait non verifie)
    c0 = 14.5*16*3.969**2
    c(f"billes supposees du 6806 : C0 = {c0:.0f} N contre 3650 N (extrait) a 15 %", abs(c0/3650-1) < .15)
    # equilibre des forces du palier avant sous 20 N : somme des reactions = F(1+a/L), hors couple propre des roulements
    q, qs = broche("PB3", 1).equilibre([(20.0, FACE)])
    c("arbre en equilibre et Newton converge", np.isfinite(q).all())
    c("precharge croissante -> seuil de decollement croissant", all(bal[a].seuil(1.0) <= bal[b].seuil(1.0)+1e-9 for a, b in ((25, 50), (50, 100), (100, 200))))
    X = Broche("6806", C1, Z6806, JEU[1], "X", FA[1])
    c("O plus raide que X a entraxe egal", R["PB3"]["F"][5.0][1][0] < X.ecart(5.0))
    x, y = Croise("RB3010", -61.0, JEU[1], Z=480).ecart(0.01), R["PB10"]["err"][1]
    c(f"jeu des rouleaux croises (480 rouleaux, sans effet de pas) : equilibre {x:.1f} um, formule {y:.1f} um (ecart < 10 %)", abs(x/y-1) < .10)
    c("EF berceau : L10 plus souple que l'entraxe 47, portees seules < berceau entier",
      EF[("L10", "bp")] > EF[("6806 L47", "bp")] and all(EF[(k, "local")] < EF[(k, "bp")] for k, _ in EF))
    with open(ICI/"ef_berceau.csv", encoding="utf-8") as g:
        m = {}
        for q in csv.DictReader(g):
            if q["fixation"] == "bp":
                m.setdefault(q["cas"], []).append(float(q["face_um_5N_x"]))
    m = {k: q for k, q in m.items() if len(q) > 1}
    c(f"EF : trois mailles a moins de 3 % ({', '.join(f'{k} {100*(max(q)/min(q)-1):.1f} %' for k, q in m.items())})", all(max(q)/min(q) < 1.03 for q in m.values()))
    h, p = (10/b.K)**(2/3), 0.00044*(10**2/3.969)**(1/3)
    c(f"ecrasement d'une bille sous 10 N : {1000*h:.2f} um, formule de Palmgren {1000*p:.2f} um (a 5 %)", abs(h/p-1) < .05)
    if not all(ok):
        sys.exit(1)


if __name__ == "__main__":
    main()
