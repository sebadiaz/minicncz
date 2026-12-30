#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Module tete et porte-outil : retenue, repose, raideur, fluage, Bo, percage. Rien n'est mesure.
Unites internes : mm, N, MPa ; erreurs en um (demi-largeur, conventions/jeux.py) ; raideurs affichees en N/um.
Repere local : z le long de l'outil, z = 0 au pivot Bo, bec a z = -80.
Usage : modele.py [--ecrire]  (--ecrire regenere solutions.csv ; sinon le fichier est compare au calcul)."""
import csv
import io
import math
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path[:0] = [str(ICI.parents[1]/"conventions"), str(RACINE/"cad/modules")]
import jeux                      # noqa: E402
import interfaces                # noqa: E402

CAS = ("optimiste", "central", "pessimiste")
# ---------- HYPOTHESES COMMUNES A TOUTES LES SOLUTIONS (optimiste, central, pessimiste) ----------
E_PLA = (3500.0, 2300.0, 700.0)       # MPa, extraits non verifies (sources-efforts-materiaux)
SIGMA = (10.0, 5.0, 3.0)              # MPa, pression permanente admise sur PLA : HYPOTHESE
P_HERTZ = (4000.0, 3000.0, 2500.0)    # MPa, contact bille / goupille trempee : HYPOTHESE
MU_PLA = (0.40, 0.25, 0.15)           # PLA contre PLA ou metal : HYPOTHESE
MU_AC = (0.20, 0.15, 0.10)            # acier contre acier : HYPOTHESE
EPS_PLA = (5.0, 10.0, 20.0)           # um, defaut de reprise d'une portee imprimee (debris, stries) : HYPOTHESE
EPS_AC = (0.5, 1.0, 3.0)              # um, idem bille sur goupille : HYPOTHESE
DISP_VIS = 0.25                       # dispersion relative de l'effort de vis : HYPOTHESE
E170 = 1040.0                         # MPa apres 170 h (extrait secondaire) ; E0 de cet essai inconnu
E0_FLUAGE = (1500.0, 2300.0, 3500.0)  # MPa, module initial suppose pour cet essai
NU = 0.36
PAROI = 8.0                           # mm, paroi de tete (56/2 - 20) ; meme epaisseur cote porte-outil imprime
A_M4, A_M5 = math.pi/4*(12**2-4.3**2), math.pi/4*(15**2-5.3**2)      # rondelles larges
EFFORTS = (5.0, 10.0, 20.0)
BEC = -interfaces.v("porte_outil", "pointe_sous_bo")
D_CART = interfaces.v("tete", "logement_d")
Z_BAS, Z_HAUT = -25.0, 35.0           # portee cylindrique de la tete L10
BRAS_MOMENT = 8.0                     # mm, bras majorant autour de l'axe outil (section du barreau)
BRAS_ARETE = 2.0                      # mm, arete de la barre d'alesage Ø4 ; 0 pour le barreau et la fraise
# criteres proposes (HYPOTHESES, a arbitrer)
MARGE_MIN, REPOSE_MAX, RAIDEUR_MIN = 2.0, 10.0, 1.0


class C:
    """Portee : position r, normale n vers le porte-outil, precharge N0, raideurs normale/tangentielle."""
    def __init__(s, r, n, N0, kn, kt, mu, eps, appui=True):
        s.r, s.n = np.array(r, float), np.array(n, float)/np.linalg.norm(n)
        s.N0, s.kn, s.kt, s.mu, s.eps, s.appui = N0, kn, kt, mu, eps, appui

    def B(s):                         # deplacement du point r pour un torseur de deplacement (u, theta)
        x, y, z = s.r
        return np.hstack([np.eye(3), np.array([[0, z, -y], [-z, 0, x], [y, -x, 0]])])

    def k(s):
        return s.kt*np.eye(3)+(s.kn-s.kt)*np.outer(s.n, s.n)


def raideur6(cs):
    return sum(c.B().T @ c.k() @ c.B() for c in cs)


def directions(n=400):
    i = np.arange(n)+0.5
    z, p = 1-2*i/n, math.pi*(1+5**0.5)*i
    s = np.sqrt(1-z*z)
    return np.vstack([np.c_[s*np.cos(p), s*np.sin(p), z], np.eye(3), -np.eye(3)])


DIRS = directions()


def souplesse(cs, bec):
    B = C(bec, (0, 0, 1), 0, 0, 0, 0, 0).B()
    return B @ np.linalg.solve(raideur6(cs), B.T)


def retenue(cs, bec):
    """Effort au bec (N), pire direction, au premier glissement ou decollement d'UNE portee : critere prudent."""
    B, K = C(bec, (0, 0, 1), 0, 0, 0, 0, 0).B(), raideur6(cs)
    q = np.linalg.solve(K, B.T @ DIRS.T)
    f = np.full(len(DIRS), np.inf)
    for c in cs:
        R = -(c.k() @ c.B() @ q)                         # reaction sur le porte-outil pour 1 N
        N = c.n @ R
        T = np.linalg.norm(R-np.outer(c.n, N), axis=0)
        d = T-c.mu*N                                      # |T| <= mu (N0+F N) ; implique aussi N0+F N >= 0
        f = np.minimum(f, np.where(d > 0, c.mu*c.N0/np.where(d > 0, d, 1), np.inf))
    return float(f.min()), DIRS[int(f.argmin())]


