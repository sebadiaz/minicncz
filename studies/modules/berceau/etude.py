#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Lot L1 : compare les topologies de modele.py a masse, encombrement et efforts egaux. SIMULATION sur HYPOTHESES.
  python3 -B etude.py            tout (environ 20 min, 1 coeur) ; ecrit resultats.csv et sortie.txt ; code 1 si un controle echoue
  python3 -B etude.py controles  console analytique et defauts injectes seulement (2 min)"""
import csv
import sys
import time
import numpy as np
sys.dont_write_bytecode = True
import modele as M                       # noqa: E402

LIGNES, TXT, ECHECS = [], [], []
E_BAS, E_HAUT, E170 = 700.0, 3500.0, 1040.0       # S (extraits non verifies) : bornes de E ; module de fluage a 170 h
PHI = 0.20                                        # H : remplissage du caisson
POIDS, Z_POIDS = 1.6*9.81, -45.0                  # H du module porte-pieces (1,6 kg bascules), centre de masse H
PRECHARGE, COURROIE = 200.0, 40.0                 # N, borne haute du ressort ; 2.T0 (H porte-piece)
SIG_COURT, SIG_COUCHE, SIG_LONG = 30.0, 10.0, 15.0  # MPa : H ; H prudente ; S (15 MPa : rupture en 2,1 h en traction)


def dit(*a):
    t = " ".join(str(x) for x in a); TXT.append(t); print(t, flush=True)


def note(etude, topo, param, grandeur, valeur, unite):
    LIGNES.append([etude, topo, param, grandeur, f"{valeur:.4g}" if isinstance(valeur, (int, float, np.floating)) else valeur, unite])


def controle(nom, ok, detail=""):
    dit(("PASS  " if ok else "ECHEC ")+nom, detail)
    if not ok:
        ECHECS.append(nom)
    return ok


# ------------------------------------------------------------------ console analytique
def console(cas, h=4.0, colle=None, e_al=None, parois=None, nu=None):
    """Poutre 20 x 20 x 120 suivant z, 5 N suivant y en bout. Rend (fleche EF, fleche de Timoshenko) en um."""
    L, a, F = 120.0, 20.0, 5.0
    if cas == "alu":
        def brut():
            al = lambda: [M.box((-10, y, 0), (10, y+2, L)) for y in (-10, 8)]
            return M.D([M.box((-10, -10, 0), (10, 10, L))], al()), [], al()
    elif cas == "coeur":
        def brut():
            return [M.box((-10, -10, 0), (10, 10, L))], [M.box((-6, -6, -0), (6, 6, L))], []
    else:
        def brut():
            return [M.box((-10, -10, 0), (10, 10, L))], [], []
    m = M.Maille(None, 0, h, brut=brut)
    if parois:
        m.parois(parois)
    fixe, bout = (np.where(abs(m.x[:, 2]-z) < 1e-6)[0] for z in (0, L))
    garde, nus = M.E_AL, (M.NU, M.NU_AL)
    M.E_AL = e_al or garde
    if nu is not None:
        M.NU = M.NU_AL = nu
    try:
        u = M.ccx(m, [[(bout, 2, F)]], fixe=fixe, phi=PHI, colle=colle)[0]
    finally:
        M.E_AL = garde
        G = M.E_C/2/(1+M.NU); M.NU, M.NU_AL = nus
    ef = 1000*np.mean([u[i][1] for i in bout])
    c = M.coeur(PHI, M.E_C)
    I = a**4/12
    if cas == "alu":
        Ip, Ia = 20*16**3/12, 20*(20**3-16**3)/12
        EI = M.E_C*Ip+garde*Ia if colle is None or colle > 0 else M.E_C*Ip+garde*2*20*2**3/12
        GA = G*20*18**2/16 if colle is None else G*320*5/6         # sandwich colle : b.d2/c ; glissant : ame seule
    elif cas == "coeur" or parois:
        b = 12.0 if cas == "coeur" else a-2*parois
        EI, GA = M.E_C*(I-b**4/12)+c["En"]*b**4/12, (G*(a*a-b*b)*.5+c["Gnp"]*b*b)
    else:
        EI, GA = M.E_C*I, G*a*a*5/6
    return ef, 1000*(F*L**3/3/EI+F*L/GA)


def controles():
    for nom, kw, tol in (("console pleine", dict(cas="plein"), .03), ("console peau + grille a 20 %", dict(cas="coeur"), .05),
                         ("console parois 4 mm par fraction d'element", dict(cas="plein", parois=4.0), .08),
                         ("console alu colle", dict(cas="alu"), .06), ("console alu glissant, nu = 0", dict(cas="alu", colle=0.0, nu=0.0), .04)):
        ef, an = console(**kw)
        controle(nom, abs(ef/an-1) < tol, f"EF {ef:.1f} um, Timoshenko {an:.1f} um, ecart {100*(ef/an-1):+.1f} %")
        note("controle", nom, "", "ecart EF / analytique", 100*(ef/an-1), "%")
    # avec nu 0,35 le modele glissant est 10 % plus raide que la poutre : l'alu bride la contraction laterale du PLA (1/(1-nu2) = 1,14)
    # defauts injectes : chacun DOIT etre vu
    ef, an = console("alu", e_al=M.E_C)
    controle("defaut injecte : alu remplace par du PLA, vu", abs(ef/an-1) > .06, f"ecart {100*(ef/an-1):+.0f} %")
    ef, an = console("alu", colle=0.0); parfait = console("alu")[1]
    controle("defaut injecte : glissement ignore, vu", abs(ef/parfait-1) > .06, f"ecart {100*(ef/parfait-1):+.0f} %")
    m0 = M.Maille(M.pleine, 0, None).masse()
    controle("defaut injecte : masse non reglee (poche 2 mm), vue", abs(M.Maille(M.tubes, 2, None).masse()/m0-1) > .02)
    try:
        M.regle_masse(M.tubes, 2*m0, .5, 20); vu = False
    except ValueError:
        vu = True
    controle("defaut injecte : masse cible impossible, refusee", vu)


# ------------------------------------------------------------------ comparaison
def prepare():
    m0 = M.Maille(M.pleine, 0, None).masse()
    P = {}
    for n, (f, plage) in M.PLAGES.items():
        P[n] = 0.0 if plage is None else M.regle_masse(f, m0, *plage, phi=PHI)
    return m0, P


def maille(n, P, h=5.0):
    return M.Maille(M.PLAGES[n][0], P[n], h)


def compare(m0, P):
    base = None
    dit("\nCOMPARAISON : E 2300 isotrope, maille 5, tourillons bloques, 5 N a la face ; um")
    dit("topologie     p mm  masse g  (PLA/alu)   X ref  Y ref | entiere X    Y     Z   pire (direction)        gain pire")
    R = {}
    for n in P:
        m = maille(n, P); ma = m.masse(PHI)
        b = m.x.max(0)-m.x.min(0)
        x, y = M.demi_arc(m, (1, 0), phi=PHI), M.demi_arc(m, (0, 1), phi=PHI)
        C = M.souplesse(m, phi=PHI); d = 5*np.diag(C); w, v = M.pire(C)
        pire = max(x, y, d[2]); base = base or pire
        R[n] = dict(C=C, x=x, y=y, z=d[2], pire=pire, gain=1-pire/base)
        dit(f"{n:12s} {P[n]:5.2f} {ma:7.1f} ({m.vol[0]*M.RHO+m.vol[1]*M.RHO*PHI:5.1f}/{m.vol[2]*M.RHO_AL:4.1f}) {x:6.2f} {y:6.2f} |"
            f" {d[0]:6.2f} {d[1]:6.2f} {d[2]:5.2f} {w:6.2f} ({v[0]:+.2f} {v[1]:+.2f} {v[2]:+.2f})  {100*R[n]['gain']:5.1f} %")
        for g, q in (("masse", ma), ("part alu", m.vol[2]*M.RHO_AL)):
            note("comparaison", n, "", g, q, "g")
        for g, q in (("X demi-arc", x), ("Y demi-arc", y), ("X bague entiere", d[0]), ("Y bague entiere", d[1]), ("Z", d[2]), ("pire", pire)):
            note("comparaison", n, "E2300 h5", g, q, "um/5N")
        note("comparaison", n, "", "gain sur la pire direction", 100*R[n]["gain"], "%")
        controle(f"{n} : masse a +-2 %", abs(ma/m0-1) < .02, f"{100*(ma/m0-1):+.2f} %")
        controle(f"{n} : encombrement", np.all(b < [2*M.EX+.01, 116.01, 128.01]), "x ".join(f"{q:.1f}" for q in b))
        controle(f"{n} : souplesse symetrique", np.abs(C-C.T).max() < 1e-3*C.max())
    controle("reference = ef_berceau.csv (7,35 et 5,17)", abs(R["pleine"]["x"]/7.35-1) < .02 and abs(R["pleine"]["y"]/5.17-1) < .02)
    return R


def machine(R, noms):
    dit("\nAXES MACHINE, bagues entieres : 5 N suivant X, Y, Z machine ; la souplesse tourne avec Bp, la pire direction ne change pas")
    for n in noms:
        for th in (0, 45, 90):
            c, s = np.cos(np.radians(th)), np.sin(np.radians(th)); Q = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
            d = 5*np.diag(Q @ R[n]["C"] @ Q.T)
            dit(f"{n:12s} Bp {th:2d} : {d[0]:5.2f} {d[1]:5.2f} {d[2]:5.2f}")
            for a, q in zip("XYZ", d):
                note("axes machine", n, f"Bp{th}", a, q, "um/5N")


def convergence(P, noms):
    dit("\nCONVERGENCE (X, Y demi-arc)")
    for n in noms:
        v = []
        for h in (6.5, 5.0, 4.0, 3.2):
            m = maille(n, P, h); v.append((M.demi_arc(m, (1, 0), phi=PHI), M.demi_arc(m, (0, 1), phi=PHI)))
            dit(f"{n:12s} h {h} : {len(m.x):6d} noeuds  {v[-1][0]:.3f} {v[-1][1]:.3f}")
            for a, q in zip("XY", v[-1]):
                note("convergence", n, f"h{h}", a, q, "um/5N")
        controle(f"{n} : ecart h 5 -> 3,2 sous 3 %", max(abs(a/b-1) for a, b in zip(v[1], v[3])) < .03)


CAS_E = [("E 700", dict(E=E_BAS)), ("E 3500", dict(E=E_HAUT)), ("E 2300, couches z (debout)", dict(aniso=M.ANISO, n=2)),
         ("E 2300, couches x (couche)", dict(aniso=M.ANISO, n=0)), ("E 700, couches z", dict(E=E_BAS, aniso=M.ANISO, n=2)),
         ("E 700, couches x", dict(E=E_BAS, aniso=M.ANISO, n=0)), ("E 1040 (170 h), couches x", dict(E=E170, aniso=M.ANISO, n=0)),
         ("appui avant libre en y", dict(mode="axial")), ("appui avant rotule", dict(mode="pivot"))]


def paire(m, **kw):
    x, y = (M.demi_arc(m, d, **{"phi": PHI, **kw}) for d in ((1, 0), (0, 1)))
    return x, y


def sensibilite(P, noms):
    dit("\nSENSIBILITE : X, Y demi-arc et gain sur la pire direction contre la reference dans le MEME cas")
    mm = {n: maille(n, P) for n in noms}
    for nom, kw in CAS_E:
        b = None
        for n in noms:
            x, y = paire(mm[n], **kw); b = b or max(x, y); g = 100*(1-max(x, y)/b)
            dit(f"{nom:28s} {n:12s} {x:6.2f} {y:6.2f}  {g:5.1f} %")
            note("sensibilite", n, nom, "X", x, "um/5N"); note("sensibilite", n, nom, "Y", y, "um/5N"); note("sensibilite", n, nom, "gain pire", g, "%")
            if n != "pleine" and "rotule" not in nom and "libre" not in nom:
                controle(f"{n}, {nom} : gain >= 25 %", g >= 25)


def impression(P, noms):
    """Parois t et remplissage phi : meme geometrie exterieure, masse NON egale (lue)."""
    dit("\nPAROIS ET REMPLISSAGE (cordon 0,45), couches x, anisotrope, maille 4 : section reelle par element")
    for t, phi in ((1.35, .15), (1.35, .4), (2.7, .2), (2.7, .4), (5.4, .4)):
        b = None
        for n in noms:
            m = maille(n, P, 4.0); f = m.parois(t); x, y = paire(m, aniso=M.ANISO, n=0, phi=phi); b = b or max(x, y)
            ma = m.vol[0]*M.RHO*(f+(1-f)*phi)+m.vol[2]*M.RHO_AL
            dit(f"{t/.45:3.0f} parois, {100*phi:2.0f} % {n:12s} peau {100*f:3.0f} % masse {ma:5.0f} g : {x:6.2f} {y:6.2f}  gain {100*(1-max(x, y)/b):5.1f} %")
            for g, q, un in (("X", x, "um/5N"), ("Y", y, "um/5N"), ("masse", ma, "g"), ("gain pire", 100*(1-max(x, y)/b), "%")):
                note("impression", n, f"{t/.45:.0f} parois {100*phi:.0f} %", g, q, un)


def collage(P, noms, ref):
    dit("\nCOLLAGE : raideur de cisaillement G/t entre alu et PLA suivant z (N/mm3) ; transversal toujours plaque")
    for n in noms:
        m = maille(n, P); a = m.aire_colle()
        for nom, k in (("epoxy G 1000, t 0,15", 6700.0), ("joint 100", 100.0), ("joint 10", 10.0), ("joint 1", 1.0), ("glissement libre", 0.0)):
            x, y = paire(m, colle=k)
            dit(f"{n:8s} aire {a:6.0f} mm2  {nom:22s} {x:6.2f} {y:6.2f}  gain {100*(1-max(x, y)/ref):5.1f} %")
            note("collage", n, nom, "X", x, "um/5N"); note("collage", n, nom, "Y", y, "um/5N"); note("collage", n, nom, "gain pire", 100*(1-max(x, y)/ref), "%")


def charges(m):
    """Cas unitaires de service, bagues entieres. Coupe 5 N x, y, z ; precharge ; courroie ; poids a Bp 0 puis 90."""
    lat = lambda f, z, d: [("r0", d, f*(1+(z-M.Z1)/(M.Z1-M.Z0))), ("r1", d, -f*(z-M.Z1)/(M.Z1-M.Z0))]
    pl = np.where((abs(m.x[:, 0]-M.EX) < .02) & (m.x[:, 2] > -66.1) & (m.x[:, 2] < -55.9))[0]   # platine moteur, bandeau au-dessus de la fenetre
    assert len(pl) > 10
    return [lat(5, M.FACE, 1), lat(5, M.FACE, 2), [("r0", 3, -5.0)], [("r0", 3, -PRECHARGE), ("r1", 3, PRECHARGE)],
            lat(COURROIE, -83.0, 1)+[(pl, 1, -COURROIE)], [("r0", 3, -POIDS)], lat(POIDS, Z_POIDS, 1)]


NOMS_C = ("coupe X", "coupe Y", "coupe Z", "precharge", "courroie", "poids Bp0", "poids Bp90")


def face(U):
    """Deplacement (um) de l'axe a la face, x y z, a partir des bagues."""
    return 1000*np.array([(1+M.BRAS1)*U[0, 0]-M.BRAS1*U[1, 0], (1+M.BRAS1)*U[0, 1]-M.BRAS1*U[1, 1], U[0, 2]])


