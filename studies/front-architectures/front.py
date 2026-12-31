#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Front a cinq criteres des architectures A-E, J, K, M (hybride), R (repli). Regles : criteres.md (ecrit avant). N, mm ; um en sortie.
  python3 -B front.py controles | balayage | volumes | front      (dans cet ordre ; 2 processus ; < 5 min au total)
Raideurs et jeux : modules.csv, seul fichier a changer quand un module change. Aucune mesure."""
import csv
import importlib.util
import inspect
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path
os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np  # noqa: E402
import fcl  # noqa: E402
sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("equitable", ICI.parent/"comparaison-equitable"/"modele.py")
E = importlib.util.module_from_spec(_s); _s.loader.exec_module(E)
M = E.M
NPROC, N_GEO, N_LHS, GRAINE = 2, 40, 23, 20261230
VOL_MAX = 765e3                       # mm3, gabarit de A (comparaison equitable)
LIM_FDM, LIM_COND, LIM_ROT = 140.0, 100.0, 40.0
COURSES = dict(x=100.0, y=50.0, z=60.0)
R_COURROIE_B, R_GOUPILLE = 80*2/(2*np.pi), 40.0

# ---------------- entrees des modules ----------------
def lire(fichier=ICI/"modules.csv"):
    out = {}
    for r in csv.DictReader(open(fichier, encoding="utf-8")):
        out.setdefault(r["type"], {})[r["cle"]] = tuple(float(r[k]) for k in ("bas", "central", "haut"))
    for t, d in out.items():
        for k, x in d.items():
            assert t in ("raideur", "facteur", "jeu_libre", "jeu_tenu") and (min(x) > 0 or t[:3] == "jeu"), (t, k, x)
            assert x[0] <= x[1] <= x[2], ("bas <= central <= haut exige", k)
    assert out["jeu_libre"].keys() == out["jeu_tenu"].keys()
    assert set(M.RAID) <= set(out["raideur"]), "raideur manquante"
    return out


MOD = lire()
niv = lambda t, i: {k: x[i] for k, x in MOD[t].items()}

# ---------------- cotes surchargees sans toucher aux fichiers importes ----------------
OV, _v, _ZP = {}, M.v, M.ZP
M.v = lambda m, n: OV.get((m, n), _v(m, n))


def reprise(mod, nom, *chg):
    """Recompile en memoire une fonction importee en remplacant une cote ecrite en dur ; echoue si le texte a change."""
    t = inspect.getsource(getattr(mod, nom))
    for a, b in chg:
        assert t.count(a) == 1, (nom, a)
        t = t.replace(a, b)
    ns = dict(mod.__dict__); ns["LIBRE"] = LIBRE
    exec(compile(t, f"{nom} (cotes liberees)", "exec"), ns)
    return ns


LIBRE = dict(joug=72.0, demi=None, hx=130.0)      # hauteur du joug du berceau d'outil ; demi-largeur et recul du portique des tripodes
_ns = reprise(M, "serie", ("pz+72+(LO-lo_piv)", "pz+LIBRE['joug']+(LO-lo_piv)"))
_nt = reprise(E, "tripode", ("max(120.0, a+75)", "(LIBRE['demi'] or max(120.0, a+75))"), ("(-130.0 if incl else 130.0)", "(-LIBRE['hx'] if incl else LIBRE['hx'])"))


def serie(m, pose, bati, tete, lo):
    _ns.update(v=M.v, ZP=M.ZP)
    return (*_ns["serie"](m, pose, bati, tete, lo), M.Ry(pose[3]))


def famille(grp, jt):
    if "guidage" in grp:
        return "vis" if np.count_nonzero(jt) == 1 else "patin"
    for cle, f in ((":coulisseaux", "patin"), (":vis", "vis"), ("rotules", "rotule"), ("axe C", "courroie_c"),
                   ("piece:roulements broche", "rlt_broche_piece"), ("roulements", "rlt"), ("pivots", "rlt")):
        if cle in grp:
            return f
    raise KeyError(grp)


class Meca(E.Meca):
    """Ajouts : deux jeux (libre, tenu) par famille, jeu de courroie ou de goupille sur Bp et Bo, solides pour les collisions, repli R."""
    def __init__(s, h, jl, jt, repli=False, ech=1.0, hyb=True):
        base = dict(patin=jl["patin"]/2, vis=jl["vis"]/2, rlt=jl["rlt"]/2, rotule=jl["rotule"]/2, courroie_c=jl["courroie_c"]/2)
        i = max(jl["rlt"], 1e-9)
        base["rlt_axial"] = E.H.axial_depuis_radial(i, E.H.ROULEMENTS["r6806"]["bille"])/2
        super().__init__(h, base, 1.0, hyb, {})
        s.jl, s.jr, s.repli, s.f, s.tenus, s.boites, s.nv = jl, jt, repli, ech, {}, [], []

    def ressort(s, grp, a, b, kt, kr=(0, 0, 0), R=np.eye(3), jt=(0, 0, 0), jr=(0, 0, 0)):
        if s.repli and grp == "outil:roulements Bo + frein":
            return super().ressort("outil:interface boulonnee", a, b, (1e6,)*3, (s.h["k_pied"]/2,)*3)
        if grp == "piece:roulements broche":
            kt = tuple(x*s.h["k_broche_piece"]/s.h["k_broche"] for x in kt)
        pivot = grp in ("piece:roulements Bp + frein", "outil:roulements Bo + frein")
        super().ressort(grp, a, b, kt, kr, R, jt, jr)
        D, j = s.elems[-1][4]
        if not j.any():
            return
        f = famille(grp, j)
        lib, ten = j.copy(), j.copy()
        if f == "rlt_broche_piece":                                # jeux propres ; axial (indice 0) deduit
            ax = lambda x: E.H.axial_depuis_radial(x, E.H.ROULEMENTS["r6806"]["bille"])/2
            for t, w in ((lib, s.jl[f]), (ten, s.jr[f])):
                t[:3] = [(ax(w) if i == 0 else w/2) if j[i] else 0 for i in range(3)]
            if s.jr[f]:
                ten[0] = min(ten[0], s.jr[f]/2)                    # precharge axiale : residu axial = residu radial
        else:
            ten *= s.jr[f]/s.jl[f]
            if f == "rlt":
                ten = np.where(j > 0, s.jr[f]/2, 0.0)
        if pivot:                                                  # rotation y : courroie, ou goupille a main du repli
            c, r = ("goupille_b", R_GOUPILLE) if s.repli else ("courroie_b", R_COURROIE_B)
            lib[4], ten[4] = s.jl[c]/2/r, s.jr[c]/2/r
        s.elems[-1] = s.elems[-1][:4]+((D, lib),)
        s.tenus[len(s.elems)-1] = ten

    def poutre(s, grp, a, b, sec, E_, G, haut):
        if s.repli and grp == "outil:tete (tourillon)" and not getattr(s, "_r", False):
            s._r = True                                            # bras fixe de meme section que le chariot
            c = M.v("tete", "chariot_section")
            s.pla("outil:bras fixe", a, b, c[0], c[1], (0, 0, 1)); s._r = False
            return
        dim = {id(M.TUBE_COL): (40, 80), id(M.TUBE_EMB): (50, 150)}.get(id(sec))
        if dim:
            s.boites.append((grp, a, b, *dim, np.array(haut, float)))
        k = MOD_F.get(grp, 1.0)
        super().poutre(grp, a, b, sec, E_*k, G*k, haut)

    def pla(s, grp, a, b, h, t, haut):
        s.boites.append((grp, a, b, h*s.f, t*s.f, np.array(haut, float)))
        s.ech = {grp: s.f}
        n = len(s.elems)
        r = getattr(s, "_r", False); s._r = True
        super().pla(grp, a, b, h, t, haut)
        s._r = r
        s.nv.append((n, grp))


MOD_F = {k: x[1] for k, x in MOD.get("facteur", {}).items()}

# ---------------- variantes ----------------
SERIE = dict(A=("colonne", "porte-a-faux"), B=("colonne", "berceau"), C=("portique", "porte-a-faux"), D=("portique", "berceau"),
             E=("portique", "berceau"), R=("colonne", "porte-a-faux"))
NOMS = dict(A="colonne, tete en porte-a-faux", B="colonne, berceau d'outil", C="portique, tete en porte-a-faux", D="portique, double berceau",
            E="double berceau, pivot pres du bec", J="double tripode, petite plateforme", K="double tripode, grande plateforme",
            M="hybride : berceau piece, tripode outil", R="repli : A a tete fixe, indexage manuel")
_paf = dict(p1=(42, 60), p2=(80, 97), lo=(45, 95), zp=(150, 185), s=(.8, 1.6), dy=(-4, 0))
_ber = dict(bo=(40, 60), jo=(0, 40), lo=(45, 95), zp=(150, 185), s=(.8, 1.6), dy=(-4, 0))
_por = dict(hx=(60, 110), zp=(168, 203))                   # table Y sous X : 18 mm plus haut
_tri = dict(L=(60, 110), piv=(30, 60), s=(.8, 1.6), demi=(120, 200))
BOX = dict(A=_paf, B=_ber, C={**_paf, **_por, "dz": (20, 90)}, D={**_ber, **_por, "dz": (10, 50)},
           E={**_ber, "lo": (15, 40), **_por, "dz": (10, 50)}, R=_paf,
           J=dict(a=(45, 58), incl=(15, 45), hx=(100, 220), **_tri),
           K=dict(a=(58, 71.5), incl=(15, 45), hx=(100, 220), **_tri),
           M=dict(a=(45, 71.5), beta=(15, 30), zp=(168, 203), dy=(-4, 0), **_tri))
_ra = dict(p1=51, p2=88.5, lo=80, zp=175, s=1, dy=0)
_rb = dict(bo=46, jo=0, lo=80, zp=175, s=1, dy=0)
REF = dict(A=_ra, B=_rb, C={**_ra, "hx": 75, "dz": 84}, D={**_rb, "hx": 75, "dz": 12}, E={**_rb, "lo": 25, "hx": 75, "dz": 12}, R=_ra,
           J=dict(a=55, L=80, incl=30, piv=60, s=1, demi=130, hx=130), K=dict(a=70, L=65, incl=30, piv=60, s=1, demi=145, hx=130),
           M=dict(a=55, L=80, beta=30, piv=60, zp=175, s=1, dy=0, demi=130))
VARS, NIVEAU = list("ABCDEJKMR"), dict(R=1)
AXES = dict(J=9, K=9, M=7, R=4)
FAM = ("moteurs", "rails", "patins", "vis", "rlt_6806", "rlt_petits", "rotules", "courroies")
# vis : 2 petits roulements ; pivot de jambe : 2 ; broche outil : 2 ; broche C, Bp, Bo : 2 x 6806 ; jambe : 1 rail, 2 patins
ART = {**{n: (6, 6, 12, 3, 6, 8, 0, 4) for n in "ABCDE"}, "J": (9, 10, 20, 8, 2, 30, 6, 2), "K": (9, 10, 20, 8, 2, 30, 6, 2),
       "M": (7, 7, 14, 5, 4, 18, 3, 3), "R": (4, 6, 12, 3, 4, 8, 0, 2)}


def regle(n, p):
    """Surcharge des cotes d'interface pour la geometrie p."""
    OV.clear()
    s, dy = p["s"], p.get("dy", 0)
    M.ZP = p.get("zp", _ZP)
    OV["guidages", "x_patins"] = (30*s, 35*s)
    OV["guidages", "y_patins"] = (min(55*s, 56.0), 24*s)
    OV["guidages", "z_patins_dz"] = (-28*s, 35*s)
    for k, x in (("berceau_bras_y", 40), ("bp_demi_entraxe", 51.25), ("montant_demi_y", 59)):
        OV["porte_piece", k] = x+dy
    if "p1" in p:
        OV["tete", "bo_paliers_porte_a_faux"] = (p["p1"], p["p2"])
    if "bo" in p:
        OV["tete", "bo_demi_entraxe_berceau"] = p["bo"]
    LIBRE.update(joug=72.0+p.get("jo", 0), demi=p.get("demi"), hx=p.get("hx", 130.0))
    if n in "CDE":
        OV["bati", "portique_x"] = p["hx"]
        OV["bati", "traverse_z"] = M.ZP+26+(p["lo"] if n == "C" else 152+p["jo"])+p["dz"]


