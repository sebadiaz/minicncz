#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Comparaison simplifiee d'architectures : portique 3D de poutres, ressorts de liaison et liens rigides.
Boucle d'effort fermee (+F a la pointe, -F a la piece), deplacement RELATIF. Jeux comptes a part (travaux virtuels).
Criteres : criteres.md (ecrits avant execution). Unites : N, mm, rad ; sorties en um. Raideurs et jeux = HYPOTHESES.
Aucune mesure ; ni collisions, ni modes propres, ni fluage, ni resistance."""
import os
import sys
from functools import lru_cache
from pathlib import Path
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"cad"/"modules"))
import interfaces as I  # noqa: E402

I.controle()
v = I.v
F = v("commun", "effort_N")
ZP, ZO = v("porte_piece", "bp_z"), v("tete", "bo_z")
FACE = v("porte_piece", "face_finie_z")
LO = v("porte_outil", "pointe_sous_bo")

# (bas, moyen, haut) - hypotheses reprises de L8/L10 ; rot_patin, k_rotule : posees ici
RAID = dict(E_pla=(1600, 2500, 3500), k_patin=(2e4, 5e4, 1e5), r_patin=(2e6, 5e6, 1e7), k_vis=(5e3, 1e4, 2.5e4),
            k_rlt=(8e3, 2e4, 4e4), k_broche=(1e4, 2.5e4, 5e4), k_frein=(4e6, 1.2e7, 3e7), k_pied=(2e7, 5e7, 2e8),
            k_mandrin=(5e5, 2e6, 8e6), k_po=(3e6, 1e7, 3e7), k_cidx=(4e6, 1.2e7, 3e7), k_cmot=(30e3, 61e3, 120e3),
            ea_courroie=(5e3, 7.5e3, 1e4), k_rotule=(3e3, 1e4, 3e4))
# jeux (favorable, central, defavorable), mm ; courroie C : mm au rayon primitif
JEUX = dict(patin=(.002, .005, .015), vis=(.005, .02, .10), rlt=(.003, .01, .03), rotule=(.005, .02, .05),
            courroie_c=(.05, .10, .25))
E_AL, G_AL, E_AC, G_AC, E_WC = 70e3, 26e3, 210e3, 80e3, 600e3


# Explorations hors criteres (jamais utilisees pour departager). Defaut : convention L8/L10, deux paliers axiaux.
OPT = dict(axial_un_seul=False, ep_bras_outil=None, E_tige=None)


def Ry(t):
    c, s = np.cos(np.radians(t)), np.sin(np.radians(t))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def Rz(t):
    c, s = np.cos(np.radians(t)), np.sin(np.radians(t))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def S(r):
    return np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])


def rect(h, t):
    """Section pleine : h suivant la direction 'haut', t suivant la troisieme. (aire, Ih, It, J)."""
    a, b = max(h, t), min(h, t)
    return h*t, t*h**3/12, h*t**3/12, a*b**3*(1/3-0.21*b/a*(1-b**4/(12*a**4)))


def rond(d, di=0.0):
    I_ = np.pi*(d**4-di**4)/64
    return np.pi*(d*d-di*di)/4, I_, I_, 2*I_


TUBE_COL = (670, 1.84e5, 5.6e5, 4.3e5)      # tube 80x40 : I flexion suivant le petit cote, puis le grand (L10)
TUBE_EMB = (1140, 5.4e5, 3.2e6, 1.48e6)     # tube 150x50


class Meca:
    def __init__(s, h, jeu, sec):
        s.h, s.jeu, s.sec = h, jeu, sec      # raideurs, jeux, facteur de dimension des sections imprimees
        s.pos, s.maitre, s.elems, s.n = {}, {}, [], 0

    def nd(s, p, maitre=None):
        s.n += 1
        s.pos[s.n] = np.array(p, float)
        if maitre is not None:
            while maitre in s.maitre:
                maitre = s.maitre[maitre]
            s.maitre[s.n] = maitre
        return s.n

    def poutre(s, grp, a, b, sec, E, G, haut):
        d = s.pos[b]-s.pos[a]; L = np.linalg.norm(d); e1 = d/L
        e2 = np.array(haut, float); e2 -= (e2@e1)*e1
        if np.linalg.norm(e2) < 1e-6:
            e2 = np.cross(e1, [1.0, 0.3, 0.1])
        e2 /= np.linalg.norm(e2); R = np.column_stack([e1, e2, np.cross(e1, e2)])
        A, Ih, It, J = sec
        K = np.zeros((12, 12))

        def add(idx, m):
            for i, p in enumerate(idx):
                for j, q in enumerate(idx):
                    K[p, q] += m[i][j]
        add((0, 6), np.array([[1, -1], [-1, 1]])*E*A/L)
        add((3, 9), np.array([[1, -1], [-1, 1]])*G*J/L)
        for (u, th, I_, sg) in ((1, 5, Ih, 1), (2, 4, It, -1)):
            k = E*I_/L**3
            add((u, th, u+6, th+6), k*np.array([[12, sg*6*L, -12, sg*6*L], [sg*6*L, 4*L*L, -sg*6*L, 2*L*L],
                                                [-12, -sg*6*L, 12, -sg*6*L], [sg*6*L, 2*L*L, -sg*6*L, 4*L*L]]))
        T = np.zeros((12, 12))
        for i in range(4):
            T[3*i:3*i+3, 3*i:3*i+3] = R
        s.elems.append((grp, a, b, T@K@T.T, None))

    def pla(s, grp, a, b, h, t, haut):
        E = s.h["E_pla"]
        s.poutre(grp, a, b, rect(h*s.sec, t*s.sec), E, E/2.7, haut)

    def ressort(s, grp, a, b, kt, kr=(0, 0, 0), R=np.eye(3), jt=(0, 0, 0), jr=(0, 0, 0)):
        assert np.allclose(s.pos[a], s.pos[b]), grp
        k = np.r_[kt, kr].astype(float) + 1e-4          # degres libres : raideur negligeable
        T = np.zeros((6, 6)); T[:3, :3] = R; T[3:, 3:] = R
        D = np.diag(k)@T.T
        K6 = T@D
        K = np.block([[K6, -K6], [-K6, K6]])
        s.elems.append((grp, a, b, K, (D, np.r_[jt, jr].astype(float))))

    def liaison(s, grp, p, ma, mb, **kw):
        """Ressort au point p entre le solide portant le noeud ma et celui portant mb."""
        s.ressort(grp, s.nd(p, ma), s.nd(p, mb), **kw)

    # ---- resolution ----
    def resoudre(s, sol, outil, piece):
        maitres = [i for i in range(1, s.n+1) if i not in s.maitre and i != sol]
        col = {m: 6*k for k, m in enumerate(maitres)}
        N = 6*len(maitres)

        def T(i):                               # noeud i = T . degres de liberte de son maitre (None : sol)
            m = s.maitre.get(i, i)
            if m == sol:
                return None
            B = np.eye(6); B[:3, 3:] = -S(s.pos[i]-s.pos[m])
            return col[m], B
        Kr = np.zeros((N, N))
        for _, a, b, Ke, _ in s.elems:
            bl = [(0, T(a)), (6, T(b))]
            for i, ta in bl:
                for j, tb in bl:
                    if ta and tb:
                        Kr[ta[0]:ta[0]+6, tb[0]:tb[0]+6] += ta[1].T@Ke[i:i+6, j:j+6]@tb[1]
        assert np.allclose(s.pos[outil], s.pos[piece])
        Fr = np.zeros((N, 3))
        for noeud, sg in ((outil, 1), (piece, -1)):
            t = T(noeud)
            if t:                             # noeud au sol : aucune charge a placer
                Fr[t[0]:t[0]+6] += sg*t[1].T[:, :3]
        d = np.sqrt(np.diag(Kr))
        assert d.min() > 0, "degre de liberte flottant"
        X = np.linalg.solve(Kr/np.outer(d, d), Fr/d[:, None])/d[:, None]
        U = np.zeros((6*s.n, 3))
        for i in range(1, s.n+1):
            t = T(i)
            if t:
                U[6*i-6:6*i] = t[1]@X[t[0]:t[0]+6]
        C = U[6*outil-6:6*outil-3]-U[6*piece-6:6*piece-3]
        return U, C

    def evalue(s, sol, outil, piece, normale):
        U, C = s.resoudre(sol, outil, piece)
        w, V = np.linalg.eigh((C+C.T)/2)
        f = V[:, -1]; d = F*1000*w[-1]
        contrib = {}
        for grp, a, b, Ke, _ in s.elems:
            ue = U[np.r_[6*a-6:6*a, 6*b-6:6*b]]@f
            contrib[grp] = contrib.get(grp, 0.0)+F*1000*ue@Ke@ue
        assert abs(sum(contrib.values())-d) < 1e-3*d, (sum(contrib.values()), d)       # controle V2
        jeu, detail = 0.0, {}
        for grp, a, b, _, jr in s.elems:
            if jr is None:
                continue
            D, j = jr
            eff = D@((U[6*b-6:6*b]-U[6*a-6:6*a])@normale)      # efforts dans la liaison sous 1 N sur la normale
            x = np.abs(eff)@j*1000
            jeu += x
            detail[grp] = detail.get(grp, 0.0)+x
        return d, F*1000*np.linalg.norm(C.T@normale), jeu, contrib, detail


# ---------------- operations temoins (memes points et angles pour toutes les variantes) ----------------
def poses():
    """(mode, nom, point piece, bp, bo, c, normale dans le repere piece)."""
    z, xr, out = FACE, v("commun", "piece_d")/2, []
    for x in (-xr, -xr/2, 0.0):
        out.append(("tournage", "dressage", (x, 0, z), 0, 0, 0, (0, 0, 1)))
    for h in (z+1, z/2, -2.0):
        out.append(("tournage", "chariotage", (-xr, 0, h), 0, 0, 0, (-1, 0, 0)))
    for h in (z, z-12):
        out.append(("alesage", "alesage", (-4, 0, h), 0, 0, 0, (-1, 0, 0)))
    for c in (0, 180):
        for y in (-10, 10):
            for h in (z-12, z-6):
                q = Rz(c).T@[-13, y, h]
                out.append(("fraisage", "meplat", tuple(q), 90, 0, c, tuple(Rz(c).T@[-1, 0, 0])))
    for h in (z-9,):
        out.append(("fraisage", "percage radial", tuple(Rz(90).T@[-xr, 0, h]), 90, 0, 90, tuple(Rz(90).T@[-1, 0, 0])))
    out.append(("fraisage", "percage 45", (-9, 0, z), 45, 0, 0, (0, 0, 1)))
    for bp, bo in ((0, 30), (0, -30), (30, 30), (60, -30)):                    # orientations independantes
        out.append(("fraisage", "orientations", (-9, 0, z), bp, bo, 0, (0, 0, 1)))
    return out


# ---------------- sous-ensembles communs ----------------
def guide(m, grp, axe, pts, vis, ma, mb, orient="h"):
    """4 patins + vis entre les solides ma (cote bati) et mb (mobile). axe : direction du mouvement."""
    h, j = m.h, m.jeu
    i = "xyz".index(axe)
    for p in pts:
        kt = np.full(3, h["k_patin"]); kt[i] = 0
        jt = np.full(3, j["patin"]); jt[i] = 0
        m.liaison("bati:"+grp, p, ma, mb, kt=kt, kr=(h["r_patin"],)*3, jt=jt)
    kt = np.zeros(3); kt[i] = h["k_vis"]
    jt = np.zeros(3); jt[i] = j["vis"]
    m.liaison("bati:"+grp, vis, ma, mb, kt=kt, jt=jt)


def paliers(m, grp, pts, axe, k, ma, mb, krot=0.0):
    """Deux roulements sur l'axe 'axe' (axial sur le premier) ; blocage en rotation reparti (frein serre)."""
    a = np.array(axe, float); a /= np.linalg.norm(a)
    e = np.cross(a, [0.0, 1.0, 0.0] if abs(a[1]) < 0.9 else [1.0, 0, 0]); e /= np.linalg.norm(e)
    R = np.column_stack([a, e, np.cross(a, e)])
    for n, p in enumerate(pts):
        m.liaison(grp, p, ma, mb, kt=(k if n == 0 else 0, k, k), kr=(krot/len(pts), 0, 0), R=R,
                  jt=(m.jeu["rlt"] if n == 0 else 0, m.jeu["rlt"], m.jeu["rlt"]))


