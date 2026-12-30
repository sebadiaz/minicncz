#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Ordres de grandeur a la main sous 5 N : axe seul, machine, colonne en deux troncons avec ses joints. CALCUL sur HYPOTHESES,
aucune mesure. Unites N, mm, MPa. Limite : ni trous, ni jeu des guidages, ni fluage dans le temps."""
import math
import numpy as np
F = 5.0
E_ACIER = 2e5
# E apparent de l'imprime : (haut = presque plein, bas = remplissage partiel, couches). HYPOTHESES a remplacer par le banc.
E = {"PLA": (3000, 1500), "PETG": (1800, 900), "ABS": (2000, 1000)}
K_DOUILLE = (20000, 5000)     # N/mm, une LM12UU dans son logement imprime. HYPOTHESE
M_TETE = (2.5, 4.5)           # kg, masse mobile en haut de colonne. HYPOTHESE (0,9 kg de plastique plein, acier, outil)


def tiges(L, H, d=12, appui=0, k=1e9):
    """Module d'axe : fleche a la hauteur H pour un effort en travers, chariot au milieu (translation + bascule)."""
    c = L**3/((192 if appui == 0 else 48)*E_ACIER*math.pi*d**4/64)+1/(2*k)
    return F*c/2+F*H/(2*32)*c/32*H


def barre(L, b, h, e):
    return F*L**3/(3*e*b*h**3/12)


# --- colonne : caisson 96 x 80, parois 8 et 11, deux troncons de 140, joints en bas (z = 0) et au milieu (z = 140)
I_COL = (96*80**3-80*61**3)/12                 # flexion avant-arriere, axe faible (N dans Y) ; trous oublies
A_JOINT = 96*80-48*38
W_JOINT = (96*80**3-48*38**3)/12/40


def colonne(e, tau, zf=170, contact=0.1):
    """tau : precharge par tirant (N). contact : part de la face qui porte vraiment (impression jamais plane)."""
    M0 = F*zf
    flex = F*zf**3/(3*e*I_COL)
    # joint ferme : la couche d'accommodation est prise egale a 5 mm de plastique portant sur `contact` de la face
    rot = sum(F*(zf-z)*5/(e*contact*I_COL)*(zf-z) for z in (0, 140) if z < zf)
    ouvre = 4*tau*W_JOINT/A_JOINT               # moment qui decolle le bord : N/A = M/W
    return flex, rot, ouvre/M0, 4*tau/(contact*A_JOINT)


def portique(b, h, pied=14.2, a=96.15):
    """Deux tirants encastres, plat, bout libre : (fleche au bout, moment du tirant proche) pour 1 N."""
    xy = np.array([[0, -pied], [67.08, -pied], [0, 0], [67.08, 0], [67.08+a, 0]])
    K, el = np.zeros((15, 15)), []
    for i, j, A, I in ((0, 2, 36.6, math.pi*6.47**4/64), (1, 3, 36.6, math.pi*6.47**4/64), (2, 3, b*h, b*h**3/12), (3, 4, b*h, b*h**3/12)):
        L = math.hypot(*(xy[j]-xy[i]))
        c, s = (xy[j]-xy[i])/L
        a, e = 2e5*A/L, 2e5*I/L**3
        k = np.array([[a, 0, 0, -a, 0, 0], [0, 12*e, 6*e*L, 0, -12*e, 6*e*L], [0, 6*e*L, 4*e*L*L, 0, -6*e*L, 2*e*L*L],
                      [-a, 0, 0, a, 0, 0], [0, -12*e, -6*e*L, 0, 12*e, -6*e*L], [0, 6*e*L, 2*e*L*L, 0, -6*e*L, 4*e*L*L]])
        R = np.kron(np.eye(2), [[c, s, 0], [-s, c, 0], [0, 0, 1]])
        d = [3*i, 3*i+1, 3*i+2, 3*j, 3*j+1, 3*j+2]
        K[np.ix_(d, d)] += R.T@k@R
        el.append((k, R, d))
    u = np.zeros(15)
    f = np.zeros(15)
    f[13] = -1
    u[6:] = np.linalg.solve(K[6:, 6:], f[6:])
    k, R, d = el[1]
    F = k@R@u[d]
    return -u[13], max(abs(F[2]), abs(F[5]))


