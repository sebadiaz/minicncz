#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Un module = une piece imprimee, en elements finis quadratiques (C3D10), condensee a ses interfaces ("ports").
Aucune piece n'est encastree : la souplesse est calculee en appui libre (mouvement rigide retire), puis l'assemblage est fait par machine.py.
Port : ensemble de noeuds de peau ; effort reparti lineairement sur la surface, mouvement = moyenne (couplage distribue, comme *DISTRIBUTING de CalculiX).
Module d'Young de reference 1000 MPa ; la souplesse varie en 1/E. L'anisotropie (entre couches / dans la couche) demande un calcul par rapport.
    python3 modules.py            tous les modules, maillage de reference
    python3 modules.py --convergence"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import scipy.sparse as sp
from geometrie import CACHE, PIECES, maille
NU = 0.35
RATIOS = (0.95, 0.8, 0.6)
COUCHES = dict(bout_moteur=2, bout_palier=2, chariot=2, colonne=2, berceau=2, corps_broche=0, support_outil=1, collier_outil=1, bague_reduction=2, porte_barreau=2, planche=None)
TAILLE = dict(bout_moteur=6, bout_palier=5, chariot=6, colonne=8, berceau=7, corps_broche=6, support_outil=6, collier_outil=6, bague_reduction=5, porte_barreau=5, planche=10)


def cyl(c, axe, r, a, b):
    """Peau cylindrique : centre c, axe 0/1/2, rayon, de a a b le long de l'axe."""
    o = [i for i in range(3) if i != axe]
    f = lambda X: (abs(np.hypot(X[:, o[0]]-c[o[0]], X[:, o[1]]-c[o[1]])-r) < 0.35) & (X[:, axe] > a-.05) & (X[:, axe] < b+.05)
    f.cercles = [([v if i == axe else c[i] for i in range(3)], axe, r) for v in (a, b)]
    return f


def disque(c, axe, r0, r1):
    """Anneau plan : centre c, normale axe."""
    o = [i for i in range(3) if i != axe]

    def f(X):
        d = np.hypot(X[:, o[0]]-c[o[0]], X[:, o[1]]-c[o[1]])
        return (abs(X[:, axe]-c[axe]) < 0.02) & (d > r0-.1) & (d < r1+.1)
    f.cercles = [(list(c), axe, r1)]
    return f


def rect(axe, v, lo, hi):
    o = [i for i in range(3) if i != axe]
    f = lambda X: (abs(X[:, axe]-v) < 0.02) & np.all((X[:, o] > np.array(lo)-.05) & (X[:, o] < np.array(hi)+.05), axis=1)
    f.rect = (v, lo, hi)
    return f


