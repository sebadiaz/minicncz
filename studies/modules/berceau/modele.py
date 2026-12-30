#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Topologies du berceau porte-broche : geometrie (gmsh/OCC) et EF C3D10 (ccx). ETUDE, NE PAS FABRIQUER.
Repere du berceau : origine au pivot Bp, y = axe Bp, z = axe C. mm, N, MPa ; fleches en um. Rien n'est mesure.
Matieres : peau PLA pleine (transverse isotrope, axe normal aux couches), coeur = grille de remplissage dont les modules
viennent de la section reelle des cloisons (voir coeur()), aluminium. H = hypothese, S = source du depot."""
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1]/"conventions"))
import gmsh                              # noqa: E402
from hypotheses import EFFORT_FINITION as F5      # noqa: E402  5 N
gmsh.initialize(["", "-noenv"], readConfigFiles=False)
gmsh.option.setNumber("General.Terminal", 0)
occ = gmsh.model.occ
Z1, Z0, B, FACE = -59.5, -106.5, 7.0, 25.0       # paliers 6806 (PB3), largeur, face finie
R, BAS, HAUT = 21.15, Z0-B/2, 18.0               # logement (jeu de collage 0,15 par rayon, L10), fond, haut des bras
YI, YE, EX = 34.0, 46.0, 26.0                    # bras : faces interieure et exterieure ; demi-largeur hors tout
RHO, RHO_AL, E_AL, NU_AL = 1.24e-3, 2.70e-3, 70e3, 0.33   # g/mm3, MPa (H, valeurs usuelles)
E_C, NU, ANISO = 2300.0, 0.35, 0.6               # S (Prusament) ; H ; S extrait : environ 40 % d'ecart debout


def box(a, b):
    return (3, occ.addBox(*a, *[q-p for p, q in zip(a, b)]))


def cyl(p, axe, L, r):
    v = [0, 0, 0]; v["xyz".index(axe)] = L
    return (3, occ.addCylinder(*p, *v, r))


def prisme(pts, y0, y1):
    """Polygone (x, z) extrude de y0 a y1."""
    p = [occ.addPoint(x, y0, z) for x, z in pts]
    s = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(p[i], p[(i+1) % len(p)]) for i in range(len(p))])])
    return [o for o in occ.extrude([(2, s)], 0, y1-y0, 0) if o[0] == 3][0]


def U(o):
    return occ.fuse(o[:1], o[1:])[0] if len(o) > 1 else o


def D(a, b):
    return occ.cut(a, b)[0] if b else a


# ------------------------------------------------------------------ geometrie
def bras(profil):
    return [prisme(profil, YI, YE), prisme(profil, -YE, -YI)]


RECT = lambda e: [(-e, BAS), (e, BAS), (e, HAUT), (-e, HAUT)]


def enveloppe(profil):
    v = U([box((-EX, -YE, BAS), (EX, YE, -56))]+bras(profil)
          + [cyl((0, 46, 0), "y", 24, 14.5), cyl((0, 48, 0), "y", 7, 15), cyl((0, 46, 0), "y", 2, 18)])
    return D(v, fonctionnel())


def fonctionnel():
    """Coupes communes a toutes les topologies : logements, epaulements 3 mm, chambre, fenetre de courroie, bride avant."""
    h, f = Z1-B/2-3, Z0+B/2+3
    return [cyl((0, 0, Z1-B/2), "z", -Z1+B/2-55, R), cyl((0, 0, BAS), "z", -55-BAS, R-2.15), cyl((0, 0, BAS), "z", B, R),
            cyl((0, 0, f), "z", h-f, 23), box((0, -23, f), (EX+1, 23, h)), box((-18.1, -46, -18.1), (18.1, -40, 18.1))]


def sym(f):
    """f(s) pour les deux cotes y (s = +1 arriere, -1 avant)."""
    return [q for s in (1, -1) for q in f(s)]


def ybox(s, x0, x1, y0, y1, z0, z1):
    a, b = sorted((s*y0, s*y1))
    return box((x0, a, z0), (x1, b, z1))


# chaque topologie rend (corps, coeurs, aluminium) ; p = parametre d'ajustement de masse
def evase(zt=-30.0, xt=18.0, hx=12.0, zg=-20.0):
    """Bras de largeur 52 jusqu'a zt, retrecis au-dessus du pivot (peu sollicites) ; goussets d'angle autour du mandrin,
    face interieure R34 (mandrin 63 : 2,5 mm de garde) jusqu'a zg."""
    v = enveloppe([(-EX, BAS), (EX, BAS), (EX, zt), (xt, -4), (hx, HAUT), (-hx, HAUT), (-xt, -4), (-EX, zt)])
    g = D([box((-EX, a, -56.5), (EX, b, zg)) for a, b in ((20, YE), (-YE, -20))], [cyl((0, 0, -57), "z", zg+58, 34.0)])
    return D(U(v+g), fonctionnel())