def plateforme_fdm(a):
    return a*np.sqrt(3)*np.cos(np.radians(15))+20


def dim_max(n, p):
    s = p["s"]
    d = [2*35*s+28, 2*min(55*s, 56)+28, 63*s+28 if n not in "JKM" else 0]
    if n in "ABCDEMR":
        d += [2*(59+p["dy"]+11), 92 if "bo" not in p else 2*p["bo"]+12]
    if n in "JKM":
        d.append(plateforme_fdm(p["a"]))
    return max(d)


def pose_var(n, p, pose):
    """Partage de l'angle relatif : J, K et M choisissent le leur ; la liberte est la meme pour les trois."""
    if n == "M":
        bo = float(np.clip(pose[4], -p["beta"], p["beta"]))
        return (*pose[:3], pose[3]-pose[4]+bo, bo, *pose[5:])
    return pose


def jambes_outil(m, nom, base, centre, R0, th, a, L, piv, sens):
    """Une plateforme 3-PRS (meme montage que le tripode de la comparaison equitable, verifie par controles())."""
    h = m.h
    par, jambes = M.pose_tripode(th, a, a, L, sens)
    plat = m.nd(centre)
    for B_, Sl, r, t in jambes:
        B_, Sl, r, t = centre+R0@(B_-par), centre+R0@(Sl-par), R0@r, R0@t
        axe = R0@[0.0, 0, 1]
        zloc = (Sl-m.pos[base])@axe
        pied, haut_t, coul = m.nd(Sl-axe*zloc, base), m.nd(Sl), m.nd(Sl)
        m.pla(f"{nom}:tours", pied, haut_t, 40, 30, r)
        for d in (-22.5, 22.5):
            m.liaison(f"{nom}:coulisseaux + vis", Sl+axe*d, haut_t, coul, kt=(h["k_patin"], h["k_patin"], 0), kr=(h["r_patin"],)*3,
                      R=R0, jt=(m.jeu["patin"], m.jeu["patin"], 0))
        m.liaison(f"{nom}:vis", Sl, haut_t, coul, kt=(0, 0, h["k_vis"]), R=R0, jt=(0, 0, m.jeu["vis"]))
        tige, bout = m.nd(Sl), m.nd(B_)
        for s in (-piv/2, piv/2):
            m.liaison(f"{nom}:pivots des jambes", Sl+t*s, coul, tige, kt=(h["k_rlt"],)*3, jt=(m.jeu["rlt"],)*3)
        m.pla(f"{nom}:tiges", tige, bout, 20, 16, t)
        m.ressort(f"{nom}:rotules", bout, m.nd(B_, plat), kt=(h["k_rotule"],)*3, jt=(m.jeu["rotule"],)*3)
    return plat


HC = 100.0                              # plan des rotules -> bec, comme la comparaison equitable


def base_hybride(p):
    """Hauteur fixe de la base d'outil : la plus haute demandee par les poses, comme base_z."""
    z = []
    for q in M.poses():
        _, _, pt, bp, bo, c, _ = pose_var("M", p, q)
        z.append((M.Ry(bp)@M.Rz(c)@np.array(pt, float))[2]+HC*np.cos(np.radians(bo)))
    return M.ZP+max(z)+p["L"]+p["a"]*np.sin(np.radians(p["beta"]))+34.5


def cote_piece(m, pose):
    """Partie piece de la variante D (tables X et Y, montants, berceau, broche) : le cote outil, construit apres, est efface."""
    m.h, h0 = m.h, m.h
    sol, _, piece, ax, _ = serie(m, pose, "portique", "berceau", HC)
    m.elems = [e for e in m.elems if max(e[1], e[2]) <= piece]
    m.tenus = {k: x for k, x in m.tenus.items() if k < len(m.elems)}
    m.boites = [b for b in m.boites if max(b[1], b[2]) <= piece]
    for i in range(piece+1, m.n+1):
        m.pos.pop(i); m.maitre.pop(i, None)
    m.n = piece
    for k in [k for k in m.vol if not k.startswith("piece:")]:
        m.vol.pop(k)
    m.mat = {"membres": 0.0, "bati": 0.0}
    return sol, piece, ax