S2 = [(a, b) for a in (-1, 1) for b in (-1, 1)]
PORTS = {
    "bout_moteur": {**{f"pied{i}{s:+d}": disque((x, s*y, 0), 2, 2.6, 9) for i, (x, y) in enumerate(((22, 38), (55, 22.4))) for s in (-1, 1)},
                    **{f"tige{s:+d}": cyl((0, 32*s, 24), 0, 6.1, 37.8, 70) for s in (-1, 1)},
                    "butee": disque((51, 0, 24), 0, 8, 11)},
    "bout_palier": {**{f"pied{s:+d}": disque((10, s*22.4, 0), 2, 2.6, 9) for s in (-1, 1)}, **{f"tige{s:+d}": cyl((0, 32*s, 24), 0, 6.1, 0, 18) for s in (-1, 1)},
                    "palier": cyl((0, 0, 24), 0, 11.1, 13, 20)},
    "chariot": {**{f"douille{a:+d}{b:+d}": cyl((0, 32*b, 24), 0, 10.6, *((9.8, 40) if a > 0 else (-40, -9.8))) for a, b in S2},
                **{f"boulon{a:+d}{b:+d}": disque((30*a, 15*b, 48), 2, 4.3, 10) for a, b in S2}, "ecrou": disque((-36, 0, 24), 0, 5.5, 11.4),
                **{f"joue{a:+d}{b:+d}": disque((20*a, 37*b, 48), 2, 0, 6.5) for a, b in S2}},
    "colonne": {**{f"{n}{a:+d}{b:+d}": disque((15*a, 30*b, z), 2, 4.3, 12) for n, z in (("bas", 0), ("haut", 140)) for a, b in S2},
                **{f"z{z}{s:+d}": disque((x*s, -40, z), 1, 2.15, 9) for x, z in ((22.4, 15), (22.4, 100), (38, 133)) for s in (-1, 1)}},
    "berceau": {**{f"boulon{a:+d}{b:+d}": disque((30*a, 15*b, 0), 2, 4.3, 10) for a, b in S2}, **{f"joue{a:+d}{b:+d}": disque((20*a, 37*b, 0), 2, 0, 6.5) for a, b in S2}, **{f"pivot{s:+d}": disque((0, 30*s, 92), 1, 4.2, 28) for s in (-1, 1)},
                **{f"petit{s:+d}": disque((0, 30*s, 92), 1, 4.2, 10) for s in (-1, 1)}},
    "corps_broche": {**{f"pivot{s:+d}": disque((0, 29*s, 0), 1, 4.2, 28) for s in (-1, 1)}, **{f"petit{s:+d}": disque((0, 29*s, 0), 1, 4.2, 10) for s in (-1, 1)},
                     "rlt_av": cyl((0, 0, 0), 0, 21.1, 8, 20), "rlt_ar": cyl((0, 0, 0), 0, 21.1, -42, -30)},
    "support_outil": {**{f"boulon{a:+d}{b:+d}": disque((15*a, 0, 30*b), 1, 4.3, 10) for a, b in S2}, "face": disque((0, -22, 52), 1, 4.2, 45), "petit": disque((0, -22, 52), 1, 4.2, 12),
                      **{f"corniere{s:+d}": disque((15*s, -10, -30), 1, 4.3, 10) for s in (-1, 1)}},
    "collier_outil": {"face": disque((0, 0, 0), 1, 4.2, 45), "petit": disque((0, 0, 0), 1, 4.2, 12), "alesage": cyl((0, -50, 0), 2, 21.6, -17, 17)},
    "bague_reduction": {"ext": cyl((0, 0, 0), 2, 21.5, 3, 34), "int": cyl((0, 0, 0), 2, 10.1, 0, 34)},
    "porte_barreau": {"ext": cyl((0, 0, 0), 2, 21.5, 3, 37), "barreau": rect(0, -16.15, (-4.15, 38), (4.15, 62))},
    # planche posee : sous-face aux quatre coins ; dessus aux vis des axes X et Y (repere : coin de la planche)
    "planche": {**{f"coin{a:+d}{b:+d}": disque((200+180*a, 210+190*b, 0), 2, 0, 22) for a, b in S2},
                **{f"X{x}{s:+d}": disque((305+x-219, 65+s*y, 18), 2, 0, 16) for x, y in ((22, 38), (55, 22.4), (280, 22.4)) for s in (-1, 1)},
                **{f"Y{x}{s:+d}": disque((305+s*y, 65+325-x, 18), 2, 0, 16) for x, y in ((22, 38), (55, 22.4), (230, 22.4)) for s in (-1, 1)}},
}
def contours(piece):
    C, vu = [], set()
    for f in PORTS[piece].values():
        for c, a, r in getattr(f, "cercles", []):
            k = (tuple(np.round(c, 3)), a, r)
            if k not in vu:
                vu.add(k)
                C.append((c, a, r))
    # cylindres : seulement les bouts qui ne sont pas deja une arete du dessin
    if piece == "porte_barreau":
        C = [([0, 0, 37], 2, 21.5)]
    elif piece in ("bout_moteur", "bout_palier", "chariot", "corps_broche", "bague_reduction", "collier_outil"):
        C = [k for k in C if not any(k[0] == c[0] and k[2] == c[2] for f in PORTS[piece].values() if len(getattr(f, "cercles", [])) == 2 for c in f.cercles)]
    return C, [f.rect for f in PORTS[piece].values() if hasattr(f, "rect")]


_a, _b = (5+3*5**.5)/20, (5-5**.5)/20
GAUSS = np.array([[_b, _b, _b], [_a, _b, _b], [_b, _a, _b], [_b, _b, _a]])


def derivees(g):
    r, s, t = g
    u = 1-r-s-t
    # sommets 1-4, milieux 12 23 13 14 24 34 (ordre C3D10)
    N = np.array([u*(2*u-1), r*(2*r-1), s*(2*s-1), t*(2*t-1), 4*r*u, 4*r*s, 4*s*u, 4*t*u, 4*r*t, 4*s*t])
    d = np.array([[1-4*u]*3, [4*r-1, 0, 0], [0, 4*s-1, 0], [0, 0, 4*t-1], [4*(u-r), -4*r, -4*r], [4*s, 4*r, 0], [-4*s, 4*(u-s), -4*s], [-4*t, -4*t, 4*(u-t)], [4*t, 0, 4*r], [0, 4*t, 4*s]])
    return N, d