def biseau(p, z=-78.0):
    """Fond aminci de p sous z, pente a 45 deg au-dessus."""
    def f(s):
        q = [occ.addPoint(-27, s*y, w) for y, w in ((YE+1, BAS-1), (YE-p, BAS-1), (YE-p, z-p), (YE+1, z+1))]
        a = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(q[i], q[(i+1) % 4]) for i in range(4)])])
        return [o for o in occ.extrude([(2, a)], 54, 0, 0) if o[0] == 3]
    return sym(f)


def pleine(p):
    """Reference : berceau de porte-piece/ef_berceau.py, cas 6806 L47."""
    return enveloppe(RECT(18)), [], []


def nervuree(p):
    """Bras evases ; poche exterieure de profondeur p dans le fond, nervures de bord de 8 mm."""
    return D(evase(), sym(lambda s: [ybox(s, -18, 18, YE-p, YE+1, BAS-1, -66)])), [], []


def biseautee(p):
    """Bras evases pleins, fond aminci vers le bas."""
    return D(evase(), biseau(p)), [], []


def triangulee(p):
    """Comme biseautee, plus une fenetre triangulaire dans chaque bras."""
    tri = lambda s: prisme([(-13, -52), (13, -52), (0, -28)], *sorted((s*(YI-14), s*(YE+1))))
    return D(evase(), biseau(p)+sym(lambda s: [tri(s)])), [], []


def caisson(p):
    """Exterieur ferme, sans poche. Deux cellules par cote (fond et bras), peau d'epaisseur p, remplies a 20 %."""
    return evase(), sym(lambda s: [ybox(s, -EX+p, EX-p, 24+p, YE-p, BAS+p, -66), ybox(s, -EX+p, EX-p, YI+p, YE-p, -56, -30)]), []


CT, ET, XT, HT = 8.0, 1.0, 19.0, -24.0           # tube carre 8 x 8 x 1 (format H), axe a x = +-19, y = +-40, haut a -24


def tubes(p):
    """Quatre tubes colles dans les nervures ; poche exterieure p entre elles. Montage par le bas."""
    k = lambda d, lo, hi: sym(lambda s: [ybox(s, x-CT/2+d, x+CT/2-d, 40-CT/2+d, 40+CT/2-d, lo, hi) for x in (-XT, XT)])
    v = D(evase(zt=-20.0), sym(lambda s: [ybox(s, -12, 12, YE-p, YE+1, BAS-1, -66)])+k(0, BAS-1, HT))
    return v, [], D(k(0, BAS, HT), k(ET, BAS-1, HT+1))


def plats(p, l=50.0, e=2.0):
    """Un plat l x e affleurant la face exterieure de chaque bras, colle et visse sur les nervures ; poche p derriere lui."""
    f = lambda: sym(lambda s: [ybox(s, -l/2, l/2, YE-e, YE, BAS, -20)])
    v = D(evase(zt=-20.0), sym(lambda s: [ybox(s, -16, 16, YE-e-p, YE+1, BAS-1, -66)])+f())
    return v, [], f()


