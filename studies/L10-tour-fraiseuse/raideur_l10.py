#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Fleche sous 5 N aux poses des operations temoins, pour plusieurs variantes. Ressorts en serie (souplesses des
pieces imprimees par CalculiX, reprises de L8/L9) plus les termes omis par L9 : axe C, broches et porte-a-faux,
serrage de la piece, porte-outil. Tout coefficient est une HYPOTHESE ; rien n'est mesure.
Deux sorties : norme (critere C8) et composante normale a la surface usinee (pour information)."""
import os, subprocess, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ICI = Path(__file__).parent
sys.path.insert(0, str(ICI.parent/"L9-grande")); sys.path.insert(0, str(ICI))
_run = subprocess.run


def run1(*a, **k):                      # CalculiX sur un seul fil : resultats reproductibles
    if "env" in k:
        k["env"] = dict(k["env"], OMP_NUM_THREADS="1", CCX_NPROC_EQUATION_SOLVER="1")
    return _run(*a, **k)


subprocess.run = run1
import simule                   # noqa: E402,F401  (geometrie L9)
import raideur as R             # noqa: E402

M, A = R.M, R.A
F = 5.0
NIVEAUX = ("bas", "moyen", "haut")
print("Elements finis L9")
fe9 = R.pieces_fem()
import operations as O          # noqa: E402  (installe la geometrie L10)
l10 = O.l10
Z, ZO = M.ZP, M.ZO
print("Elements finis : berceau L10")


def ber10():
    o = l10.berceau(); a = M.tourillon_avant()
    return M.occ.fuse(o, a)[0]


fe10 = dict(fe9, berceau=(R.fem("berceau_l10", ber10, R.cyl_r(15, lambda c: abs(c[1]) > 47), R.cyl_r(21.15),
                                (0, 0, Z-72)), (0, 0, Z-72)))


def saut(v):
    return np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])


def paliers(o, a, cotes, k, P):
    """Deux roulements (raideur radiale k ; axiale sur le premier) sur l'axe a passant par o."""
    proj = np.eye(3)-np.outer(a, a)
    K = np.zeros((6, 6))
    for i, s in enumerate(cotes):
        r = o+a*s-P; J = np.hstack([np.eye(3), -saut(r)])
        K += J.T @ (k*proj + (k*np.outer(a, a) if i == 0 else 0)) @ J
    K[3:, 3:] += np.outer(a, a)*1e9
    return np.linalg.inv(K)[:3, :3]


def console(a, depasse, entraxe, d, E=210e3):
    I = np.pi*d**4/64
    return (np.eye(3)-np.outer(a, a))*depasse**2*(entraxe+depasse)/(3*E*I)


def rotule(a, pivot, P, kr):
    h = P-pivot; S = saut(h)
    return S @ ((np.eye(3)-np.outer(a, a))/kr) @ S.T


def chaine(v, n, mode, e, p):
    """v : variante ; p : point usine, repere piece."""
    x, y, z, bp, bo, c = e
    fe = fe10 if v["l10"] else fe9
    el = [el for el in R.chaine(fe, n, bp, bo, A.Rz(c) @ p) if not el[0].startswith("broche")]
    q = A.Rz(c) @ p
    P = np.array([x, 0, Z]) + A.Ry(bp) @ q
    kb = dict(bas=1e4, moyen=2.5e4, haut=5e4)[n]
    # --- piece ---
    a = A.Ry(bp) @ [0, 0, 1.0]; o = np.array([x, 0, Z])
    if v["l10"]:
        el.append(("broche piece 6806", paliers(o, a, (-59.5, -84.5), kb, P) + console(a, 34.5, 25, 24)))
        kr = dict(bas=5e5, moyen=2e6, haut=8e6)[n]
        el.append(("serrage mandrin", rotule(a, o+a*(l10.MORS-5), P, kr)))
    else:
        el.append(("broche piece 6001", paliers(o, a, (-34, -86), kb, P) + console(a, 21, 52, 12)))
        kr = dict(bas=3e5, moyen=1e6, haut=4e6)[n]
        el.append(("plateau (emmanchement)", rotule(a, o-a*19, P, kr)))
    # --- axe C ---
    if v["C"] == "frein" and mode != "tournage" and mode != "alesage":
        kc = dict(bas=4e6, moyen=1.2e7, haut=3e7)[n]
    else:
        kc = dict(bas=30e3, moyen=61e3, haut=120e3)[n]*(v["rapport"]/1.75)**2
    w = np.cross(a, P-o)
    el.append(("axe C", np.outer(w, w)/kc))
    # --- outil ---
    at = A.Ry(bo) @ [0, 0, -1.0]; ot = np.array([0, y, ZO+z])
    if mode in ("fraisage",):
        s = paliers(ot, at, (21, -31), kb, P) + console(at, 29, 52, 12)
        s = s + (np.eye(3)-np.outer(at, at))*30**3/(3*210e3*np.pi*6**4/64)
        el.append(("broche outil", s))
    else:
        kr = dict(bas=3e6, moyen=1e7, haut=3e7)[n]                 # cartouche serree dans la tete
        el.append(("porte-outil dans la tete", rotule(at, ot+at*25, P, kr)))
        if mode == "alesage":
            el.append(("barre d'alesage Ø4, 28 mm", (np.eye(3)-np.outer(at, at))*28**3/(3*210e3*np.pi*4**4/64)))
    return el