def hybride(m, pose, p):
    zb = base_hybride(p)
    traverse = zb+45
    OV["bati", "traverse_z"], OV["bati", "portique_x"] = traverse+400, 75.0     # provisoire : efface avec le cote outil
    sol, piece, ax = cote_piece(m, pose)
    coupe = m.pos[piece].copy()
    at = M.Ry(pose[4])@[0.0, 0, -1]
    co = coupe-at*HC
    demi = p["demi"]
    mil = m.nd((co[0], 0, traverse))                                       # tables X et Y : l'outil reste sous la traverse
    hx = co[0]
    c0 = m.nd((hx, 0, -25), sol)
    for s in (-1, 1):
        f = m.nd((hx, s*demi, -25)); m.poutre("bati:embase", c0, f, M.TUBE_EMB, M.E_AL, M.G_AL, (0, 0, 1))
        bas, tc, bout = m.nd((hx, s*demi, -25)), m.nd((hx, s*demi, traverse)), m.nd((hx, s*demi, traverse))
        m.liaison("bati:assemblages (pieds, traverse)", (hx, s*demi, -25), f, bas, kt=(1e6,)*3, kr=(m.h["k_pied"],)*3)
        m.poutre("bati:colonnes", bas, tc, M.TUBE_COL, M.E_AL, M.G_AL, (0, 1, 0))
        m.liaison("bati:assemblages (pieds, traverse)", (hx, s*demi, traverse), tc, bout, kt=(1e6,)*3, kr=(m.h["k_pied"],)*3)
        m.poutre("bati:traverse", bout, mil, M.TUBE_COL, M.E_AL, M.G_AL, (0, 0, 1))
    base = m.nd((co[0], co[1], zb), mil)
    plat = jambes_outil(m, "outil", base, co, np.eye(3), pose[4], p["a"], p["L"], p["piv"], -1)
    outil = M.cartouche(m, plat, coupe, at, pose[0], M.LO+M.v("porte_outil", "appui_au_dessus_bo"))
    return sol, outil, piece, dict(x=ax["x"], y=ax["y"], z=zb), M.Ry(pose[3])


def construit(n, p, pose, h, jl, jt, ech=1.0, hyb=True):
    regle(n, p)
    m = Meca(h, jl, jt, n == "R", ech, hyb)
    q = pose_var(n, p, pose)
    if n in "JK":
        r = _nt["tripode"](m, q, p["a"], p["L"], p["incl"], p["piv"])
    elif n == "M":
        r = hybride(m, q, p)
    else:
        r = serie(m, q, *SERIE[n], p["lo"])
    return m, r, q


def angles(n, p, pose):
    """Inclinaisons absolues (piece, outil) et inclinaisons relatives a la base de chaque tripode."""
    q = pose_var(n, p, pose)
    if n in "JK":
        a, b = E.partage(q, p["incl"])
        return a, b, [("piece", a), ("outil", b+p["incl"])]
    return q[3], q[4], [("outil", q[4])] if n == "M" else []

# ---------------- cinematique : jacobienne, rotules, courses ----------------
def jacobienne(th, a, L):
    """Six lignes : effort le long de chaque jambe et effort dans l'axe de chaque pivot, au centre des rotules ; moment / a."""
    par, j = M.pose_tripode(th, a, a, L, 1)
    J = []
    for B_, Sl, _, t in j:
        u = (B_-Sl)/L
        for d in (u, t):
            J.append(np.r_[d, np.cross(B_-par, d)/a])
    s = np.linalg.svd(np.array(J), compute_uv=False)
    return s[0]/max(s[-1], 1e-12)


def poses_fe():
    return M.poses()


def poses_cine():
    """T1 (Ø25 x 15, face finie a z = 16 dans L10) et angles relatifs tous les 15 deg."""
    out = [("tournage", "T1 dressage", (0.0, 0, 16.0), 0, 0, 0, (0, 0, 1)), ("tournage", "T1 cylindre", (-12.5, 0, 17.0), 0, 0, 0, (-1, 0, 0)),
           ("tournage", "T1 epaulement", (-12.5, 0, 2.0), 0, 0, 0, (-1, 0, 0)), ("alesage", "T1 alesage", (-3.0, 0, 1.0), 0, 0, 0, (-1, 0, 0))]
    for rel in range(-30, 91, 15):
        out.append(("fraisage", f"angle {rel}", (-9.0, 0, M.FACE), max(rel, 0), max(-rel, 0), 0, (0, 0, 1)))
    return out


def axes_de(n, p, m, r):
    """Position de chaque axe motorise (mm, deg) dans la pose construite."""
    ax = r[3]
    out = dict(x=ax["x"], y=ax["y"])
    if n in "JK":
        R0 = M.Ry(-p["incl"]); bo = np.array([ax["x"], ax["y"], ax["z"]-45])
        for nom, R, o in (("piece", np.eye(3), np.zeros(3)), ("outil", R0, bo)):
            els = [e for e in m.elems if e[0] == nom+":vis"]
            for i, e in enumerate(els):
                out[f"{nom[0]}{i+1}"] = float((m.pos[e[1]]-o)@(R@[0, 0, 1.0]))
    elif n == "M":
        for i, e in enumerate(e for e in m.elems if e[0] == "outil:vis"):
            out[f"o{i+1}"] = float(m.pos[e[1]][2])
    else:
        out["z"] = ax["z"]
    return out

# ---------------- collisions ----------------
def cadre(z, x=None):
    z = z/np.linalg.norm(z)
    x = np.array([1.0, 0, 0]) if x is None else np.array(x, float)
    x = x-(x@z)*z
    if np.linalg.norm(x) < 1e-6:
        x = np.cross(z, [0.3, 1.0, 0.1])
    x /= np.linalg.norm(x)
    return np.column_stack([x, np.cross(z, x), z])


def corps(nom, forme, R, c):
    return [nom, fcl.CollisionObject(forme, fcl.Transform(R, np.array(c, float)))]


def capsule(nom, a, b, r):
    d = b-a
    return corps(nom, fcl.Capsule(r, float(np.linalg.norm(d))), cadre(d), (a+b)/2)


