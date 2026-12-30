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
sys.path[:0] = [str(ICI), str(ICI.parents[1]/"conventions"), str(RACINE/"cad/modules")]
import jeux                      # noqa: E402
import interfaces                # noqa: E402
import hypotheses as H           # noqa: E402
from percage import KC, diametre_max, effort_percage, kc     # noqa: E402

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
EFFORTS = (H.EFFORT_FINITION, 10.0, 20.0)  # au-dela de 5 N : SENSIBILITE
BALOURD_BO = 0.21                     # N.m, calcul du module guidages-transmissions (masses supposees)
BEC = -interfaces.v("porte_outil", "pointe_sous_bo")
D_CART = interfaces.v("tete", "logement_d")
Z_BAS, Z_HAUT = -25.0, 35.0           # portee cylindrique de la tete L10
BRAS_MOMENT = 8.0                     # mm, bras majorant autour de l'axe outil (section du barreau)
BRAS_ARETE = 2.0                      # mm, arete de la barre Ø4 (0 : barreau, fraise) ; effet en y, publie a part
# criteres proposes (HYPOTHESES, a arbitrer)
MARGE_MIN, REPOSE_MAX, RAIDEUR_MIN = 2.0, 10.0, 1.0


class C:
    """Portee : position r, normale n vers le porte-outil, precharge N0, raideurs normale/tangentielle."""
    def __init__(s, r, n, N0, kn, kt, mu, eps, appui=True, vis=0):
        s.vis = vis                   # vis (ou paire) qui charge cette portee : dispersions independantes entre vis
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
    """Effort au bec (N), pire direction : (premier glissement, premier decollement) d'UNE portee."""
    B, K = C(bec, (0, 0, 1), 0, 0, 0, 0, 0).B(), raideur6(cs)
    q = np.linalg.solve(K, B.T @ DIRS.T)
    f, dec = np.full(len(DIRS), np.inf), np.inf
    for c in cs:
        R = -(c.k() @ c.B() @ q)                         # reaction sur le porte-outil pour 1 N
        N = c.n @ R
        T = np.linalg.norm(R-np.outer(c.n, N), axis=0)
        d = T-c.mu*N                                      # |T| <= mu (N0+F N) ; implique aussi N0+F N >= 0
        if N.min() < 0:
            dec = min(dec, c.N0/-N.min())
        f = np.minimum(f, np.where(d > 0, c.mu*c.N0/np.where(d > 0, d, 1), np.inf))
    return float(f.min()), float(dec)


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
    for g in {c.vis for c in ap}:
        t.append(S @ sum(c.B().T @ (c.n*c.N0) for c in ap if c.vis == g)*DISP_VIS*1000)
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


# ---------- SOLUTIONS ----------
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
                        *portee(E, b*15, t), mu, EPS_PLA[i], vis=int(z > zm)))
    G = E/(2*(1+NU))
    kv = 2*math.pi*G*PAROI/math.log(PAROI/1.5)
    cs += [C((-20, 0, z), (1, 0, 0), Nv, kv, E*3*PAROI/PAROI, mu, 0, False) for z in (5, 21)]
    ang = math.radians((0.5, 1.0, 2.0)[i])*BRAS_ARETE*1000        # calage a l'oeil
    return cs, J, np.array([0, jeux.deux_paliers(verrou(J, mu), L_PORTEE, PAF), EPS_PLA[i]]), ang


def fermeture(E, D):
    """Anneau fendu : effort par mm de fermeture de la fente."""
    return E*(L_PORTEE*PAROI**3/12)/(3*math.pi*(D/2+PAROI/2)**3)


