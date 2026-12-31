#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Machine complete : deux modules 6-PUS + bati, elements poutre / barre / ressort (N, mm).
Toutes les raideurs de composants sont des HYPOTHESES, sauf chape et chariot (elements finis, pieces.py).
Jeux, fluage, broutement et dynamique NON simules."""
import json
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
from geometrie import Rt, points, resout, DZ  # noqa: E402

ICI = Path(__file__).parent
GEO = (57.0, 78.0, 105.0, 18.0, 48.0)         # a, Rb, L, ap, ab (voir geometrie.py)
H = 115.0                                    # plan des rotules -> point de coupe
BETA, F = 30.0, 30.0

COL_L = 300.0
ZM = 210.0                                   # hauteur neutre du plan des rotules
M = np.diag([1.0, -1.0, -1.0])
AXE = (90, 210, 330)


def section(cote, ep):
    i = cote - 2*ep
    return dict(A=cote**2-i**2, I=(cote**4-i**4)/12, J=((cote-ep)**3)*ep)


ACIER = dict(E=200e3, G=77e3)
CP = dict(E=8e3, G=2e3)                      # contreplaque
PLA = dict(E=2.5e3, G=0.93e3)                # bras imprimes des noeuds
BRAS = dict(A=24*24, I=24**4/12, J=0.14*24**4)
TUBE20, TUBE30 = section(20, 1.5), section(30, 2.0)
PLATEAU = dict(A=18*40, I=18*40**3/12*0.5 + 40*18**3/12*0.5, J=0.25*40*18**3)


def skew(v):
    return np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])


class Modele:
    def __init__(s):
        s.x, s.el, s.fixes = [], [], []

    def noeud(s, p):
        s.x.append(np.array(p, float)); return len(s.x)-1

    def poutre(s, i, j, mat, sec):
        d = s.x[j]-s.x[i]; L = np.linalg.norm(d); e1 = d/L
        ref = np.array([0, 0, 1.0]) if abs(e1[2]) < 0.9 else np.array([1.0, 0, 0])
        e2 = np.cross(ref, e1); e2 /= np.linalg.norm(e2); T = np.array([e1, e2, np.cross(e1, e2)])
        E, G, A, I, J = mat["E"], mat["G"], sec["A"], sec["I"], sec["J"]
        k = np.zeros((12, 12))

        def put(idx, m):
            k[np.ix_(idx, idx)] += m
        put([0, 6], E*A/L*np.array([[1, -1], [-1, 1]]))
        put([3, 9], G*J/L*np.array([[1, -1], [-1, 1]]))
        b = E*I/L**3*np.array([[12, 6*L, -12, 6*L], [6*L, 4*L*L, -6*L, 2*L*L],
                               [-12, -6*L, 12, -6*L], [6*L, 2*L*L, -6*L, 4*L*L]])
        put([1, 5, 7, 11], b)
        S = np.diag([1, -1, 1, -1]); put([2, 4, 8, 10], S @ b @ S)
        R = np.zeros((12, 12))
        for n in range(4):
            R[3*n:3*n+3, 3*n:3*n+3] = T
        s.el.append(([i, j], R.T @ k @ R))

    def lien(s, i, ri, j, rj, K6):
        """Ressort 6x6 entre un point lie rigidement au noeud i (bras ri) et un autre lie a j."""
        def T(r):
            t = np.eye(6); t[:3, 3:] = -skew(r); return t
        B = np.hstack([-T(ri), T(rj)])
        s.el.append(([i, j], B.T @ K6 @ B))

    def barre(s, i, ri, j, rj, k):
        u = (s.x[j]+rj)-(s.x[i]+ri); u /= np.linalg.norm(u)
        K = np.zeros((6, 6)); K[:3, :3] = k*np.outer(u, u)
        s.lien(i, ri, j, rj, K)

    def resout(s, charges):
        n = 6*len(s.x); K = np.zeros((n, n))
        for nds, k in s.el:
            idx = np.concatenate([np.arange(6*a, 6*a+6) for a in nds])
            K[np.ix_(idx, idx)] += k
        libres = np.setdiff1d(np.arange(n), np.concatenate([np.arange(6*a, 6*a+6) for a in s.fixes]))
        U = np.zeros((n, charges.shape[1]))
        U[libres] = np.linalg.solve(K[np.ix_(libres, libres)], charges[libres])
        return U


def module(m, T0, R0, p, R, kr, opt):
    """Un module dans le repere (origine T0, rotation R0). Retourne noeud plateforme et noeuds du bati."""
    w = lambda v: T0 + R0 @ np.asarray(v, float)
    r = resout(GEO, R, p)
    assert r is not None, "pose inaccessible"
    P, u, q = r
    A, B = points(GEO)
    plat = m.noeud(w(p))
    bas, haut = [], []
    for i in range(6):
        t = np.arctan2(B[i, 1], B[i, 0]); rc = GEO[1] + opt["deport"]; c = np.array([rc*np.cos(t), rc*np.sin(t), 0])
        assert 80 <= q[i] <= COL_L-80, f"glissiere hors course : {q[i]:.0f}"
        n0 = m.noeud(w(c)); nc = m.noeud(w(c+[0, 0, q[i]])); n1 = m.noeud(w(c+[0, 0, COL_L-15]))
        nb = m.noeud(w(c+[0, 0, 15])); m.poutre(n0, nb, ACIER, opt["colonne"]); m.poutre(nb, nc, ACIER, opt["colonne"]); m.poutre(nc, n1, ACIER, opt["colonne"])
        bout = c*(1+DEBORD/np.linalg.norm(c))
        e0, e1_ = m.noeud(w(bout+[0, 0, 15])), m.noeud(w(bout+[0, 0, COL_L-15]))
        m.poutre(nb, e0, PLA, BRAS); m.poutre(n1, e1_, PLA, BRAS)
        chariot = m.noeud(w(c+[0, 0, q[i]]))
        e1, e2, e3 = R0 @ [np.cos(t), np.sin(t), 0], R0 @ [-np.sin(t), np.cos(t), 0], R0[:, 2]
        Q = np.array([e1, e2, e3])
        K6 = np.zeros((6, 6))
        K6[:3, :3] = Q.T @ np.diag([kr["rail"], kr["rail"], 1.0]) @ Q
        K6[3:, 3:] = np.eye(3)*kr["rail_rot"]*opt["patins"]
        m.lien(nc, np.zeros(3), chariot, np.zeros(3), K6)
        # vis : entre le pied de colonne et le chariot, le long de l'axe
        K6 = np.zeros((6, 6)); K6[:3, :3] = kr["vis"]*np.outer(e3, e3)
        m.lien(n0, w(c+[0, 0, q[i]])-m.x[n0], chariot, np.zeros(3), K6)
        base = np.array([B[i, 0], B[i, 1], q[i]])
        m.barre(chariot, w(base)-m.x[chariot], plat, w(P[i])-m.x[plat], kr["tige"])
        bas.append((t, n0, e0)); haut.append((t, n1, e1_))
    bas.sort(); haut.sort()
    for k in range(6):                               # socle : contreplaque sous les pieds de colonne
        m.poutre(bas[k][1], bas[(k+1) % 6][1], CP, {q: v*opt["plateau"] for q, v in PLATEAU.items()})
    return plat, [b[1:] for b in bas], [h[1:] for h in haut]


DEBORD = 45.0                                # longueur des bras radiaux qui portent la cage
XOFF = 7.0                                   # recentrage du module outil dans sa course


def _entretoises():
    f = ICI/"entretoises.json"
    return [tuple(map(tuple, e)) for e in json.loads(f.read_text())] if f.exists() else []


DESSIN = dict(deport=48.0, colonne=TUBE30, patins=10.0, plateau=1.0, entretoises=_entretoises())


def pose_machine(gamma, dx, dy):
    """Poses des deux modules : (pP, R, T0, W, pO). gamma : angle entre axes."""
    th = (gamma-BETA)/2
    R = Rt(abs(th), 180.0 if th >= 0 else 0.0)
    Cw = np.array([0, 0, ZM+H]); W = Rt(BETA, 0) @ M
    pP = np.array([dx/2, dy/2, ZM])
    T0 = Cw - W @ Cw + W @ [XOFF, 0, 0]
    pO = W.T @ (pP + R @ [0, 0, H] + [dx/2, dy/2, 0] - T0) - R @ [0, 0, H]
    return pP, R, T0, W, pO


def noeuds_cage():
    """(module, indice, bout) -> position monde du noeud de cage ; bout 0 = pied, 1 = tete."""
    T0, W = pose_machine(0, 0, 0)[2:4]
    _, B = points(GEO)
    r = GEO[1]+DESSIN["deport"]+DEBORD
    out = {}
    for m, (t0, w) in enumerate(((np.zeros(3), np.eye(3)), (T0, W))):
        for i in range(6):
            t = np.arctan2(B[i, 1], B[i, 0])
            for b, z in ((0, 15.0), (1, COL_L-15)):
                out[(m, i, b)] = t0 + w @ [r*np.cos(t), r*np.sin(t), z]
    return out


def machine(gamma, dx, dy, kr, broche=True, opt=None):
    opt = opt or DESSIN
    """Pire fleche (um) outil/piece sous F. gamma : angle entre axes ; dx, dy : decalage de la piece."""
    pP, RP, T0, W, pO = pose_machine(gamma, dx, dy)
    RO = RP
    cible = pP + RP @ [0, 0, H] + [dx/2, dy/2, 0]
    m = Modele()
    sP, bP, hP = module(m, np.zeros(3), np.eye(3), pP, RP, kr, opt)
    sO, bO, hO = module(m, T0, W, pO, RO, kr, opt)
    B_ = points(GEO)[1]
    ordre = {i: k for k, i in enumerate(np.argsort(np.arctan2(B_[:, 1], B_[:, 0])))}
    # entretoises en tube 20x20 entre extremites de colonnes (voir entretoises.py)
    noeud = lambda c: ((bP, hP), (bO, hO))[c[0]][c[2]][ordre[c[1]]][1]
    for a, b in opt["entretoises"]:
        m.poutre(noeud(a), noeud(b), ACIER, TUBE20)
    m.fixes = [bP[0][0], bP[2][0], bP[4][0]]
    pt = cible
    rP, rO = pt-m.x[sP], (T0 + W @ (pO + RO @ [0, 0, H]))-m.x[sO]
    assert np.allclose(m.x[sO]+rO, pt, atol=1e-6)
    ch = np.zeros((6*len(m.x), 3))
    for k in range(3):
        f = np.eye(3)[k]
        ch[6*sO:6*sO+3, k] = f;  ch[6*sO+3:6*sO+6, k] = np.cross(rO, f)
        ch[6*sP:6*sP+3, k] = -f; ch[6*sP+3:6*sP+6, k] = -np.cross(rP, f)
    U = m.resout(ch)
    d = lambda n, r: U[6*n:6*n+3] - skew(r) @ U[6*n+3:6*n+6]
    C = d(sO, rO) - d(sP, rP)
    if broche:
        C = C + np.eye(3)*2/kr["broche"]           # les deux broches en serie (hypothese)
    if kr.get("nacelles"):
        C = C + np.eye(3)*sum(1/k for k in kr["nacelles"])    # plateforme + tete imprimees, en serie
    return np.linalg.eigvalsh((C+C.T)/2)[-1]*F*1000


def serie(*k):
    return 1/sum(1/x for x in k)


def raideurs(niveau, pieces=None):
    """N/mm. 'tige' = embout + cardan + tige M6 + chapes imprimees."""
    embout, cardan, vis, rail, rot, broche = {"bas": (8e3, 4e3, 5e3, 2e4, 2e6, 5e3),
                                              "moyen": (20e3, 10e3, 10e3, 5e4, 5e6, 10e3),
                                              "haut": (40e3, 25e3, 25e3, 1e5, 1e7, 25e3)}[niveau]
    parts = [embout, cardan, 200e3*20.1/GEO[2]]
    if pieces:
        parts += [pieces["chape"][niveau], pieces["chariot"][niveau]]
    nac = [pieces[q][niveau] for q in ("nacelle_outil", "nacelle_piece")] if pieces and "nacelle_outil" in pieces else None
    return dict(nacelles=nac, tige=serie(*parts), vis=vis, rail=rail, rail_rot=rot, broche=broche)


def balaie(kr, **kw):
    return max(machine(g, dx, dy, kr, **kw) for g in (0, 45, 90) for dx, dy in [(0, 0), (15, 0), (-15, 0), (0, 10)])


if __name__ == "__main__":
    f = ICI/"pieces_raideurs.json"
    pieces = json.loads(f.read_text()) if f.exists() else None
    print(f"Pire fleche outil/piece sous {F:.0f} N, um (gamma 0/45/90, quatre positions)")
    print("pieces imprimees :", "elements finis (pieces.py)" if pieces else "NON comptees")
    for n in ("bas", "moyen", "haut"):
        kr = raideurs(n, pieces)
        v = balaie(kr)
        print(f"{n:6s} : tige {kr['tige']/1000:5.1f} N/um | machine {v:6.1f} um  (10 N : {v/3:5.1f})"
              f" | sans les broches {balaie(kr, broche=False):6.1f}")
    if pieces:
        print("\nChape et chariot en aluminium (memes formes, raideur x E_alu/E_PLA) au lieu d'imprimes")
        alu = dict(pieces, **{q: {n: pieces[q]["moyen"]*70000/2500 for n in ("bas", "moyen", "haut")} for q in ("chape", "chariot")})
        for n in ("bas", "moyen", "haut"):
            kr = raideurs(n, alu); v = balaie(kr)
            print(f"  {n:6s} : tige {kr['tige']/1000:5.1f} N/um | 30 N {v:6.1f} um | 10 N {v/3:5.1f} | 5 N {v/6:5.1f}")
    print("\nContributions (moyen) : chaque element rendu quasi rigide")
    base = raideurs("moyen", pieces); ref = balaie(base)
    for quoi in ("tige", "vis", "rail", "rail_rot", "broche"):
        kr = dict(base); kr[quoi] *= 1e3
        print(f"  {quoi:9s} : {ref-balaie(kr):5.1f} um gagnes sur {ref:.1f}")
    vis = [balaie(dict(base, vis=v)) for v in (2e3, 5e2)]
    print(f"\nSensibilite a la vis et a son support : 2 N/um -> {vis[0]:.0f} um ; 0,5 N/um -> {vis[1]:.0f} um")
    print(f"  nacelles  : {ref-balaie(dict(base, nacelles=None)):5.1f} um gagnes")
    for nom in ("ACIER", "CP"):
        mat = globals()[nom]; old = dict(mat)
        mat.update(E=old["E"]*1e3, G=old["G"]*1e3)
        print(f"  bati {nom:4s} : {ref-balaie(base):5.1f} um gagnes")
        mat.update(old)
