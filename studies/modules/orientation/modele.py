#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Orientation de Bp, Bo et C : precision d'orientation et tenue sous charge, calculees SEPAREMENT.
  python3 -B modele.py        tableaux, controles, comparaison a solutions.csv (code 1 au moindre ecart)
  python3 -B modele.py --csv  reecrit solutions.csv
Calcul sur HYPOTHESES, aucune mesure. mm, N, N.m, deg, um. Triplets = (favorable, central, defavorable) ; sauf mention,
erreurs en demi-largeur. Une raideur d'axe K est en N.m/rad ; au point de coupe k = K/d^2 (N/um, d en mm)."""
import csv
import importlib.util
import io
import math
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
GT = ICI.parent/"guidages-transmissions"
sys.path[:0] = [str(ICI), str(GT), str(ICI.parents[1]/"conventions"), str(ICI.parents[2]/"cad"/"modules")]
_s = importlib.util.spec_from_file_location("guidages_modele", GT/"modele.py")
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)      # console, courroie, moteur : memes fonctions
import geometrie as G               # noqa: E402
import hypotheses as H              # noqa: E402
import interfaces as I              # noqa: E402
import jeux                         # noqa: E402
import volumes as V                 # noqa: E402

rad, deg = math.radians, math.degrees
trois = lambda f: tuple(f(i) for i in range(3))
F = H.EFFORT_FINITION                          # E  5 N
MU, MARGE = H.FREIN["mu"], H.FREIN["marge"]    # H  communs
E_PLA = T.E_PLA[::-1]                          # H  favorable 3500, central 2300, defavorable 700
TOL = 0.3                                      # E  deg, ADR-004
ALLOC, POSTE = 5.0, 50.0                       # H  um : part d'un module ; demi-tolerance de position TOUTE la machine
# ---------------------------------------------------------------- axes
FACE, RP = I.v("porte_piece", "face_finie_z"), I.v("commun", "piece_d")/2
BRAS = dict(Bp=FACE, Bo=I.v("porte_outil", "pointe_sous_bo"), C=RP)
BRAS_COUPLE = dict(Bp=math.hypot(FACE, RP), Bo=BRAS["Bo"], C=RP)       # arete de la face : plus grand bras de la coupe
COURSE = {a: I.v("commun", a.lower()) for a in ("Bp", "Bo")}
BALOURD = {l["axe"]: {k: float(x) for k, x in l.items() if k != "axe"} for l in csv.DictReader((ICI/"balourd.csv").open())}
# ---------------------------------------------------------------- interface commune (proposition)
R_DISQUE, R_UTILE = V.RD, 35.0                 # disque Ø80 ; centre de la piste de frein ET des encoches
EP_DISQUE, PAS_ENCOCHE, N_ENCOCHES = 8.0, 15.0, 7
BILLE, V_DEMI = 6.0, 30.0                      # mm ; demi-angle de l'encoche en V radiale
LAME = dict(L=40.0, b=20.0, t=0.3)             # acier a ressort, dans le sens TANGENTIEL
F_DOIGT = 40.0                                 # H  N, ressort du doigt
PATIN = 20.0                                   # mm, longueur tangentielle d'une garniture
# ---------------------------------------------------------------- entrees d'erreur, toutes H
MOTEUR_DEG = (0.05, 0.15, 0.20)                # deg a l'arbre moteur : 5 % d'un pas de 1,8 deg + quantification 1/16
IMPRESSION = (0.05, 0.10, 0.20)                # mm, position d'une encoche imprimee, demi-largeur
J_GUIDE = (0.01, 0.02, 0.05)                   # mm total, doigt coulissant dans sa douille
J_TROU = (0.02, 0.05, 0.10)                    # mm total, goupille cylindrique dans un trou imprime alese (= B2 de guidages)
DECENTRE, FOND = (0.05, 0.10, 0.20), (0.002, 0.005, 0.010)  # mm : defaut radial d'un trou conique ; cone non descendu a fond
J_ETRIER = (0.05, 0.10, 0.20)                  # mm total, etrier ou patin coulissant
COMPARATEUR = (5.0, 10.0, 20.0)                # um sur une base de 80 mm : angle mesure au comparateur
CAPTEUR = (0.1, 0.3, 0.8)                      # deg, capteur magnetique monte sans etalonnage
J_VIS = (0.05, 0.10, 0.20)                     # mm total, vis sans fin module 1, R25 (= B4 de guidages)
PLANET = dict(i=20, jeu=(10., 20., 40.), K=(2000., 1000., 500.))       # arcmin total ; N.m/rad ; aucune fiche
ONDE = dict(i=50, jeu=(0.5, 1., 3.), K=(5000., 3500., 2000.))          # reducteur a onde de deformation ; aucune fiche
FROTT = (0.01, 0.03, 0.08)                     # N.m, frottement de l'axe (roulements, joints, cables)
DETENTE = (0.03, 0.02, 0.01)                   # N.m, couple moteur non alimente (favorable = grand)
MOTEUR_NM = 0.4                                # H  comme T