def repose_portees(cs, bec, linaire):
    """Erreur (x, y, z) au bec, um : defaut de reprise normal + hysteresis de frottement mu.N0/kt + dispersion de vis.
    Quadratique (portees distinctes, defauts supposes independants) ou somme lineaire (pire cas)."""
    ap = [c for c in cs if c.appui]
    B, K = C(bec, (0, 0, 1), 0, 0, 0, 0, 0).B(), raideur6(ap)
    S = B @ np.linalg.inv(K)
    t = []
    for c in ap:
        t.append(S @ c.B().T @ (c.kn*c.n)*c.eps)
        h = 1000*c.mu*c.N0/c.kt
        u = np.cross(c.n, [0, 0, 1.0] if abs(c.n[2]) < 0.9 else [1.0, 0, 0]); u /= np.linalg.norm(u)
        for v in (u, np.cross(c.n, u)):
            t.append(S @ c.B().T @ (c.kt*v)*h/math.sqrt(2))
    t.append(S @ sum(c.B().T @ (c.n*c.N0) for c in ap)*DISP_VIS*1000)
    f = jeux.pire_cas if linaire else jeux.quadratique
    return np.array([f([x[i] for x in t]) for i in range(3)])


def portee(E, A, t):
    k = E*A/t
    return k, k/(2*(1+NU))


def hertz_N(p0, R, Es=115000.0):
    return p0**3*math.pi**3*R*R/(6*Es*Es)


def hertz_k(N, R, Es=115000.0):
    d = (9*N*N/(16*R*Es*Es))**(1/3)
    return 1.5*N/d


# ---------- SOLUTIONS : (contacts, bec, jeu total, erreur de jeu (x,y,z) um) ----------
def verrou(J, mu):
    """Cylindre plaque dans un alesage plus grand : le frottement l'arrete n'importe ou dans +/- atan(mu)."""
    return J*math.sin(math.atan(mu))


L_PORTEE = Z_HAUT-Z_BAS
PAF = -BEC+Z_BAS


def l10(i, alu=False):
    E, mu, J = E_PLA[i], MU_PLA[i], (0.20, 0.30, 0.40)[i]         # CAO : alesage 40,30 pour 40 ; +/-0,1 suppose
    Nv = SIGMA[i]/math.sqrt(3)*math.pi*3*(PAROI-0.15)             # filet M3 taille dans la paroi PLA
    N, zs, t = 2*Nv, 13.0, PAROI*(1 if alu else 2)
    R = 20*(20+J/2)/(J/2)                                         # rayon relatif du contact cylindre / alesage
    b = min(math.sqrt(4*(N/L_PORTEE)*R/(math.pi*E/(1-NU**2)*(1 if alu else 0.5))), 14.0)
    cs = []
    zm = (Z_BAS+Z_HAUT)/2
    for z in (-17.5, -2.5, 12.5, 27.5):
        for y in (-b/2, b/2):
            n0 = N/8*(1+(zs-zm)*(z-zm)/281.25)                    # 281,25 = moyenne de (z-zm)^2 : equilibre du moment
            cs.append(C((20*math.cos(y/20), 20*math.sin(y/20), z), (-math.cos(y/20), -math.sin(y/20), 0), n0,
                        *portee(E, b*15, t), mu, EPS_PLA[i]))
    G = E/(2*(1+NU))
    kv = 2*math.pi*G*PAROI/math.log(PAROI/1.5)
    cs += [C((-20, 0, z), (1, 0, 0), Nv, kv, E*3*PAROI/PAROI, mu, 0, False) for z in (5, 21)]
    ang = math.radians((0.5, 1.0, 2.0)[i])*BRAS_ARETE*1000        # calage a l'oeil
    return cs, J, np.array([0, jeux.deux_paliers(verrou(J, mu), L_PORTEE, PAF)+ang, EPS_PLA[i]])