def cylindre(i, D=D_CART, t=2*PAROI):
    E, mu, J = E_PLA[i], MU_PLA[i], (0.10, 0.15, 0.25)[i]
    Fb = 2*SIGMA[i]*A_M5
    k_ferme = fermeture(E, D)
    assert Fb > 5*k_ferme*math.pi*J, "le collier ne se ferme pas : l'etat enveloppant n'est pas acquis"
    Fb -= k_ferme*math.pi*J
    ks = portee(E, math.pi*D*L_PORTEE/16, t)
    cs = [C((D/2*math.cos(a), D/2*math.sin(a), z), (-math.cos(a), -math.sin(a), 0), 2*Fb/16, *ks, mu, EPS_PLA[i],
            vis=z)
          for z in (-10, 20) for a in np.arange(8)*math.pi/4+math.pi/8]
    clav = jeux.angulaire((0.05, 0.10, 0.20)[i], D/2, BRAS_ARETE)
    return cs, J, np.array([0, 0, EPS_PLA[i]]), clav          # ferme partout : aucun jeu radial residuel


def vee(i):
    E, mu, J = E_PLA[i], MU_PLA[i], (0.05, 0.10, 0.20)[i]                  # jeu = goupille d'indexage seule
    F = min(2*SIGMA[i]*A_M5, 4*SIGMA[i]*240*math.cos(math.pi/4))
    ks = portee(E, 240, 2*PAROI)                                           # portee concave 12 x 20
    cs = [C((20*math.cos(a), 20*math.sin(a), z), (-math.cos(a), -math.sin(a), 0), F/(4*math.cos(math.pi/4)), *ks,
            mu, EPS_PLA[i], vis=a) for z in (-15, 25) for a in (math.pi/4, 3*math.pi/4)]
    return cs, J, np.array([0, 0, EPS_PLA[i]]), jeux.angulaire(J, 20, BRAS_ARETE)


R_BILLE, R_GOUP, L_GOUP, R_CERCLE = 5.0, 3.0, 10.0, 28.5
Z_BILLE = Z_BAS-3.0                                    # goupilles noyees dans la tete, 3 mm de lame entre plateaux
ANGLES_BILLES = (math.pi, math.pi/3, -math.pi/3)       # aucune bille du cote du moteur de broche (+x)
VIS_BILLE = 14.0                                       # deux vis M4 par bille, a +/-14 mm le long de la tangente
E_PLATEAU, LARG_ANNEAU = 10.0, 14.0


def cinematique(i):
    """Chemin d'effort : vis -> plateau en flexion sur 28 mm -> bille -> vé -> tete -> ecrou au droit de la vis."""
    E, mu = E_PLA[i], MU_AC[i]
    Re = 1/math.sqrt((1/R_BILLE)*(1/R_BILLE+1/R_GOUP))
    ag, ar, L = 2*R_GOUP*L_GOUP, A_M5, 2*VIS_BILLE                         # goupille ; rondelle Ø15 sous bille
    c45 = math.cos(math.pi/4)
    F_flex = 4*SIGMA[i]*LARG_ANNEAU*E_PLATEAU**2/6/L                       # bille au milieu, sigma <= SIGMA
    limites = dict(hertz=hertz_N(P_HERTZ[i], Re), goupille=SIGMA[i]*ag, vis=2*SIGMA[i]*A_M4/(2*c45),
                   rondelle=SIGMA[i]*ar/(2*c45), flexion=F_flex/(2*c45))
    N = min(limites.values())
    kb = 48*E*(LARG_ANNEAU*E_PLATEAU**3/12)/L**3
    pla = PAROI/(E*ag)+PAROI/(E*ar)
    k = 1/(1/hertz_k(N, Re)+pla+1/kb)
    kt = 1/(1/(0.82*hertz_k(N, Re))+pla*2*(1+NU)+1/kb)
    cs = []
    for g, a in enumerate(ANGLES_BILLES):
        r, tg = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        for s in (-1, 1):
            cs.append(C(r*R_CERCLE+[0, 0, Z_BILLE], s*tg+[0, 0, -1], N, k, kt, mu, EPS_AC[i], vis=g))
    cinematique.limite = min(limites, key=limites.get)
    return cs, 0.0, np.zeros(3), 0.0


