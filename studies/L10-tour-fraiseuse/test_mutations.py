#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Le controle doit echouer quand un defaut est injecte, et passer sans lui. Code de sortie 1 sinon.
Scene reduite (mandrin, brut, outil, porte-outil, nez) pour rester rapide."""
import sys
from pathlib import Path
import numpy as np
import manifold3d as mf
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import controle as C                       # noqa: E402
import operations as O                     # noqa: E402
from cinematique import l10, A, direct, inverse   # noqa: E402

Z, ZO = l10.M.ZP, l10.M.ZO
base = C.charge("tournage")
SCENE = {n: base[n] for n in ("mandrin", "brut", "nez", "porte_outil", "barreau")}


def cube(corps, p, a=2.0):
    return (corps, "pla", mf.Manifold.cube((a, a, a), True).translate(tuple(float(v) for v in p)))


# trajectoire : l'outil passe au-dessus de la piece, sans la toucher
h = l10.HAUT_BRUT + 6.0


def pose(x, c=0.0):
    e = O.etape((x, 0, h)); e[5] = c; return e


def juge(extra, seq, coupe=False):
    ctl = C.Controle(dict(SCENE, **extra))
    ctl.verifie([(n, coupe, e) for n, e in seq], coeurs=1)
    return bool(ctl.defauts), bool(ctl.proches)


ligne = [("a", pose(-20)), ("b", pose(20))]
resultats = {}
resultats["scene saine"] = juge({}, ligne) == (False, False)
# 1. obstacle de 2 mm au milieu du trajet, entre les deux points programmes
obst = cube("bati", (-2.0 + pose(0)[0]*0, 0, ZO+pose(0)[2]-60))
resultats["obstacle en cours de trajet"] = juge({"obstacle": obst}, ligne)[0]
# 2. jeu de 0,5 mm sans penetration
pres = cube("bati", (0, 0.5 + 1.0, ZO+pose(0)[2]-66))          # face de coupe du barreau en y = 0
d, p = juge({"obstacle": pres}, ligne)
resultats["jeu de 0,5 mm sans contact"] = p and not d
# 3. obstacle porte par la piece, atteint seulement quand C tourne
teton = ("C", "pla", mf.Manifold.cube((3, 3, 3), True).translate((27.0, 0.0, Z-20.0)))
fixe = cube("bati", (29*np.cos(np.radians(135)), 29*np.sin(np.radians(135)), Z-20.0), 3.0)
tourne = [("a", pose(0, 0)), ("b", pose(0, 270))]
resultats["sans rotation C : rien"] = not any(juge({"teton": teton, "fixe": fixe}, [("a", pose(0, 0)), ("b", pose(1, 0))]))
resultats["defaut visible seulement en tournant C"] = juge({"teton": teton, "fixe": fixe}, tourne)[0]
# 4. petit solide entierement inclus dans un autre
inclus = cube("bati", (0, 0, ZO+pose(0)[2]-40), 1.5)
resultats["solide inclus"] = juge({"inclus": inclus}, ligne)[0]
# 5. coupe non autorisee : l'outil dans le brut hors segment de travail
dans = [("a", O.etape((-20, 0, l10.FACE))), ("b", O.etape((0, 0, l10.FACE)))]
resultats["outil dans le brut hors coupe"] = juge({}, dans, coupe=False)[0]
resultats["meme trajet en coupe : admis"] = not juge({}, dans, coupe=True)[0]
# 6. butee a 1 mm au-dela d'un extreme programme (marge exigee : 2 mm)
bord = base["mandrin"][2].bounding_box()[3]
bloc = mf.Manifold.cube((2, 6, 6), True)


def course(jeu):
    ctl = C.Controle(dict(SCENE, glissiere=("X", "pla", bloc.translate((float(bord-1), 0.0, float(Z-35)))),
                          mur=("bati", "pla", bloc.translate((float(bord+20+jeu+1), 0.0, float(Z-35))))))
    return any(c[3] for c in ctl.verifie([("a", False, pose(-20)), ("b", False, pose(20))], coeurs=1)[1])


resultats["butee a 1 mm d'un extreme"] = course(1.0)
resultats["butee a 3 mm : admise"] = not course(3.0)
# patin qui depasse de son rail
rail = mf.Manifold.cube((60, 4, 4), True)
pat = mf.Manifold.cube((20, 4, 4), True)
court = {"rail_xa": ("bati", "acier", rail), "patin_xag": ("X", "acier", pat)}
resultats["patin dans son rail : admis"] = not C.hors_guide(court, np.array([10.0, 0, 0, 0, 0, 0]))
resultats["patin hors de son rail : detecte"] = bool(C.hors_guide(court, np.array([25.0, 0, 0, 0, 0, 0])))
# 7. convention de C inversee : le modele inverse ne retombe plus sur le point vise
p = np.array([10.0, 3.0, 5.0])
x, y, z = inverse(p, 40, 10, -70)
resultats["signe de C inverse detecte"] = np.abs(direct(x, y, z, 40, 10, 70)[0]-p).max() > 1

for nom, ok in resultats.items():
    print(f"{'ok    ' if ok else 'ECHEC '}{nom}")
print("VERDICT :", "PASS" if all(resultats.values()) else "FAIL")
sys.exit(0 if all(resultats.values()) else 1)
