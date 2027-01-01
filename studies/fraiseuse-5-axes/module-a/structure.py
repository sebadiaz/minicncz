# SPDX-License-Identifier: GPL-3.0-only
"""Module A, éléments finis : raideurs en TORSION autour de A de la structure (géométrie r6).
python3 structure.py -> resultats/structure_a.json   (Gmsh + CalculiX, contacts collés : optimiste)"""
import json
import re
from pathlib import Path
import numpy as np

ICI = Path(__file__).resolve().parent
R6 = ICI.parent/"cube-200-r6"
from commun import fem, M   # noqa: E402

T = 100e3                                   # N.mm appliqué
BERCEAU = r"^(arbre A|moyeu A|joue|pont berceau|aile|fond|disque A|reducteur C stator|adaptateur C)"
SUPPORT = r"^(semelle A 1|palier A 1|reducteur A stator|semelle A -1|palier A -1)"


def couple(m, noeuds, centre):
    """Couple T autour de X réparti en forces tangentielles proportionnelles au rayon ; renvoie le cas et les bras."""
    r = m.X[noeuds][:, 1:]-np.array(centre)
    F = T/np.sum(r**2)
    return {str(i): ([n], (0.0, -F*r[k, 1], F*r[k, 0])) for k, (i, n) in enumerate(zip(noeuds, noeuds))}


def rotation(m, fix, charges, centre, mesure):
    """Raideur (kN.m/rad) : travail des forces appliquées = T x rotation équivalente."""
    noeuds = [c[0][0] for c in charges.values()]
    u = m.statique(fix, [{k: v for k, v in charges.items()}], {f"n{i}": [n] for i, n in enumerate(noeuds)})[0]
    W = sum(float(np.dot(charges[k][1], u[f"n{i}"])) for i, k in enumerate(charges))
    return T/(W/T)/1e6


def pieces(regex, h):
    S = M.solides(R6, A=0, C=0, brut=200)
    l = []
    for n, o in S.items():
        if re.search(regex, n):
            l.append(M._s(o, mat="acier" if re.search(r"^(arbre|moyeu|disque)", n) else "alu"))
    return S, l


def berceau(cotes, h):
    """Charge sur la face de sortie de la cartouche C ; bloqué à l'interface réducteur (droite), ou aux deux joues."""
    S, l = pieces(BERCEAU, h)
    m = fem.Modele(l, h)
    J = S["joue berceau 1"]["pos"][0]
    ext = J+S["joue berceau 1"]["demi"][0]
    disque = lambda s: m.noeuds("^joue berceau "+s, lambda V: (abs(abs(V[:, 0])-ext) < .6) & (np.hypot(V[:, 1], V[:, 2]-zp) < 50))
    zp = S["reducteur A stator"]["pos"][2]
    assert len(disque("1")) > 5 and len(disque("-1")) > 5
    fix = disque("1") if cotes == 1 else np.unique(np.concatenate([disque("1"), disque("-1")]))
    o = S["reducteur C stator"]
    haut = o["pos"][2]+o["demi"][2]
    charge = m.noeuds("^reducteur C stator", lambda V: (abs(V[:, 2]-haut) < .6))
    charge = charge[::max(1, len(charge)//150)]
    z = m.X[charge][:, 2].mean()
    # couple autour de l'axe A (X) appliqué au niveau de la cartouche : forces en (y, z) autour de son centre
    return rotation(m, fix, couple(m, charge, (0.0, z)), (0, z), charge)


def support(h):
    """Réaction du stator : plaque palier droite + semelle, bloquée sous la semelle, couple sur le stator."""
    S, l = pieces(r"^(semelle A 1|palier A 1|reducteur A stator)", h)
    m = fem.Modele(l, h)
    fix = m.noeuds("^semelle A 1", lambda V: V[:, 2] < .01)
    o = S["reducteur A stator"]
    x = o["pos"][0]+13
    ch = m.noeuds("^reducteur A stator", lambda V: (abs(V[:, 0]-x) < .6) & (np.hypot(V[:, 1], V[:, 2]-o["pos"][2]) > 35))
    ch = ch[::max(1, len(ch)//150)]
    return rotation(m, fix, couple(m, ch, (0.0, o["pos"][2])), None, ch)


if __name__ == "__main__":
    res = dict(statut="SIMULATION : contacts collés, sans jeu ni glissement de vis ; raideurs de roulement supposées",
               unite="kN.m/rad", mailles={})
    for h in (16, 11):
        res["mailles"][str(h)] = dict(berceau_1_cote=round(berceau(1, h), 1), berceau_2_cotes=round(berceau(2, h), 1),
                                      support_stator=round(support(h), 1))
        print(h, res["mailles"][str(h)], flush=True)
    import verif
    res["empreinte"] = verif.empreinte("structure")
    (ICI/"resultats/structure_a.json").write_text(json.dumps(res, indent=1, ensure_ascii=False)+"\n")