def cylindre(i, D=D_CART, t=2*PAROI):
    E, mu, J = E_PLA[i], MU_PLA[i], (0.10, 0.15, 0.25)[i]
    Fb = 2*SIGMA[i]*A_M5
    k_ferme = E*(L_PORTEE*PAROI**3/12)/(3*math.pi*(D/2+PAROI/2)**3)   # anneau fendu : effort pour fermer pi.J
    Fb -= k_ferme*math.pi*J
    ks = portee(E, math.pi*D*L_PORTEE/16, t)
    cs = [C((D/2*math.cos(a), D/2*math.sin(a), z), (-math.cos(a), -math.sin(a), 0), 2*Fb/16, *ks, mu, EPS_PLA[i])
          for z in (-10, 20) for a in np.arange(8)*math.pi/4+math.pi/8]
    clav = jeux.angulaire((0.05, 0.10, 0.20)[i], D/2, BRAS_ARETE)
    e = 0 if i == 0 else jeux.deux_paliers(verrou(J, mu), L_PORTEE, PAF)   # optimiste : enveloppement complet
    return cs, J, np.array([0, e+clav, EPS_PLA[i]])


def vee(i):
    E, mu, J = E_PLA[i], MU_PLA[i], (0.05, 0.10, 0.20)[i]                  # jeu = goupille d'indexage seule
    F = min(2*SIGMA[i]*A_M5, 4*SIGMA[i]*240*math.cos(math.pi/4))
    ks = portee(E, 240, 2*PAROI)                                           # portee concave 12 x 20
    cs = [C((20*math.cos(a), 20*math.sin(a), z), (-math.cos(a), -math.sin(a), 0), F/(4*math.cos(math.pi/4)), *ks,
            mu, EPS_PLA[i]) for z in (-15, 25) for a in (-math.pi/4, math.pi/4)]
    return cs, J, np.array([0, jeux.angulaire(J, 20, BRAS_ARETE), EPS_PLA[i]])


R_BILLE, R_GOUP, R_CERCLE = 5.0, 3.0, 28.0


def cinematique(i):
    E, mu = E_PLA[i], MU_AC[i]
    Re = 1/math.sqrt((1/R_BILLE)*(1/R_BILLE+1/R_GOUP))
    ag, ar = 2*R_GOUP*16.0, A_M5                                           # goupille Ø6 x 16 ; rondelle sous bille
    N = min(hertz_N(P_HERTZ[i], Re), SIGMA[i]*ag, 3*SIGMA[i]*A_M4/(6*math.cos(math.pi/4)))
    k = 1/(1/hertz_k(N, Re)+PAROI/(E*ag)+PAROI/(E*ar))
    kt = 1/(1/(0.82*hertz_k(N, Re))+(PAROI/(E*ag)+PAROI/(E*ar))*2*(1+NU))
    cs = []
    for a in (math.pi/2, math.pi*7/6, math.pi*11/6):
        r, tg = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        for s in (-1, 1):
            cs.append(C(r*R_CERCLE+[0, 0, Z_BAS], s*tg+[0, 0, -1], N, k, kt, mu, EPS_AC[i]))
    return cs, 0.0, np.zeros(3)


def aronde(i):
    E, mu, J = E_PLA[i], MU_PLA[i], (0.05, 0.10, 0.20)[i]                  # coulissement avant serrage du lardon
    G = 2*SIGMA[i]/math.sqrt(3)*math.pi*4*PAROI                            # 2 vis M4 taraudees dans 8 mm
    c60, s60 = 0.5, math.sqrt(3)/2
    Nf = G/s60
    cs = [C((s*25, 4, z), (-s*s60, -c60, 0), Nf/2, *portee(E, 9*25, 2*PAROI), mu, EPS_PLA[i])
          for s in (-1, 1) for z in (-10, 20)]
    cs += [C((s*16, 0, z), (0, 1, 0), 2*Nf*c60/4, *portee(E, 14*25, 2*PAROI), mu, EPS_PLA[i])
           for s in (-1, 1) for z in (-10, 20)]
    return cs, J, np.array([0, 0, EPS_PLA[i]])


def bride(i):
    E, mu, J = E_PLA[i], MU_PLA[i], (0.02, 0.05, 0.10)[i]                  # goupille Ø5 dans bague ou trou repris
    cs = [C((x, y, Z_BAS), (0, 0, -1), SIGMA[i]*A_M4, *portee(E, 200, 2*PAROI), mu, EPS_PLA[i])
          for x in (-25, 25) for y in (-25, 25)]
    e = jeux.demi(J)
    return cs, J, np.array([e, e+jeux.angulaire(J, 30, BRAS_ARETE), 0])


DECALAGE = 45.0                       # entraxe broche / porte-outil : 20 + 20 + 5 de cloison
ALPHA_PLA = 70e-6                     # 1/K, HYPOTHESE
DT = (2.0, 5.0, 10.0)