def broche_piece(m, carter, monde, axe, mode, coupe):
    """Broche C + mandrin. monde(s) : point de l'axe a la cote s (repere piece, relative au pivot). Retourne le noeud piece."""
    h = m.h
    z1, z2 = v("porte_piece", "broche_paliers_z")
    arbre = m.nd(monde(z2))
    haut, nez = m.nd(monde(z1)), m.nd(monde(v("porte_piece", "mandrin_appui_z")))
    m.poutre("piece:arbre broche", arbre, haut, rond(30, 12), E_AC, G_AC, (1, 0, 0))
    m.poutre("piece:arbre broche", haut, nez, rond(30, 12), E_AC, G_AC, (1, 0, 0))
    paliers(m, "piece:roulements broche", [monde(z1), monde(z2)], axe, h["k_broche"], carter, arbre)
    r = v("transmissions", "c_rayon_poulie")
    if mode == "fraisage" and v("transmissions", "frein_c_indexe"):
        kc, jc = h["k_cidx"], 0.0
    else:
        km = h["k_cmot"]*(v("transmissions", "c_rapport")/1.75)**2
        kc, jc = 1/(1/km+1/(2*h["ea_courroie"]/57.0*r**2)), m.jeu["courroie_c"]/r
    a = np.array(axe, float)
    e = np.cross(a, [0.0, 1.0, 0.0]); e /= np.linalg.norm(e)
    R = np.column_stack([a, e, np.cross(a, e)])
    m.liaison("piece:axe C", monde(z2), carter, arbre, kt=(0, 0, 0), kr=(kc, 0, 0), R=R, jr=(jc, 0, 0))
    mandrin = m.nd(monde(v("porte_piece", "mandrin_appui_z")))
    m.ressort("piece:serrage mandrin", nez, mandrin, kt=(1e7,)*3, kr=(h["k_mandrin"],)*3)
    return m.nd(coupe, mandrin)