def aronde(i):
    E, mu, J = E_PLA[i], MU_PLA[i], (0.05, 0.10, 0.20)[i]                  # coulissement avant serrage du lardon
    G = 2*SIGMA[i]/math.sqrt(3)*math.pi*4*PAROI                            # 2 vis M4 taraudees dans 8 mm
    c60, s60 = 0.5, math.sqrt(3)/2
    Nf = G/s60
    cs = [C((s*25, 4, z), (-s*s60, -c60, 0), Nf/2, *portee(E, 9*25, 2*PAROI), mu, EPS_PLA[i], vis=z)
          for s in (-1, 1) for z in (-10, 20)]
    cs += [C((s*16, 0, z), (0, 1, 0), 2*Nf*c60/4, *portee(E, 14*25, 2*PAROI), mu, EPS_PLA[i], vis=z)
           for s in (-1, 1) for z in (-10, 20)]
    return cs, J, np.array([0, 0, EPS_PLA[i]]), 0.0


X_VIS, Y_VIS, Y_GOUP = 20.0, 27.0, 30.0       # vis M4 au droit des portees ; goupilles Ø5 en (0, +/-30)


def bride(i):
    E, mu, J = E_PLA[i], MU_PLA[i], (0.02, 0.05, 0.10)[i]                  # goupille Ø5 dans bague ou trou repris
    cs = [C((x, y, Z_BAS), (0, 0, -1), SIGMA[i]*A_M4, *portee(E, 200, 2*PAROI), mu, EPS_PLA[i], vis=(x, y))
          for x in (-X_VIS, X_VIS) for y in (-Y_VIS, Y_VIS)]
    e = jeux.demi(J)
    return cs, J, np.array([e, e, 0]), jeux.angulaire(J, Y_GOUP, BRAS_ARETE)


# ---------- GARDES : volumes nouveaux dans le repere de tete (x0, x1, y0, y1, z0, z1) ----------
MOTEUR = dict(x=52.0, r=21.0, z=(-30.0, 37.0), recul=2.7)     # cad/l10 (775) ; recul = tension de courroie, bord a 28,3
POULIE_BO = dict(y=(37.0, 47.5), r=27.4)                      # poulie de tete r 26 + courroie, axe y
PASSAGE = 20.15
GARDE_MIN, VOILE_MIN = 1.0, 2.0


def volumes():
    v = {"TPO-1": [(-13, 13, -48, -28, -25, 35)],
         "TPO-2": [(-31.5, 31.5, -36, -14, -25, 35)],
         "TPO-4": [(-30, 30, -61, -28, -25, 35)],
         "TPO-5": [(-27, 27, -36, 36, -33, -17)]}
    b = []
    for a in ANGLES_BILLES:                                    # un pave par vé, un par vis (rondelle Ø12)
        r, t = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        p = [r*u+t*w for u in (R_CERCLE-L_GOUP/2-VOILE_MIN, R_CERCLE+L_GOUP/2+VOILE_MIN)
             for w in (-10.7, 10.7)]
        q = np.array(p)
        b.append((q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), min(q[:, 1].max(), 36.0), Z_BILLE-13, -11))
        for w in (-VIS_BILLE, VIS_BILLE):
            x, y = r*R_CERCLE+t*w
            b.append((x-6, x+6, y-6, y+6, Z_BILLE-17, Z_BILLE-13))
    return {**v, "TPO-3": b}


def gardes():
    """Garde plane (mm) au moteur 775 recule et a la poulie Bo ; inf si les hauteurs ne se recouvrent pas."""
    out = {}
    for n, bs in volumes().items():
        gm = gp = math.inf
        for x0, x1, y0, y1, z0, z1 in bs:
            if z1 > MOTEUR["z"][0]-GARDE_MIN and z0 < MOTEUR["z"][1]+GARDE_MIN:
                cx = MOTEUR["x"]-MOTEUR["recul"]
                gm = min(gm, math.hypot(cx-min(max(cx, x0), x1), min(max(0, y0), y1))-MOTEUR["r"])
            dx, dz = max(x0, -x1, 0), max(z0, -z1, 0)
            dy = max(POULIE_BO["y"][0]-y1, y0-POULIE_BO["y"][1], 0)
            gp = min(gp, math.hypot(max(math.hypot(dx, dz)-POULIE_BO["r"], 0), dy))
        out[n] = (gm, gp)
    return out