def elasticite(E, ratio, couche, nu=NU):
    """Matrice 6x6 (xx yy zz xy yz zx). ratio = module entre couches / dans la couche ; couche = axe d'impression."""
    S = np.zeros((6, 6))
    e = np.full(3, E, float)
    if couche is not None:
        e[couche] = E*ratio
    for i in range(3):
        for j in range(3):
            S[i, j] = 1/e[i] if i == j else -nu/max(e[i], e[j])
    for k, (i, j) in enumerate(((0, 1), (1, 2), (2, 0))):
        S[3+k, 3+k] = 2*(1+nu)/min(e[i], e[j])
    D = np.linalg.inv(S)
    assert np.linalg.eigvalsh(D).min() > 0
    return D


def matrices_b(X, E, g):
    N, d = derivees(g)
    J = np.einsum("ni,enj->eij", d, X[E])
    det = np.linalg.det(J)
    dx = np.einsum("eij,nj->eni", np.linalg.inv(J), d)
    B = np.zeros((len(E), 6, 30))
    n = np.arange(10)
    for c in range(3):
        B[:, c, 3*n+c] = dx[:, :, c]
    for k, (i, j) in enumerate(((0, 1), (1, 2), (2, 0))):
        B[:, 3+k, 3*n+i] = dx[:, :, j]
        B[:, 3+k, 3*n+j] = dx[:, :, i]
    return N, det, B


def raideur(X, E, D):
    ke = np.zeros((len(E), 30, 30))
    for g in GAUSS:
        _, det, B = matrices_b(X, E, g)
        assert det.min() > 0
        ke += np.einsum("eki,kl,elj,e->eij", B, D, B, det/24, optimize=True)
    d = (3*E[:, :, None]+np.arange(3)).reshape(len(E), 30)
    n = 3*len(X)
    return sp.csr_matrix((ke.ravel(), (np.repeat(d, 30, 1).ravel(), np.tile(d, (1, 30)).ravel())), (n, n))


def poids_peau(X, F, masque):
    """Aire portee par chaque noeud d'un port (triangles entierement dedans ; repartition coherente des T6 : milieux seuls)."""
    f = F[masque[F[:, :3]].all(1)]                    # sommets seulement : les milieux d'aretes droites sortent un peu du cercle
    a = np.linalg.norm(np.cross(X[f[:, 1]]-X[f[:, 0]], X[f[:, 2]]-X[f[:, 0]]), axis=1)/2
    w = np.zeros(len(X))
    for k in (3, 4, 5):
        np.add.at(w, f[:, k], a/3)
    return w


def port(X, w):
    """Matrice B (3n x 6) : torseur au centre du port -> efforts aux noeuds ; et le centre."""
    k = np.flatnonzero(w)
    c = (w[k, None]*X[k]).sum(0)/w[k].sum()
    r = X[k]-c
    A = np.zeros((len(k), 3, 6))
    A[:, [0, 1, 2], [0, 1, 2]] = 1
    A[:, 0, 4], A[:, 0, 5], A[:, 1, 3], A[:, 1, 5], A[:, 2, 3], A[:, 2, 4] = r[:, 2], -r[:, 1], -r[:, 2], r[:, 0], r[:, 1], -r[:, 0]
    G = np.linalg.inv(np.einsum("n,nij,nik->jk", w[k], A, A))
    return sp.csr_matrix((np.einsum("n,nij,jk->nik", w[k], A, G).ravel(), (np.repeat(3*k[:, None]+np.arange(3), 6, 1).ravel(), np.tile(np.arange(6), 3*len(k)))), (3*len(X), 6)), c


def rigide(X, c=(0, 0, 0)):
    r = X-np.array(c)
    R = np.zeros((3*len(X), 6))
    R[0::3, 0] = R[1::3, 1] = R[2::3, 2] = 1
    R[0::3, 4], R[0::3, 5], R[1::3, 3], R[1::3, 5], R[2::3, 3], R[2::3, 4] = r[:, 2], -r[:, 1], -r[:, 2], r[:, 0], r[:, 1], -r[:, 0]
    return R


def masse(X, E):
    """Volume, centre, inertie (mm5) au centre."""
    v, m1, m2 = 0, np.zeros(3), np.zeros((3, 3))
    for g in GAUSS:
        N, d = derivees(g)
        x = N@X[E]
        w = np.linalg.det(np.einsum("ni,enj->eij", d, X[E]))/24
        v += w.sum()
        m1 += w@x
        m2 += np.einsum("e,ei,ej->ij", w, x, x)
    c = m1/v
    m2 -= v*np.outer(c, c)
    return v, c, np.trace(m2)*np.eye(3)-m2