def solides(n, p, m, r, q, az=(0, 0), enc=1.0):
    """Volumes simples. Prefixe P (chaine piece), O (chaine outil), B (bati fixe). enc : encombrement du mandrin et de l'outil.
    az : azimut des moteurs de C et de broche ; tripodes : entre deux jambes ; serie : +x ou -x."""
    s = []
    cote = lambda g: "B" if g in ("bati:colonnes", "bati:traverse", "bati:embase") else "P" if g.startswith("piece") else "O"
    for grp, a, b, h, t, haut in m.boites:
        A, B = m.pos[a], m.pos[b]
        L = float(np.linalg.norm(B-A))
        if L < 1:
            continue
        nom = cote(grp)+":"+grp.split(":")[1]
        if grp.endswith("tiges"):
            s.append(capsule(nom, A, B, 9.0)); continue
        c = (A+B)/2
        if grp.endswith("tours"):                                 # tour derriere le patin et le corps de jambe ; depasse de 35
            ax = (B-A)/L
            c = c+haut/np.linalg.norm(haut)*43+ax*17.5; L += 35
        s.append(corps(nom, fcl.Box(h, t, L), cadre(B-A, haut), c))
    outil, piece = r[1], r[2]
    tip = m.pos[outil]
    thp, tho, trip = angles_q(n, p, q)
    Rp, Ro = M.Ry(thp), M.Ry(tho)
    pt = np.array(q[2], float)
    o = tip-Rp@M.Rz(q[5])@pt                                      # origine du repere piece (pivot Bp en serie)
    cyl = lambda nom, R, org, r_, z0, z1, x=0.0, y=0.0: corps(nom, fcl.Cylinder(r_, z1-z0), R, org+R@np.array([x, y, (z0+z1)/2]))
    s += [cyl("P:mandrin", Rp, o, 25*enc, -50, -5), cyl("P:piece", Rp, o, 15, -5, 25), cyl("P:broche", Rp, o, 30, -95, -50)]
    ca, sa = np.cos(np.radians(az[0])), np.sin(np.radians(az[0]))
    s.append(corps("P:moteur C", fcl.Box(42, 42, 40), Rp, o+Rp@[60*ca, 60*sa, -64]))
    ca, sa = np.cos(np.radians(az[1])), np.sin(np.radians(az[1]))
    lo = p.get("lo", 80)
    s += [cyl("O:bec", Ro, tip, 3 if q[0] == "fraisage" else 2, 0.5, 30), cyl("O:nez", Ro, tip, 10*enc if q[0] == "fraisage" else 15*enc, 30.5, 52),
          cyl("O:cartouche", Ro, tip, 20*enc, 52, 118), cyl("O:moteur broche", Ro, tip, 21, 50, 117, 52*ca, 52*sa)]
    if n not in "JKM":
        s.append(corps("O:tete", fcl.Box(56, 60, 60), Ro, tip+Ro@[0, 0, 85]))
        if lo < 55:                                               # pivot sous la tete : joues jusqu'au pivot
            ys = (p["bo"],) if "bo" in p else (38,)
            for y in ([-ys[0], ys[0]] if "bo" in p else ys):
                s.append(corps("O:joue", fcl.Box(40, 10, 95-lo+20), Ro, tip+Ro@[0, y, (95+lo-20)/2]))
    else:
        for nom, th in trip:                                      # plateforme : moyeu et trois bras jusqu'aux rotules
            pre = "P" if nom == "piece" else "O"
            B_ = [m.pos[e[1]] for e in m.elems if e[0] == nom+":rotules"]
            c = sum(B_)/3
            s += [capsule(pre+":plateforme", c+(b-c)*0.3, b, 8.0) for b in B_]
    if n not in "JK":
        px, py = M.v("guidages", "x_patins")
        ty = [e for e in m.elems if e[0] == "bati:guidage X + vis"][:4]
        c = sum(m.pos[e[1]] for e in ty)/4
        s.append(corps("P:table X", fcl.Box(max(110, 2*px+28), max(2*M.v("porte_piece", "montant_demi_y")+22, 2*py+28), 10), np.eye(3), c+[0, 0, 20]))
    return s


def angles_q(n, p, q):
    if n in "JK":
        a, b = E.partage(q, p["incl"])
        return a, b, [("piece", a), ("outil", b)]
    return q[3], q[4], [("outil", q[4])] if n == "M" else []


BAS = ("broche", "mandrin", "piece", "moteur C", "berceau", "bec", "nez", "cartouche", "moteur broche", "tete", "joue", "plateforme", "tiges")


def paires(s, volume=False):
    """Paires a controler ; les corps assembles entre eux sont ecartes et enumeres ici."""
    out = []
    for i, (a, _) in enumerate(s):
        for j in range(i+1, len(s)):
            b = s[j][0]
            x, y = (a, b) if a[0] <= b[0] else (b, a)            # ordre B, O, P
            u, w = x[2:], y[2:]
            if x[0] != y[0]:
                if x[0] == "O" and w == "piece" and (u == "bec" or volume):
                    continue
                if volume and w == "piece":
                    continue
                if x[0] == "B" and not (w in BAS or (w in ("montants", "tours", "berceau d'outil") and u != "embase")):
                    continue
                if x[0] == "B" and u == "embase" and w == "tiges":
                    continue
                out.append((i, j))
            elif x[0] == "P" and {u, w} & {"broche", "moteur C", "mandrin"} and {u, w} & {"tiges", "tours", "montants", "table X"}:
                out.append((i, j))
            elif x[0] == "O" and {u, w} & {"cartouche", "moteur broche", "nez"} and {u, w} & {"tiges", "tours", "berceau d'outil", "coulant Z", "colonne", "support de base"}:
                out.append((i, j))
            elif {u, w} == {"plateforme", "tours"}:
                out.append((i, j))
    return out


REQ, RES = fcl.CollisionRequest(), None


def touche(s, prs):
    out = set()
    for i, j in prs:
        if fcl.collide(s[i][1], s[j][1], REQ, fcl.CollisionResult()):
            out.add(tuple(sorted((s[i][0], s[j][0]))))
    return out


def azimuts(n):
    """Places des moteurs de C et de broche : entre deux jambes, ou +x / -x pour une tete en serie."""
    return ((30, 150, 270) if n in "JK" else (0,)), ((30, 150, 270) if n in "JKM" else (0, 180))


def conflits(n, p, cons):
    """Corps sans moteurs d'abord ; puis chaque moteur a sa meilleure place ; puis controle complet a ces places."""
    ap, ao = azimuts(n)
    fixe, mp, mo = set(), {a: set() for a in ap}, {a: set() for a in ao}
    for (m, r, q), _ in cons:
        for i in range(max(len(ap), len(ao))):
            a, b = ap[min(i, len(ap)-1)], ao[min(i, len(ao)-1)]
            s = solides(n, p, m, r, q, (a, b))
            pr = paires(s)
            tag = lambda i_, j_: {s[i_][0], s[j_][0]} & {"P:moteur C", "O:moteur broche"}
            if i == 0:
                fixe |= {(q[1], *t) for t in touche(s, [x for x in pr if not tag(*x)])}
            if i < len(ap):
                mp[a] |= {(q[1], *t) for t in touche(s, [x for x in pr if tag(*x) == {"P:moteur C"}])}
            if i < len(ao):
                mo[b] |= {(q[1], *t) for t in touche(s, [x for x in pr if tag(*x) == {"O:moteur broche"}])}
    a, b = min(ap, key=lambda k: len(mp[k])), min(ao, key=lambda k: len(mo[k]))
    pris = fixe | mp[a] | mo[b]
    if not pris:
        for (m, r, q), _ in cons:
            s = solides(n, p, m, r, q, (a, b))
            pris |= {(q[1], *t) for t in touche(s, [x for x in paires(s) if {s[x[0]][0], s[x[1]][0]} == {"P:moteur C", "O:moteur broche"}])}
    return pris, (a, b)

# ---------------- evaluation d'une geometrie ----------------
def fleche(m, r, q, n, p):
    sol, outil, piece, _, Rn = r
    nm = Rn@M.Rz(q[5])@np.array(q[6], float)
    U, C = m.resoudre(sol, outil, piece)
    w, V = np.linalg.eigh((C+C.T)/2)
    jl = jt = 0.0
    det, nl, eff = {}, 0, {}
    f = V[:, -1]
    ener = {}
    for i, (grp, a, b, Ke, jr) in enumerate(m.elems):
        ue = np.r_[U[6*a-6:6*a]@f, U[6*b-6:6*b]@f]
        ener[grp] = ener.get(grp, 0.0)+M.F*1000*float(ue@Ke@ue)
        if jr is None or not jr[1].any():
            continue
        nl += 1
        D, j = jr
        du = U[6*b-6:6*b]-U[6*a-6:6*a]
        e = np.abs(D@(du@nm))*1000
        jl += e@j; jt += e@m.tenus[i]
        det[grp] = det.get(grp, 0.0)+float(e@j)
        mask = j[:3] > 0
        eff[grp] = max(eff.get(grp, 0.0), float(np.linalg.norm((D[:3]@du)*mask[:, None], 2))*M.F)
    return M.F*1000*float(w[-1]), float(jl), float(jt), nl, det, ener, eff


def echelle(n, p, h, jl, jt):
    """Reduction homothetique pour tenir le gabarit commun (jamais d'augmentation : sans effet mesurable en tube)."""
    vol = {}
    ps = M.poses()
    for q in (ps[0], ps[5], ps[8], ps[12], ps[-1], ps[-4], ps[-3]):
        m, _, _ = construit(n, p, q, h, jl, jt)
        for k, x in m.vol.items():
            vol[k] = max(vol.get(k, 0), x)
    return min(1.0, (VOL_MAX/sum(vol.values()))**0.5)