def voiles():
    """Matiere (mm) entre le passage R20,15 et les percages des platines."""
    return {"TPO-5 goupille/passage": Y_GOUP-2.5-PASSAGE, "TPO-5 goupille/bord": 36-Y_GOUP-2.5,
            "TPO-5 vis/passage": math.hypot(X_VIS, Y_VIS)-2.25-PASSAGE, "TPO-5 vis/bord x": 27-X_VIS-2.25,
            "TPO-3 goupille/passage": math.hypot(R_CERCLE-L_GOUP/2, (R_BILLE+R_GOUP)*math.sqrt(.5)-R_GOUP)-PASSAGE,
            "TPO-3 vis/goupille": VIS_BILLE-2.25-(R_BILLE+R_GOUP)*math.sqrt(.5)-R_GOUP,
            "TPO-3 vis/passage": math.hypot(R_CERCLE, VIS_BILLE)-2.25-PASSAGE}


DECALAGE = 45.0                       # entraxe broche / porte-outil : 20 + 20 + 5 de cloison
ALPHA_PLA = 70e-6                     # 1/K, HYPOTHESE
DT = (2.0, 5.0, 10.0)


SOL = {   # une fonction rend (portees, jeu total, erreur de jeu (x, y, z) sur l'axe, erreur angulaire en y a l'arete)
    # id : (fonction, bec, surcote de fluage : longueur serree, aire, section vis)
    "TPO-0": (l10, (BRAS_MOMENT, 0, BEC), (PAROI, math.pi*3*PAROI/math.sqrt(3), None)),
    "TPO-1": (cylindre, (BRAS_MOMENT, 0, BEC), (2*PAROI, A_M5, 14.2)),
    "TPO-2": (vee, (BRAS_MOMENT, 0, BEC), (2*PAROI, A_M5, 14.2)),
    "TPO-3": (cinematique, (BRAS_MOMENT, 0, BEC),
              (2*PAROI, A_M4, 8.78, 2*(2*VIS_BILLE)**3/(48*LARG_ANNEAU*E_PLATEAU**3/12))),
    "TPO-4": (aronde, (BRAS_MOMENT, -25.0, BEC), (PAROI, math.pi*4*PAROI/math.sqrt(3), 8.78)),
    "TPO-5": (bride, (BRAS_MOMENT, 0, BEC), (2*PAROI, A_M4, 8.78)),
    "TPO-6": (bride, (DECALAGE/2+BRAS_MOMENT, 0, BEC), (2*PAROI, A_M4, 8.78)),
    "TPO-7": (lambda i: cylindre(i, 52.0, PAROI), (BRAS_MOMENT, 0, BEC), (2*PAROI, A_M5, 14.2)),
}


def fluage(i, L, A, As, flex=0.0):
    """Fraction de precharge restante a allongement impose : vis elastique + empilage PLA qui se ramollit.
    Rend aussi la souplesse (um/N) de rondelles elastiques a ajouter pour garder 80 %."""
    if As is None:                                    # vis pointeau : aucune souplesse metallique utile
        sb = 0.0
    else:
        sb = (L+5)/(200000*As)
    geo = L/A+flex                                    # flex : flexion de plateau, 1/mm, meme module
    s0, st = geo/E0_FLUAGE[i], geo/E170
    st = max(st, s0)
    return (sb+s0)/(sb+st), max(0.0, (0.8*(sb+st)-(sb+s0))/0.2)*1000