def condense(piece, h=None, ratio=0.8, garder=True, maillage=None, courbure=10):
    """Souplesse 6p x 6p a 1000 MPa, mouvement rigide retire. Q1 : equilibre verifie sur les reactions des appuis isostatiques."""
    import pypardiso
    X, E, F, vol, q = maillage or maille(piece, h or TAILLE[piece], cercles=contours(piece)[0], rects=contours(piece)[1], courbure=courbure)
    K = raideur(X, E, elasticite(1000, ratio, COUCHES[piece]))
    noms = list(PORTS[piece])
    Bs, C = [], []
    for n in noms:
        w = poids_peau(X, F, PORTS[piece][n](X))
        assert w.sum() > 1, f"{piece} {n} : port vide"
        b, c = port(X, w)
        Bs.append(b)
        C.append(c)
    B = sp.hstack(Bs).tocsr()
    C = np.array(C)
    v, cg, I = masse(X, E)
    R = rigide(X, cg)
    Rp = np.vstack([rigide(c[None], cg)[:3] for c in C]) if False else B.T@R            # mouvement rigide vu des ports
    # chargement autoequilibre : f - (repartition rigide) ; meme projection sur u : souplesse d'une piece libre
    G = np.linalg.inv(R.T@R)
    f = B.toarray()-R@(G@(R.T@B.toarray()))
    # trois noeuds non alignes, appui isostatique 3-2-1
    i = int(np.argmin(X.sum(1)))
    j = int(np.argmax(np.linalg.norm(X-X[i], axis=1)))
    k = int(np.argmax(np.linalg.norm(np.cross(X-X[i], X[j]-X[i]), axis=1)))
    t = (X[j]-X[i])/np.linalg.norm(X[j]-X[i])
    n = np.cross(t, X[k]-X[i])
    a = np.argsort(-abs(t))
    bl = [3*i, 3*i+1, 3*i+2, 3*j+a[1], 3*j+a[2], 3*k+int(np.argmax(abs(n)))]
    L = np.setdiff1d(np.arange(3*len(X)), bl)
    u = np.zeros_like(f)
    s = pypardiso.PyPardisoSolver()
    u[L] = s.solve(K[L][:, L].tocsr(), np.asfortranarray(f[L]))
    s.free_memory(everything=True)
    reac = abs((K@u-f)[bl]).max()/abs(f).max()
    u -= R@(G@(R.T@u))
    S = f.T@u
    S = (S+S.T)/2
    r = dict(noms=np.array(noms), centres=C, S=S, Rp=Rp, volume=v, cg=cg, inertie=I, qualite=q, vol_cao=vol, reaction=reac, noeuds=len(X), h=h or TAILLE[piece])
    if garder:
        r.update(X=X, E=E, F=F, U=u.astype(np.float32))
    return r


def contraintes(X, E, u, D, B=None):
    """Tenseur (xx yy zz xy yz zx) moyen par element aux 4 points de Gauss : (e, 4, 6)."""
    ue = u.reshape(-1, 3)[E].reshape(len(E), 30)
    return np.stack([np.einsum("kl,eli,ei->ek", D, matrices_b(X, E, g)[2], ue, optimize=True) for g in GAUSS], 1)


def mises(s):
    return np.sqrt(.5*((s[..., 0]-s[..., 1])**2+(s[..., 1]-s[..., 2])**2+(s[..., 2]-s[..., 0])**2)+3*(s[..., 3:]**2).sum(-1))


def un(t):
    piece, ratio = t
    t0 = time.time()
    r = condense(piece, ratio=ratio, garder=ratio == 0.8)
    np.savez(CACHE/f"mod_{piece}_{int(ratio*100)}.npz", **r)
    return f"{piece:16} E_Z/E_XY {ratio:.2f}  {r['noeuds']:7} noeuds  reaction parasite {r['reaction']:.1e}  {time.time()-t0:.0f} s"


FINESSE = dict(grossier=(1.4, 8), reference=(1, 10), fin=(0.75, 14))       # taille relative, elements par tour de cercle


def convergence(t):
    piece, nom = t
    k, c = FINESSE[nom]
    r = condense(piece, h=TAILLE[piece]*k, garder=False, courbure=c)
    np.savez(CACHE/f"conv_{nom}_{piece}.npz", **r)
    return piece, nom, r["noeuds"], float(r["reaction"])


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True)
    P = [p for p in sys.argv[1:] if p in TAILLE] or list(TAILLE)
    with ProcessPoolExecutor(1 if "fin" in sys.argv else 2) as ex:
        if "--convergence" in sys.argv:
            for l in ex.map(convergence, [(p, n) for n in ([f for f in FINESSE if f in sys.argv] or FINESSE) for p in P]):
                print(*l, flush=True)
        else:
            for l in ex.map(un, [(p, r) for p in P for r in RATIOS if COUCHES[p] is not None or r == 0.8]):
                print(l, flush=True)