def cartouche(m, logement, pointe, at, mode, appui):
    """Cartouche commune. at : axe unitaire vers la pointe ; appui : hauteur du serrage au-dessus de la pointe."""
    h = m.h
    P_ = lambda s: pointe-at*s          # s : distance au-dessus de la pointe
    corps = m.nd(P_(appui))
    m.liaison("outil:serrage cartouche", P_(appui), logement, corps, kt=(1e7,)*3, kr=(h["k_po"],)*3)
    bas = LO-v("porte_outil", "broche_paliers")[0]
    haut = LO-v("porte_outil", "broche_paliers")[1]
    if mode == "fraisage":
        arbre = m.nd(P_(haut)); av = m.nd(P_(bas))
        paliers(m, "outil:roulements broche outil", [P_(bas), P_(haut)], at, h["k_broche"], corps, arbre)
        m.liaison("outil:roulements broche outil", P_(bas), corps, av, kt=(0, 0, 0), kr=(0, 0, 0))
        m.poutre("outil:arbre outil", arbre, av, rond(12), E_AC, G_AC, (1, 0, 0))
        d, L = v("porte_outil", "fraise")
        col = m.nd(P_(L)); tip = m.nd(pointe)
        m.poutre("outil:arbre outil", av, col, rond(12), E_AC, G_AC, (1, 0, 0))
        m.poutre("outil:outil", col, tip, rond(d), E_AC, G_AC, (1, 0, 0))
    else:
        d, L = v("porte_outil", "barre")
        sortie = L
        col = m.nd(P_(sortie)); tip = m.nd(pointe)
        ref = m.nd(P_(appui), corps)
        m.poutre("outil:corps porte-outil", ref, col, rond(30), E_AL, G_AL, (1, 0, 0))
        sec, E = (rond(d), E_WC) if mode == "alesage" else (rect(*v("porte_outil", "barreau")), E_AC)
        m.poutre("outil:outil", col, tip, sec, E, E/2.6, (1, 0, 0))
    return tip