PLAGES = dict(pleine=(pleine, None), nervuree=(nervuree, (.5, 22)), biseautee=(biseautee, (.5, 18)), triangulee=(triangulee, (.5, 18)),
              caisson=(caisson, (2.5, 8)), tubes=(tubes, (.5, 20)), plats=(plats, (.5, 22)))


# ------------------------------------------------------------------ matieres
def coeur(phi, E):
    """Grille carree de cloisons t au pas a, paralleles aux parois, debout suivant n : phi = 1-(1-t/a)^2.
    En = phi.E ; Ep = (t/a).E (une cloison sur deux porte) ; Gnp = (t/a).G ; Gpp = E.(t/a)^3/2 (flexion des cloisons)."""
    q = 1-math.sqrt(1-phi)
    return dict(En=phi*E, Ep=q*E, Gnp=q*E/2/(1+NU), Gpp=max(E*q**3/2, 1e-3*E), nu_np=NU, nu_pp=0.0)


def peau(E, aniso):
    return dict(En=aniso*E, Ep=E, Gnp=aniso*E/2/(1+NU), Gpp=E/2/(1+NU), nu_np=NU*aniso, nu_pp=NU)


def carte(nom, m, n):
    """Constantes ccx E1 E2 E3 nu12 nu13 nu23 G12 G13 G23 ; n = axe normal aux couches (0, 1, 2)."""
    e = [m["En"] if i == n else m["Ep"] for i in range(3)]

    def nu(i, j):
        return m["nu_np"] if i == n else m["nu_np"]*m["Ep"]/m["En"] if j == n else m["nu_pp"]
    g = [m["Gnp"] if n in q else m["Gpp"] for q in ((0, 1), (0, 2), (1, 2))]
    c = e+[nu(0, 1), nu(0, 2), nu(1, 2)]+g
    return [f"*MATERIAL,NAME={nom}", "*ELASTIC,TYPE=ENGINEERING CONSTANTS", ",".join(f"{x:.8g}" for x in c[:8])+",", f"{c[8]:.8g}"]


def melange(f, E, aniso, phi):
    """Element a cheval : fraction f de peau, reste en coeur (moyenne des modules, borne haute de Voigt)."""
    a, b = peau(E, aniso), coeur(phi, E)
    return {k: f*a[k]+(1-f)*b[k] for k in a}


