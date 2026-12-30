#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Supports de vis : geometrie parametree (gmsh/OCC) et EF C3D10 (ccx). ETUDE, NE PAS FABRIQUER. mm, N, MPa.
Repere local : x = axe de la vis (0 = face libre exterieure), z = normale a la semelle (0 = appui), axe a z = h.
Semelle sur appui elastique UNILATERAL (jeu actif itere), vis de fixation = ressorts sous tete + serrage.
Rien n'est mesure. H = hypothese, S = source du depot (extrait non verifie), C = CAO L10."""
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.dont_write_bytecode = True
import gmsh                                                       # noqa: E402
gmsh.initialize(["", "-noenv"], readConfigFiles=False)
gmsh.option.setNumber("General.Terminal", 0)
occ = gmsh.model.occ
NU, ANISO, RHO = 0.35, 0.6, 1.24e-3                               # H ; S (40 % d'ecart debout) ; g/mm3 usuel
E_AL, NU_AL, RHO_AL, E_AC = 70e3, 0.33, 2.70e-3, 210e3            # valeurs usuelles
E_PLA = (700.0, 2300.0, 3500.0)                                   # S, comme guidages-transmissions
KN = (100.0, 300.0, 1000.0)                                       # H  N/mm3, contact PLA ou alu sur alu (planeite, 1re couche)
KT = 0.8                                                          # H  raideur tangentielle / normale, contact ferme et colle
SECTION = {3: 5.03, 4: 8.78}                                      # aire resistante M3, M4
R16, R13 = 8.05, 6.5                                              # logement 688 (jeu L10) ; passage, epaulement 6,5 a 8
PROF = 13.0                                                       # couvercle 1, rondelle 1,5, 688 5, cale 0,5, 688 5


# ------------------------------------------------------------------ geometrie
def box(x0, y0, z0, x1, y1, z1):
    return (3, occ.addBox(x0, y0, z0, x1-x0, y1-y0, z1-z0))


def cyl(p, axe, L, r):
    v = [0, 0, 0]
    v["xyz".index(axe)] = L
    return (3, occ.addCylinder(*p, *v, r))


def prisme(pts, y0, y1):
    p = [occ.addPoint(x, y0, z) for x, z in pts]
    s = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(p[i], p[(i+1) % len(p)]) for i in range(len(p))])])
    return [o for o in occ.extrude([(2, s)], 0, y1-y0, 0) if o[0] == 3][0]


def U(o):
    return occ.fuse(o[:1], o[1:])[0] if len(o) > 1 else o


def D(a, b):
    return occ.cut(a, b)[0] if b else a


L, W, HT = 34.0, 57.0, 32.0                                       # encombrement commun X (longueur, largeur, hauteur)
VIS_X = [(x, y, 4) for x in (6.0, 28.0) for y in (-23.5, 23.5)]   # 4 M4 communes a toutes les formes
RT = {3: 3.5, 4: 4.5}                                             # rayon de rondelle


def percages(vis, tb):
    """Trous de fixation (+0,5 au rayon : reglage lateral) et lamage de 0,3 qui dessine l'appui de la rondelle."""
    o = []
    for x, y, m in vis:
        o += [cyl((x, y, -1), "z", tb+2, m/2+0.5), cyl((x, y, tb-0.3), "z", 60, RT[m])]
    return o


def alesages(h, prof=PROF):
    return [cyl((-1, 0, h), "x", prof+1, R16), cyl((0, 0, h), "x", 80, R13)]