def normale(mode, nom, p):
    if nom in ("dressage", "percage 45"):
        return np.array([0, 0, 1.0])
    r = np.array([p[0], p[1], 0.0])
    return r/np.linalg.norm(r)


POSES = []                               # (mode, operation, etape, point piece)
for mode in ("tournage", "alesage", "fraisage"):
    for nom, op in O.gamme(mode):
        for _, _, e in op[1:-1]:
            x, y, z, bp, bo, c = e
            pointe = np.array([0, y, ZO+z]) + A.Ry(bo) @ [0, 0, -M.LO]
            p = A.Rz(c).T @ A.Ry(bp).T @ (pointe-np.array([x, 0, Z]))
            POSES.append((mode, nom, e, p))

VARIANTES = {
    "L9 (6001, plateau, C 14/8)": dict(l10=False, rapport=1.75, C="moteur"),
    "L9 avec C 60/16": dict(l10=False, rapport=3.75, C="moteur"),
    "L10 (6806, mandrin, C 14/8)": dict(l10=True, rapport=1.75, C="moteur"),
    "L10 C 60/16": dict(l10=True, rapport=3.75, C="moteur"),
    "L10 C 60/16 + frein indexe": dict(l10=True, rapport=3.75, C="frein"),
}


def evalue(v, n):
    pire = {}
    for mode, nom, e, p in POSES:
        C = sum(c for _, c in chaine(v, n, mode, e, p))
        d = F*1000*np.linalg.eigvalsh((C+C.T)/2)[-1]
        nq = A.Ry(e[3]) @ A.Rz(e[5]) @ normale(mode, nom, p)
        dn = F*1000*np.linalg.norm(C.T @ nq)
        k = (mode, nom.split()[0])
        if d > pire.get(k, (0, 0))[0]:
            pire[k] = (d, max(dn, pire.get(k, (0, 0))[1]))
    return pire


print(f"\nFleche sous {F:.0f} N aux poses de travail, um : norme (composante normale)")
cles = sorted({(m, n.split()[0]) for m, n, _, _ in POSES})
for nom, v in VARIANTES.items():
    res = {n: evalue(v, n) for n in NIVEAUX}
    print(f"\n{nom}")
    for k in cles:
        print(f"  {k[0]:9s} {k[1]:11s}" + " | ".join(f"{n} {res[n][k][0]:6.1f} ({res[n][k][1]:5.1f})" for n in NIVEAUX))
    pire = {n: max(res[n].values())[0] for n in NIVEAUX}
    print(f"  PIRE (norme) : bas {pire['bas']:.1f} / moyen {pire['moyen']:.1f} / haut {pire['haut']:.1f}"
          f" -> C8 (<= 15 um, moyen) : {'PASS' if pire['moyen'] <= 15 else 'FAIL'}")

v = VARIANTES["L10 C 60/16 + frein indexe"]
pm = max(POSES, key=lambda t: np.linalg.eigvalsh(sum(c for _, c in chaine(v, "moyen", t[0], t[2], t[3])))[-1])
el = chaine(v, "moyen", pm[0], pm[2], pm[3])
ref = np.linalg.eigvalsh(sum(c for _, c in el))[-1]
print(f"\nSensibilite a la pire pose ({pm[0]}, {pm[1]}), {ref*F*1000:.1f} um : gain si l'element etait rigide")
for nom, g in sorted(((nm, (ref-np.linalg.eigvalsh(sum(c for m, c in el if m != nm))[-1])*F*1000) for nm, _ in el),
                     key=lambda t: -t[1]):
    print(f"  {nom:30s}{g:6.1f}")
