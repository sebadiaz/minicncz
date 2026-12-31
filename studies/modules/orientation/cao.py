#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""CAO L10 en LECTURE SEULE (gmsh/OCC), mm. (1) balourd de Bp et Bo : centre de gravite de chaque ensemble -> balourd.csv ;
(2) garde des volumes proposes (disque commun, frein, doigt) contre L10. Paves enveloppes, poses de gamme, PAS les trajets.
Densites = HYPOTHESES. ~20 min ; modele.py ne reprend que balourd.csv. Code 1 si garde < 1 mm ou temoin non vu."""
import math
import sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
R = ICI.parents[2]
sys.path[:0] = [str(ICI)]
sys.path.insert(0, str(R/"studies/L10-tour-fraiseuse"))
import gmsh                         # noqa: E402
from volumes import RD, R_POULIE, VOL          # noqa: E402
import operations                   # noqa: E402
from cinematique import l10, A      # noqa: E402
occ, ZO, ZP = gmsh.model.occ, l10.ZO, l10.Z
RHO = dict(pla=1.24, alu=2.7, acier=7.85, laiton=8.5, moteur=4.0, caoutchouc=1.2, cable=1.5)     # H g/cm3
MIN = 1.0                           # mm, meme seuil que controle.py de L10
liste = lambda r: r if isinstance(r, list) else [r]
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)

# remplaces par la proposition
OTE = {"Bo": ("poulie_bo",), "Bp": ("poulie_bp",)}


def solides(axe, rd=RD):
    v, z = VOL[axe], VOL[axe]["pivot"]
    y0, y1 = v["disque"]
    d = occ.cut([(3, occ.addCylinder(0, y0, z, 0, y1-y0, 0, rd))], [(3, occ.addCylinder(0, y0-1, z, 0, y1-y0+2, 0, 15.3))])[0]
    p0, p1 = v["poulie"]
    p = occ.cut([(3, occ.addCylinder(0, p0, z, 0, p1-p0, 0, R_POULIE))], [(3, occ.addCylinder(0, p0-1, z, 0, p1-p0+2, 0, 15.3))])[0]
    bloc = lambda bs: [(3, occ.addBox(b[0], b[2], b[4]+z, b[1]-b[0], b[3]-b[2], b[5]-b[4])) for b in bs]
    return dict(disque=d, poulie=p, frein=bloc(v["frein"]), doigt=bloc(v["doigt"]),
                vis_tangente=bloc(v["vis_tangente"]))


def pose(sol, T):
    c = occ.copy(sol); occ.affineTransform(c, [float(x) for x in T.flatten()]); return c


def ecart(a, b, utile=8.0):
    pire = 1e9
    for x in a:
        p = occ.getBoundingBox(*x)
        for y in b:
            q = occ.getBoundingBox(*y)
            d = math.sqrt(sum(max(p[i]-q[i+3], q[i]-p[i+3], 0)**2 for i in range(3)))
            pire = min(pire, occ.getDistance(*x, *y)[0] if d < min(utile, pire) else d)
    return pire


def tete_modifiee(t):
    """Fond de tete ramene de y = 34 a 28 (tourillon garde) ; cote frein (x < 0) tourne a R29 pour y > 19,5."""
    fond = occ.cut([(3, occ.addBox(-60, 28, ZO-60, 120, 6.02, 130))], [(3, occ.addCylinder(0, 27, ZO, 0, 9, 0, 14.5))])[0]
    rond = occ.cut([(3, occ.addBox(-60, 19.5, ZO-60, 60, 11, 130))], [(3, occ.addCylinder(0, 19, ZO, 0, 13, 0, 29))])[0]
    return occ.cut(t, fond+rond)[0]


# ---- (1) balourd
P = l10.pieces(tetes=False, mode="fraisage")
S = {n: (c, m, liste(f())) for n, (c, m, f) in P.items()}
lignes = ["axe,poids_N,xg_mm,zg_mm,balourd_max_Nm,angle_nul_deg"]
print("(1) Balourd (densites supposees) ; couple(angle) = W (xg cos a + zg sin a), + dans le sens de rotation autour de +y")
for axe, corps, zp in (("Bp", ("berceau", "C"), ZP), ("Bo", ("tete", "outil"), ZO)):
    m, mom = 0.0, np.zeros(3)
    for n, (c, mat, s) in S.items():
        if c in corps:
            for q in s:
                w = occ.getMass(*q)*RHO[mat]*1e-6*9.81
                m += w; mom += w*np.array(occ.getCenterOfMass(*q))
    g = mom/m - [0, 0, zp]
    # force -W z au point g : moment autour de y = -(... ) ; M_y = z.Fx - x.Fz = +W x ; x tourne : xg cos a + zg sin a
    nul = math.degrees(math.atan2(-g[0], g[2])); nul = (nul+90) % 180-90
    b = math.hypot(g[0], g[2])
    lignes.append(f"{axe},{m:.2f},{g[0]:.2f},{g[2]:.2f},{m*b/1000:.3f},{nul:.1f}")
    print("  "+lignes[-1])
(ICI/"balourd.csv").write_text("\n".join(lignes)+"\n", encoding="utf-8")

# ---- (2) gardes
print(f"\n(2) Gardes (mm), disque R{RD:.0f} ; minorant au-dela de 8 ; poses de gamme de L10")
defaut = False
for axe, porteur, tournant in (("Bo", "Z", ("tete", "outil")), ("Bp", "X", ("berceau", "C"))):
    for mode in ("fraisage", "tournage"):
        gmsh.clear()
        S = {n: (c, liste(f())) for n, (c, _, f) in l10.pieces(tetes=False, mode=mode).items() if n not in OTE[axe]}
        if axe == "Bo":
            S["tete_L10"] = ("temoin", occ.copy(S["tete"][1]))
            S["tete"] = ("tete", tete_modifiee(S["tete"][1]))
        V = solides(axe)
        uniq = list({tuple(round(float(v), 3) for v in e): e for _, _, e in operations.sequence(mode)}.values())
        for nom, vol in V.items():
            mobile = nom in ("disque", "poulie")
            res = {}
            for q, (c, sol) in S.items():
                if c == "temoin":
                    continue
                if nom == "poulie" and q.startswith("courroie_b"):
                    continue                                       # contact voulu
                if c == porteur or (mobile and c in tournant):
                    res[q] = min(res.get(q, (1e9, "")), (ecart(vol, sol), "fixe"))
                elif c in tournant:                                # fixe contre tournant : balayage de l'axe
                    for a in ((-30, -15, 0, 15, 30) if axe == "Bo" else (0, 15, 30, 45, 60, 75, 90)):
                        T = A.poses(a if axe == "Bp" else 0, a if axe == "Bo" else 0, 0, 0, 0, 0)
                        w = pose(sol, np.linalg.inv(T[porteur]) @ T[c])
                        res[q] = min(res.get(q, (1e9, "")), (ecart(vol, w), f"{axe} {a}"))
                        occ.remove(w, recursive=True)
            for e in uniq:
                x, y, z, bp, bo, cc = e
                T = A.poses(bp, bo, x, y, z, cc)
                W = {c: pose(vol, np.linalg.inv(T[c]) @ T[porteur]) for c in T if c != porteur and c not in tournant}
                for q, (c, sol) in S.items():
                    if c in W:
                        res[q] = min(res.get(q, (1e9, "")), (ecart(W[c], sol), f"Bp {bp:.0f} Bo {bo:.0f} x {x:.0f} z {z:.0f}"))
                for w in W.values():
                    occ.remove(w, recursive=True)
            # contacts voulus : piece qui porte le volume (vissee ou enfilee), jeu de pose
            voulu = {"disque": ("tete", "tourillon_avant"), "poulie": ("tete", "tourillon_avant"),
                     "frein": ("chariot_z", "montant_avant"), "doigt": ("chariot_z", "montant_avant"), "vis_tangente": ()}[nom]
            bas = sorted((d, q, p) for q, (d, p) in res.items() if not (q in voulu and 0 < d or q in voulu and mobile))[:3]
            ko = bas[0][0] < MIN
            defaut |= ko
            print(f"  {axe} {mode} {nom:7s} : {'FAIL' if ko else 'PASS'} ; "+" ; ".join(f"{q} {d:.1f} ({p})" for d, q, p in bas), flush=True)
        if axe == "Bo":                                            # temoins : la tete L10 non modifiee DOIT etre vue
            T = A.poses(0, 30, 0, 0, 0, 0)
            w = pose(S["tete_L10"][1], np.linalg.inv(T["Z"]) @ T["tete"])
            d = ecart(V["frein"], w); g55 = ecart(solides("Bo", 55.0)["disque"], S["moteur_bo"][1])
            print(f"  temoins : tete L10 contre frein {d:.1f} (0 attendu) ; disque R55 contre moteur_bo {g55:.1f}")
            defaut |= d > 0
gmsh.finalize()
print("VERDICT", "FAIL" if defaut else "PASS", ": enveloppes seulement")
sys.exit(int(defaut))
