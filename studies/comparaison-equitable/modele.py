#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Comparaison a materiaux, volume, operations et composants identiques. Criteres : criteres.md (commites avant).
Reprend le solveur de ../comparaison-architectures/modele.py ; tripodes reecrits. N, mm ; sorties en um. Aucune mesure."""
import os
import sys
import time
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np  # noqa: E402
sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent/"comparaison-architectures"), str(ICI.parent/"conventions")]
import modele as M  # noqa: E402
import hypotheses as H  # noqa: E402

# jeux communs (studies/conventions/hypotheses.py), totaux -> demi-largeurs
_J = H.JEU
JEUX = dict(patin=_J["patin"], rlt=_J["roulement_radial"], rotule=_J["rotule"], courroie_c=_J["courroie_primitif"],
            rlt_axial=tuple(H.axial("r6806", i) for i in range(3)),
            vis=tuple(_J["ecrou_tr8"][i]+H.axial(H.PALIER_VIS, i) for i in range(3)))      # ecrou + palier de vis
JEUX = {k: tuple(x/2 for x in t) for k, t in JEUX.items()}
PAROI, DEMI_ROT = 2.0, 1e6
BORNES = (0.6, 1.8)
RIG = dict(membres=1.0, bati=1.0)          # explorations hors criteres : multiplicateurs de rigidite


class Meca(M.Meca):
    """Membres par groupe : echelle de section et classe de materiau ; volume total des membres hors bati."""
    def __init__(s, h, jeu, sec, hyb, ech):
        super().__init__(h, jeu, sec)
        s.hyb, s.ech, s.vol, s.mat = hyb, ech, {}, {}

    def ressort(s, grp, a, b, kt, kr=(0, 0, 0), R=np.eye(3), jt=(0, 0, 0), jr=(0, 0, 0)):
        """Direction axiale des roulements : 1 (y) pour Bp et Bo, 0 (repere local) pour les broches ; jeu axial propre."""
        if "roulements" in grp:
            jt, i = list(jt), 1 if ("Bp" in grp or "Bo" in grp) else 0
            if jt[i]:
                jt[i] = s.jeu["rlt_axial"]
        super().ressort(grp, a, b, kt, kr, R, jt, jr)

    def poutre(s, grp, a, b, sec, E, G, haut):
        L = float(np.linalg.norm(s.pos[b]-s.pos[a]))
        if s.hyb and grp == "outil:tete (tourillon)":            # tube alu Ø29, paroi 2, colle dans le corps imprime
            a2 = s.nd(s.pos[a])
            super().ressort(grp+" (assemblages)", a, a2, kt=(DEMI_ROT,)*3, kr=(s.h["k_pied"]*RIG["membres"],)*3)
            a, sec, E, G = a2, M.rond(29*s.sec, 29*s.sec-2*PAROI), M.E_AL*RIG["membres"], M.G_AL*RIG["membres"]
        f = RIG["bati"] if grp.startswith("bati:") else 1.0
        cle = "bati" if grp.startswith("bati:") else "membres" if E in (M.E_AL, s.h["E_pla"]) else None
        if cle:
            s.mat[cle] = s.mat.get(cle, 0.0)+sec[0]*L           # matiere reelle, mm3
        super().poutre(grp, a, b, sec, E*f, G*f, haut)

    def pla(s, grp, a, b, h, t, haut):
        f = s.sec*s.ech.get(grp, 1.0)
        h, t = h*f, t*f
        L = float(np.linalg.norm(s.pos[b]-s.pos[a]))
        s.vol[grp] = s.vol.get(grp, 0.0)+h*t*L
        if not s.hyb:
            E = s.h["E_pla"]*RIG["membres"]
            return s.poutre(grp, a, b, M.rect(h, t), E, E/2.7, haut)
        hi, ti = h-2*PAROI, t-2*PAROI
        assert min(hi, ti) > 0
        am, tm = (h-PAROI)*(t-PAROI), 2*(h+t-2*PAROI)/PAROI       # Bredt
        sec = (h*t-hi*ti, (t*h**3-ti*hi**3)/12, (h*t**3-hi*ti**3)/12, 4*am*am/tm)
        a2, b2 = s.nd(s.pos[a]), s.nd(s.pos[b])
        for x, y in ((a, a2), (b2, b)):
            s.ressort(grp+" (assemblages)", x, y, kt=(DEMI_ROT,)*3, kr=(s.h["k_pied"]*RIG["membres"],)*3)
        s.poutre(grp, a2, b2, sec, M.E_AL*RIG["membres"], M.G_AL*RIG["membres"], haut)


def rot_tripode(angles, a, L, decal=0.0):
    """Demi-cone balaye par chaque jambe vue de la plateforme (deg)."""
    dirs = [[], [], []]
    for th in angles:
        _, j = M.pose_tripode(th, a, a, L, 1)
        for k, (B, Sl, _, _) in enumerate(j):
            dirs[k].append(M.Ry(th).T@((Sl-B)/L))
    out = 0
    for d in dirs:
        d = np.array(d); c = d.mean(0); c /= np.linalg.norm(c)
        out = max(out, np.degrees(np.arccos(np.clip(d@c, -1, 1))).max())
    return out


def partage(pose, incl):
    """Angle relatif pose = bp - bo, reparti a egalite autour de l'inclinaison de la base d'outil."""
    rel = pose[3]-pose[4]
    return (rel-incl)/2, -(rel-incl)/2-incl          # inclinaisons absolues piece, outil


@lru_cache(maxsize=None)
def base_z(a, L, incl, zc, hc, dbase):
    """Hauteur unique de la base d'outil : la plus haute demandee par les poses. La course Z est dans les tours."""
    z = []
    for pose in M.poses():
        thp, tho = partage(pose, incl)
        q = M.Ry(thp)@(M.Rz(pose[5])@np.array(pose[2], float)-[0, 0, M.FACE])
        co = np.array([0, 0, zc])+M.Ry(thp)@[0, 0, hc]+q-M.Ry(tho)@[0.0, 0, -1]*hc
        z.append(co[2]+dbase*np.cos(np.radians(incl)))
    return max(z)


