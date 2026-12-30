#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Assemblage des modules condenses, tiges en poutres, douilles, roulements, joints et ecrous en ressorts orientes.
Rien n'est encastre sauf la table sous la planche. Un chariot n'est relie a ses tiges que PERPENDICULAIREMENT a elles : il coulisse ; seul l'ecrou le retient en long.
Unites N, mm, MPa, tonnes, s."""
import csv
import math
from functools import lru_cache
import numpy as np
import scipy.linalg as sl
from geometrie import CACHE
from modules import COUCHES, elasticite, contraintes, mises
from pathlib import Path
ETUDE = Path(__file__).resolve().parents[1]
JEUX = ("raide", "nominal", "souple")
G9 = 9810.0                                   # mm/s2
YC, HC, PB, OF, EP, BR = 160, 48, 92, 52, 22, 50
RIG = 1e7


def parametres(jeu="nominal", matiere="PLA"):
    P = {}
    for r in csv.DictReader(open(ETUDE/"hypotheses.csv")):
        try:
            P[r["parametre"]] = float(r[jeu])
        except ValueError:
            P[r["parametre"]] = r[jeu]
    P["E"] = P[f"E_{matiere}_XY"]
    P["ratio"] = P["rapport_E_Z"]
    P["table"] = jeu != "souple"              # souple : planche posee sur ses quatre coins ; sinon table plane dessous
    return P


@lru_cache(None)
def module(piece, ratio, finesse=None, variante=None):
    r = np.load(CACHE/(f"var_{variante}.npz" if variante else f"conv_{finesse}_{piece}.npz" if finesse else f"mod_{piece}_{int(round(100*ratio))}.npz"))
    d = {k: r[k] for k in ("noms", "centres", "S", "Rp", "volume", "cg", "inertie")}
    n = len(d["S"])
    A = np.zeros((n+6, n+6))
    s = np.tile([1, 1, 1, .05, .05, .05], n//6)                       # mise a l'echelle des moments
    A[:n, :n], A[:n, n:], A[n:, :n] = d["S"]*np.outer(s, s), d["Rp"]*s[:, None], (d["Rp"]*s[:, None]).T
    k = np.linalg.inv(A)[:n, :n]*np.outer(s, s)
    d["K"] = (k+k.T)/2
    return d


def rot(axe, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array({0: [[1, 0, 0], [0, c, -s], [0, s, c]], 1: [[c, 0, s], [0, 1, 0], [-s, 0, c]], 2: [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axe], float)


def croix(v):
    return np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]], float)


def T6(Q):
    d = np.sign(np.linalg.det(Q))
    return sl.block_diag(Q, d*Q)


class Modele:
    def __init__(self, P):
        self.P, self.x, self.nom, self.el, self.m, self.sol, self.corps = P, [], {}, [], [], [], {}

    def noeud(self, nom, x):
        assert nom not in self.nom, nom
        self.nom[nom] = len(self.x)
        self.x.append(np.array(x, float))
        return nom

    def pos(self, n):
        return self.x[self.nom[n]]

    def piece(self, nom, piece, Q=np.eye(3), t=(0, 0, 0), E=None):
        """Place un module : x_monde = Q x + t."""
        P = self.P
        m = module(piece, P["ratio"] if COUCHES[piece] is not None else 0.8, P.get("finesse"), P.get("variantes", {}).get(piece))
        E = E or (P["E_planche"] if piece == "planche" else P["E"])
        Q, t = np.array(Q, float), np.array(t, float)
        T = np.kron(np.eye(len(m["noms"])), np.eye(6))@sl.block_diag(*[T6(Q)]*len(m["noms"]))
        N = [self.noeud(f"{nom}.{p}", Q@c+t) for p, c in zip(m["noms"], m["centres"])]
        self.el.append((nom, N, T@m["K"]@T.T*E/1000, None))
        self.corps[nom] = (piece, Q, t, E)
        rho = (P["densite_plastique_imprime"] if piece != "planche" else 600)*1e-12
        self.masse(N, m["volume"]*rho, Q@m["cg"]+t, Q@m["inertie"]@Q.T*rho)

    def masse(self, N, m, cg, I=None):
        """Masse rigide repartie sur les noeuds N (repartition statiquement exacte)."""
        self.m.append((N if isinstance(N, list) else [N], m, np.array(cg, float), np.zeros((3, 3)) if I is None else I))

    def ressort(self, a, b, k, label, R=np.eye(3), p=None):
        """k : 6 raideurs (3 translations, 3 rotations) dans le repere R, au point p (defaut : noeud a, ou noeud b si a est le sol, dont la position n'a pas de sens). Bras de levier compris."""
        p = (self.pos(b) if a in self.sol else self.pos(a)) if p is None else np.array(p, float)
        J = lambda n: np.block([[np.eye(3), -croix(p-self.pos(n))], [np.zeros((3, 3)), np.eye(3)]])
        T = sl.block_diag(R.T, R.T)
        D = np.hstack([-T@J(a), T@J(b)])
        self.el.append((label, [a, b], D.T@np.diag(k)@D, (D, np.array(k, float))))

    def rigide(self, a, b, label="rigide"):
        self.ressort(a, b, [RIG]*3+[RIG*1e3]*3, label)

    def poutre(self, a, b, E, A, Iy, Iz, J, label, y=None):
        """Poutre de Timoshenko droite ; y : direction de l'axe fort local (Iz)."""
        v = self.pos(b)-self.pos(a)
        L = np.linalg.norm(v)
        e = v/L
        y = np.array(y if y is not None else ([0, 1, 0] if abs(e[1]) < .9 else [1, 0, 0]), float)
        z = np.cross(e, y)
        z /= np.linalg.norm(z)
        R = np.array([e, np.cross(z, e), z])
        Gm = E/2.6
        k = np.zeros((12, 12))
        for i, s in ((0, E*A/L), (3, Gm*J/L)):
            k[np.ix_([i, i+6], [i, i+6])] += s*np.array([[1, -1], [-1, 1]])
        for I, (u, t), sg in ((Iz, (1, 5), 1), (Iy, (2, 4), -1)):
            f = 12*E*I/(Gm*A*.85*L*L)
            c = E*I/(L**3*(1+f))
            d = [u, t, u+6, t+6]
            S = np.diag([1, sg, 1, sg])
            k[np.ix_(d, d)] += S@(c*np.array([[12, 6*L, -12, 6*L], [6*L, (4+f)*L*L, -6*L, (2-f)*L*L], [-12, -6*L, 12, -6*L], [6*L, (2-f)*L*L, -6*L, (4+f)*L*L]]))@S
        T = sl.block_diag(R, R, R, R)
        self.el.append((label, [a, b], T.T@k@T, ("poutre", T, k, A)))

    def rond(self, a, b, d, label, E=2e5, rho=7850):
        I = math.pi*d**4/64
        self.poutre(a, b, E, math.pi*d*d/4, I, I, 2*I, label)
        L = np.linalg.norm(self.pos(b)-self.pos(a))
        self.masse([a, b], math.pi*d*d/4*L*rho*1e-12, (self.pos(a)+self.pos(b))/2)

    def joint(self, a, b, axe, aire, r, label, E=None, f=None):
        """Joint serre, ferme : couche rugueuse de 1 mm portant sur une fraction de la face. axe : normale (vecteur)."""
        E = E or self.P["E"]
        kn = E*aire*(f or self.P["contact_joint"])
        n = np.array(axe, float)
        R = np.linalg.svd(n[None])[2].T
        R = np.c_[n, R[:, 1:]]
        self.ressort(a, b, [kn, .4*kn, .4*kn, .4*kn*r*r/2, kn*r*r/4, kn*r*r/4], label, R)

    # ---------------------------------------------------------------- resolution
    def ddl(self, N):
        return np.concatenate([6*self.nom[n]+np.arange(6) for n in N])

    def assemble(self):
        n = 6*len(self.x)
        K, M, W = np.zeros((n, n)), np.zeros((n, n)), np.zeros(n)
        for _, N, k, _ in self.el:
            d = self.ddl(N)
            K[np.ix_(d, d)] += k
        for N, m, cg, I in self.m:
            R = np.vstack([np.block([[np.eye(3), -croix(self.pos(a)-cg)], [np.zeros((3, 3)), np.eye(3)]]) for a in N])
            # mouvement rigide moyen des noeuds ; rotations ponderees pour un seul noeud
            w = np.tile([1, 1, 1, 10, 10, 10], len(N)).astype(float)
            Pi = np.linalg.solve(R.T@(w[:, None]*R), R.T*w)
            d = self.ddl(N)
            M[np.ix_(d, d)] += Pi.T@sl.block_diag(m*np.eye(3), I)@Pi
            W[d] += Pi.T@np.array([0, 0, -m*G9, 0, 0, 0])
        fixe = np.concatenate([6*self.nom[a]+np.arange(6) for a in self.sol])
        self.libre = np.setdiff1d(np.arange(n), fixe)
        self.K, self.M, self.W = K, M, W
        self.lu = sl.cho_factor(K[np.ix_(self.libre, self.libre)])
        return self

    def resout(self, F):
        """F : vecteur ou colonnes. Rend u et l'ecart d'equilibre global (forces et moments) relatif."""
        F = F.reshape(len(F), -1)
        u = np.zeros_like(F)
        u[self.libre] = sl.cho_solve(self.lu, F[self.libre])
        r = self.K@u-F
        R = np.vstack([np.block([[np.eye(3), -croix(x)], [np.zeros((3, 3)), np.eye(3)]]) for x in self.x])
        ech = abs(R).T@abs(F)+1e-12
        self.q1 = float((abs(R.T@(F+r))/ech.max(0)).max())
        return u, r

    def force(self, n, f):
        F = np.zeros(6*len(self.x))
        F[6*self.nom[n]:6*self.nom[n]+3] = f
        return F

    def energie(self, u, fv=None):
        """Energie elastique par element (etiquette), pour repartir la fleche."""
        E = {}
        for l, N, k, _ in self.el:
            v = u[self.ddl(N)]
            E[l] = E.get(l, 0)+.5*float(v@k@v)
        return E

    def effort(self, u, i):
        """Effort interne d'un element : ressort -> 6 efforts dans son repere ; poutre -> 12 efforts d'extremite."""
        l, N, k, x = self.el[i]
        v = u[self.ddl(N)]
        if x is None:
            return k@v
        if isinstance(x[0], str):
            return x[2]@x[1]@v
        return x[1]*(x[0]@v)

    def modes(self, n=12):
        a = np.ix_(self.libre, self.libre)
        M = self.M[a]+np.diag(np.full(len(self.libre), 1e-12))
        w, v = sl.eigh(M, self.K[a], subset_by_index=[len(self.libre)-n, len(self.libre)-1])
        w, v = w[::-1], v[:, ::-1]
        V = np.zeros((len(self.K), n))
        V[self.libre] = v
        return np.sqrt(1/w)/2/math.pi, V

    def contrainte_piece(self, nom, u):
        """von Mises, traction entre couches et maxi hors du voisinage des ports : champ complet reconstruit."""
        piece, Q, t, E = self.corps[nom]
        r = brut(piece)
        l, N, k, _ = next(e for e in self.el if e[0] == nom)
        T = sl.block_diag(*[T6(Q)]*len(N))
        f = T.T@(k@u[self.ddl(N)])                                      # efforts de port, repere de la piece
        s = contraintes(r["X"], r["E"], r["U"].astype(float)@f, elasticite(1000, 0.8, COUCHES[piece]))
        c = COUCHES[piece]
        return mises(s), s[..., c] if c is not None else np.zeros(s.shape[:2]), f


@lru_cache(3)
def brut(piece):
    r = np.load(CACHE/f"mod_{piece}_80.npz")
    return {k: r[k] for k in ("X", "E", "F", "U")}


# ==================================================================== la machine
A_PATCH, A_BASE = math.pi*(10**2-4.3**2), math.pi*(9**2-2.6**2)


def axe(m, t, L, c, Q, o, P, planche=None, sans=()):
    """Module d'axe : repere local x le long de l'axe, monde = Q x + o. c : centre du chariot compte dans la partie libre."""
    C, E = 70+c, 70+L
    W = lambda *p: Q@np.array(p, float)+o
    n = Q@np.array([0, 0, 1.])
    m.piece(f"{t}/bout_moteur", "bout_moteur", Q, W(0, 0, 0))
    m.piece(f"{t}/bout_palier", "bout_palier", Q, W(E, 0, 0))
    m.piece(f"{t}/chariot", "chariot", Q, W(C, 0, 0))
    ex = np.c_[Q@[1, 0, 0], Q@[0, 1, 0], Q@[0, 0, 1]]*1.0
    for s in (-1, 1):
        xs = [53.9, C-24.9, C+24.9, E+9]
        N = [m.noeud(f"{t}/tige{s:+d}.{i}", W(x, 32*s, 24)) for i, x in enumerate(xs)]
        # longueur vraiment libre : la tige est tenue jusqu'au bord du bout, et par la douille sur une certaine longueur
        bm, bp_, bd = P.get("bras_moteur", 0), P.get("bras_palier", 0), P.get("bras_douille", 0)
        for i, (g, d) in enumerate(((bm, bd), (bd, bd), (bd, bp_))):
            a, b = N[i], N[i+1]
            if g:
                a = m.noeud(f"{t}/tige{s:+d}.{i}+", W(xs[i]+g, 32*s, 24))
                m.rigide(N[i], a, f"{t}/tige tenue")
            if d:
                b = m.noeud(f"{t}/tige{s:+d}.{i+1}-", W(xs[i+1]-d, 32*s, 24))
                m.rigide(N[i+1], b, f"{t}/tige tenue")
            m.rond(a, b, 12, f"{t}/tiges")
        kr = RIG*100 if P["tige_dans_bout"] == "pincee" else 10.
        for a, b in ((f"{t}/bout_moteur.tige{s:+d}", N[0]), (f"{t}/bout_palier.tige{s:+d}", N[3])):
            m.ressort(a, b, [RIG]*3+[1e6, kr, kr], f"{t}/bouts de tige", ex)
        k, kb = P["k_douille"], P["k_douille_bascule"]+1
        for a, b in ((-1, N[1]), (1, N[2])):                          # zero en long et en rotation propre : la douille coulisse
            if f"{t}/douille{a:+d}{s:+d}" not in sans:
                m.ressort(b, f"{t}/chariot.douille{a:+d}{s:+d}", [0, k, k, 0, kb, kb], f"{t}/douilles", ex)
    m.masse([f"{t}/chariot.douille{a:+d}{s:+d}" for a in (-1, 1) for s in (-1, 1)], 0.25e-3, W(C, 0, 24))      # 4 douilles, ecrous, vis : hypothese
    if f"{t}/vis" not in sans:
        d = C-36-52
        kv = 1/(1/P["k_608_axial"]+1/P["k_ecrou"]+d/(P["E_acier"]*math.pi*6.5**2/4))
        m.ressort(f"{t}/bout_moteur.butee", f"{t}/chariot.ecrou", [kv, 0, 0, 0, 0, 0], f"{t}/vis, ecrou, butee", ex)
    m.masse([f"{t}/bout_moteur.butee", f"{t}/bout_palier.palier"], 0.10e-3, W((C+E)/2, 0, 24))
    return C, n


def machine(q, P, mode="fraisage", groupes=("planche", "X", "piece", "Y", "colonne", "Z", "outil"), cote=1, sans=(), retenue=None, plus=None):
    """q : px, py, pz, bp, bo. groupes : modules presents ; ce qui manque dessous est remplace par un bati rigide."""
    m = Modele(P)
    g = set(groupes)
    m.noeud("SOL", (0, 0, 0))
    m.sol.append("SOL")
    px, py, pz, bp, bo = (q[k] for k in ("px", "py", "pz", "bp", "bo"))
    I = np.eye(3)
    if "planche" in g:
        m.piece("planche", "planche", I, (-305, -65, -18))
        for n in [n for n in m.nom if n.startswith("planche.")]:       # table plane : appui sous chaque vis ; souple : quatre coins seulement
            coin = n.startswith("planche.coin")
            if coin != P["table"]:
                m.joint("SOL", n, (0, 0, 1), 1000 if coin else 400, 10, "appui de la planche", E=P["E_planche"], f=0.2)

    def pieds(t, cles):
        for c, a in cles:
            m.joint(f"planche.{a}" if "planche" in g else "SOL", f"{t}/{c}", (0, 0, 1), A_BASE, 7, f"{t}/pieds sur planche")
    if "X" in g:
        axe(m, "X", 200, px+149, I, np.array([-219., 0, 0]), P, sans=sans)
        pieds("X", [(f"bout_moteur.pied{i}{s:+d}", f"X{x}{s:+d}") for i, x in ((0, 22), (1, 55)) for s in (-1, 1)]+[(f"bout_palier.pied{s:+d}", f"X280{s:+d}") for s in (-1, 1)])
    if "piece" in g:
        o = np.array([px, 0, HC+PB], float)
        m.piece("berceau", "berceau", I, (px, 0, HC))
        for a in (-1, 1):
            for b in (-1, 1):
                m.joint(f"X/chariot.boulon{a:+d}{b:+d}" if "X" in g else "SOL", f"berceau.boulon{a:+d}{b:+d}", (0, 0, 1), A_PATCH, 7.5, "joint berceau")
                m.joint(f"X/chariot.joue{a:+d}{b:+d}" if "X" in g else "SOL", f"berceau.joue{a:+d}{b:+d}", (0, 0, 1), P["aire_joue"], 6, "joint berceau")
        R = rot(1, -bp)
        m.piece("corps_broche", "corps_broche", R, o)
        for s in (-1, 1):
            petit = P.get("articulation") == "petit"
            n = "petit" if petit else "pivot"
            m.joint(f"berceau.{n}{s:+d}", f"corps_broche.{n}{s:+d}", (0, 1, 0), 250 if petit else 1800, 7.5 if petit else 20, "articulation berceau")
        xs, ds = [-72, -36, 14, 22, 52, 76, 100], [20, 20, 20, 40, 50, 18]
        N = [m.noeud(f"broche.{i}", R@[x, 0, 0]+o) for i, x in enumerate(xs)]
        for i, d in enumerate(ds):
            m.rond(N[i], N[i+1], d, "broche et brut", E=2e5 if i < 5 else 7e4, rho=7850 if i < 5 else 2700)
        kr = P["k_6004_radial"]
        m.ressort("corps_broche.rlt_av", N[2], [0, kr, kr, 0, 1, 1], "roulements broche", R)
        m.ressort("corps_broche.rlt_ar", N[1], [kr, kr, kr, 1e7, 1, 1], "roulements broche", R)
        m.masse(N[0], 0.08e-3, R@[-72, 0, 0]+o)
    if "Y" in g:
        axe(m, "Y", 150, 95-py, rot(2, -90), np.array([0., YC-75+240, 0]), P, sans=sans)
        pieds("Y", [(f"bout_moteur.pied{i}{s:+d}", f"Y{x}{s:+d}") for i, x in ((0, 22), (1, 55)) for s in (-1, 1)]+[(f"bout_palier.pied{s:+d}", f"Y230{s:+d}") for s in (-1, 1)])
    b0 = np.array([0, YC+py, HC], float)
    ap = math.pi*(12**2-4.3**2)
    if "colonne" in g:
        for i in (0, 1):
            m.piece(f"colonne{i}", "colonne", I, b0+[0, 0, 140*i])
        for a in (-1, 1):
            for b in (-1, 1):                                          # (30a',15b') du chariot tourne de -90 degres
                m.joint(f"Y/chariot.boulon{-b:+d}{a:+d}" if "Y" in g else "SOL", f"colonne0.bas{a:+d}{b:+d}", (0, 0, 1), ap, 9, "joint chariot Y / colonne")
                m.joint(f"colonne0.haut{a:+d}{b:+d}", f"colonne1.bas{a:+d}{b:+d}", (0, 0, 1), ap, 9, "joint entre troncons")
        m.masse([f"colonne1.haut{a:+d}{b:+d}" for a in (-1, 1) for b in (-1, 1)], 2.0e-3, b0+[0, -20, 285])      # tirants, plaques, plats, barres : 2,0 kg
    # axe Z : local (x, y, z) -> (-y, -z-40.02, 295-x)
    QZ = np.array([[0, -1, 0], [0, 0, -1], [-1, 0, 0]], float)
    oZ = b0+[0, -40.02, 295]
    zc = pz-OF-HC
    if "Z" in g:
        if "Z/rail" in sans:                                           # bout ou chariot casse : la tete n'a plus de guidage
            pass
        else:
            axe(m, "Z", 200, 295-zc-70, QZ, oZ, P, sans=sans)
            L = [("bout_palier.pied%+d" % s, 0, 15, -s) for s in (-1, 1)]+[("bout_moteur.pied0%+d" % s, 1, 133, -s) for s in (-1, 1)]+[("bout_moteur.pied1%+d" % s, 1, 100, -s) for s in (-1, 1)]
            for c, i, z, s in L:
                m.joint(f"colonne{i}.z{z}{s:+d}" if "colonne" in g else "SOL", f"Z/{c}", (0, 1, 0), A_BASE, 7, "Z/pieds sur colonne")
    if "outil" in g:
        oS = b0+[0, -40-HC-.05, zc]
        m.piece("support_outil", "support_outil", I, oS)
        if "Z/rail" not in sans:
            for a in (-1, 1):
                for b in (-1, 1):                                      # support (15a, 30b) = chariot (30a', 15b') avec x = -15b', z = -30a'
                    m.joint(f"Z/chariot.boulon{-b:+d}{-a:+d}" if "Z" in g else "SOL", f"support_outil.boulon{a:+d}{b:+d}", (0, 1, 0), A_PATCH, 7.5, "joint support d'outil")
        R = rot(1, bo)
        oK = oS+[0, -EP-.05, OF]
        m.piece("collier_outil", "collier_outil", R, oK)
        petit = P.get("articulation") == "petit"
        n = "petit" if petit else "face"
        m.joint(f"support_outil.{n}", f"collier_outil.{n}", (0, 1, 0), 390 if petit else 5000, 8 if petit else 32, "articulation outil")
        K = lambda *p: R@np.array(p, float)+oK
        if mode == "fraisage":
            m.piece("bague_reduction", "bague_reduction", R@np.diag([1., 1, -1]), K(0, -BR, 20.1))
            m.joint("collier_outil.alesage", "bague_reduction.ext", (0, 0, 1), 1500, 21, "serrage outil")
            N = [m.noeud(f"outil.{i}", K(0, -BR, z)) for i, z in enumerate((65, 1.6, -25, -25-P.get("porte_a_faux", 20)))]
            for i, d in enumerate((30, 20, 3)):
                m.rond(N[i], N[i+1], d, "outil" if i == 2 else "corps mini-perceuse", rho=7850 if i == 2 else 1)
            m.joint("bague_reduction.int", N[1], (0, 0, 1), 800, 10, "serrage outil")
            m.masse(N[0], P["masse_mini_perceuse"]*1e-3, K(0, -BR, 55), np.eye(3)*P["masse_mini_perceuse"]*1e-3*900)
        else:
            Rp = R@(np.diag([-1., -1, -1]) if cote > 0 else np.diag([1., 1, -1]))
            m.piece("porte_barreau", "porte_barreau", Rp, K(0, -BR, 20.1))
            m.joint("collier_outil.alesage", "porte_barreau.ext", (0, 0, 1), 1500, 21, "serrage outil")
            o2 = K(0, -BR, 20.1)
            N = [m.noeud(f"outil.{i}", Rp@[-12, 0, z]+o2) for i, z in enumerate((50, 62, 62+P.get("sortie_barreau", 43)))]
            for i in (0, 1):
                m.poutre(N[i], N[i+1], 2e5, 64, 8**4/12, 8**4/12, .141*8**4, "outil")
            m.joint("porte_barreau.barreau", N[0], Rp@[1, 0, 0], 200, 14, "serrage outil")     # paroi de 8 x 24
            m.masse(N, 0.05e-3, Rp@[-12, 0, 56]+o2)
        m.masse([f"support_outil.corniere{s:+d}" for s in (-1, 1)], 0.75e-3, oS+[0, -10, 0])       # cornieres et vis
        if retenue:
            retenue(m, b0, oS, P)
    if plus:
        plus(m)
    return m.assemble()


def points(q, mode, cote=1):
    """Bout de l'outil et bout de la piece."""
    return {"fraisage": "outil.3", "tournage": "outil.2"}[mode], "broche.6"


def souplesse(m, a, b):
    """Matrices 3x3 : deplacement et rotation relatifs a - b pour un effort unite oppose sur a et b."""
    F = np.stack([(m.force(a, e) if a else 0)-(m.force(b, e) if b else 0) for e in np.eye(3)], 1)
    u, r = m.resout(F)
    d = lambda n, k: u[6*m.nom[n]+k:6*m.nom[n]+k+3] if n else 0
    return d(a, 0)-d(b, 0), d(a, 3)-d(b, 3), u, r


def pire(C):
    """Pire deplacement (norme) pour un effort unite de direction quelconque, et cette direction."""
    U, s, V = np.linalg.svd(C)
    return s[0], V[0]


REPOS = dict(px=-90, py=0, pz=215, bp=0, bo=0)
if __name__ == "__main__":
    for jeu in JEUX:
        for mode in ("fraisage", "tournage"):
            P = parametres(jeu)
            m = machine(REPOS, P, mode)
            a, b = points(REPOS, mode)
            C, Th, u, r = souplesse(m, a, b)
            s, v = pire(C)
            e = m.energie(u@v)
            t = sum(e.values())
            f, _ = m.modes(3)
            print(f"{jeu:8} {mode:9} 5 N : {5e3*s:6.1f} um, rotation {5e3*pire(Th)[0]:.2f} mrad, equilibre {m.q1:.0e}, modes {f.round(1)}, masse {1e3*sum(x[1] for x in m.m):.2f} kg")
            print("    ", ", ".join(f"{k} {100*x/t:.0f}%" for k, x in sorted(e.items(), key=lambda i: -i[1])[:9]))