def evalue(n, p, detail=False, i=1, hyb=True):
    """Dans l'ordre des contraintes de criteres.md. Retourne un dictionnaire ; 'elim' vide si faisable."""
    out = dict(var=n, p=p, elim="", dim=dim_max(n, p))
    if out["dim"] > LIM_FDM:
        out["elim"] = "impression"; return out
    h, jl, jt = niv("raideur", i), niv("jeu_libre", i), niv("jeu_tenu", i)
    toutes = [(q, True) for q in poses_fe()]+[(q, False) for q in poses_cine()]
    try:
        cond, ang = 0.0, {}
        for q, _ in toutes:
            _, _, tr = angles(n, p, q)
            for nom, th in tr:
                cond = max(cond, jacobienne(th, p["a"], p["L"])); ang.setdefault(nom, []).append(th)
        out["cond"] = cond
        out["rotule"] = max((E.rot_tripode(tuple(x), p["a"], p["L"]) for x in ang.values()), default=0.0)
        if cond > LIM_COND:
            out["elim"] = "pose inaccessible"; return out
        if out["rotule"] > LIM_ROT:
            out["elim"] = "rotule"; return out
        ech = echelle(n, p, h, jl, jt)
        out["ech"] = ech
        cons = [(construit(n, p, q, h, jl, jt, ech, hyb), fe) for q, fe in toutes]
    except (AssertionError, np.linalg.LinAlgError) as x:
        out["elim"] = "pose inaccessible"; out["note"] = str(x)[:40]; return out
    pris, az = conflits(n, p, cons)
    out["az"] = az
    if pris:
        t = {}
        for x in pris:
            t.setdefault(" / ".join(x[1:]), set()).add(x[0])
        out["elim"] = "collision"; out["note"] = " ; ".join(f"{k} ({', '.join(sorted(v))})" for k, v in sorted(t.items()))
        return out
    pos, d, vol, mat = {}, [], {}, {}
    for (m, r, q), fe in cons:
        for k, x in {**axes_de(n, p, m, r), "bp": angles(n, p, q)[0], "bo": angles(n, p, q)[1]}.items():
            pos.setdefault(k, []).append(x)
        for t, u in ((vol, m.vol), (mat, m.mat)):
            for k, x in u.items():
                t[k] = max(t.get(k, 0), x)
        if fe:
            d.append((*fleche(m, r, q, n, p), q, m))
    k = int(np.argmax([x[0] for x in d]))
    out.update(fleche=d[k][0], jeu_libre=max(x[1] for x in d), jeu_tenu=max(x[2] for x in d), nl=max(x[3] for x in d),
               pire=f"{d[k][7][1]} {d[k][7][3]:.0f}/{d[k][7][4]:.0f}", ordre=[int(x) for x in np.argsort([-x[0] for x in d])],
               ordre_j=int(np.argmax([x[2] for x in d])), ordre_l=int(np.argmax([x[1] for x in d])),
               courses={a: round(max(x)-min(x), 1) for a, x in pos.items()}, milieu={a: (max(x)+min(x))/2 for a, x in pos.items()},
               gabarit=sum(vol.values())/1000, mat_membres=mat.get("membres", 0)/1000, mat_bati=mat.get("bati", 0)/1000)
    assert out["gabarit"] <= VOL_MAX/1000*1.03, (n, out["gabarit"])
    if detail:
        m = d[k][8]
        out["ener"] = d[k][5]
        kj = out["ordre_l"]
        out["det"] = d[kj][4]
        out["effort"] = {g: max(x[6].get(g, 0) for x in d) for g in d[k][6]}
        memb, bati = len({(a, b) for _, a, b, *_ in m.boites if not _bati(m, a, b)}), 0
        g = [b[0] for b in m.boites]
        memb = sum(1 for x in g if not x.startswith("bati:"))+(1 if n in "AC" else 0)
        bati = sum(1 for x in g if x.startswith("bati:"))
        nt = dict(J=2, K=2, M=1).get(n, 0)
        mot, vis = ART[n][0], ART[n][3]
        # imprime : deux bouts par membre, un support par moteur, deux paliers et un porte-ecrou par vis, tete ou plateforme,
        # par tripode : 3 secteurs de base, 3 coulisseaux ; plateaux de table (X, Y)
        impr = 2*memb+mot+3*vis+(0 if n in "JK" else 1)+7*nt+2+(1 if n != "M" and nt == 0 else 0)
        out["metal"], out["imprime"] = memb+bati, impr
        out["specifiques"] = memb+bati+impr
    return out


_bati = lambda m, a, b: False


def tache(a):
    f, args = a
    return globals()[f](*args)


# ---------------- 1. balayage ----------------
def tirage_lhs(n, k, r):
    b = BOX[n]
    u = np.column_stack([(r.permutation(k)+r.random(k))/k for _ in b])
    return [{c: float(lo+(hi-lo)*x) for x, (c, (lo, hi)) in zip(l, b.items())} for l in u]


def score(x):
    return x["fleche"]+x["jeu_tenu"]


def balayage():
    t0 = time.time()
    rng = {n: np.random.default_rng([GRAINE, i]) for i, n in enumerate(VARS)}
    with Pool(NPROC) as pool:
        lot = [(n, p) for n in VARS for p in [REF[n]]+tirage_lhs(n, N_LHS, rng[n])]
        res = pool.map(tache, [("evalue", x) for x in lot], chunksize=2)
        lot2 = []
        for n in VARS:
            ok = sorted((x for x in res if x["var"] == n and not x["elim"]), key=score)[:3]
            if not ok:                                            # rien de faisable : meme budget, au hasard
                lot2 += [(n, p) for p in tirage_lhs(n, N_GEO-N_LHS-1, rng[n])]; continue
            for i in range(N_GEO-N_LHS-1):
                c = ok[i % len(ok)]["p"]
                lot2.append((n, {k: float(np.clip(c[k]+rng[n].normal(0, .12)*(hi-lo), lo, hi)) for k, (lo, hi) in BOX[n].items()}))
        res += pool.map(tache, [("evalue", x) for x in lot2], chunksize=2)
    for n in VARS:
        assert sum(x["var"] == n for x in res) == N_GEO, "budget de recherche inegal"
    cles = sorted({k for b in BOX.values() for k in b})
    with open(ICI/"balayage.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["variante", "reference", *cles, "elimination", "detail", "dim_impression_mm", "conditionnement", "rotule_deg", "fleche_um", "jeu_tenu_um",
                    "jeu_libre_um", "pire_pose", "course_x", "course_y", "course_z_ou_jambe_max"])
        a = lambda x, d=1: "" if x is None else round(x, d)
        for x in sorted(res, key=lambda x: VARS.index(x["var"])):
            c = x.get("courses", {})
            z = max([v_ for k, v_ in c.items() if k not in ("x", "y", "bp", "bo")], default=None)
            w.writerow([x["var"], int(x["p"] == REF[x["var"]]), *[a(x["p"].get(k), 2) for k in cles], x["elim"], x.get("note", ""), a(x["dim"]),
                        a(x.get("cond")), a(x.get("rotule")), a(x.get("fleche")), a(x.get("jeu_tenu")), a(x.get("jeu_libre")), x.get("pire", ""),
                        a(c.get("x")), a(c.get("y")), a(z)])
    json.dump(res, open(TMP/"balayage.json", "w"))
    print("| Var | Evaluees | Faisables | Impression | Inaccessible | Rotule | Collision | Reference | Fleche + jeu tenu : ref -> meilleure |\n|---|---|---|---|---|---|---|---|---|")
    for n in VARS:
        x = [y for y in res if y["var"] == n]; ok = [y for y in x if not y["elim"]]
        c = [sum(y["elim"] == e for y in x) for e in ("impression", "pose inaccessible", "rotule", "collision")]
        r = x[0]
        b = f"{min(map(score, ok)):.0f}" if ok else "aucune"
        print(f"| {n} | {len(x)} | {len(ok)} | {c[0]} | {c[1]} | {c[2]} | {c[3]} | {r['elim'] or 'faisable'} | {score(r) if not r['elim'] else 0:.0f} -> {b} |")
    print(f"duree balayage {time.time()-t0:.0f} s", file=sys.stderr)