def tripode(m, pose, a, L, incl, piv=30.0, relmax=90.0, relmin=-30.0):
    mode, _, p, _, _, c, _ = pose
    h = m.h
    hc = 100.0
    thp, tho = partage(pose, incl)
    thm = max(abs(relmax-incl), abs(relmin-incl))/2
    marge = a*np.sin(np.radians(thm))+22.5+12        # course des coulisseaux + demi-patin + jeu de montage
    zc = L+marge-25+10                               # hauteur du centre de plateforme piece : coulisseaux au-dessus de la base
    sol = m.nd((0, 0, -25))

    def cote(nom, base_noeud, centre, R0, th, sens):
        par, jambes = M.pose_tripode(th, a, a, L, sens)
        plateforme = m.nd(centre)
        for B_, Sl, r, t in jambes:
            B_, Sl, r, t = centre+R0@(B_-par), centre+R0@(Sl-par), R0@r, R0@t
            zloc = R0.T@(Sl-m.pos[base_noeud])
            axe = R0@[0.0, 0, 1]
            pied = m.nd(Sl-axe*zloc[2], base_noeud)
            haut_t = m.nd(Sl)
            m.pla(f"{nom}:tours", pied, haut_t, 40, 30, r)
            coul = m.nd(Sl)
            for d in (-22.5, 22.5):
                m.liaison(f"{nom}:coulisseaux + vis", Sl+axe*d, haut_t, coul, kt=(h["k_patin"], h["k_patin"], 0),
                          kr=(h["r_patin"],)*3, R=R0, jt=(m.jeu["patin"], m.jeu["patin"], 0))
            m.liaison(f"{nom}:vis", Sl, haut_t, coul, kt=(0, 0, h["k_vis"]), R=R0, jt=(0, 0, m.jeu["vis"]))
            tige, bout = m.nd(Sl), m.nd(B_)
            for s in (-piv/2, piv/2):
                m.liaison(f"{nom}:pivots des jambes", Sl+t*s, coul, tige, kt=(h["k_rlt"],)*3, jt=(m.jeu["rlt"],)*3)
            m.pla(f"{nom}:tiges", tige, bout, 20, 16, t)
            m.ressort(f"{nom}:rotules", bout, m.nd(B_, plateforme), kt=(h["k_rotule"],)*3, jt=(m.jeu["rotule"],)*3)
        return plateforme

    cp = np.array([0, 0, zc])
    base_p = m.nd((0, 0, -25), sol)
    plat_p = cote("piece", base_p, cp, np.eye(3), thp, 1)
    R_b = M.Ry(thp)
    axe = R_b@[0.0, 0, 1]
    q = R_b@(M.Rz(c)@np.array(p, float)-[0, 0, M.FACE])
    centre_face = cp+R_b@[0, 0, hc]
    coupe = centre_face+q
    monde = lambda s: centre_face+R_b@np.array([0, 0, s-M.FACE], float)
    carter = m.nd(monde(M.v("porte_piece", "broche_paliers_z")[0]), plat_p)
    n_piece = M.broche_piece(m, carter, monde, axe, mode, coupe)
    R_o = M.Ry(tho)
    at = R_o@[0.0, 0, -1]
    co = coupe-at*hc
    R0 = M.Ry(-incl)
    dbase = L+marge
    zb = base_z(a, L, incl, zc, hc, dbase)
    b_o = co+R0@[0, 0, (zb-co[2])/np.cos(np.radians(incl))]      # base a hauteur fixe ; tours plus ou moins sorties
    zt = zb+45
    hx, demi = (-130.0 if incl else 130.0), max(120.0, a+75)
    centre = m.nd((hx, 0, -25))
    m.poutre("bati:embase", sol, centre, M.TUBE_EMB, M.E_AL, M.G_AL, (0, 0, 1))
    mil = m.nd((hx, b_o[1], zt))
    for s in (-1, 1):
        f = m.nd((hx, s*demi, -25)); m.poutre("bati:embase", centre, f, M.TUBE_EMB, M.E_AL, M.G_AL, (0, 0, 1))
        bas, tc, bout = m.nd((hx, s*demi, -25)), m.nd((hx, s*demi, zt)), m.nd((hx, s*demi, zt))
        m.liaison("bati:assemblages (pieds, traverse)", (hx, s*demi, -25), f, bas, kt=(1e6,)*3, kr=(h["k_pied"],)*3)
        m.poutre("bati:colonnes", bas, tc, M.TUBE_COL, M.E_AL, M.G_AL, (0, 1, 0))
        m.liaison("bati:assemblages (pieds, traverse)", (hx, s*demi, zt), tc, bout, kt=(1e6,)*3, kr=(h["k_pied"],)*3)
        m.poutre("bati:traverse", bout, mil, M.TUBE_COL, M.E_AL, M.G_AL, (0, 0, 1))
    yx, yy = M.v("guidages", "y_patins"); px, py = M.v("guidages", "x_patins")
    ty = m.nd((hx, b_o[1], zt-20))
    M.guide(m, "guidage Y + vis", "y", [(hx+sx, b_o[1]+sy, zt-12) for sx in (-yy, yy) for sy in (-yx/2, yx/2)],
            (hx, b_o[1], zt-16), mil, ty)
    bras = m.nd((b_o[0], b_o[1], zt-40))
    M.guide(m, "guidage X + vis", "x", [(b_o[0]+sx, b_o[1]+sy, zt-30) for sx in (-px, px) for sy in (-py, py)],
            (b_o[0], b_o[1], zt-34), ty, bras)
    hb = m.nd((b_o[0], b_o[1], zt-40), bras)
    if zt-40-b_o[2] > 1:
        base_o = m.nd(b_o)
        m.poutre("bati:support de base", hb, base_o, M.TUBE_COL, M.E_AL, M.G_AL, (0, 1, 0))
    else:
        base_o = m.nd(b_o, hb)
    plat_o = cote("outil", base_o, co, R0, tho+incl, -1)
    outil = M.cartouche(m, plat_o, coupe, at, mode, M.LO+M.v("porte_outil", "appui_au_dessus_bo"))
    return sol, outil, n_piece, dict(x=b_o[0], y=b_o[1], z=zt), R_b