# ---------------------------------------------------------------- outils
def um(axe, angle_deg):
    return 1000*BRAS[axe]*rad(angle_deg)


def en_deg(axe, x_um):
    return deg(x_um/1000/BRAS[axe])


def angle_jeu(J, r):
    """Jeu total J (mm) au rayon r -> demi-angle (deg)."""
    return deg(jeux.demi(J)/1000/r)


def balourd(axe, a):
    """Couple de pesanteur signe (N.m) a l'angle a (deg)."""
    if axe == "C":
        return 0.0
    b = BALOURD[axe]
    return b["poids_N"]*(b["xg_mm"]*math.cos(rad(a))+b["zg_mm"]*math.sin(rad(a)))/1000


def balourd_max(axe):
    return 0.0 if axe == "C" else max(abs(balourd(axe, a)) for a in np.linspace(*COURSE[axe], 361))


def coupe(axe):
    return F*BRAS_COUPLE[axe]/1000


def couple(axe):
    return coupe(axe)+balourd_max(axe)


def k_point(axe, K):
    return K/BRAS[axe]**2


def K_tourillon(axe, E):
    """Torsion du tourillon Ø29 entre le disque et le berceau (Bp). Bo : disque visse sur la tete, hors du chemin. C : non compte."""
    if axe != "Bp":
        return math.inf
    return E/2.7*math.pi*29**4/32/36.0/1000               # 36 mm : de y = -83 a -47 (CAO L10)


def en_serie(*K):
    return 1/sum(1/x for x in K)


def K_console(E):
    return T.console(E, **T.BRIDE)*R_UTILE**2


def K_lames(n):
    return n*T.E_ACIER*LAME["b"]*LAME["t"]/LAME["L"]/1000*R_UTILE**2


def K_contact(E, n=1):
    return n*E*10/1000*R_UTILE**2                          # matage k = E.appui, ordre de grandeur, comme guidages


def K_courroie(axe, i):
    (R, r, c), _ = T.COURROIES[axe]
    z1, z2, L = T.COURROIES[axe][1]
    R, r, c = G.rayon(z1), G.rayon(z2), G.entraxe(L, z1, z2)
    brin = math.sqrt(c*c-(R-r)**2)
    kc = 2*T.EA[2-i]/brin*R*R/1000
    return en_serie(T.KT_MOTEUR*(R/r)**2, kc), R, R/r


def cone_decale(dr, eps):
    """Debattement tangentiel (mm, demi) d'un cone appuye d'un cote dans un trou conique decentre de dr radialement,
    quand il manque eps au rayon pour le fond de course : deux cercles tangents interieurement."""
    return math.sqrt((dr+eps)**2-dr**2)


def doigt(axe, mu=MU, demi=V_DEMI, Fr=F_DOIGT):
    """(marge a l'ejection, couple de rappel en N.m) d'une bille poussee par Fr dans un V de demi-angle `demi`."""
    phi = math.atan(mu); t = rad(demi)
    chasse = couple(axe)*1000/R_UTILE*math.tan(max(t-phi, 1e-9))
    return Fr/chasse, Fr/math.tan(t+phi)*R_UTILE/1000


def serrage(axe, r=R_UTILE, mu=MU, marge=MARGE):
    return marge*couple(axe)*1000/(mu*2*r)


