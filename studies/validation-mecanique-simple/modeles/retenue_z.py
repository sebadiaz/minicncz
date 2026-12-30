#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Chaine de retenue du Z, ajoutee au modele : tirants, plats, barres, butees caoutchouc, cornieres. Cotes de simple.scad."""
import math
import numpy as np
XR, YR, XL, YL, ZR = 58, -116.5, -70, -82, 309
A_L, I_L, J_L = 174., 14100., 520.            # corniere 30 x 30 x 3 (usuel)


def ajoute(k_butee=100., butees=("droite", "gauche"), lateral=False, m_tete=None):
    """m_tete : masse totale de la tete a retenir (kg), completee sur le collier d'outil."""
    def f(m, b0, oS, P):
        if m_tete:
            deja = sum(x[1] for x in m.m if any(n.startswith(("Z/chariot", "support_outil", "collier_outil", "bague_reduction", "outil")) for n in ([x[0]] if isinstance(x[0], str) else x[0])))
            m.masse("collier_outil.face", m_tete*1e-3-deja, m.pos("collier_outil.face"))
        B = lambda *p: b0+np.array(p, float)
        S = lambda *p: oS+np.array(p, float)
        n = lambda nom, x: m.noeud("R/"+nom, x)
        Es = 2e5
        for cote, X, Y, z, paires, d in (("droite", XR, YR, ZR, ((15, -30), (-15, 30)), 8.16), ("gauche", XL, YL, ZR+14.7, ((-15, -30), (15, 30)), 6.47)):
            T = []
            for x, y in paires:                                      # le tirant proche d'abord
                bas = n(f"tirant{x:+d}{y:+d}.bas", B(x, y, 288))
                h = n(f"tirant{x:+d}{y:+d}.haut", B(x, y, z+4))
                m.rigide(f"colonne1.haut{int(math.copysign(1, x)):+d}{int(math.copysign(1, y)):+d}", bas, "R/appui tirant")
                m.rond(bas, h, 6.47, f"R/tirant {cote}")
                T.append(h)
            t = n(f"barre {cote}.haut", B(X, Y, z+4))
            for a, b in ((t, T[0]), (T[0], T[1])):
                m.poutre(a, b, Es, 320, 40**3*8/12, 40*8**3/12, 4*1707, f"R/plat {cote}", y=[0, 0, 1])
            zs = [92.5, -19, -39] if cote == "droite" else [-46, -66]
            N = [t]+[n(f"barre {cote}.{i}", [b0[0]+X, b0[1]+Y, oS[2]+v]) for i, v in enumerate(zs)]
            for a, b in zip(N, N[1:]):
                m.rond(a, b, d, f"R/barre {cote}")
        # cornieres : A en travers, B a gauche, C montant, D guide haut
        ab = [n(f"A{i}", S(x, -11.5, -31)) for i, x in enumerate((-70, -15, 15, 58, 76))]
        L = lambda a, b, l, y: m.poutre(a, b, Es, A_L, I_L, I_L, J_L, l, y=y)
        for a, b in zip(ab, ab[1:]):
            L(a, b, "R/corniere A", [0, 0, 1])
        for s, i in ((-1, 1), (1, 2)):
            m.rigide(f"support_outil.corniere{s:+d}", ab[i], "R/vis M8 du support")
        ad, ag = n("aile A", S(58, -28.5, -19)), n("aile B", S(-70, 6, -46))
        m.rigide(ab[3], ad, "R/aile")
        m.rigide(ab[0], ag, "R/aile")
        c = n("C haut", S(76, -8.5, 79))
        L(ab[4], c, "R/montant C", [0, 1, 0])
        dd = n("aile D", S(58, -28.5, 92.5))
        m.rigide(c, dd, "R/aile")
        for cote, aile, bas in (("droite", ad, "R/barre droite.2"), ("gauche", ag, "R/barre gauche.1")):
            if cote in butees:
                m.ressort(aile, bas, [0, 0, k_butee, 0, 0, 0], f"R/butee {cote}")
        if lateral:                                                   # tete sans guidage : les trous des ailes portent sur les barres
            for aile, b in ((ad, "R/barre droite.1"), (dd, "R/barre droite.0"), (ag, "R/barre gauche.0")):
                m.ressort(aile, b, [5000, 5000, 0, 0, 0, 0], "R/trous guides")
    return f


def acier(m, u):
    """Contrainte maximale de chaque element de la chaine : |N|/A + |M|/W."""
    W = {"R/tirant droite": math.pi*6.47**3/32, "R/tirant gauche": math.pi*6.47**3/32, "R/barre droite": math.pi*8.16**3/32, "R/barre gauche": math.pi*6.47**3/32,
         "R/plat droite": 40*8**2/6, "R/plat gauche": 40*8**2/6, "R/corniere A": 650., "R/montant C": 650.}
    R = {}
    for i, (l, N, k, x) in enumerate(m.el):
        if l in W:
            f = m.effort(u, i)
            M = max(math.hypot(f[4], f[5]), math.hypot(f[10], f[11]))
            R[l] = max(R.get(l, 0), abs(f[0])/x[3]+M/W[l])
    return R