# ---------------- variantes en serie : berceau + (colonne|portique) x (porte-a-faux|berceau d'outil) ----------------
def serie(m, pose, bati, tete, lo_piv=LO):
    mode, _, p, bp, bo, c, _ = pose
    h = m.h
    R_b, R_o = Ry(bp), Ry(bo)
    q = R_b@Rz(c)@np.array(p, float)                       # point de coupe relatif au pivot Bp
    at = R_o@[0.0, 0, -1]
    x = lo_piv*at[0]-q[0]
    y = q[1]
    z = ZP+q[2]-lo_piv*at[2]-ZO                            # cote du pivot Bo par rapport a sa position neutre
    yt = y if bati == "colonne" else 0.0                   # portique : Y porte la piece
    yp = 0.0 if bati == "colonne" else -y
    piv = np.array([x, yp, ZP])
    pointe = piv+q
    pz = ZO+z                                              # pivot Bo
    sol = m.nd((0, 0, -25))
    # --- piece : guidages ---
    xz = v("guidages", "x_z")
    base = sol
    if bati == "portique":
        yx, yy = v("guidages", "y_patins")
        ty = m.nd((0, yp, v("guidages", "y_z")+10))
        guide(m, "guidage Y + vis", "y", [(sx, yp+sy, v("guidages", "y_z")+10) for sx in (-yx, yx) for sy in (-yy, yy)],
              (0, yp, v("guidages", "y_vis_z")+10), sol, ty)
        base, xz = ty, xz+18
    tx = m.nd((x, yp, xz+20))
    px, py = v("guidages", "x_patins")
    guide(m, "guidage X + vis", "x", [(x+sx, yp+sy, xz) for sx in (-px, px) for sy in (-py, py)],
          (x, yp, xz+4), base, tx)
    mh, mt = v("porte_piece", "montant_section")
    md, be = v("porte_piece", "montant_demi_y"), v("porte_piece", "bp_demi_entraxe")
    ber = m.nd(piv)
    zb = v("porte_piece", "berceau_fond_z")
    W = lambda lx, ly, lz: piv+R_b@np.array([lx, ly, lz], float)
    br = v("porte_piece", "berceau_bras_y")
    bh, bt = v("porte_piece", "berceau_bras_section")
    fh, ft = v("porte_piece", "berceau_fond_section")
    carter = m.nd(W(0, 0, zb))
    paliers_bp = []
    for s in (-1, 1):
        a = m.nd((x, yp+s*md, v("porte_piece", "montant_pied_z")+(18 if bati == "portique" else 0)), tx)
        b = m.nd((x, yp+s*md, ZP))
        m.pla("piece:montants", a, b, mh, mt, (1, 0, 0))
        paliers_bp.append((s, b))
    for s, b in paliers_bp:
        pt = piv+[0, s*be, 0]
        na = m.nd(pt, b); nb = m.nd(pt, ber)
        kb = h["k_rlt"]
        ax = s < 0 or not OPT["axial_un_seul"]
        m.ressort("piece:roulements Bp + frein", na, nb, kt=(kb, kb if ax else 0, kb),
                  kr=(0, h["k_frein"]/2, 0), jt=(m.jeu["rlt"], m.jeu["rlt"] if s < 0 else 0, m.jeu["rlt"]))
        top = m.nd(W(0, s*br, 0), ber)
        coin = m.nd(W(0, s*br, zb))
        m.pla("piece:berceau", top, coin, bh, bt, R_b@[1.0, 0, 0])
        m.pla("piece:berceau", coin, carter, fh, ft, R_b@[0, 0, 1.0])
    axe = R_b@[0.0, 0, 1]
    n_piece = broche_piece(m, carter, lambda s: piv+axe*s, axe, mode, pointe)
    # --- outil ---
    W2 = lambda lx, ly, lz: np.array([0, yt, pz])+R_o@np.array([lx, ly, lz], float)
    pied_y = v("bati", "colonne_y")
    zp_x = v("guidages", "z_patins_x"); dz = v("guidages", "z_patins_dz")
    cs = v("tete", "chariot_section")
    E = h["E_pla"]

    def chariot_z(origine, face_y, zc):
        """Coulisse Z dans un plan y = face_y (colonne). Retourne le noeud du chariot."""
        ch = m.nd((0, face_y-4, zc))
        guide(m, "guidage Z + vis", "z", [(sx, face_y, zc+d) for sx in (-zp_x, zp_x) for d in dz],
              (v("guidages", "z_vis_x"), face_y+4, zc), origine, ch)
        return ch

    zc = pz if tete == "porte-a-faux" else pz+72+(LO-lo_piv)
    if bati == "colonne":
        yx, yy = v("guidages", "y_patins")
        ty = m.nd((0, yt+pied_y, 25))
        # banc : du guidage X au guidage Y
        a = m.nd((0, yt+pied_y+2.5, -25)); b = m.nd((x, 0, -25), sol)
        m.poutre("bati:embase", b, a, TUBE_EMB, E_AL, G_AL, (0, 0, 1))
        guide(m, "guidage Y + vis", "y", [(sx, yt+pied_y+2.5+sy, v("guidages", "y_z")) for sx in (-yx, yx)
                                          for sy in (-yy, yy)], (0, yt+pied_y+2.5, v("guidages", "y_vis_z")), a, ty)
        zpied = v("bati", "colonne_pied_z")                  # table Y supposee rigide
        bas = m.nd((0, yt+pied_y, zpied))
        m.liaison("bati:assemblages (pieds, traverse)", (0, yt+pied_y, zpied), ty, bas, kt=(1e6,)*3, kr=(h["k_pied"],)*3)
        haut = m.nd((0, yt+pied_y, zc+5))
        m.poutre("bati:colonne", bas, haut, TUBE_COL, E_AL, G_AL, (0, 1, 0))
        ch = chariot_z(haut, yt+v("tete", "z_guide_y"), zc)
    else:
        hx, demi, zt = v("bati", "portique_x"), v("bati", "portique_demi_entraxe"), v("bati", "traverse_z")
        centre = m.nd((hx, 0, -25))
        m.poutre("bati:embase", sol, centre, TUBE_EMB, E_AL, G_AL, (0, 0, 1))
        mil = m.nd((hx, 0, zt))
        for s in (-1, 1):
            f = m.nd((hx, s*demi, -25)); m.poutre("bati:embase", centre, f, TUBE_EMB, E_AL, G_AL, (0, 0, 1))
            bas = m.nd((hx, s*demi, -25))
            m.liaison("bati:assemblages (pieds, traverse)", (hx, s*demi, -25), f, bas, kt=(1e6,)*3, kr=(h["k_pied"],)*3)
            tete_col = m.nd((hx, s*demi, zt))
            m.poutre("bati:colonnes", bas, tete_col, TUBE_COL, E_AL, G_AL, (0, 1, 0))
            bout = m.nd((hx, s*demi, zt))
            m.liaison("bati:assemblages (pieds, traverse)", (hx, s*demi, zt), tete_col, bout, kt=(1e6,)*3, kr=(h["k_pied"],)*3)
            m.poutre("bati:traverse", bout, mil, TUBE_COL, E_AL, G_AL, (0, 0, 1))
        fx = hx-28                                           # plan des patins devant la traverse
        ch = m.nd((fx-10, 0, zt))
        guide(m, "guidage Z + vis", "z", [(fx, sy, zt+d) for sy in (-zp_x, zp_x) for d in dz], (fx+4, 30, zt), mil, ch)
    # --- tete ---
    if tete == "porte-a-faux":
        p1, p2 = v("tete", "bo_paliers_porte_a_faux")
        if bati == "colonne":
            fond = m.nd((0, yt+p1, pz)); arr = m.nd((0, yt+p2, pz))
            dep = m.nd((0, yt+103, pz), ch)
            m.pla("outil:chariot Z", dep, arr, cs[0], cs[1], (0, 0, 1))
            m.pla("outil:chariot Z", arr, fond, cs[0], cs[1], (0, 0, 1))
            nez = fond
        else:
            # coulant vertical puis bras horizontal en y jusqu'aux paliers
            coin = m.nd((0, yt+p2+16, zt)); bas = m.nd((0, yt+p2+16, pz))
            dep = m.nd((hx-38, 0, zt), ch)
            m.pla("outil:coulant Z", dep, coin, cs[0], cs[1], (0, 0, 1))
            m.pla("outil:coulant Z", coin, bas, cs[0], cs[1], (0, 1, 0))
            arr = m.nd((0, yt+p2, pz), bas); fond = m.nd((0, yt+p1, pz))
            m.pla("outil:coulant Z", arr, fond, cs[0], cs[1], (0, 0, 1))
            nez = fond
        tourillon = m.nd((0, yt+p2, pz))
        t1 = m.nd((0, yt+p1, pz)); t0 = m.nd((0, yt+34, pz)); corps = m.nd((0, yt, pz))
        m.poutre("outil:tete (tourillon)", tourillon, t1, rond(29*m.sec), E, E/2.7, (0, 0, 1))
        m.poutre("outil:tete (tourillon)", t1, t0, rond(29*m.sec), E, E/2.7, (0, 0, 1))
        for n, (pt, a, b) in enumerate((((0, yt+p1, pz), nez, t1), ((0, yt+p2, pz), arr, tourillon))):
            kb = h["k_rlt"]
            ax = n == 0 or not OPT["axial_un_seul"]
            m.liaison("outil:roulements Bo + frein", pt, a, b, kt=(kb, kb if ax else 0, kb),
                      kr=(0, h["k_frein"]/2, 0), jt=(m.jeu["rlt"], m.jeu["rlt"] if n == 0 else 0, m.jeu["rlt"]))
        logement = corps
        segments = [(t0, corps)]
    else:
        be_o = v("tete", "bo_demi_entraxe_berceau")
        abh, abt = v("tete", "bras_berceau_outil_section")
        yh = m.nd((0, yt, zc))
        if bati == "colonne":
            dep = m.nd((0, yt+103, zc), ch)
            m.pla("outil:coulant Z", dep, yh, cs[0], cs[1], (0, 0, 1))
        else:
            coude = m.nd((0, 0, zt))
            dep = m.nd((hx-38, 0, zt), ch)
            m.pla("outil:coulant Z", dep, coude, cs[0], cs[1], (0, 0, 1))
            m.pla("outil:coulant Z", coude, yh, cs[0], cs[1], (1, 0, 0))
        corps = m.nd((0, yt, pz))
        bouts = []
        for s in (-1, 1):
            haut = m.nd((0, yt+s*be_o, zc)); bas = m.nd((0, yt+s*be_o, pz))
            m.pla("outil:berceau d'outil", yh, haut, fh, ft, (0, 0, 1))
            m.pla("outil:berceau d'outil", haut, bas, abh, OPT["ep_bras_outil"] or abt, (1, 0, 0))
            bout = m.nd((0, yt+s*be_o, pz))
            kb = h["k_rlt"]
            ax = s < 0 or not OPT["axial_un_seul"]
            m.liaison("outil:roulements Bo + frein", (0, yt+s*be_o, pz), bas, bout, kt=(kb, kb if ax else 0, kb),
                      kr=(0, h["k_frein"]/2, 0), jt=(m.jeu["rlt"], m.jeu["rlt"] if s < 0 else 0, m.jeu["rlt"]))
            bouts.append(bout)
        logement = corps
        segments = [(b_, corps) for b_ in bouts]
    for a, b in segments:
        ch_, cw = v("tete", "corps_section")
        sec = rect(ch_*m.sec, cw*m.sec)
        Iz = np.pi*v("tete", "logement_d")**4/64
        sec = (sec[0]-np.pi*v("tete", "logement_d")**2/4, sec[1]-Iz, sec[2]-Iz, sec[3]-2*Iz)
        m.poutre("outil:corps de tete", a, b, sec, E, E/2.7, R_o@[1.0, 0, 0])
    appui = lo_piv+v("porte_outil", "appui_au_dessus_bo")
    outil = cartouche(m, logement, pointe, at, mode, appui)
    return sol, outil, n_piece, dict(x=x, y=y, z=z)


