#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Le test de montage doit detecter des defauts injectes. Scene : porte-outil, outil, tete. Code 1 sinon."""
import sys
from pathlib import Path
import manifold3d as mf
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import montage_l10 as T        # noqa: E402

N, C = T.N, T.C
P = C.charge("tournage", tetes=False)
tout = list(N.V.VIS)
objs = {n: P[n][2] for n in ("porte_outil", "barreau", "tete")}
vis = [v for v in tout if v.nom.startswith(("cart_po", "barreau"))]
N.pieces_mat = {n: p[1] for n, p in P.items()}
corps = {n: P[n][0] for n in objs}


def defauts_vis(scene, liste):
    N.V.VIS[:] = liste
    return N.verifie_vis(scene, scene, {n: corps.get(n, "bati") for n in scene})


res = {}
res["porte-outil bloque : admis"] = not T.outil_libre(objs, vis)
res["vis de blocage retirees : detecte"] = bool(T.outil_libre(objs, [v for v in vis if not v.nom.startswith("cart_po")]))
sains = {n for n, _ in defauts_vis(objs, vis)}
v = next(v for v in vis if v.nom == "cart_po0")
mur = mf.Manifold.cube((10, 30, 30), True).translate((float(v.p[0]-12), float(v.p[1]), float(v.p[2])))
genes = {n for n, _ in defauts_vis(dict(objs, mur=mur), vis)}
res["obstacle devant la cle : detecte"] = "cart_po0" in genes - sains
N.V.VIS[:] = []
seul = mf.Manifold.cube((5, 5, 5), True).translate((200.0, 0.0, 0.0))
res["piece sans vis et libre : detectee"] = any(n == "isole" for n, _ in N.retenues(dict(objs, isole=seul)))
res["recouvrement au repos : detecte"] = N.coupe(seul, seul.translate((1.0, 0.0, 0.0))) > 1
N.V.VIS[:] = tout
T.PIECES.update(P)
ch = {n: P[n][2] for n in ("porte_outil", "barreau", "tete")}
res["changement d'outil libre : admis"] = not T.changement_outil(ch)
bas = ch["porte_outil"].bounding_box()
plaque = mf.Manifold.cube((60, 60, 2), True).translate((0.0, 0.0, float(ch["barreau"].bounding_box()[2]+62-40)))
corps_ = dict(P, plaque=("bati", "pla", plaque))
T.PIECES.update(corps_)
res["obstacle sous la cartouche : detecte"] = bool(T.changement_outil(dict(ch, plaque=plaque)))
# pose de changement : l'ancienne (X=80, Z=62) enfonce le coupleur X dans son ecrou et doit etre refusee
complet = C.charge("tournage")
res["pose de changement retenue : admise"] = not T.trajet_outil(complet)
res["ancienne pose X=80 Z=62 : detectee"] = bool(T.trajet_outil(complet, (80.0, 0.0, 62.0)))
# piece enfermee : aucune translation ne la sort
boite = mf.Manifold.cube((10, 10, 10), True) - mf.Manifold.cube((6, 6, 6), True)
coinces, _ = N.demontage({"boite": boite, "noyau": mf.Manifold.cube((5, 5, 5), True)})
res["piece enfermee : demontage detecte"] = bool(coinces)
for nom, ok in res.items():
    print(f"{'ok    ' if ok else 'ECHEC '}{nom}")
print("VERDICT :", "PASS" if all(res.values()) else "FAIL")
sys.exit(0 if all(res.values()) else 1)