def forme(nom, h, p, tb=4.5):
    """Volumes PLA et aluminium. p = l'epaisseur qui regle la masse."""
    haut = min(HT, h+12.0)
    base = box(0, -W/2, 0, L, W/2, tb)
    col = [cyl((16, 0, h), "x", L, 8.0)]                          # degagement de la bague interieure Ø14
    if nom == "actuel":                                           # forme L10 : semelle + dosseret 28 de large, epaissi
        v = U([base, box(0, -14, 0, p, 14, haut)])
        return D(v, alesages(h)+percages(VIS_X, tb)), []
    if nom == "nervure":
        o = [base, box(0, -14, 0, 5, 14, haut), cyl((0, 0, h), "x", 16, 12), box(0, -8, 0, 16, 8, h)]
        o += [prisme([(0, 0), (L, 0), (L, tb), (5, haut), (0, haut)], *sorted((s*8.5, s*(8.5+p)))) for s in (-1, 1)]
        # la nervure s'arrete au contour du dosseret, hors des rondelles
        v = occ.intersect(U(o), [box(0, -W/2, 0, L, W/2, haut)])[0]
        return D(v, alesages(h)+col+percages(VIS_X, tb)), []
    if nom == "caisson":                                          # tube ferme : face avant, cotes, toit ; arriere ouvert
        o = [base, D([box(0, -15, 0, L, 15, haut)], [box(5, -15+p, tb, L+1, 15-p, haut-p)])[0],
             cyl((0, 0, h), "x", 16, 11), box(0, -8, 0, 16, 8, h)]
        v = occ.intersect(U(o), [box(0, -W/2, 0, L, W/2, haut)])[0]
        return D(v, alesages(h)+col+[box(17, -6, haut-8, 30, 6, haut+1)]+percages(VIS_X, tb)), []
    if nom == "hybride":                                          # bloc PLA serre entre 2 cornieres alu 20 x 20 x 2
        e, d = tb, 0.3                                            # aile ; jeu modelise 0,3 : contact aux seules rondelles
        # axe a 20 : cornieres 20 x 20, vis SOUS le logement ; axe a 12 : 30 x 20 recoupee a 28, vis AU-DESSUS
        zt, aile, haut = (7.0, 20.0, haut) if h > 15 else (23.6, 28.0, 28.0)
        b = box(0, -12, 0, p, 12, haut)
        xs = (4.6, p-4.6) if p < 28 else (4.6, p/2, p-4.6)
        pb = lambda: [cyl((x, -20, zt), "y", 40, 2.25) for x in xs]   # outils consommes a chaque coupe
        b = D([b], alesages(h)+pb())
        al = []
        for s in (-1, 1):
            a, c = sorted((s*(12+d), s*(12+d+e)))
            a2, c2 = sorted((s*(12+d), s*28.5))
            al += U([box(0, a, 0, L, c, aile), box(0, a2, 0, L, c2, e)])
        al = D(al, percages(VIS_X, e+0.3)+pb())
        plots = [cyl((x, *((12.0, zt) if s > 0 else (-12.0-d, zt))), "y", d, RT[4]) for x in xs for s in (-1, 1)]
        plots = D(plots, pb())
        return b, al+plots
    raise ValueError(nom)


def palier_l10():
    """palier_x de L10 (cad/grande) ramene au repere local : la CAO reelle, pas la console 42 x 20 x 30 du module voisin."""
    v = U([box(0, -14, 0, 10, 14, 30), box(0, -25, 0, 10, 25, 4)])
    vis = [(5.0, s*20.0, 3) for s in (-1, 1)]
    return D(v, [cyl((0, 0, 20), "x", 5, R16), cyl((5, 0, 20), "x", 6, 6)]+[cyl((x, y, -1), "z", 6, 1.65) for x, y, _ in vis]
             + [cyl((x, y, 3.99), "z", 9, RT[3]) for x, y, _ in vis]), []