def serie(bati, tete, lo=M.LO):
    def f(m, pose):
        return (*M.serie(m, pose, bati, tete, lo), M.Ry(pose[3]))
    return f


def trip(a, L, incl, piv=30.0):
    return lambda m, pose: tripode(m, pose, a, L, incl, piv)


VAR = {
    "A": ("colonne, tete en porte-a-faux (L10)", serie("colonne", "porte-a-faux")),
    "B": ("colonne, berceau d'outil", serie("colonne", "berceau")),
    "C": ("portique, tete en porte-a-faux", serie("portique", "porte-a-faux")),
    "D": ("portique, double berceau", serie("portique", "berceau")),
    "E": ("double berceau, pivot a 25 mm du bec", serie("portique", "berceau", M.v("porte_outil", "pointe_sous_pivot_bec"))),
}
# double tripodes : (a, L, inclinaison de la base d'outil, ecartement des pivots). F et H : premiere execution ;
# J : jambe courte prudente ; K : meilleur du balayage (--balayage), en bord de grille, collisions non verifiees.
TRIP = dict(F=(55, 110, 0, 30), H=(55, 110, 30, 30), J=(55, 80, 30, 60), K=(70, 65, 30, 60))
for _n, (_a, _l, _i, _p) in TRIP.items():
    VAR[_n] = (f"double tripode {_a}/{_l}, base {'inclinee 30' if _i else 'droite'}, pivots {_p}", trip(_a, _l, _i, _p))