def analyse(nom, i):
    f, bec, fl = SOL[nom]
    cs, J, ej, ang = f(i)
    Fr, dec = retenue(cs, np.array(bec))
    Cb = souplesse(cs, np.array(bec))
    e = repose_portees(cs, np.array((0, bec[1], BEC)), i == 2)
    if nom == "TPO-6":                                # rien n'est demonte ; reste la derive entre les deux becs
        ang = 0.0
        J, e, ej = 0.0, np.zeros(3), np.array([ALPHA_PLA*DECALAGE*DT[i]*1000, 0, 0])
    reste, cs80 = fluage(i, *fl)
    N = sum(c.mu*c.N0 for c in cs)                    # glissement d'ensemble, prudent pour les vees
    rm = {"TPO-3": R_CERCLE, "TPO-4": 16.0, "TPO-5": math.hypot(X_VIS, Y_VIS), "TPO-6": math.hypot(X_VIS, Y_VIS),
          "TPO-7": 26.0}.get(nom, 20.0)
    return dict(ang=ang, F=Fr, dec=dec, k=1/np.linalg.eigvalsh(Cb).max()/1000, k3=1/np.diag(Cb)/1000, J=J, e=e+ej, reste=reste,
                cs80=cs80, axial=N, couple=N*rm/1000, N0=max(c.N0 for c in cs))


# ---------- PERCAGE ----------
def poussee(D, f, mat, i):
    return effort_percage(D, f, mat, i)["poussee_N"]


def fleche(F, d, L, E):
    return 1000*F*L**3/(3*E*math.pi*d**4/64)


AME = 0.8                                             # ame de fraise / diametre : HYPOTHESE


def fleche_fraise(F, d, L):
    return fleche(F, AME*d, L, 600000)


def ap_max(F, fz, mat):                               # rainure, une dent en prise, h max = fz
    return F/(kc(fz, mat)*fz)


def helice(F, D, d, prof, fz, mat, n=10000, z=2):
    """Interpolation : (ap, tours, minutes, fleche um). n et z : hypotheses de calcul de duree, pas une procedure."""
    ap = ap_max(F, fz, mat)
    t = prof/ap
    return ap, t, t*math.pi*(D-d)/(fz*z*n), fleche_fraise(F, d, prof+2)


