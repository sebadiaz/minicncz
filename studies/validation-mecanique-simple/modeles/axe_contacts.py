#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Q4 : un axe complet en elements finis 3D dans CalculiX, contre l'assemblage par modules.
Bouts, chariot, deux tiges et quatre douilles en volumes. Tige / douille : CONTACT glissant sans frottement, donc aucun guidage encastre.
Tiges collees dans les bouts (vis M4 serree), douilles collees dans le chariot (fente serree), semelles tenues sous les vis, ecrou = ressort en long.
    python3 axe_contacts.py [y|z]"""
import subprocess
import sys
import math
import numpy as np
import modules as M
import machine as A
from geometrie import CACHE, maille

E_PL, F0, FC = 2300., 20., 200.                         # comparaison a 20 N ; contact calcule a +-200 N puis ramene a 20 N
CHAR = 170.                                              # chariot au milieu


def tube(r1, r0, x0, l, h, y):
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    o = gmsh.model.occ
    a = o.addCylinder(x0, y, 24, l, 0, 0, r1)
    if r0:
        o.cut([(3, a)], [(3, o.addCylinder(x0-1, y, 24, l+2, 0, 0, r0))])
    o.synchronize()
    for k, v in (("Mesh.MeshSizeMax", h), ("Mesh.MeshSizeFromCurvature", 12), ("Mesh.ElementOrder", 2), ("Mesh.SecondOrderLinear", 0)):
        gmsh.option.setNumber(k, v)
    gmsh.model.mesh.generate(3)
    t, x, _ = gmsh.model.mesh.getNodes()
    ix = np.zeros(int(t.max())+1, int)
    ix[t.astype(int)] = np.arange(len(t))
    E = ix[gmsh.model.mesh.getElementsByType(11)[1].reshape(-1, 10).astype(int)][:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
    F = ix[gmsh.model.mesh.getElementsByType(9)[1].reshape(-1, 6).astype(int)]
    gmsh.finalize()
    return x.reshape(-1, 3), E, F


FACES = [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)]     # S1..S4 de CalculiX (sommets)


def surface(E, masque):
    """(element, face) dont les trois sommets sont dans le masque."""
    return [(e, f+1) for f, k in enumerate(FACES) for e in np.flatnonzero(masque[E[:, k]].all(1))]


def main(sens):
    d = CACHE/"ccx"
    d.mkdir(exist_ok=True)
    corps, no, ne = {}, 0, 0
    def ajoute(nom, X, E, F, dx, mat):
        nonlocal no, ne
        X = X+[dx, 0, 0]
        corps[nom] = dict(X=X, E=E, F=F, no=no, ne=ne, mat=mat)
        no += len(X)
        ne += len(E)
    for nom, p, dx, h in (("mot", "bout_moteur", 0, 9), ("pal", "bout_palier", 270, 8), ("cha", "chariot", CHAR, 9)):
        X, E, F, *_ = maille(p, h)
        ajoute(nom, X, E, F, dx, "PL")
    for s in (-1, 1):
        ajoute(f"tige{s}", *tube(6, 0, 37.8, 250.2, 5, 32*s), 0, "AC")
        for a in (-1, 1):
            ajoute(f"dou{a}{s}", *tube(10.5, 6, CHAR+(9.9 if a > 0 else -39.9), 30, 5, 32*s), 0, "AC")
    S = {}
    def surf(nom, c, f):
        k = corps[c]
        S[nom] = [(e+k["ne"]+1, g) for e, g in surface(k["E"], f(k["X"]))]
        assert S[nom], nom
    loc = lambda p, n, dx: (lambda X: M.PORTS[p][n](X-[dx, 0, 0]))
    ties, cont = [], []
    for s in (-1, 1):
        surf(f"TS{s+1}", f"tige{s}", lambda X, s=s: abs(np.hypot(X[:, 1]-32*s, X[:, 2]-24)-6) < .05)
        surf(f"HM{s+1}", "mot", loc("bout_moteur", f"tige{s:+d}", 0))
        surf(f"HP{s+1}", "pal", loc("bout_palier", f"tige{s:+d}", 270))
        ties += [(f"HM{s+1}", f"TS{s+1}"), (f"HP{s+1}", f"TS{s+1}")]
        for a in (-1, 1):
            j = f"{a+1}{s+1}"
            surf(f"DE{j}", f"dou{a}{s}", lambda X, s=s: abs(np.hypot(X[:, 1]-32*s, X[:, 2]-24)-10.5) < .05)
            surf(f"DI{j}", f"dou{a}{s}", lambda X, s=s: abs(np.hypot(X[:, 1]-32*s, X[:, 2]-24)-6) < .05)
            surf(f"LC{j}", "cha", loc("chariot", f"douille{a:+d}{s:+d}", CHAR))
            ties.append((f"LC{j}", f"DE{j}"))
            cont.append((f"DI{j}", f"TS{s+1}"))
    nom = f"axe_{sens}"
    k = corps["cha"]
    w = M.poids_peau(k["X"], k["F"], sum(loc("chariot", f"boulon{a:+d}{b:+d}", CHAR)(k["X"]) for a, b in M.S2) > 0)
    nec = np.flatnonzero(M.poids_peau(k["X"], k["F"], loc("chariot", "ecrou", CHAR)(k["X"])))+k["no"]+1
    axe = 2 if sens == "y" else 3
    with (d/f"{nom}.inp").open("w") as o:
        o.write("*NODE,NSET=TOUS\n")
        for c in corps.values():
            o.write("".join(f"{i+c['no']+1},{x:.8g},{y:.8g},{z:.8g}\n" for i, (x, y, z) in enumerate(c["X"])))
        for m in ("PL", "AC"):
            o.write(f"*ELEMENT,TYPE=C3D10,ELSET={m}\n")
            for c in corps.values():
                if c["mat"] == m:
                    o.write("".join(f"{i+c['ne']+1},"+",".join(str(n+c["no"]+1) for n in e)+"\n" for i, e in enumerate(c["E"])))
        o.write(f"*ELEMENT,TYPE=SPRING1,ELSET=ECR\n"+"".join(f"{ne+i+1},{n}\n" for i, n in enumerate(nec)))
        o.write(f"*SPRING,ELSET=ECR\n1\n{5000/len(nec):.6g}\n")
        o.write(f"*MATERIAL,NAME=PL\n*ELASTIC\n{E_PL},.35\n*MATERIAL,NAME=AC\n*ELASTIC\n200000,.3\n*SOLID SECTION,ELSET=PL,MATERIAL=PL\n*SOLID SECTION,ELSET=AC,MATERIAL=AC\n")
        for n, L in S.items():
            o.write(f"*SURFACE,NAME={n}\n"+"".join(f"{e},S{f}\n" for e, f in L))
        for i, (a, b) in enumerate(ties):
            o.write(f"*TIE,NAME=T{i},POSITION TOLERANCE=0.4,ADJUST=NO\n{a},{b}\n")
        o.write("*SURFACE INTERACTION,NAME=GLISSE\n*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR\n1.E6,1.,0.02\n")
        for a, b in cont:
            o.write(f"*CONTACT PAIR,INTERACTION=GLISSE,TYPE=SURFACE TO SURFACE,ADJUST=0.02\n{a},{b}\n")
        o.write("*BOUNDARY\n")
        for c, p, dx in (("mot", "bout_moteur", 0), ("pal", "bout_palier", 270)):
            X = corps[c]["X"]
            pied = sum(M.PORTS[p][n](X-[dx, 0, 0]) for n in M.PORTS[p] if n.startswith("pied")) > 0
            o.write("".join(f"{i+corps[c]['no']+1},1,3\n" for i in np.flatnonzero(pied)))
        # deux pas, +FC puis -FC : la demi-difference retire les efforts parasites dus aux facettes du maillage dans l'alesage
        for sg in (1, -1):
            o.write("*STEP,NLGEOM=NO,INC=50\n*STATIC\n1.,1.\n*CLOAD,OP=NEW\n"+"".join(f"{i+k['no']+1},{axe},{sg*FC*w[i]/w.sum():.8g}\n" for i in np.flatnonzero(w)))
            o.write("*NODE PRINT,NSET=TOUS,FREQUENCY=99\nU\n*END STEP\n")
    print(no, "noeuds,", ne, "C3D10,", len(cont), "contacts glissants", flush=True)
    r = subprocess.run(["ccx", nom], cwd=d, capture_output=True, text=True)
    if "Job finished" not in r.stdout:
        print(r.stdout[-1500:])
        return 1
    B = (d/f"{nom}.dat").read_text().split("displacements")[1:]
    U2 = [np.array([[float(v) for v in l.split()[1:4]] for l in t.splitlines()[2:] if len(l.split()) == 4])[:no] for t in B]
    U = (U2[0]-U2[-1])/2*F0/FC
    biais = np.linalg.norm((U2[0]+U2[-1])/2, axis=1).max()
    print(len(B), f"pas ; biais de facettes retire : {1e3*biais:.1f} um au pire")
    np.savez(CACHE/f"axe_{sens}.npz", U=U, X=np.vstack([c["X"] for c in corps.values()]), E=np.vstack([c["E"]+c["no"] for c in corps.values()]), F=np.vstack([c["F"]+c["no"] for c in corps.values()]))
    u3 = float((w@U[k["no"]:k["no"]+len(w), axe-1])/w.sum())
    # meme cas, assemble par modules : douille infiniment raide en rayon ; bascule : contact sur 30 mm, donc quasi bloquee
    res = {}
    for nomb, kb, bd in (("douille alignee par contact", 1e8, 15.), ("douille libre en bascule", 0., 0.)):
        P = dict(A.parametres("nominal"), E=E_PL, ratio=0.95, k_douille=1e6, k_douille_bascule=kb, contact_joint=50., bras_moteur=16.1, bras_palier=9., bras_douille=bd)
        q = dict(A.REPOS, px=CHAR-70-149)
        m = A.machine(q, P, groupes=("X",))
        N = [f"X/chariot.boulon{a:+d}{b:+d}" for a, b in M.S2]
        v = np.eye(3)[axe-1]
        u, _ = m.resout(sum(m.force(n, v*F0/4) for n in N))
        res[nomb] = float(np.mean([u[6*m.nom[n]+axe-1, 0] for n in N]))
    print(f"effort {F0:.0f} N suivant {sens} : contacts 3D {1e3*u3:.2f} um ; par modules : "+" ; ".join(f"{n} {1e3*v:.2f} um ({100*(v/u3-1):+.0f} %)" for n, v in res.items()))
    import csv
    from pathlib import Path
    f = Path(__file__).parents[1]/"resultats/axe_contacts.csv"
    L = [l[:6] for l in csv.reader(open(f))][1:] if f.exists() else []
    L = [l for l in L if l[0] != sens]+[[sens, F0, f"{1e3*u3:.3f}", *[f"{1e3*v:.3f}" for v in res.values()], f"{100*(res['douille alignee par contact']/u3-1):.1f}"]]
    with open(f, "w", newline="") as h:
        csv.writer(h, lineterminator="\n").writerows([["sens", "effort_N", "contacts_3D_um", "modules_douille_alignee_um", "modules_douille_libre_um", "ecart_pct"], *sorted(L)])
    return 0


def refait_modules():
    """Refait seulement la partie modules, face au resultat 3D deja calcule ; ajoute les reglages reels de la machine, pour information."""
    import csv
    from pathlib import Path
    f = Path(__file__).parents[1]/"resultats/axe_contacts.csv"
    L = []
    for l in list(csv.reader(open(f)))[1:]:
        a, u3, V = "xyz".index(l[0]), float(l[2]), []
        for x in (dict(k_douille=1e6, k_douille_bascule=1e8, contact_joint=50., bras_douille=15.), dict(k_douille=1e6, k_douille_bascule=0., contact_joint=50., bras_douille=0.), dict(contact_joint=50.)):
            m = A.machine(dict(A.REPOS, px=CHAR-70-149), dict(A.parametres("nominal"), E=E_PL, ratio=0.95, **x), groupes=("X",))
            N = [f"X/chariot.boulon{i:+d}{j:+d}" for i, j in M.S2]
            u, _ = m.resout(sum(m.force(n, np.eye(3)[a]*F0/4) for n in N))
            V.append(1e3*float(np.mean([u[6*m.nom[n]+a, 0] for n in N])))
        L.append([l[0], F0, f"{u3:.3f}", *[f"{v:.3f}" for v in V], *[f"{100*(v/u3-1):.1f}" for v in V]])
        print(*L[-1])
    with open(f, "w", newline="") as h:
        csv.writer(h, lineterminator="\n").writerows([["sens", "effort_N", "contacts_3D_um", "modules_meme_douille_um", "modules_douille_libre_um", "modules_douille_nominale_machine_um", "ecart_Q4_pct", "ecart_libre_pct", "ecart_nominale_pct"], *L])


if __name__ == "__main__":
    if "modules" in sys.argv:
        sys.exit(refait_modules())
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "z"))
