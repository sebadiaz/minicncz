#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Defauts injectes dans les assertions rapides et dans le cache. Code 1 si un defaut n'est pas detecte."""
import collections, contextlib, io, sys, tempfile
from pathlib import Path
import numpy as np
import manifold3d as mf
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import essais as E                # noqa: E402
import essais_rapides as R        # noqa: E402

V = collections.namedtuple("V", "nom p d m L")
res = {}
ok = lambda lignes: bool(lignes) and all(o for o, _ in lignes)
cube = lambda dim, c: mf.Manifold.cube(dim, True).translate(c)
disque = lambda r, c, h=6: mf.Manifold.cylinder(h, r, r, 360, True).translate(c)   # 10 degres = 10 facettes


def muet(f, *a):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a)


res["test vide refuse"] = muet(R.juge, []) == 1


def piece(epaisseur, rn):
    vis = [V(f"mandrin{k}", (19*np.cos(a), 19*np.sin(a), 8-epaisseur), (0, 0, 1), 3, 8)
           for k, a in enumerate(np.radians((0, 120, 240)))]
    nez = R.cyl((0, 0, 3), (0, 0, 1), 5, 24) + R.cyl((0, 0, -30), (0, 0, 1), 33, rn)
    for v in vis:
        nez -= R.cyl((v.p[0], v.p[1], -5), (0, 0, 1), 20, 1.7)
    return R.Scene(dict(nez=nez, entretoise_c=R.cyl((0, 0, -25), (0, 0, 1), 18, 16.5, 15.1)), vis)


res["porte-piece saine admise"] = ok(R.porte_piece(piece(4.0, 15.0)))
res["tete de vis trop mince detectee"] = not ok(R.porte_piece(piece(1.8, 15.0)))
res["jeu d'entretoise detecte"] = not ok(R.porte_piece(piece(4.0, 14.5)))


def porte(carre, butee=True):
    corps = cube((20, 20, 40), (0, 0, 0)) if carre else disque(10, (0, 0, 0), 40)
    if butee:
        corps += cube((26, 26, 3), (0, 0, -21.5)) if carre else disque(13, (0, 0, -6))
    logement = corps.scale((1.001, 1.001, 1.001))
    bloc = cube((60, 60, 40), (0, 0, 0)) - logement
    vis = [V("cart_po0", (-28, 0, 0), (1, 0, 0), 3, 8), V("cart_po1", (0, -28, 0), (0, 1, 0), 3, 8)]
    return R.Scene(dict(porte_outil=corps, tete=bloc), vis)


res["porte-outil bute et detrompe admis"] = ok(R.tete(porte(True)))
res["porte-outil rond sans anti-rotation detecte"] = not ok(R.tete(porte(False)))


def courroies(entraxe_ajoute=0.0, lumiere=True):
    """Poulies r=12 / r=12 : longueur = 2c + 2.pi.12 ; c choisi pour 100 dents, moteurs sur lumieres."""
    c = (200-2*np.pi*12)/2 + entraxe_ajoute
    s, vis = {}, []
    for nom, (a, b, axe, prefixe, support) in R.COURROIES.items():
        plan = [i for i in range(3) if i != axe]
        u = np.eye(3)[plan[0]]
        rot = (-90, 0, 0) if axe == 1 else (0, 0, 0)
        s[a] = mf.Manifold.cylinder(6, 12, 12, 48, True).rotate(rot)
        s[b] = s[a].translate(tuple(c*u))
        d = tuple(np.eye(3)[axe])
        p = tuple(c*u - 4*np.eye(3)[axe])
        trou = R.cyl(p, d, 8, 1.6)
        if lumiere:
            trou = mf.Manifold.batch_hull([trou.translate(tuple(2*u)), trou.translate(tuple(-2*u))])
        s[support] = s.get(support, cube((300, 300, 300), (0, 0, 0))) - trou
        vis.append(V(f"{prefixe}0", p, d, 3, 8))
    return R.Scene(s, vis)


res["courroies entieres et reglables admises"] = ok(R.transmissions(courroies()))
res["longueur non entiere detectee"] = not ok(R.transmissions(courroies(0.5)))
res["moteur sans reglage detecte"] = not ok(R.transmissions(courroies(lumiere=False)))


def rails(long_rail):
    s = R.Scene(dict(patin_xa=cube((40, 10, 10), (0, 0, 0)), rail_xa=cube((long_rail, 5, 5), (0, 0, 0))), [],
                corps=dict(patin_xa="X", rail_xa="bati"))

    def poses(bp, bo, x, y, z, c):
        T = {k: np.eye(4) for k in ("X", "bati")}
        T["X"][0, 3] = x
        return T
    return R.guidages(s, dict(x=(-20.0, 20.0), y=(0.0,), z=(0.0,)), poses)


res["patin dans son rail admis"] = ok(rails(100))
res["patin hors rail detecte"] = not ok(rails(70))

# defauts trouves par la revue : support hors des vis, cartouche ronde hors axe, vis opposees, selection vide
loin = courroies()
for _, _, _, _, support in R.COURROIES.values():
    loin._s[support] = loin._s[support].translate((1000.0, 0, 0))
res["support de moteur hors des vis detecte"] = not ok(R.transmissions(loin))
excentre = porte(False)
excentre._s = {k: v.translate((50.0, 0, 0)) for k, v in excentre._s.items()}
res["cartouche ronde hors axe detectee"] = not ok(R.tete(excentre))
opposes = porte(True)
opposes.vis = [V("cart_po0", (-28, 0, 0), (1, 0, 0), 3, 8), V("cart_po1", (28, 0, 0), (-1, 0, 0), 3, 8)]
res["serrages opposes detectes"] = not ok(R.tete(opposes))
palier = R.Scene(dict(r=disque(20, (0, 0, 115.5))), [])
res["interface conforme admise"] = ok(R.interfaces(palier, dict(a=(115.5, ["r"], "centre", "z"), b=(40.0, ["r"], "taille", "x"))))
res["interface fausse detectee"] = not ok(R.interfaces(palier, dict(a=(112.0, ["r"], "centre", "z"))))
res["selection sans essai non verte"] = muet(E.main, ["integration", "securite"]) != 0

# --- cache : l'empreinte suit le code, les donnees et les versions, pas les commentaires
with tempfile.TemporaryDirectory() as d:
    f = Path(d)/"a.py"
    essai = dict(cmd=["x"], env={}, entrees=["*.py"])
    cle = lambda texte, v: (f.write_text(texte), E.empreinte(essai, racine=Path(d), versions=v))[1]
    base = cle("a = 1\n", dict(numpy="1"))
    res["commentaire : meme empreinte"] = cle("# note\na = 1\n", dict(numpy="1")) == base
    res["code modifie : empreinte changee"] = cle("a = 2\n", dict(numpy="1")) != base
    res["version de dependance changee : empreinte changee"] = cle("a = 1\n", dict(numpy="2")) != base
    vide = dict(cmd=["x"], env={}, entrees=["absent/*.py"])
    try:
        E.empreinte(vide, racine=Path(d), versions={})
        res["entree introuvable refusee"] = False
    except SystemExit:
        res["entree introuvable refusee"] = True
res["versions reelles relevees"] = all(E.versions_outils().get(k) for k in ("python", "gmsh", "manifold3d", "ccx"))

for nom, bon in res.items():
    print("ok    " if bon else "ECHEC ", nom)
print("VERDICT :", "PASS" if all(res.values()) else "FAIL")
sys.exit(0 if all(res.values()) else 1)