# ---------------------------------------------------------------- solutions
def solutions(axe):
    """Chaque ligne : fixe = defaut constant a un angle donne (se mesure et se corrige), var = change d'une pose a l'autre,
    en deg (None = INCONNU) ; K en N.m/rad (None = INCONNU) ; mode ; positif = tient sans frottement."""
    S = []

    def aj(id, mode, principe, fixe, var, K, libre, tient):
        kt = trois(lambda i: K_tourillon(axe, E_PLA[i]))
        S.append(dict(id=id, mode=mode, principe=principe, fixe=fixe, var=var, libre=libre, tient=tient,
                      K=K and trois(lambda i: en_serie(K[i], kt[i]))))
    Kc = trois(lambda i: K_courroie(axe, i)[0]); R, rap = K_courroie(axe, 1)[1:]
    mot = trois(lambda i: MOTEUR_DEG[i]/rap)
    aj("K1", "continu", "courroie GT2, moteur alimente", mot, trois(lambda i: angle_jeu(T.JEU_C[i], R)), Kc, "oui", "moteur")
    aj("K2", "continu", "K1 + rappel constant (ressort) qui plaque la courroie", mot, trois(lambda i: deg(FROTT[i]/Kc[i])), Kc, "oui", "moteur")
    if axe != "C":
        Kv = trois(lambda i: T.console(E_PLA[i], 20, 20, 30)*25.0**2)
        aj("K3", "continu", "vis sans fin module 1, R25, 50:1", trois(lambda i: MOTEUR_DEG[i]/50), trois(lambda i: angle_jeu(J_VIS[i], 25.0)), Kv, "oui", "frottement du filet")
        for id, nom, q in (("K4", "reducteur planetaire 20:1 en prise directe", PLANET), ("K5", "reducteur a onde de deformation 50:1", ONDE)):
            aj(id, "continu", nom, trois(lambda i: MOTEUR_DEG[i]/q["i"]), trois(lambda i: q["jeu"][i]/120),
               trois(lambda i: en_serie(q["K"][i], T.KT_MOTEUR*q["i"]**2)), "oui", "moteur")
        K6 = trois(lambda i: T.console(E_PLA[i], **T.BRIDE)*R_DISQUE**2)
        K6 = trois(lambda i: en_serie(K6[i], E_PLA[i]*10/1000*R_DISQUE**2))
        aj("K6", "continu", "denture module 1 sur le disque commun (80 dents), vis tangente, rappel constant",
           trois(lambda i: deg(IMPRESSION[i]/R_DISQUE)), None, K6, "oui", "frottement du filet")
    Kf = trois(lambda i: en_serie(K_console(E_PLA[i]), K_lames(2)))
    aj("V1", "angle libre", "frein : pince coulissante sur le disque", mot, trois(lambda i: angle_jeu(T.JEU_C[i], R)+angle_jeu(J_ETRIER[i], R_UTILE)),
       trois(lambda i: K_console(E_PLA[i])), "oui, puis remesurer", "frottement")
    aj("V2", "angle libre", "frein : deux garnitures sur lames tangentielles", mot, None, Kf, "oui, puis remesurer", "frottement")
    aj("V3", "angle libre", "collier fendu sur tourillon Ø30, patte coulissante", mot, trois(lambda i: angle_jeu(T.JEU_C[i], R)+angle_jeu(J_ETRIER[i], 15.0)),
       trois(lambda i: T.console(E_PLA[i], **T.BRIDE)*15.0**2), "oui, puis remesurer", "frottement")
    div = trois(lambda i: deg(IMPRESSION[i]/R_UTILE))
    Kg = trois(lambda i: T.k_goupille(E_PLA[i])*R_UTILE**2)
    aj("I1", "indexe", "goupille cylindrique, trou imprime alese", div, trois(lambda i: angle_jeu(J_TROU[i]+J_GUIDE[i], R_UTILE)), Kg, "non", "forme")
    aj("I2", "indexe", "goupille conique dans trou conique, douille", div,
       trois(lambda i: angle_jeu(J_GUIDE[i], R_UTILE)+deg(cone_decale(DECENTRE[i], FOND[i])/R_UTILE)), Kg, "non", "forme")
    aj("I3", "indexe", "bille Ø6 dans encoche en V radiale, doigt sur lame", div, None,
       trois(lambda i: en_serie(K_console(E_PLA[i]), K_lames(1), K_contact(E_PLA[i]))), "non", "forme, ressort")
    aj("I4", "indexe", "denture frontale (Hirth) imprimee, 24 dents", div, None, None, "non", "forme, ressort")
    aj("I5", "indexe", "3 billes sur 24 goupilles acier radiales", div, None, None, "non", "forme, ressort")
    aj("I6", "indexe", "denture frontale du commerce", None, None, None, "non", "forme, ressort")
    return S


def fmt(t, n=3):
    return "INCONNU" if t is None else " / ".join(f"{x:.{n}g}" for x in t)


def total(s):
    """Angle non mesure : defaut fixe + variable, pire cas ; None si l'un est inconnu."""
    return None if s["fixe"] is None or s["var"] is None else trois(lambda i: s["fixe"][i]+s["var"][i])


def avis(t, seuil):
    if t is None:
        return "BLOCKED"
    return "PASS" if t[2] <= seuil else "FAIL" if t[1] > seuil else "FAIL au defavorable"