SOL = {   # id : (fonction, bec, surcote de fluage : longueur serree, aire, section vis)
    "TPO-0": (l10, (BRAS_MOMENT, 0, BEC), (PAROI, math.pi*3*PAROI/math.sqrt(3), None)),
    "TPO-1": (cylindre, (BRAS_MOMENT, 0, BEC), (2*PAROI, A_M5, 14.2)),
    "TPO-2": (vee, (BRAS_MOMENT, 0, BEC), (2*PAROI, A_M5, 14.2)),
    "TPO-3": (cinematique, (BRAS_MOMENT, 0, BEC), (2*PAROI, A_M4, 8.78)),
    "TPO-4": (aronde, (BRAS_MOMENT, -25.0, BEC), (PAROI, math.pi*4*PAROI/math.sqrt(3), 8.78)),
    "TPO-5": (bride, (BRAS_MOMENT, 0, BEC), (2*PAROI, A_M4, 8.78)),
    "TPO-6": (bride, (DECALAGE/2+BRAS_MOMENT, 0, BEC), (2*PAROI, A_M4, 8.78)),
    "TPO-7": (lambda i: cylindre(i, 52.0, PAROI), (BRAS_MOMENT, 0, BEC), (2*PAROI, A_M5, 14.2)),
}


def fluage(i, L, A, As):
    """Fraction de precharge restante a allongement impose : vis elastique + empilage PLA qui se ramollit.
    Rend aussi la souplesse (um/N) de rondelles elastiques a ajouter pour garder 80 %."""
    if As is None:                                    # vis pointeau : aucune souplesse metallique utile
        sb = 0.0
    else:
        sb = (L+5)/(200000*As)
    s0, st = L/(E0_FLUAGE[i]*A), L/(E170*A)
    st = max(st, s0)
    return (sb+s0)/(sb+st), max(0.0, (0.8*(sb+st)-(sb+s0))/0.2)*1000


def analyse(nom, i):
    f, bec, fl = SOL[nom]
    cs, J, ej = f(i)
    Fr, d = retenue(cs, np.array(bec))
    Cb = souplesse(cs, np.array(bec))
    e = repose_portees(cs, np.array((0, bec[1], BEC)), i == 2)
    if nom == "TPO-6":                                # rien n'est demonte ; reste la derive entre les deux becs
        J, e, ej = 0.0, np.zeros(3), np.array([ALPHA_PLA*DECALAGE*DT[i]*1000, 0, 0])
    reste, cs80 = fluage(i, *fl)
    N = sum(c.mu*c.N0 for c in cs)                    # glissement d'ensemble, prudent pour les vees
    rm = {"TPO-3": R_CERCLE, "TPO-4": 16.0, "TPO-5": 25*math.sqrt(2), "TPO-6": 25*math.sqrt(2),
          "TPO-7": 26.0}.get(nom, 20.0)
    return dict(F=Fr, dir=d, k=1/np.linalg.eigvalsh(Cb).max()/1000, k3=1/np.diag(Cb)/1000, J=J, e=e+ej, reste=reste,
                cs80=cs80, axial=N, couple=N*rm/1000, N0=max(c.N0 for c in cs))


# ---------- PERCAGE ----------
KC = {"laiton": (780.0, 0.28), "alu": (800.0, 0.25)}
KAPPA = math.radians(59)


def poussee(D, f, mat="laiton", coef=0.63, d0=0.0):
    """Ff = coef.kc.(D-d0)/2.f avec kc = kc11.h^-mc et h = f/2.sin(59 deg)."""
    k, m = KC[mat]
    return coef*k*(f/2*math.sin(KAPPA))**-m*(D-d0)/2*f


COEF = (0.5*math.sin(KAPPA), 0.63, math.sin(KAPPA))   # formule des sources ; L4 ; formule x 2 (arete centrale)


def d_max(F, f, mat, coef):
    return F/poussee(1.0, f, mat, coef)


def fleche(F, d, L, E):
    return 1000*F*L**3/(3*E*math.pi*d**4/64)


def ap_max(F, fz, mat):                               # rainure, une dent en prise, h max = fz
    k, m = KC[mat]
    return F/(k*fz**-m*fz)


def helice(F, D, d, prof, fz, mat, n=10000, z=2):
    """Interpolation : (ap, tours, minutes, fleche um). n et z : hypotheses de calcul de duree, pas une procedure."""
    ap = ap_max(F, fz, mat)
    t = prof/ap
    return ap, t, t*math.pi*(D-d)/(fz*z*n), fleche(F, d, prof+2, 600000)


