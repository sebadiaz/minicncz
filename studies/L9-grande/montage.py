#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Tests de montage : vis posables et en prise, demontage par translation, pieces retenues."""
import sys
from pathlib import Path
import numpy as np
import manifold3d as mf
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import simule            # noqa: E402  (geometrie agrandie)
V = simule.G

A = simule.A


def cylindre(p, d, L, r, ri=0.0):
    c = mf.Manifold.cylinder(L, r, r, 24)
    if ri:
        c = c - mf.Manifold.cylinder(L+2, ri, ri, 24).translate((0, 0, -1))
    d = np.array(d, float); d /= np.linalg.norm(d)
    a = np.cross([0, 0, 1.0], d); s, co = np.linalg.norm(a), d[2]
    if s < 1e-9:
        R = np.eye(3) if co > 0 else np.diag([1.0, -1, -1])
    else:
        a /= s; K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
        R = np.eye(3)+s*K+(1-co)*K@K
    return c.transform(np.column_stack([R, p]).tolist())


def coupe(a, b):
    x, y = a.bounding_box(), b.bounding_box()
    if any(x[i] >= y[i+3] or y[i] >= x[i+3] for i in range(3)):
        return 0.0
    return (a ^ b).volume()


# vis servies en usage (ou tete deja sur son chariot) : controlees tout present, outil releve de LEVE
EN_USAGE = ("frein", "poulie_bo")
LEVE = 40.0


def verifie_vis(objs, leves, corps):
    erreurs = []
    reference = objs
    for v in V.VIS:
        p, d, m = np.array(v.p, float), np.array(v.d, float), v.m
        usage = v.nom.startswith(EN_USAGE) and v.nom != "poulie_bo_moteur"
        objs = leves if usage else reference
        if usage and corps[v.b] in ("Z", "tete"):
            p = p + (0, 0, LEVE)
        if usage:
            v = v._replace(avant=("H_",))
        autres = {n: o for n, o in objs.items() if not n.startswith("H_")
                  and (n in (v.a, v.b) if "*" in v.avant else not n.startswith(v.avant) or n in (v.a, v.b))}
        pb = []
        if v.a:                                                   # vis a tete
            outil = cylindre(p-45*d, d, 45, 0.9*m)
            g = [n for n, o in autres.items() if coupe(outil, o) > 2]
            if g:
                pb.append(f"tete/outil bloques par {g[:3]}")
            sous = cylindre(p, d, 0.8, 0.9*m, 0.5*m+0.2)
            if coupe(sous, objs[v.a]) < 0.5*sous.volume():
                pb.append(f"pas d'appui de tete dans {v.a}")
        else:                                                     # vis sans tete : la cle doit aussi passer
            outil = cylindre(p-45*d, d, 45, 0.45*m)
            g = [n for n, o in autres.items() if coupe(outil, o) > 2]
            if g:
                pb.append(f"cle bloquee par {g[:3]}")
        if v.a is None and v.presse and coupe(cylindre(p+(v.L-0.2)*d, d, 1.5, 0.3*m), objs[v.presse]) < 0.05:
            pb.append(f"la pointe ne porte pas sur {v.presse}")
        noyau = cylindre(p+0.1*d, d, v.L-0.2, 0.40*m)
        g = [n for n, o in autres.items() if coupe(noyau, o) > 2]
        if g:
            pb.append(f"passage bouche dans {g[:3]}")
        anneau = cylindre(p, d, v.L, 0.41*m+1.0, 0.41*m+0.05)
        prise = v.L*coupe(anneau, objs[v.b])/anneau.volume()
        mini = 1.5*v.m if pieces_mat[v.b] == "pla" else 0.8*v.m
        if prise < mini:
            pb.append(f"prise {prise:.1f} mm < {mini:.1f} dans {v.b}")
        if pb:
            erreurs.append((v.nom, pb))
    return erreurs