# ---------- AUTOTESTS ----------
def autotest():
    jeux.autotest(); interfaces.controle()
    p = lambda a, b, r=0.02: abs(a-b) <= r*abs(b)
    assert p(fleche(5, 4, 28, 200000), 14.6, .01)     # L4, barre acier rapide
    # bride symetrique : souplesse fermee (translation + rotation des quatre portees)
    k, t = portee(2300, 200, 16)
    cs = bride(1)[0]
    a = -BEC+Z_BAS
    kr = 4*k*X_VIS**2
    assert p(souplesse(cs, np.array([0, 0, BEC]))[0, 0], 1/(4*t)+a*a/kr, 1e-6)
    # decollement : N0 = F.a/(4*X_VIS)
    global DIRS
    garde, DIRS = DIRS, np.array([[1.0, 0, 0]])
    assert p(retenue(cs, np.array([0, 0, BEC]))[1], cs[0].N0*4*X_VIS/a, 1e-3)
    DIRS = garde
    # precharges equilibrees : la resultante des appuis de l'aronde et du collier est nulle
    for f in (aronde, cylindre):
        assert np.linalg.norm(sum(q.n*q.N0 for q in f(1)[0])) < 1e-6
    for i in range(3):                                # L10 : appuis et vis s'equilibrent
        cs = l10(i)[0]
        assert abs(sum(q.n[0]*q.N0 for q in cs)) < 0.05*cs[-1].N0
        assert abs(sum(q.r[2]*q.n[0]*q.N0 for q in cs)) < 0.1*13*2*cs[-1].N0
    for n, (gm, gp) in gardes().items():
        assert min(gm, gp) >= GARDE_MIN-1e-9, f"{n} : garde moteur {gm:.1f}, poulie {gp:.1f}"
    for n, e in voiles().items():
        assert e >= VOILE_MIN, f"{n} : voile {e:.2f} mm"
    # mutation : les platines de la premiere version doivent echouer
    vieux = volumes
    globals()["volumes"] = lambda: {"vieux": [(-33, 33, -33, 33, -33, -17)]}
    assert gardes()["vieux"][0] < 0
    globals()["volumes"] = vieux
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
 "TPO-1": ("Collier fendu Ø40 et clavette", "56x76x60", "oui", "sans objet", "vis M5, rondelles larges, goupille Ø4",
           "vis M5 ; goupilles", "tête fendue FDM", "par le bas ; 2 vis M5 ; clavette",
           "suppose que le collier enveloppe la cartouche ; dos de tête rigide non modélisé"),
 "TPO-2": ("Cartouche Ø40 sur quatre portées en V, bride et goupille d'indexage", "56x80x60", "oui", "sans objet",
           "vis M5, rondelles larges, goupille Ø4", "vis M5 ; goupilles", "V et bride FDM sans support",
           "bride frontale ; 2 vis M5 ; plaquer sur la goupille", "portées en PLA : débris, usure et fluage"),
 "TPO-3": ("Trois billes sur trois vés de goupilles, serrage axial", "68x75x34 (aucune bille côté moteur)", "partielle",
           "billes et goupilles trempées : pression de contact", "billes Ø10, goupilles Ø6x10, vis M4, rondelles élastiques",
           "billes ; goupilles ; vis M4", "plateaux FDM, goupilles collées au gabarit", "6 vis M4 (deux par bille) ; position unique",
           "précharge plafonnée par la pression bille/goupille : glissement précoce"),
 "TPO-4": ("Queue d'aronde verticale à lardon", "60x33x60 en façade", "oui", "sans objet", "vis M4, lardon acier",
           "vis M4 ; plat acier", "flancs FDM à reprendre à la lime", "par le haut ou le bas ; 2 vis ; butée",
           "bec déporté devant le plan ; retenue verticale par frottement"),
 "TPO-5": ("Bride plane, deux goupilles Ø5, quatre M4", "54x72x16", "oui", "sans objet",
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


def apres(r):
    """Retenue pessimiste apres fluage (N), sans puis avec rondelles elastiques gardant 80 % de la precharge."""
    return r[2]["F"]*r[2]["reste"], r[2]["F"]*max(0.8, r[2]["reste"])


def regimes(r):
    """(origine refaite, origine conservee) : memes seuils pour toutes les solutions, L10 comprise."""
    F, F80 = apres(r)
    seuil = MARGE_MIN*H.EFFORT_FINITION
    if r[1]["k"] < RAIDEUR_MIN or F80 < H.EFFORT_FINITION:
        a = "FAIL"
    else:
        a = "PASS" if F >= seuil else "PASS si rondelles" if F80 >= seuil else "RESERVE"
    e = [max(q["e"]) for q in r]
    # LIMITE : central a +/-10 % du seuil, ecart sans signification devant l'incertitude des entrees
    c = ("FAIL" if a == "FAIL" or e[1] > 1.1*REPOSE_MAX else "LIMITE" if e[1] >= 0.9*REPOSE_MAX else "PASS central")
    if c != "FAIL" and max(e) > REPOSE_MAX:
        c += ", FAIL pessimiste"
    return a, c


def statuts(R):
    s = {}
    for n, r in R.items():
        F, F80 = apres(r)
        a, c = regimes(r)
        t = f"{F:.1f} N au pire après fluage ({F80:.1f} N si 80 % gardés), marge {F/5:.2f} à 5 N ; origine refaite : {a} ; conservée : {c}"
        if n == "TPO-7":
            s[n] = ("BLOCKED", "diamètre, masse, faux-rond et vendeur de la broche ; "+t)
        elif n == "TPO-6":
            x = interfaces.v("commun", "course_x")[1]
            s[n] = ("BLOCKED", f"course X : {49+DECALAGE:.0f} mm demandés pour {x:.0f} ; place du 775 à trouver ; "+t)
        else:
            s[n] = ("ECARTEE" if a == "FAIL" else "CANDIDATE", t)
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
                    "INCONNU", t[6], t[7], t[8], S[n][0], f"calcul modele.py : {S[n][1]} ; precharge max par portee {r[1]['N0']:.0f} N, premier glissement {r[1]['F']:.0f} N, décollement {r[1]['dec']:.0f} N (central)"])
    return out.getvalue()