def main():
    assert abs(tiges(100, 0, 8, 1)-F*100**3/(48*2*E_ACIER*math.pi*8**4/64)) < 1e-7    # bras nul = deux tiges paralleles
    print(f"AXE SEUL (banc) sous {F:.0f} N, tiges Ø12, 200 mm libres, au milieu :")
    for h, n in ((24, "sur le dessus du chariot"), (100, "au bout d'un bras de 100 mm")):
        print(f"   {n:32} {1000*tiges(200, h, 12, 0, K_DOUILLE[0]):4.0f} a {1000*tiges(200, h, 12, 1, K_DOUILLE[1]):4.0f} um")
    print("COLONNE a 170 mm de haut, 5 N :")
    for m, (h, b) in E.items():
        a, c = colonne(h, 500, contact=0.3), colonne(b, 500, contact=0.05)
        print(f"   {m:5} flexion {1000*a[0]:3.0f} a {1000*c[0]:3.0f} um ; joints {1000*a[1]:3.0f} a {1000*c[1]:3.0f} um")
    print("JOINTS : precharge par tirant M8, marge avant decollement, pression moyenne sur la face qui porte (5 %)")
    for tau in (50, 200, 500, 1000):
        _, _, marge, p = colonne(1500, tau, contact=0.05)
        print(f"   {tau:4} N  decolle a {marge*F:5.0f} N au bec ; {p:4.1f} MPa ; couple de serrage environ {0.2*8e-3*tau:.1f} N.m")
    for m, (h, b) in E.items():
        tot = []
        for e, k, ap, ct in ((h, K_DOUILLE[0], 0, 0.3), (b, K_DOUILLE[1], 1, 0.05)):
            f, r, _, _ = colonne(e, 500, contact=ct)
            tot.append(tiges(200, 125, 12, ap, k)+tiges(150, 130, 12, ap, k)+tiges(200, 100, 12, ap, k)+f+r+barre(75, 60, 34, e)+barre(92, 80, 28, e)+barre(68, 56, 56, e))
        f1 = [math.sqrt(F/(d/1000)/M)/(2*math.pi) for d, M in zip(tot, M_TETE)]
        print(f"MACHINE {m:5} {tot[0]:.2f} a {tot[1]:.2f} mm sous 5 N, sans les jeux ; premier mode vers {f1[1]:.0f} a {f1[0]:.0f} Hz")
    print("mini-perceuse 5000 a 20000 tr/min = 83 a 333 Hz : peut croiser ce mode. Broche piece 300 tr/min = 5 Hz")
    # retenue acier de Z : plat sur deux tirants M8 (ecart 67), barre 96 plus loin ; methode de l'agent securite
    # deux barres, mais chaque calcul suppose qu'UNE SEULE porte tout (l'autre mal reglee)
    P = 4.5*9.81
    for nom, pied, a, angle in (("droite", 7.7, 97.0, 1.0), ("gauche", 22.4, 75.7, 1.5)):   # 1,5 : plat gauche coude de 20 deg, portique 3D de l'agent securite
        d1, m = portique(40, 8, pied, a)
        for k in (55, 185):                              # butee Ø30 x 17 : E 1,5 a 5 MPa (hypothese, durete inconnue), aire 395 mm2 sous rondelle de 24 ; fourchette large gardee
            r = []
            for c in (1, 3, 10):
                Q = P*(1+math.sqrt(1+2*c/(d1*P+P/k)))
                r.append(f"{c} mm : {Q:.0f} N, plat {Q*a/((40-9)*8*8/6):.0f}, tirant {angle*Q*(m/(math.pi*6.47**3/32)+2.5/36.6):.0f} MPa, butee ecrasee de {Q/k:.1f}")
            print(f"RETENUE Z barre {nom}, butee {k} N/mm | "+" | ".join(r))
    # corniere : barre gauche a 55 mm de la vis M8 la plus proche, aile verticale seule, 30 x 3
    print(f"   corniere, 250 N a gauche : {250*55/(3*30**2/6):.0f} MPa ; 2 vis M6 : negligeable")
    # aile horizontale de 20 x 3, trou a 15 du dos ; methode de l'agent securite
    print("   aile de la corniere : " + ", ".join(f"{Q} N : {Q*15.4/(20*3**2/6):.0f} MPa" for Q in (172, 256, 425)))
    # tete qui pique : centre de gravite au plus 36 mm devant les barres, deux trous Ø12 a 110 mm l'un de l'autre sur une barre M10
    M = P*36
    print(f"   guide haut : jeu {math.degrees(2/110):.1f} deg ; barre M10 {M/(math.pi*8.16**3/32)+P/52:.0f} MPa posee, au choc : "+", ".join(f"{h} mm {Q*36/(math.pi*8.16**3/32)+Q/52:.0f}" for h, Q in ((1, 172), (3, 256), (10, 425)))+" (M8, abandonnee : 238 a 1 mm)")
    # cables 2 mm, boucle de 2 brins (rupture 48 kg par brin, fiche ; 40 GPa et 1,5 mm2 par brin, hypotheses), ancres AU-DESSUS.
    # Borne haute : collier disparu, chute verticale libre jusqu'a la tension, toute l'energie dans le cable. Traces = ceux de simple.scad
    bas = [(24.1, -67.1, 29.1), (25, -58, 29.1), (34, -52, 33), (34, -50, 70)]
    for nom, m, pts in (("porte-barreau, vis a droite", 0.17, bas+[(41, -35, 89), (41, -34, 91)]), ("porte-barreau, vis a gauche", 0.17, bas+[(50, -31, 86), (56.5, -31, 86)]),
                        ("mini-perceuse 1 kg", 1.0, [(21.5, -68, 81), (41, -34, 90), (41, -34, 91)])):
        r = []
        for mou in (3, 5, 10):
            L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))+mou
            dz, lat = pts[-1][2]-pts[0][2], math.dist(pts[0][:2], pts[-1][:2])
            z, k, P = max(0, math.sqrt(max(L*L-lat*lat, 0))-dz), 2*1.5*40000/L, m*9.81
            r.append(f"mou {mou} mm : chute {z:.0f} mm, {P+math.sqrt(P*P+2*k*P*z):.0f} N")
        print(f"CABLE {nom} : "+" ; ".join(r)+" ; rupture 940 N")
    # arbre a vis : 5 N au bout du brut
    for v, L, D in ((6, 23, 25), (8, 33, 30)):
        I = math.pi*v**4/64
        fv = 0.5e3/(0.2*v)                                  # 0,5 N.m a la main, coefficient 0,2
        print(f"ARBRE M{v} : fleche {5*L**3/(3*E_ACIER*I)*1000:.1f} um sous 5 N ; ecrou serre a 0,5 N.m : {fv:.0f} N, entraine {fv*0.15*6/1000:.2f} N.m contre {5*D/2/1000:.2f} demande par 5 N")
    # vis Tr8 seule
    lam = math.atan(2/(math.pi*7))
    mu = math.tan(lam)*math.cos(math.radians(15))
    for d in (0.05, 0.10, 0.20):
        print(f"VIS Tr8x2, frottement {d:.2f} : {'tient seule' if d > mu else 'DEVISSE sous le poids'} (limite {mu:.3f})")


if __name__ == "__main__":
    main()