# ------------------------------------------------------------------ maillage
class Maille:
    """x (noeuds), e (tetraedres 10), mat (0 peau, 1 coeur, 2 alu), vol par matiere."""

    def __init__(s, topo, p, h=5.0, brut=None):
        gmsh.clear()
        corps, co, al = brut() if brut else topo(p)
        inserts = co+al
        if inserts:
            _, m = occ.fragment(corps, inserts)
            ci = {t for q in m[len(corps):len(corps)+len(co)] for t in q}
            ai = {t for q in m[len(corps)+len(co):] for t in q}
            tous = {t for q in m for t in q}
            dans = {t for q in m[:len(corps)] for t in q}
            ci &= dans                                    # un coeur ne deborde jamais du corps
            garde = dans | ai
        else:
            garde, ci, ai, tous = set(corps), set(), set(), set(corps)
        occ.remove(list(tous-garde), recursive=True)
        occ.synchronize()
        s.tags = garde
        s.vol = [sum(occ.getMass(*t) for t in g) for g in (garde-ci-ai, ci, ai)]
        s.pieces_pla = len(garde-ai-ci)
        if h is None:
            return
        for k, x in (("MeshSizeMax", h), ("MeshSizeMin", h/3), ("ElementOrder", 2), ("MeshSizeFromCurvature", 12), ("HighOrderOptimize", 1)):
            gmsh.option.setNumber("Mesh."+k, x)
        gmsh.model.mesh.generate(3)
        n, x, _ = gmsh.model.mesh.getNodes()
        E, M = [], []
        for d, t in garde:
            q = gmsh.model.mesh.getElements(3, t)[2][0].reshape(-1, 10)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
            E.append(q); M.append(np.full(len(q), 1 if (d, t) in ci else 2 if (d, t) in ai else 0))
        E, s.mat = np.vstack(E), np.concatenate(M)
        rang = np.full(int(n.max())+1, -1); rang[n.astype(int)] = np.arange(len(n))
        uniq, inv = np.unique(rang[E.astype(int)], return_inverse=True)
        s.x, s.e = x.reshape(-1, 3)[uniq], inv.reshape(E.shape)

    def faces(s, sel):
        """Faces (3 sommets) des elements choisis, et combien de fois chacune apparait."""
        c = np.sort(np.vstack([s.e[sel][:, k] for k in ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))]), axis=1)
        return np.unique(c, axis=0, return_counts=True)

    def aire_colle(s):
        a, b = (s.faces(q)[0] for q in (s.mat == 2, s.mat != 2))
        c, n = np.unique(np.vstack([a, b]), axis=0, return_counts=True); p = s.x[c[n == 2]]
        return np.linalg.norm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), axis=1).sum()/2

    def parois(s, t):
        """Impression a parois d'epaisseur t : classe 10+k (k/10 de peau) d'apres la distance de points interieurs a la surface
        du PLA. Rend la fraction de peau en volume."""
        from scipy.spatial import cKDTree
        pla = s.mat != 2
        c, n = s.faces(pla); p = s.x[c[n == 1]]
        g = np.array([(i, j, 6-i-j) for i in range(7) for j in range(7-i)])/6
        arbre = cKDTree(np.einsum("ka,fad->fkd", g, p).reshape(-1, 3))
        q = np.array([(i, j, k, 4-i-j-k) for i in range(5) for j in range(5-i) for k in range(5-i-j)], float)
        q = (q+.25)/5
        X = s.x[s.e[pla][:, :4]]
        d = arbre.query(np.einsum("ka,ead->ekd", q, X).reshape(-1, 3))[0].reshape(-1, len(q))
        f = (d < t).mean(1)
        v = abs(np.linalg.det(X[:, 1:]-X[:, :1]))
        s.mat[pla] = 10+np.rint(10*f).astype(int)
        return float((f*v).sum()/v.sum())

    def masse(s, phi=1.0):
        return RHO*(s.vol[0]+phi*s.vol[1])+RHO_AL*s.vol[2]


def regle_masse(topo, cible, lo, hi, phi=1.0, tol=0.003, **kw):
    """Parametre p tel que masse(p) = cible (dichotomie ; masse monotone en p)."""
    f = lambda p: Maille(lambda q: topo(q, **kw), p, None).masse(phi)-cible
    a, b = f(lo), f(hi)
    if a*b > 0:
        raise ValueError(f"masse cible hors plage : {a:+.1f} {b:+.1f} g")
    for _ in range(12):
        m = (lo+hi)/2; c = f(m)
        if abs(c) < tol*cible:
            return m
        lo, hi, a = (m, hi, c) if a*c > 0 else (lo, m, a)
    return m


# ------------------------------------------------------------------ calcul
def anneaux(y, arc=None):
    """Noeuds des deux logements ; arc = direction unitaire : demi-logement comprime (convention de la reference)."""
    r, S = np.hypot(y[:, 0], y[:, 1]), []
    for i, zc in enumerate((Z1, Z0)):
        k = (abs(r-R) < .02) & (abs(y[:, 2]-zc) < B/2+.1)
        if arc is None:                                   # bague entiere et son epaulement
            ze = zc-B/2 if i == 0 else zc+B/2
            k |= (abs(y[:, 2]-ze) < .02) & (r < R+.02) & (r > R-2.2)
        else:
            k &= (1-2*i)*(y[:, :2] @ arc) >= -1e-6
        S.append(np.where(k)[0])
    return S


def appuis(y, mode="bp"):
    """bp : deux tourillons bloques (reference). axial : avant libre suivant y (un seul cote arrete axialement).
    pivot : avant libre suivant y et en rotation autour de y (frein d'un seul cote)."""
    ar = np.where(y[:, 1] > 47.9)[0]
    av = np.where((y[:, 1] < -39.9) & (y[:, 2] > -18.2) & (abs(y[:, 0]) < 18.2))[0]
    return ar, av, mode