def main():
    autotest()
    R = {n: [analyse(n, i) for i in range(3)] for n in SOL}
    print("\n1. RETENUE au bec, pire direction, N (optimiste central pessimiste) ; 10 et 20 N : sensibilite")
    for n, r in R.items():
        F, F80 = apres(r)
        print(f"{n} glissement " + " ".join(f"{q['F']:.1f}" for q in r) + " | decollement "
              + " ".join(f"{q['dec']:.0f}" for q in r) + " | reste " + " ".join(f"{q['reste']:.2f}" for q in r)
              + f" | pess apres fluage {F:.1f} (80 % : {F80:.1f}) decol {r[2]['dec']*r[2]['reste']:.0f} | marges "
              + " / ".join(f"{F/e:.1f}" for e in EFFORTS) + f" | ensemble {r[2]['axial']:.0f} N {r[2]['couple']:.2f} N.m"
              f" | N0 {r[1]['N0']:.0f} | regimes {regimes(r)}")
    limites = []
    for i in range(3):
        cinematique(i); limites.append(cinematique.limite)
    print("   precharge TPO-3 limitee par :", limites, "; fermeture du collier (N) :",
          [round(fermeture(E_PLA[i], 40)*math.pi*J) for i, J in enumerate((.10, .15, .25))], "contre",
          [round(2*SIGMA[i]*A_M5) for i in range(3)])
    print("\n2. REPOSE au bec (um, demi-largeur) x y z ; 3. RAIDEUR pire direction puis x y z (N/um) ; fleche a 5 N")
    for n, r in R.items():
        print(n, *("(" + " ".join(f"{v:.0f}" for v in q["e"]) + ")" for q in r), f"| angle, arete a {BRAS_ARETE:.0f} mm : +{r[1]['ang']:.0f} en y | k pire",
              *(f"{q['k']:.2f}" for q in r), "| xyz", " ".join(f"{v:.1f}" for v in r[1]["k3"]),
              f"| 5 N : {5/r[1]['k']:.1f} um (pess {5/r[2]['k']:.0f})", f"| rondelles pour 80 % : {r[1]['cs80']:.2f} um/N")
    a, b = analyse("TPO-0", 1), l10(1, alu=True)
    print(f"   L10 a porte-outil aluminium comme dessine : raideur {1/np.linalg.eigvalsh(souplesse(b[0], np.array((8, 0, BEC)))).max()/1000:.2f}"
          f" contre {a['k']:.2f} N/um en PLA")
    print("\n4. SENSIBILITE (cas central) : porte-a-faux bec / plan d'interface, bride et cinematique")
    for n in ("TPO-3", "TPO-5"):
        for h in (25, 40, 55, 70):
            cs = SOL[n][0](1)[0]; q = np.array((8.0, 0, (Z_BILLE if n == "TPO-3" else Z_BAS)-h))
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
          f"{5/fleche(5, 4, 28, 600000):.2f} ; fraise carbure Ø6 sortie 30 {5/fleche_fraise(5, 6, 30):.1f}")
    for n, nom in (("TPO-5", "goupilles plaquees toujours du meme cote"),):
        print(f"   {n}, {nom} : repose centrale {max(repose_portees(SOL[n][0](1)[0], np.array((0, 0, BEC)), False)):.0f} um")
    print("   un parametre a la fois au pessimiste, les autres centraux : retenue (N, avant fluage) / repose (um)")
    for g in ("E_PLA", "SIGMA", "P_HERTZ", "MU_PLA", "MU_AC", "EPS_PLA", "EPS_AC"):
        garde = globals()[g]
        globals()[g] = (garde[0], garde[2], garde[2])
        q = {n: analyse(n, 1) for n in ("TPO-1", "TPO-2", "TPO-3", "TPO-5")}
        globals()[g] = garde
        print(f"   {g:8}" + " | ".join(f"{n} {a['F']:.0f} / {max(a['e']):.0f}" for n, a in q.items()))

    print("\n5. ORIENTATION Bo : jeux de hypotheses.py (favorable, central, defavorable), um au bec")
    y1, y2 = interfaces.v("tete", "bo_paliers_porte_a_faux"); d = interfaces.v("tete", "bo_demi_entraxe_berceau")
    Jr, Ja = H.JEU["roulement_radial"], [H.axial("r6806", i) for i in range(3)]
    for h in (80.0, 25.0):
        for nom, x, L in (("porte-a-faux", [jeux.deux_paliers(J, y2-y1, y1) for J in Jr], y2-y1),
                          ("opposes", [jeux.demi(J) for J in Jr], 2*d)):
            bas = [1000*J/L*h for J in Jr]
            print(f"   bec a {h:.0f} mm, {nom} : x,z {[round(v, 1) for v in x]}  y basculement {[round(v, 1) for v in bas]}"
                  f"  y axial {[round(jeux.demi(v), 1) for v in Ja]}")
        print(f"   bec a {h:.0f} mm : jeu de courroie {H.JEU['courroie_primitif']} a r = 26 -> "
              f"{[round(jeux.angulaire(J, 26, h)) for J in H.JEU['courroie_primitif']]} um ; frein = coupe + balourd {BALOURD_BO} N.m : "
              + " / ".join(f"{F*h/1000+BALOURD_BO:.2f}" for F in EFFORTS) + " N.m")
    print(f"   broche L10, paliers a +21 et -31 : {[round(jeux.deux_paliers(J, 52, 49), 1) for J in Jr]} um a la fraise")
    print("   gardes planes moteur 775 / poulie Bo (mm) :", {n: tuple(round(v, 1) for v in g) for n, g in gardes().items()})
    print("   voiles (mm) :", {n: round(v, 1) for n, v in voiles().items()})

    print("\n6. HAUTEUR DE POINTE : erreur au rayon (um) = sqrt(r2+h2)-r")
    for h in (0.05, 0.1, 0.2, 0.3):
        print(f"   h {h:.2f} : " + ", ".join(f"r {r:g} -> {1000*(math.hypot(r, h)-r):.1f}" for r in (3, 4, 12.5, 15))
              + f" ; teton au dressage Ø{2*h:.2f}")

    print("\n7. PERCAGE en plein : poussee (N) bas / central / haut")
    for m in KC:
        for D in (0.5, 1, 1.5, 2, 2.5, 3, 4, 6, 8):
            print(f"   {m} Ø{D:<4g}" + " | ".join(f"f {f} : " + " / ".join(f"{poussee(D, f, m, c):.1f}" for c in range(3))
                                                for f in (0.005, 0.01, 0.02)))
        for F in EFFORTS:
            print(f"   {m} diametre maximal a {F:.0f} N : " + " | ".join(
                f"f {f} : " + " / ".join(f"{diametre_max(F, f, m, c):.2f}" for c in (2, 1, 0)) for f in (0.005, 0.01, 0.02)))
    print("   avance qu'il faudrait pour Ø1,5 a 5 N (coef. L4) :", ", ".join(
        f"{m} {0.01*(5/poussee(1.5, .01, m, 1))**(1/(1-KC[m][1])):.4f} mm/tr" for m in KC))
    pas = diametre_max(5, .005, "laiton", 1)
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