# ---------------------------------------------------------------- cinematique
def Ry(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def Rz(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


ZP, ZO, LO = I.v("porte_piece", "bp_z"), I.v("tete", "bo_z"), BRAS["Bo"]
DP, DO = np.array([[0, 0, 1.], [0, 0, 0], [-1, 0, 0]]), np.array([[0, -1., 0], [1, 0, 0], [0, 0, 0]])   # generateurs de y et z


def direct(q):
    """q = x, y, z (mm), Bp, Bo, C (rad) -> pointe et axe outil dans le repere piece."""
    x, y, z, bp, bo, c = q
    r = np.array([-x, y, ZO+z-ZP])+Ry(bo) @ [0, 0, -LO]
    M = Rz(-c) @ Ry(-bp)
    return M @ r, M @ Ry(bo) @ [0, 0, 1.0]


def jacobien(q):
    """6 x 6 : mm et rad d'axe outil, par mm et par rad. Colonnes x, y, z, Bp, Bo, C."""
    bo = q[4]
    M = Rz(-q[5]) @ Ry(-q[3]); p, a = direct(q)
    J = np.zeros((6, 6))
    J[:3, 0], J[:3, 1], J[:3, 2] = -M[:, 0], M[:, 1], M[:, 2]
    J[:3, 3], J[3:, 3] = -M @ DP @ (M.T @ p), -M @ DP @ (M.T @ a)
    J[:3, 4], J[3:, 4] = M @ DP @ Ry(bo) @ [0, 0, -LO], M @ DP @ Ry(bo) @ [0, 0, 1.0]
    J[:3, 5], J[3:, 5] = -DO @ p, -DO @ a
    return J


def valeurs(q, L=25.0):
    """Valeurs singulieres, axes en mm et en L.rad, orientation en L.rad (L = 25 mm, bras de la piece)."""
    D = np.diag([1, 1, 1, L, L, L])
    return np.linalg.svd(D @ jacobien(q) @ np.linalg.inv(D), compute_uv=False)


def pose(bp, bo, c=0.0, p=(10.0, 5.0, 20.0)):
    """Axes amenant la pointe au point p de la piece, angles en deg."""
    bp, bo, c = map(rad, (bp, bo, c))
    r = Ry(bp) @ Rz(c) @ np.array(p); t = Ry(bo) @ [0, 0, -LO]
    return np.array([t[0]-r[0], r[1]-t[1], r[2]-t[2]+ZP-ZO, bp, bo, c])


def vitesse_c(eps, w):
    """Vitesse maximale de C (deg/s) quand l'axe outil passe a eps (deg) de l'axe C, orientation parcourue a w (deg/s)."""
    return w/math.sin(rad(eps))


# ---------------------------------------------------------------- trajectoire : jeu qui s'inverse
def trajectoire(axe, a0, a1, i=1, rappel=0.0, K=None, J=None, n=1441):
    """Ecart crete a crete (um au point) le long de a0 -> a1 -> a0, coupe de 5 N changeant de signe 12 fois.
    Position = signe(couple).demi-jeu + couple/K : quasi statique, sans choc ni frottement."""
    Kc, R, _ = K_courroie(axe, i)
    K = K or en_serie(Kc, K_tourillon(axe, E_PLA[i])); dj = rad(angle_jeu(T.JEU_C[i] if J is None else J, R))
    s = np.linspace(0, 1, n); a = a0+(a1-a0)*(1-np.abs(2*s-1))
    m = np.array([balourd(axe, x) for x in a])+rappel+coupe(axe)*np.sign(np.sin(24*math.pi*s+1e-6))
    e = np.sign(m)*dj+m/K
    return 1000*BRAS[axe]*(e.max()-e.min()), int(np.sum(np.diff(np.sign(m)) != 0)), np.abs(m).max()


def rappel_requis(axe, marge=1.5):
    """Ressort (N.m) qui garde un seul signe au couple total sur la course ; signe du balourd dominant."""
    b = [balourd(axe, a) for a in np.linspace(*COURSE[axe], 361)]
    s = 1 if abs(max(b)) >= abs(min(b)) else -1
    oppose = max(-s*x for x in b)+coupe(axe)
    return s*marge*max(oppose, 0.0)


# ---------------------------------------------------------------- tableaux
def tableaux():
    print("CALCUL SUR HYPOTHESES, AUCUNE MESURE. favorable / central / defavorable. INCONNU n'est pas zero.\n")
    print("Couples (N.m) :", " ; ".join(f"{a} coupe {coupe(a):.3f}, balourd max {balourd_max(a):.3f}, somme {couple(a):.3f}" for a in BRAS))
    print("±0,3 deg vaut", ", ".join(f"{um(a, TOL):.0f} um ({a}, {BRAS[a]:.0f} mm)" for a in BRAS),
          "; 5 um valent", ", ".join(f"{en_deg(a, ALLOC):.4f} deg ({a})" for a in BRAS))
    print("\n(A) PRECISION D'ORIENTATION, sans charge : ou l'axe s'arrete, demi-largeur")
    for a in BRAS:
        print(f" {a}\n  id  mode        defaut fixe deg           variable deg              variable um au point     angle non mesure +-0,3 | 5 um sans remesurer")
        for s in solutions(a):
            v = s["var"] and trois(lambda i: um(a, s["var"][i]))
            print(f"  {s['id']:3s} {s['mode']:11s} {fmt(s['fixe'], 2):25s} {fmt(s['var'], 2):25s} {fmt(v):24s} {avis(total(s), TOL):20s} | {avis(v, ALLOC)}")
    print("  Mesure d'angle : comparateur sur 80 mm", fmt(trois(lambda i: deg(COMPARATEUR[i]/1000/80)), 2), "deg ; capteur magnetique non etalonne", fmt(CAPTEUR), "deg")
    print("\n(B) TENUE SOUS CHARGE, position deja prise")
    for a in BRAS:
        print(f" {a}\n  id  raideur N/um au point    fleche 5 N um             fleche balourd max um    tient par")
        for s in solutions(a):
            k = s["K"] and trois(lambda i: k_point(a, s["K"][i]))
            f5 = k and trois(lambda i: F*BRAS_COUPLE[a]/BRAS[a]/k[i])
            fb = k and trois(lambda i: balourd_max(a)*1000/BRAS[a]/k[i])
            print(f"  {s['id']:3s} {fmt(k):24s} {fmt(f5):25s} {fmt(fb):24s} {s['tient']}")
        if a == "Bp":
            print("  tourillon Ø29 seul (inclus) :", fmt(trois(lambda i: k_point(a, K_tourillon(a, E_PLA[i])))), "N/um")
    print("\n  Glissement du frein (mu 0,15, marge 3, r 35, deux faces) et du doigt (V 60 deg, ressort 40 N)")
    for a in BRAS:
        N = serrage(a)
        print(f"  {a} : serrage {N:.0f} N ; marge restante si le serrage perd 30/50/80 % : {fmt([MARGE*x for x in (.7, .5, .2)], 2)} ; collier r 15 : {serrage(a, 15.0):.0f} N"
              f" ; doigt : marge a l'ejection {doigt(a)[0]:.1f} (mu 0,05 : {doigt(a, 0.05)[0]:.1f}), couple de rappel {doigt(a)[1]:.2f} N.m")
    bl = balourd_max("Bp")/BRAS["Bp"]*1000
    k = trois(lambda i: k_point("Bp", K_tourillon("Bp", (E_PLA[1], 1040.0, 700.0)[i])))
    print("  Bp, balourd permanent dans le tourillon PLA : E 2300, 1040 (170 h, extrait), 700 ->", fmt([bl/x for x in k]), "um,",
          fmt([en_deg("Bp", bl/x) for x in k], 2), "deg ; la difference est du fluage")
    print(f"  Lames : flechies de 3 mm, {3*T.E_ACIER*LAME['t']*3/LAME['L']**2:.0f} N/mm2 ; raccourcissement a 0,2 mm d'approche {600*0.2**2/LAME['L']:.1f} um")
    print("\n(C) Rayon de la goupille : jeu total 0,05 mm, demi-erreur um au point")
    for a in BRAS:
        print(f"  {a} : "+" ; ".join(f"r {r} -> {jeux.angulaire(0.05, r, BRAS[a]):.0f}" for r in (15, 25, 35, 38, 48))
              + f" ; jeu total admis a r 35 pour 5 um : {2*ALLOC/1000*R_UTILE/BRAS[a]:.4f} mm")
    print("  trou conique decentre radialement : debattement tangentiel", fmt(trois(lambda i: 1000*cone_decale(DECENTRE[i], FOND[i]))), "um au doigt ; encoche radiale : 0")
    print("\n(D) Continu sous 5 N : reduction minimale pour la raideur du SEUL moteur, et jeu total admis")
    for a in ("Bp", "Bo"):
        for al in (5., 10., 20.):
            Kn = F*BRAS_COUPLE[a]/(al/BRAS[a])
            print(f"  {a} {al:4.0f} um : K >= {Kn:6.0f} N.m/rad ; reduction >= {math.sqrt(Kn/T.KT_MOTEUR):4.1f} ; jeu <= {2*60*en_deg(a, al):.2f} arcmin")
    print("\n(E) Jeu qui s'inverse en trajectoire continue (crete a crete, um au point)")
    for a, a0, a1 in (("Bp", 0, 45), ("Bo", -30, 30)):
        b = rappel_requis(a)
        t = lambda **k: trois(lambda i: trajectoire(a, a0, a1, i, **k)[0])
        print(f"  {a} {a0}..{a1} : balourd nul a {BALOURD[a]['angle_nul_deg']} deg ; courroie {fmt(t())}, {trajectoire(a, a0, a1)[1]} inversions ; "
              f"rappel {b:+.2f} N.m : {fmt(t(rappel=b))}, {trajectoire(a, a0, a1, rappel=b)[1]} inversion ; couple moteur {trajectoire(a, a0, a1, rappel=b)[2]/5:.2f} N.m sur {MOTEUR_NM}")
        s = {x["id"]: x for x in solutions(a)}["K5"]
        c = lambda s: trois(lambda i: 1000*BRAS[a]*2*(rad(s["var"][i] if s["var"] else 0)+coupe(a)/s["K"][i]))
        print(f"     hors balourd : K5 {fmt(c(s))} ; K6 avec rappel, flexion seule {fmt(c({x['id']: x for x in solutions(a)}['K6']))}")
    print("\n(F) Rang et conditionnement, longueur de reference 25 mm")
    for bp, bo in ((0, 0), (30, 30), (1, 0), (5, 0), (15, 0), (45, 0), (90, 0), (60, -30), (15, -30)):
        s = valeurs(pose(bp, bo)); r = int(np.sum(s > 1e-9*s[0]))
        print(f"  Bp {bp:3d} Bo {bo:4d} : rang {r} ; {'SINGULIER (outil parallele a C)' if r < 5 else f'sigma1/sigma5 = {s[0]/s[4]:.1f}'}")
    for w, vy in ((1.0, 10.0), (1.0, 20.0), (5.0, 20.0)):
        print(f"  orientation a {w:.0f} deg/s : C <= 480 deg/s exige un ecart >= {deg(math.asin(w/480)):.2f} deg a l'axe C ; chariots <= {vy:.0f} mm/s a r = 15 : >= {deg(math.asin(min(1, w/deg(vy/RP)))):.2f} deg")
    print("\n(G) Trou a 45 deg : repartition de l'inclinaison, erreur (um) pour 0,01 deg d'erreur sur chaque axe utilise")
    for bp, bo in ((45, 0), (30, -15), (15, -30)):
        print(f"  Bp {bp} Bo {bo} : Bp {um('Bp', .01):.1f}, Bo {um('Bo', .01) if bo else 0:.1f}, somme {um('Bp', .01)+(um('Bo', .01) if bo else 0):.1f} ; chariot x {pose(bp, bo, 0, (0, 0, 25))[0]:.1f} mm")
    print("\n(H) Hors tension")
    for a in ("Bp", "Bo"):
        ret = trois(lambda i: 5*DETENTE[i]+(FROTT[2], FROTT[1], FROTT[0])[i])
        A = np.linspace(*COURSE[a], 901); m = np.array([balourd(a, x) for x in A])
        w = np.concatenate([[0], np.cumsum((m[1:]+m[:-1])/2*np.diff(np.radians(A)))]); e = w.max()-w.min()     # travail du poids
        print(f"  {a} : retenue sans courant {fmt(ret, 2)} N.m contre balourd {balourd_max(a):.2f} -> {'BOUGE' if ret[0] < balourd_max(a) else 'incertain'} ; energie liberee au plus {e:.2f} J")
    print("  vis sans fin 1 filet, Ø16 module 1 : irreversible si mu >", f"{math.cos(rad(20))*math.tan(math.asin(1/16)):.3f}", "(hors vibrations)")


# ---------------------------------------------------------------- solutions.csv (Bo, axe le plus sensible ; Bp en preuve)
COLONNES = ("module,id,principe,jeu_total_mm_bas,jeu_total_mm_central,jeu_total_mm_haut,erreur_piece_um_bas,erreur_piece_um_central,"
            "erreur_piece_um_haut,part_variable,raideur_N_um_bas,raideur_N_um_central,raideur_N_um_haut,encombrement_mm,imprimable,"
            "non_imprimable_justifie,composants_standard,besoins_bom,cout_eur,statut_cout,fabrication,remontage,defaut_principal,statut,preuve").split(",")
STATUT = {   # composants ; defaut principal ; statut ; preuve ou manque
    "K1": ("GT2 80/16", "jeu qui s'inverse ; raideur", "ECARTEE", "comme maintien en coupe ; gardee comme positionneur commun"),
    "K2": ("GT2 80/16 ; ressort", "raideur du moteur a 5:1", "ECARTEE", "fleche a 5 N hors allocation ; utile a vide"),
    "K3": ("couple vis/roue module 1", "jeu de denture", "ECARTEE", "jeu favorable > 5 um sans rappel"),
    "K4": ("reducteur planetaire NEMA17", "jeu angulaire", "ECARTEE", "jeu favorable > 5 um sans rappel"),
    "K5": ("reducteur a onde de deformation", "raideur au bec de Bo ; cout", "BLOCKED", "fiche : jeu, raideur, moment admis, prix"),
    "K6": ("vis module 1 ; ressort de rappel", "usure, fluage et faux-rond de la denture ; jeu axial de la vis", "BLOCKED", "essai de rappel et d'usure a ecrire ; evolution du disque commun"),
    "V1": ("vis ou came ; garnitures", "decalage de l'etrier au serrage", "ECARTEE", "jeu d'etrier favorable > 5 um ; dominee par V2"),
    "V2": ("feuillard ressort 0,3 ; 2 rondelles elastiques ; came", "decalage au serrage INCONNU ; mu", "BLOCKED", "essai GT-T4"),
    "V3": ("collier fendu", "serrage 2,3 fois plus grand", "ECARTEE", "rayon 15 au lieu de 35"),
    "I1": ("goupille 6 h6", "jeu", "ECARTEE", "jeu favorable > 5 um"),
    "I2": ("goupille conique ; douille", "jeu de guidage et trou decentre", "ECARTEE", "favorable > 5 um ; remplacee par I3"),
    "I3": ("bille 6 ; feuillard ressort 0,3 ; ressort 40 N", "repetabilite INCONNUE ; matage du V", "BLOCKED", "essai GT-T5"),
    "I4": ("AUCUN", "etat des flancs imprimes ; recul axial", "BLOCKED", "essai GT-T5"),
    "I5": ("24 goupilles acier ; 3 billes", "recul axial ; montage hyperstatique avec les paliers", "BLOCKED", "essai GT-T5 ; evolution de I3"),
    "I6": ("denture frontale du commerce", "aucune fiche", "BLOCKED", "fiche : alesage, repetabilite, prix"),
}


def texte_csv():
    f = io.StringIO(); w = csv.writer(f, lineterminator="\n"); w.writerow(COLONNES)
    t3 = lambda t, n=3: ["INCONNU"]*3 if t is None else [f"{x:.{n}g}" for x in t]
    J = dict(K1=T.JEU_C, K3=J_VIS, I1=trois(lambda i: J_TROU[i]+J_GUIDE[i]), I2=J_GUIDE)
    for s in solutions("Bo"):
        comp, dft, st, pr = STATUT[s["id"]]
        k = s["K"] and sorted(k_point("Bo", x) for x in s["K"])
        w.writerow(["orientation", s["id"], s["principe"]+" (Bo, 80 mm)", *t3(J.get(s["id"])), *t3(s["var"] and trois(lambda i: um("Bo", s["var"][i]))),
                    "INCONNU" if s["var"] is None else "oui", *t3(k), "disque commun Ø80 x 8", "disque ; supports",
                    "acier : contact, flexion ou roulement", comp, "INCONNU", "INCONNU", "AUCUNE_FICHE", "FDM et organes standard",
                    "disque reste en place", dft, st, pr])
    return f.getvalue()


# ---------------------------------------------------------------- controles
def geometrie_ok(R=R_DISQUE, pas=PAS_ENCOCHE, n=N_ENCOCHES, patin=PATIN):
    """Defauts de l'interface commune ; liste vide = coherent."""
    d = []
    for a in ("Bp", "Bo"):
        m = T.montage_courroie(a)
        if G.controle_disque(R, m["c"], m["retrait"]):
            d.append(f"{a} : disque contre moteur")
        lo, hi = COURSE[a]; demi_f = deg(patin/2/R_UTILE); demi_v = deg(BILLE/2/R_UTILE)
        if (hi-lo)+2*demi_f + (hi-lo)+2*demi_v > 360:
            d.append(f"{a} : piste de frein et encoches se recouvrent")
        if (hi-lo) > pas*(n-1)+1e-9:
            d.append(f"{a} : course non couverte par les encoches")
    for v in (45, 30, 90):
        if abs(v/pas-round(v/pas)) > 1e-9:
            d.append(f"angle {v} hors division")
    if rad(pas)*R_UTILE < 2*BILLE*math.cos(rad(V_DEMI))*0.5+2.0:
        d.append("voile entre encoches < 2 mm")
    return d


def controles():
    n = 0

    def ok(c, m):
        nonlocal n
        n += 1
        assert c, m
    proche = lambda a, b, t=1e-6: abs(a-b) <= t*max(1, abs(b))
    # conversions et accord avec le module guidages
    ok(proche(um("Bo", TOL), 418.879, 1e-4) and proche(en_deg("Bp", um("Bp", .1)), .1), "deg-um")
    ok(proche(um("Bo", angle_jeu(.1, 38)), jeux.angulaire(.1, 38, 80)), "jeu angulaire")
    e, k = T.maintien_courroie(G.rayon(80), G.rayon(16), G.entraxe(240, 80, 16), 80.0)
    s = {x["id"]: x for x in solutions("Bo")}
    ok(proche(um("Bo", s["K1"]["var"][1]), e) and proche(k_point("Bo", s["K1"]["K"][1]), k), "courroie : ecart avec guidages")
    ok(abs(balourd_max("Bp")-.73) < .02 and abs(balourd_max("Bo")-.21) < .02, "balourd : ecart avec guidages")
    # balourd : signe par force x bras, et passage par zero
    b = BALOURD["Bp"]; g = Ry(rad(40)) @ [b["xg_mm"], 0, b["zg_mm"]]
    ok(proche(np.cross(g, [0, 0, -b["poids_N"]])[1]/1000, balourd("Bp", 40)), "signe du balourd")
    ok(abs(balourd("Bp", b["angle_nul_deg"])) < 1e-3 and balourd("Bp", 0)*balourd("Bp", 45) < 0, "zero du balourd Bp")
    ok(balourd("Bo", -30)*balourd("Bo", 30) > 0, "Bo garde son signe")
    # goupille conique decentree : intersection de cercles faite a la main (3, 4, 5)
    ok(proche(cone_decale(3, 2), 4) and proche(cone_decale(0, .01), .01), "cone decale")
    # doigt : a la limite, V = angle de frottement -> auto-bloquant ; marge exigee
    ok(all(doigt(a)[0] >= MARGE and doigt(a, .05)[0] >= MARGE for a in BRAS), "doigt : marge < 3")
    ok(all(doigt(a)[1] > balourd_max(a) for a in ("Bp", "Bo")), "doigt : ne recentre pas contre le balourd")
    ok(doigt("Bp", demi=45)[0] < MARGE, "defaut non vu : V a 90 deg")
    ok(proche(serrage("Bo")*MU*2*R_UTILE/1000, MARGE*couple("Bo")), "frein")
    # interface : bonne, puis defauts injectes
    ok(geometrie_ok() == [], geometrie_ok())
    for m, mot in ((dict(R=46.), "moteur"), (dict(pas=20.), "hors division"), (dict(n=5), "non couverte"), (dict(patin=130.), "recouvrent"), (dict(pas=5., n=19), "voile")):
        ok(any(mot in x for x in geometrie_ok(**m)), f"defaut non vu : {m}")
    # cinematique : aller-retour, jacobien contre differences finies, singularite, redondance
    g = np.random.default_rng(3); pire = 0.0
    for _ in range(200):
        p = g.uniform(-30, 30, 3); bp, bo, c = g.uniform(0, 90), g.uniform(-30, 30), g.uniform(-180, 180)
        q = pose(bp, bo, c, p); ok(np.abs(direct(q)[0]-p).max() < 1e-9, "direct/inverse")
        N = np.array([(np.concatenate(direct(q+h))-np.concatenate(direct(q-h)))/2e-5 for h in 1e-5*np.eye(6)]).T
        pire = max(pire, np.abs(N-jacobien(q)).max())
    ok(pire < 1e-5, f"jacobien {pire}")
    faux = jacobien(q); faux[:, 5] *= -1; ok(np.abs(faux-N).max() > 1e-2, "defaut non vu : signe de C")
    rang = lambda bp, bo: int(np.sum(valeurs(pose(bp, bo)) > 1e-9*valeurs(pose(bp, bo))[0]))
    ok(rang(0, 0) == 4 and rang(20, 20) == 4 and rang(20, 0) == 5 and rang(0, 20) == 5, "rang")
    a = direct(pose(45, 0))[1]-direct(pose(15, -30))[1]; ok(np.abs(a).max() < 1e-12, "meme inclinaison Bp 45 / Bp 15 Bo -30")
    # vitesse de C pres de la singularite, contre une trajectoire echantillonnee (grand cercle passant a 2 deg)
    t = np.radians(np.linspace(-20, 20, 400001)); e = rad(2)
    az = np.unwrap(np.arctan2(np.cos(t)*math.sin(e), np.sin(t)))
    ok(proche(np.abs(np.diff(az)/np.diff(t)).max(), vitesse_c(2, 1), 1e-3), "vitesse de C")
    # trajectoire : sans jeu ni balourd inverse, l'ecart est la seule elasticite ; le rappel supprime les inversions
    ok(trajectoire("Bo", -30, 30, J=0.0)[0] < trajectoire("Bo", -30, 30)[0], "jeu sans effet")
    for x, a0, a1 in (("Bp", 0, 90), ("Bo", -30, 30)):
        ok(trajectoire(x, a0, a1)[1] > 2 and trajectoire(x, a0, a1, rappel=rappel_requis(x))[1] == 0, "rappel")
        ok(trajectoire(x, a0, a1, rappel=-rappel_requis(x))[1] > 0 or x == "Bp", "defaut non vu : rappel inverse")
    try:
        angle_jeu(-.01, 35); ok(False, "jeu negatif accepte")
    except ValueError:
        n += 1
    # modele L10 d'origine, si gmsh est present
    try:
        sys.path.insert(0, str(ICI.parents[1]/"L10-tour-fraiseuse"))
        import cinematique as L
        q = pose(35, -12, 50); p1, a1 = L.direct(*q[:3], 35, -12, 50); p2, a2 = direct(q)
        ok(np.abs(p1-p2).max() < 1e-9 and np.abs(a1-a2).max() < 1e-12, "ecart avec L10"); l10 = "PASS"
    except ImportError:
        l10 = "NOT RUN (gmsh absent)"
    print(f"\nCONTROLES : PASS ({n} verifications, defauts injectes compris ; accord avec la cinematique L10 : {l10})")


if __name__ == "__main__":
    tableaux(); controles()
    c = ICI/"solutions.csv"
    if "--csv" in sys.argv:
        c.write_text(texte_csv(), encoding="utf-8")
    if not c.exists() or c.read_text(encoding="utf-8") != texte_csv():
        print("FAIL : solutions.csv differe du calcul (--csv pour regenerer)"); sys.exit(1)
