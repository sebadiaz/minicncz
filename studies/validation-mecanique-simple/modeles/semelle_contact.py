#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Joint berceau / chariot : l'appui sous les 4 vis seulement (modele de la machine) contre un vrai contact de toute la semelle.
Berceau en elements finis, semelle posee sur un plan elastique qui POUSSE mais ne TIRE jamais, 4 vis M8 en ressort + precharge. Resolution par ensemble actif."""
import csv
from pathlib import Path
import numpy as np
import pypardiso
import scipy.sparse as sp
import machine as A
import modules as M
from geometrie import maille

E, K_VIS = 2300., 2e5*36.6/40                                    # M8, 40 mm entre tete et ecrou
S = pypardiso.PyPardisoSolver()


def main():
    c = M.contours("berceau")
    X, El, F, *_ = maille("berceau", M.TAILLE["berceau"], cercles=c[0], rects=c[1])
    K = M.raideur(X, El, M.elasticite(E, .8, M.COUCHES["berceau"]))
    n = len(X)
    w = M.poids_peau(X, F, abs(X[:, 2]) < .02)
    bas = np.flatnonzero(w > 0)
    tete = {}
    for a, b in M.S2:                                             # fond du lamage Ø17, a z = 2 : 2 mm de plastique sous la tete
        t = M.poids_peau(X, F, (abs(X[:, 2]-2) < .02) & (np.hypot(X[:, 0]-30*a, X[:, 1]-15*b) < 8.6))
        assert t.sum() > 100
        tete[a, b] = t/t.sum()
    kn = .1*E*w[bas]/1.0                                          # meme couche rugueuse d'1 mm que la machine : ici 10 % sur TOUTE la face
    port = {s: M.poids_peau(X, F, M.PORTS["berceau"][f"pivot{s:+d}"](X)) for s in (-1, 1)}
    port = {s: p/p.sum() for s, p in port.items()}
    # une seule factorisation : souplesse vue des noeuds de semelle (vertical), des 4 tetes et des 2 pivots ; en travers, la semelle est tenue par le frottement
    d0 = np.zeros(3*n)
    d0[3*bas] = d0[3*bas+1] = .4*kn
    d0[3*bas+2] = 1e-3*kn
    def col(p, c):
        x = np.zeros(3*n)
        x[c::3] = p
        return x
    B = np.zeros((3*n, len(bas)+4+4))
    B[3*bas+2, np.arange(len(bas))] = 1
    for i, t in enumerate(tete.values()):
        B[:, len(bas)+i] = col(t, 2)
    pv = [(s, c) for s in (-1, 1) for c in (0, 1)]
    for i, (s, c) in enumerate(pv):
        B[:, len(bas)+4+i] = col(port[s], c)
    G = B.T@S.solve((K+sp.diags(d0)).tocsr(), np.asfortranarray(B))
    S.free_memory(everything=True)
    nb, L = len(bas), []

    def resout(P0, f, actif):
        """Efforts inconnus : r (semelle, >= 0) et t (tetes) = P0 + K_VIS x allongement."""
        for it in range(40):
            I = np.r_[np.flatnonzero(actif), nb:nb+4]
            Fe = np.zeros(nb+8)
            Fe[nb+4:] = f
            Fe[nb:nb+4] = -P0
            k = np.r_[kn[actif], [K_VIS]*4]
            r = np.linalg.solve(G[np.ix_(I, I)]+np.diag(1/k), -(G@Fe)[I])
            Fe[I] += r
            u = G@Fe
            neuf = u[:nb] < 0
            if (neuf == actif).all():
                break
            actif = neuf
        return u, actif, it
    for P0 in (150., 500., 800.):
        u0, a0, _ = resout(P0, np.zeros(4), np.ones(nb, bool))
        for c, nom in enumerate("xy"):
            for f0 in (5., 20.):
                u, a, it = resout(P0, np.array([f0/2*(k == c) for _, k in pv]), a0)
                dep = np.mean([(u-u0)[nb+4+i] for i, (_, k) in enumerate(pv) if k == c])
                L.append([f"{P0:.0f}", nom, f"{f0:.0f}", f"{1e3*dep/f0*5:.2f}", f"{100*a.mean():.0f}"])
    # modele de la machine : berceau condense, tenu par ses 4 joints
    R = {}
    for nom, v, joue in ((n, v, j) for n, v in (("x", [1, 0, 0]), ("y", [0, 1, 0])) for j in (1e-3, A.parametres()["aire_joue"])):
        P = dict(A.parametres(), E=E, aire_joue=joue)
        m = A.Modele(P)
        m.piece("berceau", "berceau")
        m.noeud("SOL", (0, 0, 0))
        m.sol.append("SOL")
        for a, b in M.S2:
            m.joint("SOL", f"berceau.boulon{a:+d}{b:+d}", (0, 0, 1), A.A_PATCH, 7.5, "joint")
            if P["aire_joue"]:
                m.joint("SOL", f"berceau.joue{a:+d}{b:+d}", (0, 0, 1), P["aire_joue"], 6, "joint")
        m.assemble()
        x = m.resout(sum(m.force(f"berceau.pivot{s:+d}", 2.5*np.array(v)) for s in (-1, 1)))[0][:, 0]
        R[nom, joue > 1] = 1e3*np.mean([x[6*m.nom[f"berceau.pivot{s:+d}"]:][:3]@v for s in (-1, 1)])
    for l in L:
        l += [f"{R[l[1], False]:.2f}", f"{R[l[1], True]:.2f}"]
        print(*l, sep=" | ")
    with open(Path(__file__).parents[1]/"resultats/semelle_contact.csv", "w", newline="") as h:
        csv.writer(h, lineterminator="\n").writerows([["precharge_par_vis_N", "sens", "effort_N", "contact_unilateral_um_pour_5N", "semelle_en_appui_pct", "modele_vis_seules_um_pour_5N", "modele_machine_vis_et_joues_um_pour_5N"], *L])


if __name__ == "__main__":
    main()