TMP = Path(os.environ.get("FRONT_TMP", "/tmp/minicncz-front")); TMP.mkdir(parents=True, exist_ok=True)

# ---------------- 2. volume utile et details ----------------
GRILLE = [np.array([x, y, z], float) for x in range(-40, 41, 10) for y in range(-20, 21, 10) for z in range(0, 41, 10)]


def deplace(n, nom, d):
    """Deplacement d'un corps quand le bec se deplace de d par rapport a la piece."""
    P, O = nom[0] == "P", nom[0] == "O"
    if nom[0] == "B":
        return np.zeros(3)
    if n in "JK":
        return np.zeros(3) if P else d*[1, 1, 0] if nom[2:] in ("tours", "support de base") else d
    if n == "M":
        return d*[-1, -1, 0] if P else np.zeros(3) if nom[2:] == "tours" else d*[0, 0, 1]
    if SERIE[n][0] == "portique":
        return d*[-1, -1, 0] if P else d*[0, 0, 1]
    return d*[-1, 0, 0] if P else d*[0, 1, 1]


def volume(n, p, x, enc=1.0):
    h, jl, jt = niv("raideur", 1), niv("jeu_libre", 1), niv("jeu_tenu", 1)
    ok = np.ones(len(GRILLE), bool)
    ref = np.array([-9.0, 0, 25.0])
    for rel in (0, 45, 90):
        q0 = ("fraisage", f"angle {rel}", tuple(ref), rel, 0, 0, (0, 0, 1))
        m, r, q = construit(n, p, q0, h, jl, jt, x["ech"])
        s = solides(n, p, m, r, q, tuple(x["az"]), enc)
        prs = paires(s, True)
        T0 = [c.getTranslation().copy() for _, c in s]
        Rp = M.Ry(angles(n, p, q0)[0])
        ax, mi = axes_de(n, p, m, r), x["milieu"]
        sg = -1 if n not in "JK" else 1
        for k, g in enumerate(GRILLE):
            if not ok[k]:
                continue
            d = Rp@(g-ref)
            port = n in "CDEM"
            u = dict(x=ax["x"]+sg*d[0], y=ax["y"]+(-1 if port and n != "M" else 1)*d[1])
            u["y"] = ax["y"]+d[1]
            bon = all(abs(u[a]-mi[a]) <= COURSES[a]/2+1e-6 for a in "xy")
            if n in "JKM":
                zm = [a for a in ax if a[0] == "o"]
                ref_z = np.mean([ax[a]-mi[a] for a in zm])
                bon &= abs(ref_z+d[2]) <= COURSES["z"]/2+1e-6+max(0, max(x["courses"][a] for a in zm)-COURSES["z"])/2
            else:
                bon &= abs(ax["z"]+d[2]-mi["z"]) <= COURSES["z"]/2+1e-6
            if bon:
                for (nom, c), t in zip(s, T0):
                    c.setTranslation(t+deplace(n, nom, d))
                bon = not touche_vite(s, prs)
            ok[k] &= bon
    return int(ok.sum())


def touche_vite(s, prs):
    return any(fcl.collide(s[i][1], s[j][1], REQ, fcl.CollisionResult()) for i, j in prs)


def vol3(n, p, x):
    return [volume(n, p, x, e) for e in (0.9, 1.0, 1.15)]


def finaliste(n, p):
    x = evalue(n, p, True)
    imp = evalue(n, p, False, 1, False) if dim_imp(n, p) else None
    x["fleche_pla"] = imp["fleche"] if imp and not imp["elim"] else None
    x["niv"] = [[evalue_niv(n, p, x, i)[k] for i in range(3)] for k in range(3)]
    return x


dim_imp = lambda n, p: True


def evalue_niv(n, p, x, i):
    return tir_un(n, p, x, niv("raideur", i), niv("jeu_libre", i), niv("jeu_tenu", i), {})


def tir_un(n, p, x, h, jl, jt, fac):
    """Trois poses de plus grande fleche, pose de plus grand jeu tenu, pose de plus grand jeu libre (nominal)."""
    ps = poses_fe()
    MOD_F.update(fac)
    idx = sorted({*x["ordre"][:3], x["ordre_j"], x["ordre_l"]})
    d = []
    for k in idx:
        m, r, q = construit(n, p, ps[k], h, jl, jt, x["ech"])
        d.append(fleche(m, r, q, n, p)[:3])
    return [max(t) for t in zip(*d)]


def volumes():
    t0 = time.time()
    res = json.load(open(TMP/"balayage.json"))
    with Pool(NPROC) as pool:
        lot = []
        for n in VARS:
            lot += [(n, x["p"], x) for x in sorted((x for x in res if x["var"] == n and not x["elim"]), key=score)[:6]]
        v = pool.map(tache, [("volume", a) for a in lot], chunksize=1)
        garde = []
        for n in VARS:
            c = [(x, w) for (k, _, x), w in zip(lot, v) if k == n]
            if not c:
                print(f"{n} : aucune geometrie faisable"); continue
            a = c[0]
            b = max(c, key=lambda t: (t[1], -score(t[0])))
            garde += [(n+"p", a)]+([(n+"v", b)] if b[1] > a[1] else [])
        det = pool.map(tache, [("finaliste", (g[0][0], g[1][0]["p"])) for g in garde], chunksize=1)
        v3 = pool.map(tache, [("vol3", (g[0][0], g[1][0]["p"], g[1][0])) for g in garde], chunksize=1)
    out = []
    for (nom, _), x, w in zip(garde, det, v3):
        x.update(nom=nom, volume=w); out.append(x)
        assert x["elim"] == ""
    json.dump(out, open(TMP/"finalistes.json", "w"))
    print("\nDessins retenus (p : le plus precis ; v : plus grand volume). um, niveau bas / central / haut du fichier de modules")
    print("| Dessin | Fleche | Jeu tenu | Jeu libre | Fleche tout PLA | Volume cm3 (encomb. 90/100/115 %) | Specifiques (metal + imprimees) | Axes / liaisons a jeu | Rotule deg | Condit. | Imprime max mm | Gabarit / matiere membres / bati cm3 |")
    print("|"+"---|"*12)
    f3 = lambda t: "/".join(f"{x:.0f}" for x in t)
    for x in out:
        n = x["var"]
        print(f"| {x['nom']} | {f3(x['niv'][0])} | {f3(x['niv'][2])} | {f3(x['niv'][1])} | {x['fleche_pla'] or 0:.0f} | {f3(x['volume'])} | "
              f"{x['specifiques']} ({x['metal']} + {x['imprime']}) | {AXES.get(n, 6)} / {x['nl']} | {x['rotule']:.0f} | {x['cond']:.1f} | {x['dim']:.0f} | "
              f"{x['gabarit']:.0f} / {x['mat_membres']:.0f} / {x['mat_bati']:.0f} |")
    for x in out:
        s = lambda d, k=5: ", ".join(f"{a} {b:.0f}" for a, b in sorted(d.items(), key=lambda t: -t[1])[:k])
        print(f"\n{x['nom']} : cotes "+", ".join(f"{a} {b:.1f}" for a, b in x["p"].items())+f" ; pire pose {x['pire']} (piece/outil)")
        print("   courses "+", ".join(f"{a} {b:.0f}" for a, b in x["courses"].items())+f" ; moteurs a {x['az']} deg")
        print("   fleche : "+s(x["ener"])+"\n   jeu libre : "+s(x["det"])+"\n   effort max par liaison sous 5 N (N) : "+s(x["effort"], 6))
    print(f"duree volumes {time.time()-t0:.0f} s", file=sys.stderr)