# ---------------- double tripode 3-PRS ----------------
AZ = (90, 210, 330)


@lru_cache(maxsize=None)
def pose_tripode(theta, a, Rb, L, sens):
    """Mouvement parasite (dx, dy, psi) annulant la composante tangentielle ; rotules et coulisseaux relatifs au centre."""
    q = np.zeros(3)
    loc = [np.array([a*np.cos(np.radians(t)), a*np.sin(np.radians(t)), 0]) for t in AZ]
    rad = [np.array([np.cos(np.radians(t)), np.sin(np.radians(t)), 0]) for t in AZ]
    tg = [np.array([-r[1], r[0], 0]) for r in rad]
    B = lambda q: [np.array([q[0], q[1], 0])+Ry(theta)@Rz(q[2])@l for l in loc]
    res = lambda q: np.array([b@t for b, t in zip(B(q), tg)])
    for _ in range(30):
        J = np.column_stack([(res(q+e*1e-6)-res(q))/1e-6 for e in np.eye(3)])
        q = q-np.linalg.solve(J, res(q))
    assert np.abs(res(q)).max() < 1e-8
    out = []
    for b, r, t in zip(B(q), rad, tg):
        ecart = b@r-Rb
        assert abs(ecart) < L, "pose inaccessible"
        out.append((b, r*Rb+[0, 0, b[2]-sens*np.sqrt(L*L-ecart**2)], r, t))
    return np.array([q[0], q[1], 0]), out