# ---------- AUTOTESTS ----------
def autotest():
    jeux.autotest(); interfaces.controle()
    p = lambda a, b, r=0.02: abs(a-b) <= r*abs(b)
    c = COEF[0]                                       # reproduit la table des sources
    for D, f, al, la in ((1, .01, 7, 8), (3, .05, 67, 74), (8, .1, 300, 320)):
        assert abs(poussee(D, f, "alu", c)-al) < 0.06*al+0.5 and abs(poussee(D, f, "laiton", c)-la) < 0.06*la+0.5
    assert p(poussee(2, .01, "alu", 0.63), 20, .05)   # L4
    assert p(fleche(5, 4, 28, 200000), 14.6, .01)     # L4, barre acier rapide
    # bride symetrique : souplesse fermee (translation + rotation des quatre portees)
    k, t = portee(2300, 200, 16)
    cs, _, _ = bride(1)
    a = -BEC+Z_BAS
    kr = 4*k*25**2
    assert p(souplesse(cs, np.array([0, 0, BEC]))[0, 0], 1/(4*t)+a*a/kr, 1e-6)
    # decollement seul (frottement infini) : N0 = F.a/(4*25)
    for q in cs:
        q.mu = 1e9
    global DIRS
    garde, DIRS = DIRS, np.array([[1.0, 0, 0]])
    assert p(retenue(cs, np.array([0, 0, BEC]))[0], cs[0].N0*100/a, 1e-3)
    DIRS = garde
    # precharges equilibrees : la resultante des appuis de l'aronde et du collier est nulle
    for f in (aronde, cylindre):
        assert np.linalg.norm(sum(q.n*q.N0 for q in f(1)[0])) < 1e-6
    for i in range(3):                                # L10 : appuis et vis s'equilibrent
        cs = l10(i)[0]
        assert abs(sum(q.n[0]*q.N0 for q in cs)) < 0.05*cs[-1].N0
        assert abs(sum(q.r[2]*q.n[0]*q.N0 for q in cs)) < 0.1*13*2*cs[-1].N0
    # Hertz : la charge admise redonne la pression visee
    N, R = 100.0, 3.0
    assert p(hertz_N((6*N*115000.0**2/(math.pi**3*R*R))**(1/3), R), N, 1e-6)
    # pression reelle sous le plafond PLA
    for i in range(3):
        for nom, aire in (("TPO-2", 240), ("TPO-5", 200), ("TPO-1", math.pi*40*60/16), ("TPO-4", 9*25)):
            for q in SOL[nom][0](i)[0]:
                assert q.N0 <= SIGMA[i]*max(aire, A_M4)*1.001, (nom, i)
    assert SIGMA[1]*A_M4/200 <= SIGMA[1]


COL = ("module,id,principe,jeu_total_mm_bas,jeu_total_mm_central,jeu_total_mm_haut,erreur_piece_um_bas,erreur_piece_um_"
       "central,erreur_piece_um_haut,part_variable,raideur_N_um_bas,raideur_N_um_central,raideur_N_um_haut,encombrement_mm,"
       "imprimable,non_imprimable_justifie,composants_standard,besoins_bom,cout_eur,statut_cout,fabrication,remontage,"
       "defaut_principal,statut,preuve").split(",")