AXES = {n: 9 if n in TRIP else 6 for n in VAR}


def balayage():
    """Fleche a sections d'origine, classe HYB et IMP, niveau moyen ; meme liste pour les deux bases."""
    cas = [(a, L, i, p) for i in (0, 30) for p in (30, 60) for a in (45, 55, 70) for L in (65, 80, 95, 110, 150)]
    for c in cas:
        VAR[str(c)] = ("", trip(*c))
    j = [(str(c), niv(M.RAID, 1), niv(JEUX, 1), y) for c in cas for y in (True, False)]
    with Pool(4) as pool:
        r = pool.map(tache, [("essai_geo", x) for x in j], chunksize=2)
    print("a L inclinaison pivots : fleche HYB / IMP (um) ; demi-cone des rotules ; inclinaison max des jambes (deg)")
    for n, c in enumerate(cas):
        a, L, i, _ = c
        an = [partage(p, i)[0] for p in M.poses()]
        if r[2*n] is None:
            print("  ", *c, ": pose inaccessible"); continue
        tilt = max(np.degrees(np.arccos(abs(((B-S_)/L)[2]))) for t in an for B, S_, _, _ in M.pose_tripode(t, a, a, L, 1)[1])
        print("  ", *c, f": {r[2*n]:.0f} / {r[2*n+1]:.0f} ; {rot_tripode(an, a, L):.0f} ; {tilt:.0f}")


def essai_geo(*x):
    try:
        return evalue(*x)["d"]
    except AssertionError:
        return None