def tripode(m, pose, a, Rb, L):
    mode, _, p, bp, bo, c, _ = pose
    h = m.h
    hc = 100.0                                                 # plan des rotules -> point de coupe (L3)
    thp, tho = bp/2, bo-bp/2                                   # meme angle relatif, partage entre les deux cotes
    E = h["E_pla"]
    sol = m.nd((0, 0, -25))

    def cote(nom, base_noeud, centre, theta, sens):
        _, jambes = pose_tripode(theta, a, Rb, L, sens)
        plateforme = m.nd(centre)
        for B_, Sl, r, t in jambes:
            B_, Sl = centre+B_-_par(theta), centre+Sl-_par(theta)
            coul = m.nd(Sl)
            for dz in (-22.5, 22.5):                           # deux appuis du coulisseau (1 rail)
                m.liaison(f"{nom}:coulisseaux + vis", Sl+[0, 0, dz], base_noeud, coul,
                          kt=(h["k_patin"], h["k_patin"], 0), kr=(h["r_patin"],)*3,
                          jt=(m.jeu["patin"], m.jeu["patin"], 0))
            m.liaison(f"{nom}:coulisseaux + vis", Sl, base_noeud, coul, kt=(0, 0, h["k_vis"]), jt=(0, 0, m.jeu["vis"]))
            tige = m.nd(Sl); bout = m.nd(B_)
            for s in (-15, 15):                                # pivot : deux roulements, entraxe 30
                m.liaison(f"{nom}:pivots des jambes", Sl+t*s, coul, tige, kt=(h["k_rlt"],)*3,
                          jt=(m.jeu["rlt"],)*3)
            if OPT["E_tige"]:
                m.poutre(f"{nom}:tiges", tige, bout, rect(20, 16), OPT["E_tige"], OPT["E_tige"]/2.7, t)
            else:
                m.pla(f"{nom}:tiges", tige, bout, 20, 16, t)
            m.ressort(f"{nom}:rotules", bout, m.nd(B_, plateforme), kt=(h["k_rotule"],)*3, jt=(m.jeu["rotule"],)*3)
        return plateforme

    _par = lambda theta: pose_tripode(theta, a, Rb, L, 1)[0]
    # piece : base fixe, centre de plateforme a z = 100
    cp = np.array([0, 0, 100.0])
    # le centre de plateforme reste sur l'axe de la base a un mouvement parasite pres
    par_p = _par(thp)
    base_p = m.nd((0, 0, -25), sol)
    plat_p = cote("piece", base_p, cp+par_p, thp, 1)
    R_b = Ry(thp)                                              # meme empilement broche/mandrin qu'en serie
    q = R_b@(Rz(c)@np.array(p, float)-[0, 0, FACE])
    coupe = cp+par_p+R_b@[0, 0, hc]+q
    monde = lambda s: coupe-q+R_b@np.array([0, 0, s-FACE], float)
    carter = m.nd(monde(v("porte_piece", "broche_paliers_z")[0]), plat_p)
    axe = R_b@[0.0, 0, 1]
    n_piece = broche_piece(m, carter, monde, axe, mode, coupe)
    # outil : base portee par le portique, glissieres X/Y
    R_o = Ry(tho)
    at = R_o@[0.0, 0, -1]
    co = coupe-at*hc
    hx, demi = 130.0, v("bati", "portique_demi_entraxe")
    zt = 450.0
    centre = m.nd((hx, 0, -25))
    m.poutre("bati:embase", sol, centre, TUBE_EMB, E_AL, G_AL, (0, 0, 1))
    mil = m.nd((hx, co[1], zt))
    for s in (-1, 1):
        f = m.nd((hx, s*demi, -25)); m.poutre("bati:embase", centre, f, TUBE_EMB, E_AL, G_AL, (0, 0, 1))
        bas = m.nd((hx, s*demi, -25))
        m.liaison("bati:assemblages (pieds, traverse)", (hx, s*demi, -25), f, bas, kt=(1e6,)*3, kr=(h["k_pied"],)*3)
        tc = m.nd((hx, s*demi, zt))
        m.poutre("bati:colonnes", bas, tc, TUBE_COL, E_AL, G_AL, (0, 1, 0))
        bout = m.nd((hx, s*demi, zt))
        m.liaison("bati:assemblages (pieds, traverse)", (hx, s*demi, zt), tc, bout, kt=(1e6,)*3, kr=(h["k_pied"],)*3)
        m.poutre("bati:traverse", bout, mil, TUBE_COL, E_AL, G_AL, (0, 0, 1))
    yx, yy = v("guidages", "y_patins")
    ty = m.nd((hx, co[1], zt-20))
    guide(m, "guidage Y + vis", "y", [(hx+sx, co[1]+sy, zt-12) for sx in (-yy, yy) for sy in (-yx/2, yx/2)],
          (hx, co[1], zt-16), mil, ty)
    bras = m.nd((co[0], co[1], zt-40))
    px, py = v("guidages", "x_patins")
    guide(m, "guidage X + vis", "x", [(co[0]+sx, co[1]+sy, zt-30) for sx in (-px, px) for sy in (-py, py)],
          (co[0], co[1], zt-34), ty, bras)
    par_o = _par(tho)
    _, jo = pose_tripode(tho, a, Rb, L, -1)
    zb = co[2]+np.mean([s_[2] for _, s_, _, _ in jo])
    haut_base = m.nd((co[0], co[1], zt-40), bras)
    if abs(zt-40-zb) > 1:                                      # fut entre chariot XY et base du tripode outil
        base_o = m.nd((co[0], co[1], zb))
        m.poutre("outil:support de base", haut_base, base_o, TUBE_COL, E_AL, G_AL, (0, 1, 0))
    else:
        base_o = haut_base
    plat_o = cote("outil", base_o, co, tho, -1)
    outil = cartouche(m, plat_o, coupe, at, mode, v("porte_outil", "pointe_sous_bo")+v("porte_outil", "appui_au_dessus_bo"))
    return sol, outil, n_piece, dict(x=co[0], y=co[1], z=zb)