TXT = {
 "TPO-0": ("Cartouche Ø40 dans alésage 40,3 ; deux M3 du même côté (L10)", "56x56x60", "partielle",
           "corps de porte-outil prévu en aluminium dans L10 : tour nécessaire ; imprimable en PLA", "vis M3 pointeau",
           "vis M3", "tête et cartouche FDM", "par le bas ; desserrer 2 vis ; angle à refaire à l'œil",
           "angle non indexé ; position Y arrêtée par le frottement dans 0,3 mm de jeu"),
 "TPO-1": ("Collier fendu Ø40 et clavette", "56x80x60", "oui", "sans objet", "vis M5, rondelles larges, goupille Ø4",
           "vis M5 ; goupilles", "tête fendue FDM", "par le bas ; 2 vis M5 ; clavette",
           "centrage final inconnu si le collier n'enveloppe pas la cartouche"),
 "TPO-2": ("Cartouche Ø40 sur quatre portées en V, bride et goupille d'indexage", "56x80x60", "oui", "sans objet",
           "vis M5, rondelles larges, goupille Ø4", "vis M5 ; goupilles", "V et bride FDM sans support",
           "bride frontale ; 2 vis M5 ; plaquer sur la goupille", "portées en PLA : débris, usure et fluage"),
 "TPO-3": ("Trois billes sur trois vés de goupilles, serrage axial", "Ø78x20 sous la tête", "partielle",
           "billes et goupilles trempées : pression de contact", "billes Ø10, goupilles Ø6x16, vis M4",
           "billes ; goupilles ; vis M4", "plateaux FDM, goupilles collées au gabarit", "3 vis M4 ; position unique",
           "précharge plafonnée par la pression bille/goupille : glissement précoce"),
 "TPO-4": ("Queue d'aronde verticale à lardon", "60x33x60 en façade", "oui", "sans objet", "vis M4, lardon acier",
           "vis M4 ; plat acier", "flancs FDM à reprendre à la lime", "par le haut ou le bas ; 2 vis ; butée",
           "bec déporté devant le plan ; retenue verticale par frottement"),
 "TPO-5": ("Bride plane, deux goupilles Ø5, quatre M4", "66x66x16 sous la tête", "oui", "sans objet",
           "goupilles Ø5, vis M4", "goupilles ; vis M4", "brides FDM, trous repris à l'alésoir à main", "4 vis M4",
           "jeu des goupilles non rattrapé"),
 "TPO-6": ("Tête unique, broche et porte-outil côte à côte, sans changement", "101x66x60", "oui", "sans objet",
           "vis M4", "vis M4", "tête FDM double", "aucun ; outils changés dans leur pince",
           "45 mm de course X en plus ; outil au repos près de la pièce ; broche présente en tournage"),
 "TPO-7": ("Broche du commerce serrée par le corps (Ø52 supposé), collier", "72x96x60 ; broche ~200", "partielle",
           "broche achetée ; porte-outil de même diamètre imprimé", "broche ER11 à corps cylindrique, vis M5",
           "broche ; vis M5", "tête fendue FDM", "par le bas ou le haut ; 2 vis M5",
           "diamètre, masse, faux-rond et paliers inconnus"),
}


def statuts(R):
    """CANDIDATE : retenue (pessimiste, apres fluage) et raideur centrale, puis position reproductible par conception."""
    s = {}
    for n, r in R.items():
        F = r[2]["F"]*r[2]["reste"]
        if n == "TPO-7":
            s[n] = ("BLOCKED", "diamètre, masse, faux-rond et vendeur de la broche")
        elif n == "TPO-0":
            s[n] = ("ECARTEE", f"repose centrale {max(r[1]['e']):.0f} um > {REPOSE_MAX:.0f} et angle non indexé")
        elif n == "TPO-6":
            x = interfaces.v("commun", "course_x")[1]
            s[n] = ("BLOCKED", f"course X : {49+DECALAGE:.0f} mm demandés pour {x:.0f} ; collisions NOT RUN")
        elif r[1]["k"] < RAIDEUR_MIN:
            s[n] = ("ECARTEE", f"raideur centrale {r[1]['k']:.2f} N/um < {RAIDEUR_MIN}")
        elif F < MARGE_MIN*5:
            s[n] = ("CANDIDATE", f"RESERVE : {F:.1f} N au pire après fluage < {MARGE_MIN*5:.0f} N ; "
                                 f"{0.8*r[2]['F']:.1f} N avec rondelles élastiques gardant 80 % ; à mesurer")
        else:
            s[n] = ("CANDIDATE", f"{F:.1f} N au pire après fluage")
    return s


def tableau(R):
    S, out = statuts(R), io.StringIO()
    w = csv.writer(out, lineterminator="\n"); w.writerow(COL)
    for n, r in R.items():
        t = TXT[n]
        f = lambda c, d, ordre: [f"{(max(r[i][c]) if c == 'e' else r[i][c]):.{d}f}" for i in ordre]
        jeu, e3 = f("J", 2, (0, 1, 2)), [max(q["e"]) for q in r]
        err = [f"{v:.0f}" for v in (min(e3), e3[1], max(e3))]          # l'optimiste n'est pas toujours le plus petit
        k = f("k", 2, (2, 1, 0))
        w.writerow(["tete-porte-outil", n, t[0], *jeu, *err, "1.0", *k, t[1], t[2], t[3], t[4], t[5], "INCONNU",
                    "INCONNU", t[6], t[7], t[8], S[n][0], f"calcul modele.py : {S[n][1]} ; precharge max par portee {r[1]['N0']:.0f} N, premier glissement {r[1]['F']:.0f} N (central)"])
    return out.getvalue()