def contraintes(P, noms):
    dit("\nCONTRAINTES (MPa) : somme des cas en valeur absolue, donc majorant ; points de Gauss du PLA ; couches x ou z")
    for n in noms:
        m = maille(n, P, 4.0)
        _, S = M.ccx(m, charges(m), M.anneaux(m.x), aniso=M.ANISO, n=0, phi=PHI, app=M.appuis(m.x), contraintes=True)
        pla = np.isin(S[0][:, 0].astype(int)-1, np.where(m.mat == 0)[0])
        T = [s[pla, 2:] for s in S]
        vm = [np.sqrt(.5*((s[:, 0]-s[:, 1])**2+(s[:, 1]-s[:, 2])**2+(s[:, 2]-s[:, 0])**2)+3*(s[:, 3:]**2).sum(1)) for s in T]
        coupe = [np.maximum(np.maximum(a[0], a[1]), a[2]) for a in (vm, [abs(s[:, 0]) for s in T], [abs(s[:, 2]) for s in T])]
        perm = [a[3]+a[4]+np.maximum(a[5], a[6]) for a in (vm, [abs(s[:, 0]) for s in T], [abs(s[:, 2]) for s in T])]
        for nom, c, p in zip(("von Mises", "traction entre couches x", "traction entre couches z"), coupe, perm):
            for k, eff in ((1, 5), (4, 20)):
                t = k*c+p; mx, q = t.max(), np.quantile(t, .999)
                lim = SIG_COURT if nom == "von Mises" else SIG_COUCHE
                dit(f"{n:12s} {eff:2d} N {nom:26s} max {mx:5.2f}  99,9 % {q:5.2f}  marge {lim/mx:5.1f} contre {lim:.0f} MPa (H)")
                note("contrainte", n, f"{eff} N", nom+" max", mx, "MPa"); note("contrainte", n, f"{eff} N", nom+" marge", lim/mx, "-")
        dit(f"{n:12s} permanent seul : von Mises max {perm[0].max():.2f} MPa ; marge {SIG_LONG/perm[0].max():.1f} contre 15 MPa (rupture en 2,1 h, S)")
        note("contrainte", n, "permanent", "von Mises max", perm[0].max(), "MPa")
        if (m.mat == 2).any():
            al = [abs(s[~pla, 4]) for s in S]; mx = max(a.max() for a in al[:3])
            A = 28.0 if n == "tubes" else 100.0; per = 32.0 if n == "tubes" else 50.0
            tau = mx*A/(per*43)
            dit(f"{n:12s} alu : {mx:.2f} MPa axial sous 5 N, soit au plus {mx*A:.0f} N par barre ; cisaillement moyen du joint sur 43 mm {tau:.3f} MPa")
            note("contrainte", n, "5 N", "effort axial par barre, majorant", mx*A, "N")


