#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Jeux de la chaine L10 ramenes au point de coupe, par direction machine. mm en entree, um (demi-largeur) en sortie.
Convention : ../conventions/jeux.py (jeu total). Bras : cad/modules/interfaces.py. Aucune valeur mesuree.
Corps rigides, pire cas geometrique. Repere machine : X table, Y colonne, Z vertical."""
import ast
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ETUDES = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ETUDES/"conventions"), str(ETUDES.parent/"cad"/"modules")]
import hypotheses as H  # noqa: E402
import interfaces as I  # noqa: E402
from jeux import angulaire, demi, deux_paliers  # noqa: E402

# Jeux TOTAUX communs (mm) : une seule source, conventions/hypotheses.py. Rien n'est recopie ici.
JEUX = dict(patin=H.JEU["patin"], vis=H.JEU["ecrou_tr8"], rlt=H.JEU["roulement_radial"], courroie_c=H.JEU["courroie_primitif"])
NON_UTILISES = dict(rotule="rotules presentes seulement dans les tripodes ; ce budget decrit la chaine serie L10")
GUIDAGES = ETUDES/"modules"/"guidages-transmissions"/"modele.py"


def lire_table(nom, chemin=GUIDAGES):
    """Lit un dictionnaire constant d'un module sans l'executer (numpy inutile, aucune recopie)."""
    def val(n):
        if isinstance(n, ast.Dict):
            return {ast.literal_eval(k): val(x) for k, x in zip(n.keys, n.values)}
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "dict":
            return {k.arg: val(k.value) for k in n.keywords}
        return ast.literal_eval(n)
    for n in ast.parse(chemin.read_text()).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == nom:
            return val(n.value)
    raise ValueError(f"{nom} introuvable dans {chemin}")


_C, INCLINES = lire_table("COURROIES"), lire_table("INCLINES")
RAYON_COURROIE = dict(cbp=_C["Bp"][0][0], cbo=_C["Bo"][0][0])     # mm, poulies menees de L10
BALOURD = {k: x["W"]*x["bras"] for k, x in INCLINES.items()}      # N.m
ROULEMENT = dict(roul="r6806", rbp="r6806", rbo="r6806", rout="r6001", pvis=H.PALIER_VIS)

v = I.v
Z_BP, FACE, LO = v("porte_piece", "bp_z"), v("porte_piece", "face_finie_z"), v("porte_outil", "pointe_sous_bo")
PC1, PC2 = v("porte_piece", "broche_paliers_z")
RAYON = v("commun", "piece_d")/2
F = v("commun", "effort_N")


def controler_jeux(source=None):
    """Tout jeu commun est utilise ou ecarte avec une raison ; memes valeurs que la source."""
    source = source or H.JEU
    pris = dict(patin="patin", ecrou_tr8="vis", roulement_radial="rlt", courroie_primitif="courroie_c")
    err = [f"jeu commun {k} ni utilise ni ecarte" for k in source if k not in pris and not NON_UTILISES.get(k)]
    err += [f"jeu {k} different de la source commune" for k, n in pris.items() if source.get(k) != JEUX[n]]
    return err+([] if F == H.EFFORT_FINITION else ["effort des interfaces different de l'effort commun"])


def bascule(j, entraxe, distance):
    """Part de rotation seule : jeu j oppose sur deux appuis distants de entraxe, vu a la distance donnee."""
    return deux_paliers(j, entraxe, distance)-demi(j)


def axial(palier, i):
    """Demi-largeur (um) suivant l'axe d'un arbre arrete par ses roulements a gorge, jeu axial tire du jeu radial."""
    return deux_paliers(H.axial(ROULEMENT[palier], i), 1.0, 0.0, axial=True)


def bras():
    gx, gy = v("guidages", "x_patins")
    yx, yy = v("guidages", "y_patins")
    d1, d2 = v("guidages", "z_patins_dz")
    b1, b2 = v("tete", "bo_paliers_porte_a_faux")
    o1, o2 = v("porte_outil", "broche_paliers")
    return dict(gx=2*gx, gy=2*gy, yx=2*yx, yy=2*yy, ydep=v("bati", "colonne_y")-yy, zz=d2-d1, zdep=LO+d1,
                zx=2*v("guidages", "z_patins_x"), zy=v("tete", "z_guide_y"), bo=b2-b1, bodep=b1,
                bp=2*v("porte_piece", "bp_demi_entraxe"), c=PC1-PC2, o=o1-o2, odep=LO-o1)


def jeu(terme, axe, bp, i, r=RAYON, h=FACE):
    """um a la piece dans la direction machine axe, pour bp = 0 ou 90 ; i = 0, 1, 2 ; r, h : point sur la piece."""
    B, jp, jr = bras(), JEUX["patin"][i], JEUX["rlt"][i]
    hp = Z_BP+(h if bp == 0 else r)
    hx, hy = hp-v("guidages", "x_z"), hp-v("guidages", "y_z")
    if terme == "vis":
        return demi(JEUX["vis"][i])
    if terme == "pvis":                                  # palier de vis : jeu axial, transmis tel quel a l'axe
        return axial("pvis", i)
    if terme == "pat":
        return {"X": bascule(jp, B["gx"], hx)+deux_paliers(jp, B["yy"], B["ydep"])+bascule(jp, B["yx"], hy)
                + deux_paliers(jp, B["zz"], B["zdep"])+bascule(jp, B["zx"], B["zy"]),
                "Y": demi(jp)+bascule(jp, B["gy"], hx)+bascule(jp, B["yy"], hy)+deux_paliers(jp, B["zz"], B["zdep"]),
                "Z": demi(jp)+deux_paliers(jp, B["yy"], B["ydep"])+bascule(jp, B["zz"], B["zy"])}[axe]
    if terme == "roul":                                  # broche piece : axe Z si bp = 0, axe X si bp = 90
        if axe == ("Z" if bp == 0 else "X"):
            return axial("roul", i)+bascule(jr, B["c"], r)
        return deux_paliers(jr, B["c"], h-PC1)
    if terme == "rbp":
        return axial("rbp", i)+bascule(jr, B["bp"], h) if axe == "Y" else demi(jr)
    if terme == "rbo":
        return axial("rbo", i)+bascule(jr, B["bo"], LO) if axe == "Y" else deux_paliers(jr, B["bo"], B["bodep"])
    if terme == "rout":
        return axial("rout", i) if axe == "Z" else deux_paliers(jr, B["o"], B["odep"])
    if terme in RAYON_COURROIE:                           # Bp et Bo tournent autour de Y : bras lu dans le plan X Z
        dx, dz = (r, h) if bp == 0 else (h, r)
        bras_ = {"X": dz if terme == "cbp" else LO, "Z": dx if terme == "cbp" else 0.0, "Y": 0.0}[axe]
        return angulaire(JEUX["courroie_c"][i], RAYON_COURROIE[terme], bras_)
    if terme == "c":
        return angulaire(JEUX["courroie_c"][i], v("transmissions", "c_rayon_poulie"), r)
    raise KeyError(terme)


def jeu_angle(terme, i, base=10.0):
    """Inclinaison due aux jeux, en um sur une longueur base (mm)."""
    B, jp, jr = bras(), JEUX["patin"][i], JEUX["rlt"][i]
    if terme in RAYON_COURROIE:
        return angulaire(JEUX["courroie_c"][i], RAYON_COURROIE[terme], base)
    return {"pat": lambda: bascule(jp, B["gx"], base)+bascule(jp, B["yx"], base)+bascule(jp, B["zx"], base),
            "roul": lambda: bascule(jr, B["c"], base), "rbp": lambda: bascule(jr, B["bp"], base),
            "rbo": lambda: bascule(jr, B["bo"], base), "rout": lambda: bascule(jr, B["o"], base)}[terme]()


FROTTEMENT = (1.2, 4.0, 8.0)                  # N, H : guidages d'un axe (module guidages-transmissions)


def maintien():
    """terme -> [(description, (bas, central, haut), unite)] : effort a depasser pour que le jeu reste plaque sous F.
    Statique, sans choc. Un jeu absent de cette table n'est jamais annonce tenu."""
    B = bras()
    h, m = Z_BP+FACE, lambda x: (x, x, x)
    pousse = tuple(F+x for x in FROTTEMENT)
    return {
        "vis": [("effort permanent sur chaque ecrou (Z : poids de l'ensemble)", pousse, "N")],
        "pvis": [("precharge axiale des paliers de chaque vis (Z : poids)", pousse, "N")],
        "pat": [("precharge par patin, axe X", m(F*(h-v("guidages", "x_z"))/(2*B["gx"])), "N"),
                ("precharge par patin, axe Y", m(F*(h-v("guidages", "y_z"))/(2*B["yy"])), "N"),
                ("precharge par patin, axe Z", m(F*B["zy"]/(2*B["zz"])), "N")],
        "roul": [("charge radiale, palier avant de la broche piece", m(F*(1+(FACE-PC1)/B["c"])), "N"),
                 ("charge radiale, palier arriere de la broche piece", m(F*(FACE-PC1)/B["c"]), "N"),
                 ("effort axial permanent, broche piece", m(F), "N")],
        "rbp": [("charge radiale par palier Bp", m(F*(0.5+RAYON/B["bp"])), "N"),
                ("effort axial permanent, axe Bp", m(F), "N")],
        "cbp": [("couple de frein ou de goupille Bp, coupe + balourd, serre apres approche du meme cote",
                 m(F*(FACE**2+RAYON**2)**.5/1000+BALOURD["Bp"]), "N.m")],
        "rbo": [("charge radiale, palier avant de Bo", m(F*(1+B["bodep"]/B["bo"])), "N"),
                ("effort axial permanent, axe Bo", m(F), "N")],
        "cbo": [("couple de frein ou de goupille Bo, coupe + balourd, serre apres approche du meme cote",
                 m(F*LO/1000+BALOURD["Bo"]), "N.m")],
        "rout": [("charge radiale, palier avant de la broche outil", m(F*(1+B["odep"]/B["o"])), "N"),
                 ("effort axial permanent, broche outil", m(F), "N")],
        "c": [("couple de frein C, r = 15", m(F*RAYON/1000), "N.m"),
              ("soit, au rayon primitif de la poulie", m(F*RAYON/v("transmissions", "c_rayon_poulie")), "N")],
    }