# ------------------------------------------------------------------ maillage
def maille(pla, alu, h):
    """Noeuds, elements C3D10 (ordre ccx), materiau (0 PLA, 1 alu), faces exterieures T6 (3 sommets, 3 milieux)."""
    occ.remove([x for x in occ.getEntities(3) if x not in [tuple(q) for q in pla+alu]], recursive=True)
    if alu:
        _, m = occ.fragment(pla, alu)
        pla, alu = [q for l in m[:len(pla)] for q in l], [q for l in m[len(pla):] for q in l]
    occ.synchronize()
    for k, x in (("MeshSizeMax", h), ("MeshSizeMin", h/4), ("ElementOrder", 2), ("MeshSizeFromCurvature", 12),
                 ("HighOrderOptimize", 1), ("SecondOrderLinear", 1), ("Algorithm3D", 1)):
        gmsh.option.setNumber("Mesh."+k, x)
    gmsh.model.mesh.generate(3)
    n, x, _ = gmsh.model.mesh.getNodes()
    x = x.reshape(-1, 3)
    E, mat = [], []
    for k, vol in enumerate((pla, alu)):
        for _, t in vol:
            _, _, c = gmsh.model.mesh.getElements(3, t)
            q = c[0].reshape(-1, 10)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
            E.append(q)
            mat.append(np.full(len(q), k))
    E, mat = np.vstack(E), np.concatenate(mat)
    ids = np.unique(E)
    pos = np.zeros(int(n.max())+1, int)
    pos[ids.astype(int)] = np.arange(len(ids))
    ordre = np.zeros(int(n.max())+1, int)
    ordre[n.astype(int)] = np.arange(len(n))
    X, E = x[ordre[ids.astype(int)]], pos[E.astype(int)]
    f = np.vstack([E[:, q] for q in ((0, 1, 2, 4, 5, 6), (0, 3, 1, 7, 8, 4), (1, 3, 2, 8, 9, 5), (2, 3, 0, 9, 7, 6))])
    o = np.concatenate([E[:, k] for k in (3, 2, 0, 1)])           # sommet oppose : normales mises vers l'exterieur
    a = X[f[:, 0]]
    s = np.einsum("ij,ij->i", np.cross(X[f[:, 1]]-a, X[f[:, 2]]-a), X[o]-a) > 0
    f[s] = f[s][:, [0, 2, 1, 5, 4, 3]]
    _, i, c = np.unique(np.sort(f[:, :3], 1), axis=0, return_index=True, return_counts=True)
    return X, E, mat, f[i[c == 1]]


def geo_faces(X, f):
    a, b, c = X[f[:, 0]], X[f[:, 1]], X[f[:, 2]]
    v = np.cross(b-a, c-a)
    A = np.linalg.norm(v, axis=1)/2
    return (a+b+c)/3, A


def poids(X, f, A):
    """Poids nodaux coherents d'une pression uniforme sur T6 droits : tout sur les milieux, A/3 chacun."""
    w = np.zeros(len(X))
    for k in (3, 4, 5):
        np.add.at(w, f[:, k], A/3)
    return w


def volumes(X, E):
    a, b, c, d = (X[E[:, k]] for k in range(4))
    return np.abs(np.einsum("ij,ij->i", b-a, np.cross(c-a, d-a)))/6


def part_peau(X, E, f, ep, semelle=True):
    """Part de peau pleine de chaque element : tirage de 20 points, distance a la surface <= ep."""
    rng = np.random.default_rng(1)
    c, A = geo_faces(X, f)
    r = rng.dirichlet((1, 1, 1), size=(len(f), 12))
    pts = np.einsum("ijk,ikl->ijl", r, X[f[:, :3]]).reshape(-1, 3)
    arbre = cKDTree(np.vstack([pts, X[np.unique(f)]]))
    b = rng.dirichlet((1, 1, 1, 1), size=20)
    q = np.einsum("jk,ikl->ijl", b, X[E[:, :4]])
    d, _ = arbre.query(q.reshape(-1, 3))
    return (d.reshape(len(E), 20) <= ep).mean(1)