def fluage(P, noms):
    dit("\nFLUAGE : meme charge permanente, module initial puis 1040 MPa a 170 h (S, extrait non verifie) ; couches x ; um a la face (x, y, z)")
    for n in noms:
        m = maille(n, P); S = M.anneaux(m.x)
        u = {E: [face(q) for q in M.ccx(m, charges(m)[3:], S, E=E, aniso=M.ANISO, n=0, phi=PHI, app=M.appuis(m.x))] for E in (E170, 1500.0, 2300.0, 3500.0)}
        for E0, et in ((1500.0, "bas"), (2300.0, "central"), (3500.0, "haut")):
            d = [a-b for a, b in zip(u[E170], u[E0])]
            for nom, k in (("Bp 0", 2), ("Bp 90", 3)):
                t = d[0]+d[1]+d[k]
                dit(f"{n:12s} {et:8s} {nom:6s} derive {t[0]:+6.2f} {t[1]:+6.2f} {t[2]:+6.2f} ; dont precharge {np.linalg.norm(d[0]):.2f}, courroie {np.linalg.norm(d[1]):.2f}, poids {np.linalg.norm(d[k]):.2f}")
                note("fluage", n, f"{nom} {et}", "derive totale a 170 h", np.linalg.norm(t), "um")
        r = [q[0, 2]-q[1, 2] for q in M.ccx(m, charges(m)[3:4], S, E=E170, aniso=M.ANISO, n=0, phi=PHI, app=M.appuis(m.x))][0]
        dit(f"{n:12s} rapprochement des bagues sous 200 N, 1040 MPa : {1000*abs(r):.1f} um (course perdue par le ressort)")
        note("fluage", n, "200 N, 1040 MPa", "rapprochement des bagues", 1000*abs(r), "um")