# ---------------- 3. front ----------------
def cout_ok(x, y, tolere=True):
    a, b = np.array(ART[x]), np.array(ART[y])
    d = dict(zip(FAM, b-a))                                       # marge de y
    if not tolere:
        return min(d.values()) >= 0
    for k, par in (("courroies", "moteurs"), ("rlt_6806", "patins")):
        if d[k] < 0:
            d[par] += d[k]; d[k] = 0
    return min(d.values()) >= 0


def domine(x, y, prec, vol, cout):
    """x domine y. prec, vol : dictionnaires par dessin ; cout(vx, vy) : x pas plus cher que y."""
    vx, vy = x["var"], y["var"]
    if NIVEAU.get(vx, 2) < NIVEAU.get(vy, 2):
        return False
    nx, ny = x["nom"], y["nom"]
    ax, ay = AXES.get(vx, 6), AXES.get(vy, 6)
    pas_pire = (prec[nx] <= prec[ny], cout(vx, vy), x["specifiques"] <= y["specifiques"], ax <= ay and x["nl"] <= y["nl"], vol[nx] >= 0.9*vol[ny])
    mieux = (prec[nx] < prec[ny], not cout(vy, vx), x["specifiques"] < y["specifiques"], ax < ay or x["nl"] < y["nl"], 0.9*vol[nx] > vol[ny])
    return all(pas_pire) and any(mieux)


def tire(n, p, x, graines):
    out = []
    for g in graines:
        r = np.random.default_rng([GRAINE, 7, g])
        lu = lambda t: float(np.exp(r.uniform(np.log(t[0]), np.log(t[2]))))
        li = lambda t: float(r.uniform(t[0], t[2]))
        h = {k: lu(t) for k, t in MOD["raideur"].items()}
        fac = {k: lu(t) for k, t in MOD.get("facteur", {}).items()}
        jl = {k: lu(t) for k, t in MOD["jeu_libre"].items()}
        jt = {k: li(t) for k, t in MOD["jeu_tenu"].items()}
        out.append(tir_un(n, p, x, h, jl, jt, fac))
    return out


def variantes(noms):
    return sorted({n[0] for n in noms})


def front(tirages=100):
    t0 = time.time()
    F = json.load(open(TMP/"finalistes.json"))
    noms = [x["nom"] for x in F]
    blocs = [range(i, tirages, 4) for i in range(4)]
    with Pool(NPROC) as pool:
        job = [(x["var"], x["p"], x, b) for x in F for b in blocs]
        res = pool.map(tache, [("tire", j) for j in job], chunksize=1)
    T = {n: np.zeros((tirages, 3)) for n in noms}
    for j, r in zip(job, res):
        T[j[2]["nom"]][list(j[3])] = r
    prec = {x["nom"]: x["fleche"]+x["jeu_tenu"] for x in F}
    libre = {x["nom"]: x["fleche"]+x["jeu_libre"] for x in F}
    vol = {x["nom"]: x["volume"][1] for x in F}
    print("\nArticles achetes par famille (hors broche outil, visserie, commande). Cout en euros : INCONNU, aucune fiche.")
    print("| Var | "+" | ".join(FAM)+" | total |\n"+"|---"*(len(FAM)+2)+"|")
    for n in VARS:
        print(f"| {n} | "+" | ".join(map(str, ART[n]))+f" | {sum(ART[n])} |")

    def un_front(G, pr, vo, cout):
        d = {y["nom"]: [x["nom"] for x in G if x is not y and domine(x, y, pr, vo, cout)] for y in G}
        return d

    def montre(titre, G, pr, cout):
        d = un_front(G, pr, vol, cout)
        s = variantes([n for n in d if not d[n]])
        print(f"  {titre} : front = {' '.join(s) or 'vide'} ; domines : "+(", ".join(f"{k} par {'+'.join(v)}" for k, v in d.items() if v) or "aucun"))
        return d
    print("\n== Front nominal et variantes de regle")
    nom = montre("regle de criteres.md", F, prec, cout_ok)
    montre("cout sans substitution (toute famille <=)", F, prec, lambda a, b: cout_ok(a, b, False))
    montre("jeux libres au lieu de tenus", F, libre, cout_ok)
    montre("fleche seule", F, {x["nom"]: x["fleche"] for x in F}, cout_ok)
    for lim in (30, 15):
        montre(f"rotule limitee a {lim} deg", [x for x in F if x["rotule"] <= lim], prec, cout_ok)
    montre("niveau 2 seulement (sans R)", [x for x in F if x["var"] != "R"], prec, cout_ok)
    cpt = {a: {b: 0 for b in noms} for a in noms}
    absent = {n: 0 for n in VARS}
    for t in range(tirages):
        r = np.random.default_rng([GRAINE, 9, t])
        w = np.exp(r.uniform(0, np.log(10), len(FAM)))
        c = {n: float(w@ART[n]) for n in VARS}
        k = int(r.integers(3))
        d = un_front(F, {n: T[n][t, 0]+T[n][t, 2] for n in noms}, {x["nom"]: x["volume"][k] for x in F}, lambda a, b: c[a] <= c[b])
        for y, xs in d.items():
            for x in xs:
                cpt[x][y] += 1
        for n in {x["var"] for x in F}:
            absent[n] += all(d[m] for m in noms if m[0] == n)
    print(f"\n== Robustesse, {tirages} tirages (raideurs, jeux tenus, encombrement, poids de cout)")
    print("| Var | Principe | Hors du front, % des tirages | Domine le plus souvent par | Statut |\n|---|---|---|---|---|")
    statut = {}
    for n in VARS:
        G = [m for m in noms if m[0] == n]
        if not G:
            statut[n] = "AUCUNE GEOMETRIE FAISABLE"; print(f"| {n} | {NOMS[n]} | - | - | {statut[n]} |"); continue
        # meme variante dominante pour tous les dessins de n
        par = {v_: min(max(cpt[x][y] for x in noms if x[0] == v_) for y in G) for v_ in variantes(noms) if v_ != n}
        b = max(par, key=par.get)
        nomi = all(nom[m] for m in G)
        nb = [v_ for v_ in par if all(any(x[0] == v_ for x in nom[m]) for m in G)]
        pc = 100*absent[n]/tirages
        statut[n] = ("ELIMINEE" if any(par[v_] >= .95*tirages for v_ in nb) else "FRAGILE" if nomi or pc >= 50 else "SUR LE FRONT")
        print(f"| {n} | {NOMS[n]} | {pc:.0f} | {b} ({100*par[b]/tirages:.0f} %) | {statut[n]} |")
    print("\n== Precision : rapport a A, tirages apparies (fleche + jeu tenu), mediane [5 ; 95 %]")
    ref = next((n for n in noms if n == "Ap"), noms[0])
    tot = {n: T[n][:, 0]+T[n][:, 2] for n in noms}
    for n in noms:
        q = tot[n]/tot[ref]
        print(f"  {n} : {np.median(tot[n]):.0f} um [{np.percentile(tot[n], 5):.0f} ; {np.percentile(tot[n], 95):.0f}] ; /{ref} {np.median(q):.2f} [{np.percentile(q, 5):.2f} ; {np.percentile(q, 95):.2f}]")
    dessin(F, prec, vol, statut)
    print(f"duree front {time.time()-t0:.0f} s", file=sys.stderr)