VARIANTES = {
    "A  colonne, tete en porte-a-faux (principe L10)": lambda m, p: serie(m, p, "colonne", "porte-a-faux"),
    "B  colonne, berceau d'outil (paliers opposes)": lambda m, p: serie(m, p, "colonne", "berceau"),
    "C  portique, tete en porte-a-faux": lambda m, p: serie(m, p, "portique", "porte-a-faux"),
    "D  portique, double berceau": lambda m, p: serie(m, p, "portique", "berceau"),
    "E  double berceau, pivot Bo a 25 mm du bec": lambda m, p: serie(m, p, "portique", "berceau",
                                                                    v("porte_outil", "pointe_sous_pivot_bec")),
    "F  double tripode 55/55/110": lambda m, p: tripode(m, p, 55, 55, 110),
    "G  double tripode 70/70/150": lambda m, p: tripode(m, p, 70, 70, 150),
}
NIV = ("bas", "moyen", "haut")
NJ = ("favorable", "central", "defavorable")


def raid(i):
    return {k: t[i] for k, t in RAID.items()}


def jeux(i):
    return {k: t[i] for k, t in JEUX.items()}


def evalue(nom, h, jeu, sec=1.0):
    res = []
    for pose in poses():
        m = Meca(h, jeu, sec)
        sol, outil, piece, ax = VARIANTES[nom](m, pose)
        mode, _, _, bp, _, c, n = pose
        nm = Ry(bp)@Rz(c)@np.array(n, float)
        if nom[0] in "FG":
            nm = Ry(bp/2)@Rz(c)@np.array(n, float)
        d, dn, j, contrib, detail = m.evalue(sol, outil, piece, nm)
        res.append(dict(d=d, dn=dn, jeu=j, contrib=contrib, detail=detail, pose=pose, axes=ax))
    return res


def controle_console():
    m = Meca(raid(1), jeux(1), 1.0)
    a, b, p = m.nd((0, 0, 0)), m.nd((100, 0, 0)), m.nd((100, 0, 0))
    m.poutre("t", a, b, rect(10, 10), 210e3, 80e3, (0, 0, 1))
    m.ressort("r", b, p, kt=(1e12,)*3, kr=(1e12,)*3)
    q = m.nd((100, 0, 0), a)
    _, C = m.resoudre(a, p, q)
    att = 100**3/(3*210e3*rect(10, 10)[1])
    assert abs(C[2, 2]/att-1) < 1e-3, (C[2, 2], att)
    print(f"V1 console : {C[2,2]:.6e} mm/N, analytique {att:.6e} : PASS")