def evalue(n, h, jeu, hyb, ech=None, sec=1.0, complet=False):
    """Pire fleche, pire jeu ; energie et volume par groupe a la pire pose ; efforts de liaison sur demande."""
    pire = dict(d=0.0, jeu=0.0, eff={}, ops={}, nl=0)
    for pose in M.poses():
        m = Meca(h, jeu, sec, hyb, ech or {})
        sol, outil, piece, _, Rn = VAR[n][1](m, pose)
        nm = Rn@M.Rz(pose[5])@np.array(pose[6], float)
        if complet:
            d, _, j, contrib, detail = m.evalue(sol, outil, piece, nm)
            pire["jeu"] = max(pire["jeu"], j)
            U, _ = m.resoudre(sol, outil, piece)
            for grp, a, b, _, jr in m.elems:
                if jr and jr[1].any():
                    e = jr[0][:3]@(U[6*b-6:6*b]-U[6*a-6:6*a])*M.F
                    e = e*(jr[1][:3] > 0)[:, None]
                    pire["eff"][grp] = max(pire["eff"].get(grp, 0.0), float(np.linalg.norm(e, 2)))
            pire["nl"] = max(pire["nl"], sum(1 for x in m.elems if x[4] and x[4][1].any()))
            pire["ops"][pose[1]] = max(pire["ops"].get(pose[1], 0), d)
            if d > pire["d"]:
                pire.update(d=d, contrib=contrib, detail=detail, pose=pose, vol=dict(m.vol))
        else:
            _, C = m.resoudre(sol, outil, piece)
            d = M.F*1000*np.linalg.eigvalsh((C+C.T)/2)[-1]
            if d > pire["d"]:
                pire.update(d=d, pose=pose)
        for k, x in m.vol.items():                    # volume d'un groupe : pose la plus longue
            pire.setdefault("volmax", {})[k] = max(pire.get("volmax", {}).get(k, 0), x)
        for k, x in m.mat.items():
            pire.setdefault("mat", {})[k] = max(pire.get("mat", {}).get(k, 0), x)
    return pire


def niv(t, i):
    return {k: x[i] for k, x in t.items()}


def optimise(n, hyb, vmax, it=24):
    """Critere d'optimalite : la section croit la ou l'energie par volume est forte. Seuls les points tenant le volume
    vmax (IMP de A) comptent, y compris le point de depart, obtenu par reduction homothetique."""
    h, j = niv(M.RAID, 1), niv(JEUX, 1)
    v = evalue(n, h, j, hyb, complet=True)["volmax"]
    v0 = dict(v)
    f0 = float(np.clip((vmax/sum(v0.values()))**0.5, *BORNES))
    ech, best = {k: min(f0, 1.0) for k in v0}, None
    for _ in range(it):
        r = evalue(n, h, j, hyb, ech, complet=True)
        if sum(r["volmax"].values()) <= vmax*1.001 and (best is None or r["d"] < best[0]):
            best = (r["d"], dict(ech))
        dens = {k: (r["contrib"].get(k, 0)+r["contrib"].get(k+" (assemblages)", 0))/r["volmax"][k] for k in v0}
        brut = {k: ech[k]*(max(dens[k], 1e-12)/max(dens.values()))**0.12 for k in v0}
        lo, hi = 0.05, 20.0
        for _ in range(50):
            mu = (lo*hi)**0.5
            if sum(v0[k]*float(np.clip(brut[k]*mu, *BORNES))**2 for k in v0) > vmax:
                hi = mu
            else:
                lo = mu
        ech = {k: float(np.clip(brut[k]*lo, *BORNES)) for k in v0}
    assert best, f"{n} : aucun dessin ne tient le volume"
    return best


def borne(n, hyb, ech, rig):
    RIG.update(rig)
    h = niv(M.RAID, 1)
    h["k_pied"] *= rig["bati"]
    try:
        return evalue(n, h, niv(JEUX, 1), hyb, ech)["d"]
    finally:
        RIG.update(membres=1.0, bati=1.0)


def tache(a):
    f, args = a
    return globals()[f](*args)


def tirage(n, hyb, ech, graines):
    out = []
    for g in graines:
        r = np.random.default_rng(g)
        h = {k: float(np.exp(r.uniform(np.log(t[0]), np.log(t[2])))) for k, t in M.RAID.items()}
        out.append(evalue(n, h, niv(JEUX, 1), hyb, ech, float(r.uniform(0.9, 1.1)))["d"])
    return out