# ------------------------------------------------------------------ ccx
def carte(E, axe):
    """Constantes orthotropes ; axe = normale aux couches (None : isotrope)."""
    if axe is None:
        return f"*ELASTIC\n{E},{NU}"
    e = [E]*3
    e[axe] = ANISO*E
    g = E/2/(1+NU)
    n = lambda i: NU*e[i]/E
    G = lambda i, j: g*(ANISO if axe in (i, j) else 1)
    return (f"*ELASTIC,TYPE=ENGINEERING CONSTANTS\n{e[0]},{e[1]},{e[2]},{n(0)},{n(0)},{n(1)},{G(0, 1)},{G(0, 2)}\n{G(1, 2)}")


def classe(k):
    """Raideur arrondie a 1 % pres (progression geometrique) : quelques centaines de cartes *SPRING au plus."""
    return float(f"{1.02**round(math.log(k)/math.log(1.02)):.5g}")


def ccx(X, E, mats, ressorts, forces, dos, contraintes=False):
    """mats : [(liste d'elements, texte)] ; ressorts : {k: [(noeud, ddl)]} ; forces : tableau noeud x 3. Rend u (et sigma)."""
    t = ["*NODE,NSET=ALL"]+[f"{i+1},{p[0]:.6f},{p[1]:.6f},{p[2]:.6f}" for i, p in enumerate(X)]
    ne = len(E)
    for k, (l, txt) in enumerate(mats):
        t += [f"*ELEMENT,TYPE=C3D10,ELSET=E{k}"]+[f"{i+1},"+",".join(str(q+1) for q in E[i]) for i in l]
        t += [f"*MATERIAL,NAME=M{k}", txt, f"*SOLID SECTION,ELSET=E{k},MATERIAL=M{k}"]
    assert all(k > 1e-3 for k, _ in ressorts)
    for j, ((k, ddl), nds) in enumerate(ressorts.items()):
        t.append(f"*ELEMENT,TYPE=SPRING1,ELSET=R{j}")
        for q in nds:
            ne += 1
            t.append(f"{ne},{q+1}")
        t += [f"*SPRING,ELSET=R{j}", f"{ddl}", f"{k:.4f}"]                # ccx refuse une raideur sans point decimal
    t += ["*STEP", "*STATIC", "*CLOAD"]
    t += [f"{i+1},{j+1},{forces[i, j]:.8g}" for i, j in zip(*np.nonzero(forces))]
    t += ["*NODE FILE", "U"]+(["*EL FILE", "S"] if contraintes else [])+["*END STEP", ""]
    (dos/"c.inp").write_text("\n".join(t))
    r = subprocess.run(["ccx", "c"], cwd=dos, stdout=subprocess.PIPE, text=True, env=dict(os.environ, OMP_NUM_THREADS="1"))
    if r.returncode or not (dos/"c.frd").exists():
        raise RuntimeError(r.stdout[-800:])
    u, s, bloc = np.zeros((len(X), 3)), np.zeros((len(X), 6)), None
    for li in open(dos/"c.frd"):
        if li.startswith(" -4"):
            bloc = li.split()[1]
        elif li.startswith(" -3"):
            bloc = None
        elif li.startswith(" -1") and bloc in ("DISP", "STRESS"):
            i = int(li[3:13])-1
            if i < len(X):
                v = [float(li[13+12*k:25+12*k]) for k in range((len(li.rstrip())-13)//12)]
                (u if bloc == "DISP" else s)[i] = v
    (dos/"c.frd").unlink()
    return (u, s) if contraintes else u


class Support:
    """Maillage, surfaces fonctionnelles, puis reponse a (Fx, Fy, Fz) au palier, serrage des vis compris."""

    def __init__(self, vols, h_axe, vis, tb, maille_mm, prof=PROF, r_ep=(R13, R16), x0=0.0, plans=(0.0,)):
        self.X, self.E, self.mat, f = maille(*vols, maille_mm)
        X = self.X
        c, A = geo_faces(X, f)
        rr = np.hypot(c[:, 1], c[:, 2]-h_axe)
        self.f = f
        self.vol = volumes(X, self.E)
        self.masse = float(self.vol[self.mat == 0].sum()*RHO+self.vol[self.mat == 1].sum()*RHO_AL)
        k = (abs(c[:, 0]-prof) < 1e-3) & (rr < R16) & (rr > r_ep[0]-0.2)
        self.w_ax = poids(X, f[k], A[k])
        self.w_ax /= self.w_ax.sum()
        self.ep = np.unique(f[k])
        k = (abs(rr-R16) < 0.15) & (c[:, 0] > x0) & (c[:, 0] < prof)
        self.cyl = {}
        for d, s in ((1, 1), (2, -1), (2, 1)):
            n = s*((c[k, 1]) if d == 1 else (c[k, 2]-h_axe))/R16
            w = poids(X, f[k], A[k]*np.maximum(n, 0))
            self.cyl[d, s] = w/w.sum()
        k = np.zeros(len(c), bool)
        nz = np.cross(X[f[:, 1]]-X[f[:, 0]], X[f[:, 2]]-X[f[:, 0]])[:, 2]
        for z in plans:                                           # facettes tournees vers le bas, dans un plan d'appui
            k |= (abs(c[:, 2]-z) < 1e-6) & (nz < 0)
        self.w_base = poids(X, f[k], A[k])
        self.base = np.nonzero(self.w_base > 1e-9)[0]
        self.aire = self.w_base.sum()
        self.vis, self.wv, self.tb0 = vis, [], tb
        for x, y, m, *zt in vis:
            tb = zt[0] if zt else self.tb0
            k = (np.hypot(c[:, 0]-x, c[:, 1]-y) < RT[m]) & (abs(c[:, 2]-tb) < 0.32) & (np.hypot(c[:, 0]-x, c[:, 1]-y) > m/2)
            w = poids(X, f[k], A[k])
            assert w.sum() > 0.7*math.pi*(RT[m]**2-(m/2+.5)**2), (x, y, w.sum())
            self.wv.append(w/w.sum())

    def materiaux(self, E, axe, peau=None, dens=None, n_exp=1.5):
        """Plein, ou peau `peau` mm et coeur E.dens^n (H : grille cubique, 1 a 2) selon la part reelle de peau."""
        p, a = np.nonzero(self.mat == 0)[0], np.nonzero(self.mat == 1)[0]
        al = [(a, f"*ELASTIC\n{E_AL},{NU_AL}")] if len(a) else []
        if peau is None:
            return [(p, carte(E, axe))]+al, self.masse
        part = part_peau(self.X, self.E, self.f, peau)[p]
        cl = np.round(part*8).astype(int)
        mats = [(p[cl == k], carte(E*(k/8+(1-k/8)*dens**n_exp), axe)) for k in range(9) if (cl == k).any()]
        m = float((self.vol[p]*(part+(1-part)*dens)).sum()*RHO+self.vol[a].sum()*RHO_AL)
        return mats+al, m

    def resout(self, mats, F, kn, serrage, dos, colle=False, contraintes=False, garde=None, kb_mult=1.0):
        """F au palier. Appui unilateral itere. Rend u, l'ensemble ferme, la compression minimale, (sigma)."""
        X = self.X
        f = np.zeros_like(X)
        f[:, 0] += F[0]*self.w_ax
        if F[1]:
            f[:, 1] += F[1]*self.cyl[1, 1]
        if F[2]:
            f[:, 2] += F[2]*self.cyl[2, 1 if F[2] > 0 else -1]
        ress = {}
        for (x, y, m, *zt), w in zip(self.vis, self.wv):
            f[:, 2] -= serrage[m]*w
            kb = kb_mult*E_AC*SECTION[m]/((zt[1] if zt else self.tb0)+m)                # prise + un diametre dans l'aluminium
            for i in np.nonzero(w > 1e-9)[0]:
                ress.setdefault((classe(kb*w[i]), 3), []).append(i)
        ferme = np.ones(len(self.base), bool) if garde is None else garde.copy()
        avant, w = None, np.c_[self.w_ax, self.cyl[1, 1], self.cyl[2, 1]]
        for it in range(15):
            r = {k: list(v) for k, v in ress.items()}
            for i, a in zip(self.base[ferme], self.w_base[self.base][ferme]):
                for d, k in ((3, kn*a), (1, KT*kn*a), (2, KT*kn*a)):
                    r.setdefault((classe(k), d), []).append(i)
            res = ccx(X, self.E, mats, r, f, dos, contraintes)
            u = res[0] if contraintes else res
            neuf = u[self.base, 2] < 0
            lu = np.einsum("ij,ij->j", u, w)
            if colle or (neuf == ferme).all() or (avant is not None and abs(lu-avant).max() < 2e-6+0.002*abs(lu).max()):
                break                                              # deplacement au palier stable a 0,2 %
            avant, ferme = lu, neuf
        else:
            raise RuntimeError("appui unilateral non converge")
        return u, ferme, (res[1] if contraintes else None), it+1

    def lit(self, u, d, s=1):
        """Deplacement pondere (travail-coherent) au palier."""
        return float(u[:, 0] @ self.w_ax) if d == 0 else float(u[:, d] @ self.cyl[d, s])

    def tilt(self, u):
        """Basculement de l'epaulement autour de y (rad)."""
        q = self.X[self.ep]
        return float(np.linalg.lstsq(np.c_[q[:, 1:], np.ones(len(q))], u[self.ep, 0], rcond=None)[0][1])

    def souplesses(self, mats, kn, serrage, dos, F=(45.0, 10.0, 10.0), dirs=(0, 1, 2), colle=False, kb_mult=1.0):
        """um/N au palier, chaque direction isolee, ecart avec l'etat serre sans effort ; + part d'appui ferme."""
        u0, f0, _, _ = self.resout(mats, (0, 0, 0), kn, serrage, dos, colle, kb_mult=kb_mult)
        s, ouvert, tl = [], [], 0.0
        for d in dirs:
            G = [0, 0, 0]
            G[d] = F[d]
            u, f, _, _ = self.resout(mats, G, kn, serrage, dos, colle, garde=f0, kb_mult=kb_mult)
            s.append(1000*(self.lit(u, d)-self.lit(u0, d))/F[d])
            ouvert.append(float(1-self.w_base[self.base][f].sum()/self.aire))
            if d == 0:
                tl = 1e6*(self.tilt(u)-self.tilt(u0))/F[0]
        return s, tl, ouvert


SERRAGE = {3: 150.0, 4: 300.0}                                    # H  N par vis, apres une premiere perte ; sensibilite /3


def regle(nom, h, cible, tb=4.5, bornes=(1.5, 30.0)):
    """Epaisseur p donnant la masse cible (g), PLA plein, par dichotomie sur les volumes OCC."""
    def m(p):
        occ.remove(occ.getEntities(3), recursive=True)
        a, b = forme(nom, h, p, tb)
        return sum(occ.getMass(*q) for q in a)*RHO+sum(occ.getMass(*q) for q in b)*RHO_AL
    a, b = bornes
    if not m(a) < cible < m(b):
        raise ValueError(f"{nom} h{h} : masse {m(a):.1f} a {m(b):.1f} g, cible {cible} hors plage")
    for _ in range(14):
        c = (a+b)/2
        a, b = (c, b) if m(c) < cible else (a, c)
    return (a+b)/2


def fabrique(nom, h, p, maille_mm, tb=4.5):
    gmsh.model.mesh.clear()
    occ.remove(occ.getEntities(3), recursive=True)
    occ.synchronize()
    if nom == "L10":
        return Support(palier_l10(), 20.0, [(5.0, s*20.0, 3) for s in (-1, 1)], 4.0, maille_mm, prof=5.0, r_ep=(6.0, R16))
    return Support(forme(nom, h, p, tb), h, VIS_X, tb, maille_mm)