def autotest():
    assert not controler_jeux(), controler_jeux()
    assert controler_jeux(dict(H.JEU, ecrou_tr8=(.005, .02, .10)))   # divergence avec la source commune
    assert controler_jeux(dict(H.JEU, nouveau=(1, 2, 3)))            # jeu commun nouveau, ignore ici
    # courroie de Bo : le bec a 80 mm, poulie de 26 mm ; meme valeur que le module guidages (154 um)
    assert abs(jeu("cbo", "X", 0, 1)-50*80/26) < 1e-6 and jeu("cbo", "Z", 0, 1) == jeu("cbp", "Y", 0, 1) == 0
    assert abs(jeu("cbp", "X", 0, 1)-50*25/26) < 1e-6 and jeu("cbp", "Z", 90, 1) == jeu("cbp", "X", 0, 1)
    k = maintien()
    assert set(k) == set(ROULEMENT) | set(RAYON_COURROIE) | {"vis", "pat", "c"}
    assert abs(k["roul"][0][1][1]-k["roul"][1][1][1]-F) < 1e-9       # equilibre des forces sur la broche
    assert abs(k["c"][1][1][1]*v("transmissions", "c_rayon_poulie")-F*RAYON) < 1e-6
    assert abs(jeu("roul", "X", 0, 1)-38.8) < 1e-9                   # valeur de la convention
    # solide sur deux paliers opposes : calcul independant de la formule
    assert abs(jeu("rbo", "X", 0, 1)-1000*(.005+.010/bras()["bo"]*bras()["bodep"])) < 1e-9
    assert abs(jeu("rout", "X", 90, 1)-1000*(.005+.010/52*59)) < 1e-9
    assert abs(jeu("c", "Y", 90, 1, r=15)-50*15/19.1) < 0.05
    # axial : contact bille-gorges recalcule ; une face subit bien plus qu'un diametre au centre de la piece
    A = 0.04*3.969
    assert abs(axial("roul", 1)-1000*(A*A-(A-.005)**2)**.5) < 1e-6
    assert jeu("roul", "Z", 0, 1, r=0) == axial("roul", 1) > 7*demi(.010)
    assert jeu("roul", "X", 90, 1, r=0) == axial("roul", 1) and jeu("rbp", "Z", 0, 1) == demi(.010)
    print("autotest chaine : PASS")


if __name__ == "__main__":
    autotest()
    for t in ("vis", "pvis", "pat", "roul", "rbp", "rbo", "cbp", "cbo", "rout"):
        print(t, {(a, bp): [round(jeu(t, a, bp, i), 1) for i in range(3)] for a in "XYZ" for bp in (0, 90)})
    for t, l in maintien().items():
        for n, x, u in l:
            print(f"{t} : {n} : " + " / ".join(f"{a:.2f}" for a in x) + " " + u)