def controles():
    M.controle_console()
    # console tubulaire de la classe HYB, assemblages quasi rigides : verifie la section et l'ajout des ressorts
    h = dict(niv(M.RAID, 1), k_pied=1e15)
    m = Meca(h, niv(JEUX, 1), 1.0, True, {})
    a, b = m.nd((0, 0, 0)), m.nd((0, 200, 0))
    m.pla("t", a, b, 30, 20, (0, 0, 1))
    _, C = m.resoudre(a, b, m.nd((0, 200, 0), a))
    I_ = (20*30**3-16*26**3)/12
    att = 200**3/(3*M.E_AL*I_)+2/DEMI_ROT+(200**2)/1e15
    assert abs(C[2, 2]/att-1) < 1e-3, (C[2, 2], att)
    for n in VAR:
        for y in (False, True):
            g = set()
            m = Meca(niv(M.RAID, 1), niv(JEUX, 1), 1.0, y, {})
            VAR[n][1](m, M.poses()[0])
            g = {e[0] for e in m.elems if e[0].endswith("(assemblages)")}
            droits = {k for k in m.vol} | ({"outil:tete (tourillon)"} if n in "AC" else set())
            assert not y and not g or y and {x[:-14] for x in g} >= droits, (n, y, "membre droit reste en PLA")
    for n, t in TRIP.items():
        z = set()
        for p in M.poses():
            m = Meca(niv(M.RAID, 1), niv(JEUX, 1), 1.0, True, {})
            z.add(round(float(VAR[n][1](m, p)[3]["z"]), 3))
        assert len(z) == 1, (n, "portique ou base a hauteur variable")
    r = evalue("F", niv(M.RAID, 1), niv(JEUX, 1), False)
    assert r["d"] > 0
    for p in M.poses():
        for i in (0, 30):
            tp, to = partage(p, i)
            assert abs((tp-to)-(p[3]-p[4])) < 1e-9, "angle relatif non conserve"
    print("controles : console PLA, console tube, angle relatif conserve : PASS")