def ccx(m, cas, S=None, E=E_C, aniso=1.0, n=2, phi=.2, colle=None, app=None, contraintes=False, dos=None, fixe=None, refs_z=None):
    """cas : liste de listes (noeud logique, ddl, effort) ; noeud logique 'r0','r1' (bagues) ou tableau de noeuds.
    colle : None = parfait, sinon raideur de cisaillement G/t (N/mm3) suivant z entre alu et PLA ; 0 = glissement libre."""
    x, e = m.x, m.e.copy()
    eq, ressorts, nn = [], [], len(x)
    if colle is not None and (m.mat == 2).any():
        com = np.intersect1d(np.unique(e[m.mat == 2]), np.unique(e[m.mat != 2]))
        neuf = {a: nn+i for i, a in enumerate(com)}
        t = np.arange(nn+len(com)); t[com] = [neuf[a] for a in com]
        e[m.mat == 2] = t[e[m.mat == 2]]
        x = np.vstack([x, x[com]]); nn = len(x)
        eq = [(neuf[a], a, d) for a in com for d in (1, 2)]
        aire = m.aire_colle()
        if colle > 0:
            ressorts = [(a, neuf[a]) for a in com]; k_res = colle*aire/len(com)
    t = ["*NODE,NSET=ALL"]+[f"{i+1},{p[0]:.7g},{p[1]:.7g},{p[2]:.7g}" for i, p in enumerate(x)]
    S = S or []
    refs = [nn+1+2*i for i in range(len(S))]
    for q, zc in zip(refs, refs_z or (Z1, Z0)):
        t += [f"{q},0,0,{zc}", f"{q+1},0,0,{zc}"]
    mats = [int(k) for k in np.unique(m.mat)]
    for k in mats:
        q = np.where(m.mat == k)[0]
        if len(q):
            t += [f"*ELEMENT,TYPE=C3D10,ELSET=E{k}"]+[f"{i+1},"+",".join(map(str, e[i]+1)) for i in q]
    if ressorts:
        t += ["*ELEMENT,TYPE=SPRING2,ELSET=RES"]+[f"{len(e)+i+1},{a+1},{b+1}" for i, (a, b) in enumerate(ressorts)]
        t += ["*SPRING,ELSET=RES", "3,3", f"{k_res:.6g}"]
    for k in mats:
        t += ["*MATERIAL,NAME=M2", "*ELASTIC", f"{E_AL},{NU_AL}"] if k == 2 else \
            carte(f"M{k}", peau(E, aniso) if k == 0 else coeur(phi, E) if k == 1 else melange((k-10)/10, E, aniso, phi), n)
        t += [f"*SOLID SECTION,ELSET=E{k},MATERIAL=M{k}"]
    for a, b, d in eq:
        t += ["*EQUATION", "2", f"{a+1},{d},1.,{b+1},{d},-1."]
    for i, (s, q) in enumerate(zip(S, refs)):
        assert len(s) > 5
        t += [f"*NSET,NSET=S{i}"]+[f"{j+1}," for j in s]+[f"*RIGID BODY,NSET=S{i},REF NODE={q},ROT NODE={q+1}"]
    if refs:
        t += ["*NSET,NSET=R"]+[f"{q},\n{q+1}," for q in refs]
    t += ["*BOUNDARY"]
    if fixe is not None:
        t += [f"{j+1},1,3" for j in fixe]
    else:
        ar, av, mode = app
        t += [f"{j+1},1,3" for j in ar]
        if mode == "bp":
            t += [f"{j+1},1,3" for j in av]
        elif mode == "axial":
            t += [f"{j+1},{d}" for j in av for d in (1, 3)]
    if fixe is None and app[2] == "pivot":              # bride avant rigide, seule sa rotation autour de y et uy libres
        q = nn+1+2*len(S)
        k = [i for i, a in enumerate(t) if a == "*BOUNDARY"][0]
        t[k:k] = ["*NODE", f"{q},0,-43,0", f"{q+1},0,-43,0", "*NSET,NSET=AV"]+[f"{j+1}," for j in av] \
            + [f"*RIGID BODY,NSET=AV,REF NODE={q},ROT NODE={q+1}"]
        t += [f"{q},1", f"{q},3"]
    for c in cas:
        t += ["*STEP", "*STATIC", "*CLOAD,OP=NEW"]
        for w, d, f in c:
            if isinstance(w, str):
                t.append(f"{refs[int(w[1])]},{d},{f:.8g}")
            else:
                t += [f"{j+1},{d},{f/len(w):.8g}" for j in w]
        t += ["*NODE PRINT,NSET=R", "U"] if refs else ["*NODE PRINT,NSET=ALL", "U"]
        if contraintes:
            t += [f"*EL PRINT,ELSET=E{k}\nS" for k in mats if k in (0, 2)]
        t += ["*END STEP"]
    with tempfile.TemporaryDirectory(dir=dos) as td:
        td = Path(td); (td/"c.inp").write_text("\n".join(t)+"\n")
        r = subprocess.run(["ccx", "c"], cwd=td, capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS="1"))
        if r.returncode or "*ERROR" in r.stdout:
            raise RuntimeError(r.stdout[-1500:])
        u, sig, pas, bloc = [], [], -1, None
        for li in open(td/"c.dat"):
            if "displacements" in li:
                pas += 1; bloc = "u"; u.append({})
            elif "stresses" in li:
                bloc = "s"; sig += [[]]*(pas+1-len(sig)) if len(sig) <= pas else []
            elif "S T E P" in li or "INCREMENT" in li:
                bloc = None
            elif li.strip():
                q = li.split()
                if bloc == "u":
                    u[-1][int(q[0])-1] = [float(w) for w in q[1:4]]
                elif bloc == "s":
                    sig[-1].append([float(w) for w in q])
    if not refs:
        return u
    U_ = np.array([[k[q-1] for q in refs] for k in u])          # cas, bague, ddl
    return (U_, [np.array(q) for q in sig]) if contraintes else U_