def main(tirages=200, graine=1):
    controle_console()
    print("V2 somme des contributions = deplacement : verifie a chaque resolution (assert)")
    base = {n: [evalue(n, raid(i), jeux(i)) for i in range(3)] for n in VARIANTES}
    ref = list(VARIANTES)[0]
    a = max(r["d"] for r in base[ref][1])
    print(f"V3 reference A moyen {a:.1f} um contre L10 EF 65.8 um : ecart {100*(a/65.8-1):+.0f} % : "
          + ("PASS" if abs(a/65.8-1) <= 0.3 else "FAIL (valeurs absolues inutilisables)"))
    print("\n== P1/P2 : pire pose, um sous 5 N (fleche : norme [normale]) ; jeu pire cas sur la normale, a part")
    for n, r in base.items():
        print(f"{n}")
        print("   fleche  " + " | ".join(f"{NIV[i]} {max(x['d'] for x in r[i]):6.1f} [{max(x['dn'] for x in r[i]):6.1f}]" for i in range(3)))
        print("   jeu     " + " | ".join(f"{NJ[i]} {max(x['jeu'] for x in r[i]):6.0f}" for i in range(3)))
        w = max(r[1], key=lambda x: x["d"])
        print(f"   pire pose {w['pose'][0]}/{w['pose'][1]} bp={w['pose'][3]} bo={w['pose'][4]} ; principaux (um) : "
              + ", ".join(f"{k} {x:.1f}" for k, x in sorted(w["contrib"].items(), key=lambda t: -t[1])[:6]))
        cot = {s: sum(x for k, x in w["contrib"].items() if k.startswith(s)) for s in ("piece", "outil", "bati")}
        print("   cotes : " + ", ".join(f"{k} {x:.1f}" for k, x in cot.items()))
        wj = max(r[1], key=lambda x: x["jeu"])
        print("   jeu central, principaux (um) : "
              + ", ".join(f"{k} {x:.0f}" for k, x in sorted(wj["detail"].items(), key=lambda t: -t[1])[:5]))
        am = np.array([[x["axes"][k] for k in "xyz"] for x in r[1]])
        print("   positions demandees x/y/z : " + " ".join(f"[{am[:,i].min():.0f},{am[:,i].max():.0f}]" for i in range(3)))
        print("   fleche par operation (moyen) : " + ", ".join(
            f"{o} {max(x['d'] for x in r[1] if x['pose'][1] == o):.0f}" for o in dict.fromkeys(x['pose'][1] for x in r[1])))

    print("\n== E2 (partiel) : variante E, jeu vertical entre logement de palier Bo (R21) et palier Bp (R21), |y| superposes")
    for x in base[list(VARIANTES)[4]][1]:
        if x["pose"][1] in ("dressage", "alesage", "chariotage"):
            _, nom, p, bp = x["pose"][:4]
            g = (ZP+p[2]+v("porte_outil", "pointe_sous_pivot_bec")-21)-(ZP+21)
            print(f"   {nom:11s} h={p[2]:5.1f} : {g:6.1f} mm" + ("  INTERFERENCE possible" if g < 0 else ""))

    print("\n== Explorations HORS CRITERES (moyen, pire pose, um) : ne departagent rien")
    for titre, opt in (("reference du modele", {}), ("un seul palier axial par axe incline", dict(axial_un_seul=True)),
                       ("bras du berceau d'outil 24 mm au lieu de 12", dict(ep_bras_outil=24)),
                       ("tiges de tripode en aluminium plein 20x16", dict(E_tige=E_AL))):
        OPT.update(opt)
        print(f"  {titre:48s}" + " ".join(f"{n[0]} {max(x['d'] for x in evalue(n, raid(1), jeux(1))):6.1f}" for n in VARIANTES))
        OPT.update(axial_un_seul=False, ep_bras_outil=None, E_tige=None)

    print(f"\n== D1 : {tirages} tirages apparies (raideurs log-uniformes dans [bas, haut], sections imprimees 0,85-1,15), graine {graine}")
    g = np.random.default_rng(graine)
    pire = {n: [] for n in VARIANTES}
    for _ in range(tirages):
        h = {k: float(np.exp(g.uniform(np.log(t[0]), np.log(t[2])))) for k, t in RAID.items()}
        sec = float(g.uniform(0.85, 1.15))
        for n in VARIANTES:
            pire[n].append(max(x["d"] for x in evalue(n, h, jeux(1), sec)))
    pire = {n: np.array(x) for n, x in pire.items()}
    for n in VARIANTES:
        rr = pire[n]/pire[ref]
        print(f"  {n:50s} fleche med {np.median(pire[n]):6.1f} [p5 {np.percentile(pire[n],5):5.1f}, p95 {np.percentile(pire[n],95):6.1f}]"
              f"  X/A med {np.median(rr):.2f} [p5 {np.percentile(rr,5):.2f}, p95 {np.percentile(rr,95):.2f}]"
              f"  P(X/A<=0,75) {np.mean(rr <= 0.75):.2f}")
    print("\n  Matrice P(ligne / colonne <= 0,75) ; D1 exige >= 0,95")
    L = [n[0] for n in VARIANTES]
    print("     " + "  ".join(f"{c:>4s}" for c in L))
    for n in VARIANTES:
        print(f"  {n[0]}  " + "  ".join(f"{np.mean(pire[n]/pire[o] <= 0.75):4.2f}" for o in VARIANTES))
    J = {n: [round(float(max(x["jeu"] for x in base[n][i])), 1) for i in range(3)] for n in VARIANTES}   # 0,1 um : bruit
    print("\n== Departage (D1 et D2)")
    bat = {(n, o): np.mean(pire[n]/pire[o] <= 0.75) >= 0.95 and all(J[n][i] <= J[o][i] for i in range(3))
           for n in VARIANTES for o in VARIANTES if n != o}
    for n in VARIANTES:
        print(f"  {n[0]} bat : {[o[0] for o in VARIANTES if o != n and bat[n, o]]} ; "
              f"P1 {'PASS' if max(x['d'] for x in base[n][1]) <= 15 else 'FAIL'} ; "
              f"P2 {'PASS' if J[n][1] <= 15 else 'FAIL'}")


if __name__ == "__main__":
    main()