def modes(P, noms):
    dit("\nMODES : masse ponctuelle 1,6 kg (H) a z = -45 sur le berceau seul, bagues entieres ; ni roulements, ni frein Bp, ni chariots")
    for n in noms:
        m = maille(n, P); f1 = (Z_POIDS-M.Z1)/(M.Z1-M.Z0); f = []
        for d in (1, 2):
            U = M.ccx(m, [[("r0", d, 1+f1), ("r1", d, -f1)]], M.anneaux(m.x), app=M.appuis(m.x), phi=PHI)[0]
            c = (1+f1)*U[0, d-1]-f1*U[1, d-1]
            f.append(np.sqrt(1/(c*1.6e-3))/2/np.pi)
        dit(f"{n:12s} x {f[0]:.0f} Hz, y {f[1]:.0f} Hz")
        note("modes", n, "Rayleigh 1,6 kg", "x", f[0], "Hz"); note("modes", n, "Rayleigh 1,6 kg", "y", f[1], "Hz")


def main():
    t = time.time(); controles()
    if "controles" not in sys.argv:
        m0, P = prepare(); R = compare(m0, P)
        noms = ["pleine", "biseautee", "caisson", "tubes", "plats"]
        machine(R, ["pleine", "biseautee", "tubes"])
        convergence(P, ["pleine", "biseautee", "tubes"])
        sensibilite(P, noms)
        impression(P, ["pleine", "biseautee", "tubes"])
        collage(P, ["tubes", "plats"], R["pleine"]["pire"])
        contraintes(P, ["pleine", "biseautee", "tubes"])
        fluage(P, ["pleine", "biseautee", "tubes"])
        modes(P, ["pleine", "biseautee", "tubes"])
        with open(M.ICI/"resultats.csv", "w", newline="", encoding="utf-8") as g:
            w = csv.writer(g, lineterminator="\n"); w.writerow(["etude", "topologie", "parametre", "grandeur", "valeur", "unite"]); w.writerows(LIGNES)
        dit(f"\n{len(ECHECS)} controle(s) en echec : {ECHECS}")
        (M.ICI/"sortie.txt").write_text("\n".join(TXT)+"\n", encoding="utf-8")
        print(f"{time.time()-t:.0f} s")
    return 1 if ECHECS else 0


if __name__ == "__main__":
    sys.exit(main())