def demontage(objs):
    """Retire une a une les pieces qui peuvent partir en ligne droite ; renvoie celles qui restent coincees."""
    reste = dict(objs); ordre = []
    pas = [0.6, 1.2] + list(np.arange(2.5, 120, 2.5)) + list(np.arange(120, 320, 5.0))
    while len(reste) > 1:
        sorti = None
        for n, o in reste.items():
            for d in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
                libre = True
                for s in pas:
                    m = o.translate(tuple(float(s*x) for x in d))
                    if any(coupe(m, q) > 1 for k, q in reste.items() if k != n):
                        libre = False; break
                if libre:
                    sorti = n; break
            if sorti:
                break
        if not sorti:
            break
        ordre.append(sorti); del reste[sorti]
    return list(reste) if len(reste) > 1 else [], ordre


def retenues(objs):
    tenues = {v.a for v in V.VIS} | {v.b for v in V.VIS} | {v.presse for v in V.VIS}
    libres = []
    for n, o in objs.items():
        if n in tenues:
            continue
        dirs = [d for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
                if not any(coupe(o.translate(tuple(1.5*x for x in d)), q) > 0.3 for k, q in objs.items() if k != n)]
        if dirs:
            libres.append((n, len(dirs)))
    return libres


def axes_de_vis(objs):
    """Jeu axial de chaque vis T8 (0,1 mm doit suffire pour toucher) et paroi autour des logements de 688."""
    erreurs = []
    for a, i, centre in (("x", 0, (-155.5, 0, 30)), ("y", 1, (0, 62.5, 19)), ("z", 2, (62, 115, 347.5))):
        fixes = objs["palier_vis_z" if a == "z" else f"palier_{a}"] + objs[f"couv_{a}"]
        rlt, bagues = objs[f"rlt_{a}"], objs[f"bv_{a}1"] + objs[f"bv_{a}2"]
        for s in (-0.1, 0.1):
            d = [0.0]*3; d[i] = s
            if coupe(rlt.translate(tuple(d)), fixes) < 0.05:
                erreurs.append(f"{a}: roulement libre vers {'+' if s > 0 else '-'}")
            if coupe(bagues.translate(tuple(d)), rlt) < 0.05:
                erreurs.append(f"{a}: vis libre vers {'+' if s > 0 else '-'}")
        axe = [0, 0, 0]; axe[i] = 1
        bloc = objs["palier_vis_z" if a == "z" else f"palier_{a}"]
        anneau = cylindre(np.array(centre, float)-0.5*np.array(axe), axe, 1.0, 9.5, 8.2)
        plein = coupe(anneau, bloc)/anneau.volume()
        if plein < 0.99:
            erreurs.append(f"{a}: paroi du logement pleine a {100*plein:.0f} %")
    poids = objs["ecrou_z"].bounding_box()
    if poids[5] > objs["chariot_z"].bounding_box()[2] + 47+12+0.1:            # flasque sur le dessus : depasse
        erreurs.append("z: flasque de l'ecrou au-dessus du bossage (poids sur les vis)")
    return erreurs


if __name__ == "__main__":
    pieces = A.charge()
    pieces_mat = {n: p[1] for n, p in pieces.items()}
    # pose de reference du modele (chariots a zero) ; les tetes de vis sont retirees
    objs = {n: p[3] for n, p in pieces.items() if not n.startswith("H_")}
    T = A.poses(0, 0, 0, 0, LEVE)                # outil releve : on ne demonte pas fraise dans la piece
    leves = {n: m.transform(T[pieces[n][0]][:3].tolist()) for n, m in objs.items()}
    e = verifie_vis(objs, leves, {n: p[0] for n, p in pieces.items()})
    print(f"vis : {len(V.VIS)} controlees, {len(e)} en defaut")
    for n, pb in e:
        print(f"  {n}: {' ; '.join(pb)}")
    repos = [(a, b, round(coupe(leves[a], leves[b]))) for a in leves for b in leves if a < b and coupe(leves[a], leves[b]) > 1]
    print(f"recouvrements au repos : {len(repos)} {repos}")
    coinces, ordre = demontage(leves)
    print(f"demontage par translation : {len(ordre)} pieces sorties, {len(coinces)} coincees {coinces}")
    lib = retenues(leves)
    print(f"pieces sans vis et non captives : {len(lib)} {lib}")
    ax = axes_de_vis(objs)
    print(f"vis T8 (jeu axial 0,1 mm, parois, ecrou Z) : {len(ax)} defaut {ax}")
    print("VERDICT :", "PASS" if not (e or repos or coinces or lib or ax) else "FAIL")