def main(tirages=160):
    t0 = time.time()
    controles()
    with Pool(4) as pool:
        lance = lambda f, l: pool.map(tache, [(f, x) for x in l], chunksize=1)
        N = list(VAR)
        cas = [(n, hyb) for hyb in (False, True) for n in N]
        R0 = dict(zip(cas, lance("evalue", [(n, niv(M.RAID, 1), niv(JEUX, 1), y, None, 1.0, True) for n, y in cas])))
        vref = sum(R0["A", False]["volmax"].values())
        print(f"A, IMP, sections d'origine : {R0['A', False]['d']:.1f} um (L10 EF : 65,8, indicatif) ; volume plafond {vref/1000:.0f} cm3")
        opt = dict(zip(cas, lance("optimise", [(n, y, vref) for n, y in cas])))
        ech = {k: x[1] for k, x in opt.items()}
        full = {(k, i): r for (k, i), r in zip([(k, i) for k in cas for i in range(3)], lance(
            "evalue", [(n, niv(M.RAID, i), niv(JEUX, i), y, ech[n, y], 1.0, True) for n, y in cas for i in range(3)]))}
        blocs = [range(i, tirages, 8) for i in range(8)]
        tj = [(n, y, ech[n, y], b) for n, y in cas for b in blocs]
        res = lance("tirage", tj)
        rigs = (dict(membres=1e3, bati=1.0), dict(membres=1e3, bati=1e3))
        bor = {(k, i): d for (k, i), d in zip([(k, i) for k in cas for i in (0, 1)], lance(
            "borne", [(n, y, ech[n, y], g) for n, y in cas for g in rigs]))}
    for k in cas:
        assert sum(full[k, 1]["volmax"].values()) <= vref*1.001, (k, "volume depasse")
    T = {k: np.zeros(tirages) for k in cas}
    for (n, y, _, b), x in zip(tj, res):
        T[n, y][list(b)] = x
    J = {k: [round(full[k, i]["jeu"], 1) for i in range(3)] for k in cas}
    bat = {}
    for y in (False, True):
        print(f"\n== Classe {'HYB (membres droits en tube alu, paroi 2)' if y else 'IMP (membres en PLA plein)'} : um, 5 N, pire pose")
        print("| Var | Principe | Origine | Optimise bas/moyen/haut | Gabarit cm3 | Matiere membres / bati cm3 | Jeu demi-larg. fav/centr/defav | P1 | P2 | Tirages med [p5-p95] | X/A med |")
        print("|---|---|---|---|---|---|---|---|---|---|---|")
        for n in N:
            k = (n, y); d = [full[k, i]["d"] for i in range(3)]; t = T[k]
            print(f"| {n} | {VAR[n][0]} | {R0[k]['d']:.0f} | {d[0]:.0f}/{d[1]:.0f}/{d[2]:.0f} | {sum(full[k, 1]['volmax'].values())/1000:.0f} | {full[k, 1]['mat'].get('membres', 0)/1000:.0f} / {full[k, 1]['mat']['bati']/1000:.0f} | "
                  f"{J[k][0]:.0f}/{J[k][1]:.0f}/{J[k][2]:.0f} | {'PASS' if d[1] <= 15 else 'FAIL'} | {'PASS' if J[k][1] <= 15 else 'FAIL'} | "
                  f"{np.median(t):.0f} [{np.percentile(t, 5):.0f}-{np.percentile(t, 95):.0f}] | {np.median(t/T['A', y]):.2f} |")
        print("  P(ligne/colonne <= 0,75) :     " + "    ".join(N))
        for n in N:
            print(f"    {n}  " + " ".join(f"{np.mean(T[n, y]/T[o, y] <= .75):4.2f}" for o in N))
            for o in N:
                bat[n, o, y] = n != o and np.mean(T[n, y]/T[o, y] <= .75) >= .95 and all(a <= b for a, b in zip(J[n, y], J[o, y]))
    print("\n== Ou va la fleche (moyen, optimise) et ou va le jeu (central)")
    for k in cas:
        r = full[k, 1]
        s = lambda d: ", ".join(f"{a} {b:.0f}" for a, b in sorted(d.items(), key=lambda t: -t[1])[:5])
        print(f"  {k[0]} {'HYB' if k[1] else 'IMP'} [{r['pose'][1]} bp={r['pose'][3]} bo={r['pose'][4]}] : {s(r['contrib'])}\n        jeu : {s(r['detail'])}")
        print("        echelles : " + ", ".join(f"{a} {b:.2f}" for a, b in ech[k].items()))
    print("\n== P3 : effort maximal dans une liaison a jeu sous 5 N, N (precharge minimale, sans marge) ; classe IMP")
    for n in N:
        print(f"  {n} : " + ", ".join(f"{a} {b:.0f}" for a, b in sorted(full[(n, False), 1]['eff'].items(), key=lambda t: -t[1])))
    print("\n== P4 / P5")
    for n in N:
        s = f"  {n} : {AXES[n]} axes motorises, {full[(n, False), 1]['nl']} liaisons a jeu"
        if n in TRIP:
            a, L, i, _ = TRIP[n]
            an = [partage(p, i)[0] for p in M.poses()]
            s += f" ; inclinaison de chaque plateforme {min(an):.0f} a {max(an):.0f} deg ; demi-cone des rotules {rot_tripode(an, a, L):.0f} deg"
        print(s)
    print("\n== Borne favorable, hors criteres (um, moyen) : membres rigides ; puis membres et bati rigides (classe HYB)")
    for n in N:
        print(f"  {n} : {full[(n, True), 1]['d']:.0f} -> {bor[(n, True), 0]:.0f} -> {bor[(n, True), 1]:.0f}")
    print("\n== Decision")
    for n in N:
        e = [o for o in N if bat.get((o, n, False)) and bat.get((o, n, True))]
        g = all(bat[n, o, y] for o in N if o != n for y in (False, True))
        print(f"  {n} : " + ("RETENUE" if g else f"ELIMINEE par {e}" if e else "non departagee"))
    print(f"duree {time.time()-t0:.0f} s", file=sys.stderr)


if __name__ == "__main__":
    controles() if "--controles" in sys.argv else balayage() if "--balayage" in sys.argv else main(int(os.environ.get("TIRAGES", 160)))