def dessin(F, prec, vol, statut):
    """front.svg : precision contre volume ; taille du disque = nombre d'articles ; couleur = statut."""
    W, H, g, b = 760, 470, 70, 60
    xm, ym = max(prec.values())*1.15, max(max(vol.values())*1.2, 10)
    X, Y = lambda x: g+x/xm*(W-g-190), lambda y: H-b-y/ym*(H-b-50)
    col = {"SUR LE FRONT": "#1b7f4d", "FRAGILE": "#c98a00", "ELIMINEE": "#b03030"}
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif" font-size="12">', f'<rect width="{W}" height="{H}" fill="white"/>',
         f'<text x="{g}" y="24" font-size="15">Front des architectures : simulation sur hypotheses, aucune mesure</text>',
         f'<path d="M{g} 45V{H-b}H{W-185}" fill="none" stroke="#444"/>']
    pas = 10 if xm < 120 else 25
    s += [f'<text x="{X(v_):.0f}" y="{H-b+18}" text-anchor="middle">{v_}</text>' for v_ in range(0, int(xm)+1, pas)]
    s += [f'<path d="M{g} {Y(v_):.0f}H{W-185}" stroke="#ddd"/><text x="{g-8}" y="{Y(v_)+4:.0f}" text-anchor="end">{v_}</text>' for v_ in range(0, int(ym)+1, 20)]
    s += [f'<text x="{(g+W-190)/2}" y="{H-18}" text-anchor="middle">Fleche + jeu tenu, um sous 5 N (mieux a gauche)</text>',
          f'<text transform="translate(20 {H/2}) rotate(-90)" text-anchor="middle">Volume utile commun, cm3 (mieux en haut)</text>']
    for x in sorted(F, key=lambda x: -sum(ART[x["var"]])):
        n = x["nom"]; r = 1.3*sum(ART[x["var"]])**.5
        s.append(f'<circle cx="{X(prec[n]):.1f}" cy="{Y(vol[n]):.1f}" r="{r:.1f}" fill="{col[statut[n[0]]]}" fill-opacity=".45" stroke="{col[statut[n[0]]]}"/>')
        s.append(f'<text x="{X(prec[n]):.1f}" y="{Y(vol[n])+4:.1f}" text-anchor="middle">{n}</text>')
    for i, (k, c) in enumerate(col.items()):
        s.append(f'<rect x="{W-175}" y="{60+22*i}" width="12" height="12" fill="{c}" fill-opacity=".6"/><text x="{W-157}" y="{71+22*i}">{k.lower()}</text>')
    s += [f'<text x="{W-175}" y="{140+16*i}">{t}</text>' for i, t in enumerate(("surface du disque :", "nombre d\'articles achetes", "p : le plus precis", "v : plus grand volume", "R : niveau 1, indexe main"))]
    (ICI/"front.svg").write_text("\n".join(s)+"\n</svg>\n", encoding="utf-8")

# ---------------- controles ----------------
def controles():
    M.controle_console()
    h, jl, jt = niv("raideur", 1), niv("jeu_libre", 1), niv("jeu_tenu", 1)
    ps = M.poses()
    # 1. references A a E, J, K : meme fleche que la comparaison equitable (sections d'origine) si modules.csv vaut les hypotheses communes
    origine = all(MOD["raideur"][k] == t for k, t in M.RAID.items()) and all(x == (1, 1, 1) for x in MOD.get("facteur", {}).values())
    if origine and h["k_broche_piece"] == h["k_broche"]:
        for n in "ABCDEJK":
            regle(n, REF[n]); OV.clear(); M.ZP = _ZP
            a = E.evalue(n, E.niv(M.RAID, 1), E.niv(E.JEUX, 1), True)["d"]
            d = 0
            for q in ps:
                m, r, q2 = construit(n, REF[n], q, h, jl, jt)
                d = max(d, fleche(m, r, q2, n, REF[n])[0])
            print(f"  reference {n} : {d:.1f} um contre {a:.1f} (comparaison equitable)")
            assert abs(d/a-1) < 0.01, n
    # 2. cote piece de M = cote piece de D ; jambes = celles de E.tripode (energie sous le meme effort)
    p = dict(REF["M"], zp=_ZP); q = ps[12]
    m, r, _ = construit("M", p, q, h, jl, jt)
    U, _ = m.resoudre(r[0], r[1], r[2]); u1 = U[6*r[2]-6:6*r[2]-3]
    m2, r2, _ = construit("D", REF["D"], q, h, jl, jt)
    U, _ = m2.resoudre(r2[0], r2[1], r2[2]); u2 = U[6*r2[2]-6:6*r2[2]-3]
    assert np.allclose(u1, u2, rtol=1e-6, atol=1e-12), "cote piece de M different de D"
    q0 = ("fraisage", "x", (-9, 0, 25.0), 0, 0, 0, (0, 0, 1))
    def ener(m, r):
        U, _ = m.resoudre(*r[:3]); e = {}
        for g, a, b, K, _ in m.elems:
            if g.startswith("outil:") and any(t in g for t in ("tiges", "rotules", "pivots")):
                w = np.r_[U[6*a-6:6*a], U[6*b-6:6*b]]; e[g] = e.get(g, 0)+w.T@K@w
        return e
    a, b = REF["J"]["a"], REF["J"]["L"]
    e1 = ener(*construit("M", dict(p, a=a, L=b), q0, h, jl, jt)[:2]); e2 = ener(*construit("J", dict(REF["J"], incl=0), q0, h, jl, jt)[:2])
    assert e1.keys() == e2.keys() and all(np.allclose(e1[k], e2[k], rtol=1e-5, atol=1e-9) for k in e1), "jambes differentes"
    # 3. jacobienne : la plateforme a plat est reguliere ; jambes presque horizontales -> degeneree
    assert jacobienne(0, 55, 80) < 10 and jacobienne(75, 55, 80) > jacobienne(30, 55, 80)
    # 4. collisions : distance analytique, cas connus, absence de fausse alerte
    A, B = capsule("O:a", np.array([0., 0, 0]), np.array([0, 0, 50.]), 5), capsule("P:b", np.array([20., 0, 0]), np.array([20., 50, 0]), 5)
    d = fcl.distance(A[1], B[1], fcl.DistanceRequest(), fcl.DistanceResult())
    assert abs(d-10) < 1e-3, d
    x = evalue("A", REF["A"])
    print("  A, dessin L10 :", x["elim"] or "sans collision", x.get("note", ""))
    n, p = "J", REF["J"]
    m, r, q = construit(n, p, q0, h, jl, jt)
    s = solides(n, p, m, r, q, (30, 30)); prs = paires(s)
    base = touche(s, prs)
    for nom, c in s:
        if nom[0] == "O":
            c.setTranslation(c.getTranslation()+[0, 0, -40.0])
    assert ("O:nez", "P:piece") in touche(s, prs), "outil enfonce de 40 mm non detecte"
    for nom, c in s:
        if nom[0] == "O":
            c.setTranslation(c.getTranslation()+[0, 0, 540.0])
    assert not any(t[0][0] != t[1][0] for t in touche(s, prs)), "fausse alerte outil eloigne"
    def l5(rayon, L):                                             # corps de broche derriere la plateforme 55/110, 30 deg
        par, j = M.pose_tripode(30, 55, 55, 110, 1)
        c = corps("P:broche", fcl.Cylinder(rayon, L), M.Ry(30), par+M.Ry(30)@[0, 0, -L/2.0])
        return any(fcl.collide(c[1], capsule("P:tiges", S_, B_, 9)[1], REQ, fcl.CollisionResult()) for B_, S_, _, _ in j)
    assert l5(26, 100) and not l5(15, 40), "cas connu L5"
    # 5. dimension : plateforme de l'etude L3 ; regles de dominance
    assert abs(plateforme_fdm(70)-137) < 1 and abs(plateforme_fdm(75)-145) < 1 and dim_max("K", dict(REF["K"], a=75)) > LIM_FDM
    assert evalue("K", dict(REF["K"], a=75))["elim"] == "impression"
    assert cout_ok("A", "J") and not cout_ok("J", "A") and not cout_ok("A", "J", False) and cout_ok("R", "A")
    # 6. jeu : independance vis-a-vis du modele importe : tenus <= libres, et zero si toutes les entrees sont nulles
    z = {k: 0.0 for k in jt}
    m, r, q = construit("A", REF["A"], ps[0], h, jl, z)
    t = fleche(m, r, q, "A", REF["A"])
    assert t[2] == 0 and t[1] > 0
    # 7. volume : enfoncer le mandrin (encombrement x 2) reduit le volume
    if not x["elim"]:
        v1, v2 = volume("A", REF["A"], x), volume("A", REF["A"], x, 2.0)
        assert v2 < v1, (v1, v2)
        print(f"  volume A reference {v1} cm3, encombrement double {v2}")
    print("controles : PASS")


if __name__ == "__main__":
    dict(controles=controles, balayage=balayage, volumes=volumes, front=front)[sys.argv[1]]()
