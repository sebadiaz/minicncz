# SPDX-License-Identifier: GPL-3.0-only
"""Les contrôles doivent voir les défauts qu'on leur injecte. python3 test_verif.py"""
import numpy as np
import modele as M
import verif as V

p, a = M.construire()
repos = dict(xc=0, yc=0, tip=480, A=0, C=0)
trop = [dict(p[0], nom="géante", s=M.box(0, 150, 0, 10, 0, 10))]
assert V.controle_pieces(trop)[0], "pièce de 150 mm non détectée"
deux = [dict(p[0], nom="deux", s=M.box(0, 10, 0, 10, 0, 10)+M.box(20, 30, 0, 10, 0, 10))]
assert V.controle_pieces(deux)[0], "pièce en deux morceaux non détectée"
intrus = p+[dict(g="F", nom="intrus", s=M.box(-110, -90, -20, 0, 20, 60), mod="x", haut=2)]
assert any("intrus" in r[:2] for r in V.interferences(V.solides(intrus, a, repos), True)+V.interferences(V.solides(intrus, a, repos), False)), "interférence non détectée"
q = M.viser((0, 100, 100), 90, 0)
assert M.dans_courses(q) and not M.dans_courses(dict(q, yc=q["yc"]+200)), "hors course non détecté"
# la broche plantée dans le plateau doit se voir
l = V.solides(p, a, M.viser((60, 0, M.DESSUS-10), 0, 0), False)
b = next(x for x in l if x[0] == "broche+outil")
assert any(V.volume_commun(b[2], s) > V.SEUIL for n, g, s, _ in l if n.startswith("plateau")), "outil dans le plateau non détecté"
print("5 défauts injectés, 5 détectés")


def degres_de_liberte():
    """Chaque mobile poussé de 1 mm hors de sa course doit buter : galets contre tube, vis contre écrous d'arrêt."""
    sol = {x["nom"]: x["s"] for x in a}
    def bute(mobile, fixe, v):
        return sum(V.volume_commun((sol[m].translate(v), V.boite(sol[m].translate(v))), (sol[f], V.boite(sol[f]))) for m in mobile for f in fixe) > V.SEUIL
    galets = lambda g, mot: [n for n, x in ((x["nom"], x) for x in a) if x["g"] == g and n.startswith(mot)]
    poutres, rails, tubes_z = ["poutre X 1", "poutre X 2"], ["rail Y g", "rail Y d"], ["tube Z g", "tube Z d"]
    y_galets = [x["nom"] for x in a if x["nom"].startswith("chariot Y") and x["art"] == "roulement 608ZZ"]
    cas = [("chariot X", galets("X", "galet poutre")+galets("X", "galet avant")+galets("X", "galet arrière"), poutres, (1, 2)),
           ("coulant Z", galets("X", "galet Z")+galets("X", "galet latéral Z"), tubes_z, (0, 1)),
           ("table Y", y_galets, rails, (0, 2))]
    for nom, g, t, axes in cas:
        for ax in axes:
            for s in (-1, 1):
                v = [0, 0, 0]
                v[ax] = s
                assert bute(g, t, v), "%s libre en %s%s" % (nom, "+" if s > 0 else "-", "xyz"[ax])
    for vis, ax in (("vis Y", 1), ("vis X", 0), ("vis Z", 2)):
        # la vis entraîne ses écrous d'arrêt contre les bagues du roulement
        ecr = [n for n in sol if n.startswith("écrou "+vis)]
        assert len(ecr) == 2, vis+" sans écrous d'arrêt"
        for s in (-1, 1):
            v = [0, 0, 0]
            v[ax] = s
            assert bute(ecr, ["roulement "+vis+(" 0" if vis == "vis Y" else " g" if vis == "vis X" else "")], v), vis+" non arrêtée"
    print("guidages et arrêts de vis : aucun degré de liberté parasite à ±1 mm")


degres_de_liberte()