BRAS1 = (FACE-Z1)/(Z1-Z0)                              # effort F a la face : bague avant F(1+BRAS1), arriere -F.BRAS1


def souplesse(m, **kw):
    """3 x 3, um/N, a la face, bagues entieres (epaulements compris) ; z transmis par l'epaulement avant."""
    L = np.zeros((3, 2, 3))                               # effort unitaire a la face -> efforts de bague
    for d in (0, 1):
        L[d, 0, d], L[d, 1, d] = 1+BRAS1, -BRAS1
    L[2, 0, 2] = 1
    cas = [[(f"r{i}", d+1, L[c, i, d]) for i in (0, 1) for d in range(3) if L[c, i, d]] for c in range(3)]
    u = ccx(m, cas, anneaux(m.x), app=appuis(m.x, kw.pop("mode", "bp")), **kw)
    return 1000*np.einsum("aid,cid->ac", L, u)


def demi_arc(m, direction, **kw):
    """Fleche (um) sous 5 N suivant direction (x, y), bague appuyee sur le demi-logement comprime : convention de reference."""
    d = np.array(direction, float)/np.linalg.norm(direction)
    cas = [[(f"r{i}", k+1, F5*f*d[k]) for i, f in ((0, 1+BRAS1), (1, -BRAS1)) for k in (0, 1) if d[k]]]
    u = ccx(m, cas, anneaux(m.x, d), app=appuis(m.x, kw.pop("mode", "bp")), **kw)[0]
    return 1000*float(((1+BRAS1)*u[0, :2]-BRAS1*u[1, :2]) @ d)


def pire(C):
    w, v = np.linalg.eigh((C+C.T)/2)
    return F5*w[-1], v[:, -1]*np.sign(v[np.argmax(abs(v[:, -1])), -1])