def main():
    autotest()
    R = {n: [analyse(n, i) for i in range(3)] for n in SOL}
    print("\n1. RETENUE au bec, pire direction, premier glissement d'une portee (N) ; marges cas pessimiste apres fluage")
    print("id      opt   cent  pess | reste fluage o/c/p | pess apres fluage | marge a 5 / 10 / 20 N | central apres fluage"
          " | ensemble axial N, couple N.m (pess)")
    for n, r in R.items():
        F = r[2]["F"]*r[2]["reste"]
        print(f"{n} {r[0]['F']:6.0f}{r[1]['F']:6.1f}{r[2]['F']:6.1f} | {r[0]['reste']:.2f} {r[1]['reste']:.2f} "
              f"{r[2]['reste']:.2f} | {F:5.1f} | " + " / ".join(f"{F/e:.1f}" for e in EFFORTS)
              + f" (80 % : {0.8*r[2]['F']:.1f} N) | {r[1]['F']*r[1]['reste']:.1f} | {r[2]['axial']:.0f} {r[2]['couple']:.2f} | N0 max {r[1]['N0']:.0f}")
    print("\n2. REPOSE au bec (um, demi-largeur) x y z ; 3. RAIDEUR pire direction puis x y z (N/um) ; fleche a 5 N")
    for n, r in R.items():
        print(n, *("(" + " ".join(f"{v:.0f}" for v in q["e"]) + ")" for q in r), "| k pire",
              *(f"{q['k']:.2f}" for q in r), "| xyz", " ".join(f"{v:.1f}" for v in r[1]["k3"]),
              f"| 5 N : {5/r[1]['k']:.1f} um (pess {5/r[2]['k']:.0f})", f"| rondelles pour 80 % : {r[1]['cs80']:.2f} um/N")
    a, b = analyse("TPO-0", 1), l10(1, alu=True)
    print(f"   L10 a porte-outil aluminium comme dessine : raideur {1/np.linalg.eigvalsh(souplesse(b[0], np.array((8, 0, BEC)))).max()/1000:.2f}"
          f" contre {a['k']:.2f} N/um en PLA")
    print("\n4. SENSIBILITE (cas central) : porte-a-faux bec / plan d'interface, bride et cinematique")
    for n in ("TPO-3", "TPO-5"):
        for h in (25, 40, 55, 70):
            cs = SOL[n][0](1)[0]; q = np.array((8.0, 0, Z_BAS-h))
            print(f"   {n} {h} mm : retenue {retenue(cs, q)[0]:.0f} N, raideur "
                  f"{1/np.linalg.eigvalsh(souplesse(cs, q)).max()/1000:.2f} N/um, repose x "
                  f"{(repose_portees(cs, np.array((0, 0, Z_BAS-h)), False)+SOL[n][0](1)[2])[0]:.0f} um")
    print("   raideur minimale proposee", RAIDEUR_MIN, "N/um ; repose maximale proposee", REPOSE_MAX, "um")
    for nom in ("TPO-2", "TPO-5", "TPO-3"):
        print(f"   {nom} : defaut de reprise tolere pour 10 um au bec (quadratique, sans jeu ni frottement) :", end=" ")
        cs = SOL[nom][0](1)[0]
        for c in cs:
            c.eps, c.mu, c.N0 = 1.0, 0.0, 0.0
        print(f"{10/max(repose_portees(cs, np.array((0, 0, BEC)), False)):.1f} um")

    print("   raideur des outils seuls (N/um) : barreau 8x8 sortie 28 "
          f"{3*200000*8**4/12/28**3/1000:.1f} ; barre acier Ø4 {5/fleche(5, 4, 28, 200000):.2f}, carbure "
          f"{5/fleche(5, 4, 28, 600000):.2f} ; fraise carbure Ø6 sortie 30 {5/fleche(5, 6, 30, 600000):.1f}")
    for n, nom in (("TPO-1", "collier qui enveloppe vraiment"), ("TPO-5", "goupilles plaquees toujours du meme cote")):
        print(f"   {n}, {nom} : repose centrale {max(repose_portees(SOL[n][0](1)[0], np.array((0, 0, BEC)), False)):.0f} um")
    print("   un parametre a la fois au pessimiste, les autres centraux : retenue (N, avant fluage) / repose (um)")
    for g in ("E_PLA", "SIGMA", "P_HERTZ", "MU_PLA", "MU_AC", "EPS_PLA", "EPS_AC"):
        garde = globals()[g]
        globals()[g] = (garde[0], garde[2], garde[2])
        q = {n: analyse(n, 1) for n in ("TPO-1", "TPO-2", "TPO-3", "TPO-5")}
        globals()[g] = garde
        print(f"   {g:8}" + " | ".join(f"{n} {a['F']:.0f} / {max(a['e']):.0f}" for n, a in q.items()))

    print("\n5. ORIENTATION Bo : jeu ramene au bec (um) pour J = 5 / 10 / 20 um par palier")
    y1, y2 = interfaces.v("tete", "bo_paliers_porte_a_faux"); d = interfaces.v("tete", "bo_demi_entraxe_berceau")
    for h in (80.0, 25.0):
        for nom, x, L in (("porte-a-faux", [jeux.deux_paliers(J, y2-y1, y1) for J in (.005, .01, .02)], y2-y1),
                          ("opposes", [jeux.demi(J) for J in (.005, .01, .02)], 2*d)):
            y = [1000*J/L*h for J in (.005, .01, .02)]
            print(f"   bec a {h:.0f} mm, {nom} : x,z {[round(v, 1) for v in x]}  y {[round(v, 1) for v in y]}")
        print(f"   bec a {h:.0f} mm : jeu de courroie 0,1 mm a r = 26 -> {jeux.angulaire(0.1, 26, h):.0f} um ; couple de frein "
              + " / ".join(f"{F*h/1000:.2f}" for F in EFFORTS) + " N.m")
    print(f"   broche L10, paliers a +21 et -31, J = 0,01 : {jeux.deux_paliers(.01, 52, 49):.1f} um a la fraise")

    print("\n6. HAUTEUR DE POINTE : erreur au rayon (um) = sqrt(r2+h2)-r")
    for h in (0.05, 0.1, 0.2, 0.3):
        print(f"   h {h:.2f} : " + ", ".join(f"r {r:g} -> {1000*(math.hypot(r, h)-r):.1f}" for r in (3, 4, 12.5, 15))
              + f" ; teton au dressage Ø{2*h:.2f}")

    print("\n7. PERCAGE en plein : poussee (N) bas / central / haut")
    for m in KC:
        for D in (0.5, 1, 1.5, 2, 2.5, 3, 4, 6, 8):
            print(f"   {m} Ø{D:<4g}" + " | ".join(f"f {f} : " + " / ".join(f"{poussee(D, f, m, c):.1f}" for c in COEF)
                                                for f in (0.005, 0.01, 0.02)))
        for F in EFFORTS:
            print(f"   {m} diametre maximal a {F:.0f} N : " + " | ".join(
                f"f {f} : " + " / ".join(f"{d_max(F, f, m, c):.2f}" for c in COEF[::-1]) for f in (0.005, 0.01, 0.02)))
    print("   avance qu'il faudrait pour Ø1,5 a 5 N (coef. L4) :", ", ".join(
        f"{m} {0.01*(5/poussee(1.5, .01, m))**(1/(1-KC[m][1])):.4f} mm/tr" for m in KC))
    pas = d_max(5, .005, "laiton", 0.63)
    print(f"   paliers a 5 N, f 0,005, laiton : +{pas:.2f} mm de diametre par foret -> Ø6 : {math.ceil(6/pas)} forets, "
          f"Ø8 : {math.ceil(8/pas)}")
    print("\n8. INTERPOLATION a 5 N (fraise carbure, sortie = profondeur + 2 ; n 10000, 2 dents, pour la duree seulement)")
    for nom, D, d, p, m in (("T1 avant-trou", 5.5, 4, 17, "laiton"), ("T2 avant-trou", 7.5, 5, 27, "alu"),
                            ("T2 avant-trou", 7.5, 4, 27, "alu"), ("radial Ø3 en T2", 3, 2, 11, "alu"),
                            ("radial Ø2,5 en T2", 2.5, 2, 11, "alu")):
        for fz in (0.005, 0.01):
            a, t, mn, fl = helice(5, D, d, p, fz, m)
            print(f"   {nom} Ø{D} fraise Ø{d} prof {p}, fz {fz} : ap <= {a:.2f} mm, {t:.0f} tours, {mn:.0f} min, "
                  f"fleche {fl:.1f} um{'' if d >= D/2 else ' ; NOYAU CENTRAL'}")
    print("   faux-rond >= fz : une dent prend 2.fz ; ap <= " + ", ".join(
        f"{m} fz {fz} : {ap_max(5, 2*fz, m):.2f} mm" for m in KC for fz in (0.005, 0.01)))
    for d in (4, 5):
        print(f"   barre Ø{d}, sortie 28, 5 N : acier {fleche(5, d, 28, 200000):.1f} um, carbure {fleche(5, d, 28, 600000):.1f} um")

    texte = tableau(R)
    for l in csv.DictReader(io.StringIO(texte)):
        assert None not in l and all(v for v in l.values()), l["id"]
    f = ICI/"solutions.csv"
    if "--ecrire" in sys.argv:
        f.write_text(texte, encoding="utf-8")
    assert f.is_file() and f.read_text(encoding="utf-8") == texte, "solutions.csv perime : relancer avec --ecrire"
    print("\nstatuts :", {n: s[0] for n, s in statuts(R).items()}, "\nPASS interne (coherence du modele, aucune validation physique)")


if __name__ == "__main__":
    main()
