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
import interfaces as I  # noqa: E402
from jeux import angulaire, axial_depuis_radial, demi, deux_paliers  # noqa: E402

MODELE = ETUDES/"comparaison-architectures"/"modele.py"
# Jeu TOTAL (favorable, central, defavorable), mm : copie de JEUX du modele de comparaison ; controler_jeux() compare.
JEUX = dict(patin=(.002, .005, .015), vis=(.005, .02, .10), rlt=(.003, .01, .03), courroie_c=(.05, .10, .25))
# Ecarts admis avec le modele : cle -> raison ecrite.
ECARTS = dict(rotule="rotules presentes seulement dans les tripodes F et G ; ce budget decrit la chaine serie L10")

# Le modele de comparaison applique le jeu RADIAL aussi dans l'axe des roulements ; ici : jeu axial de la convention.
# Diametres de bille (mm), H : 6806 (broche piece, Bp, Bo) et 608 (vis) comme les modules porte-piece et guidages ; 6001 suppose.
BILLE = dict(roul=3.969, rbp=3.969, rbo=3.969, rout=4.762, pvis=3.969)

v = I.v
Z_BP, FACE, LO = v("porte_piece", "bp_z"), v("porte_piece", "face_finie_z"), v("porte_outil", "pointe_sous_bo")
PC1, PC2 = v("porte_piece", "broche_paliers_z")
RAYON = v("commun", "piece_d")/2
F = v("commun", "effort_N")
G = 9.81


def jeux_du_modele():
    """Lit JEUX dans modele.py sans l'executer (numpy inutile)."""
    for n in ast.parse(MODELE.read_text()).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "JEUX":
            return {k.arg: ast.literal_eval(k.value) for k in n.value.keywords}
    raise ValueError("JEUX introuvable dans modele.py")


def controler_jeux(ici=None, modele=None):
    ici, modele = ici or JEUX, modele or jeux_du_modele()
    return [f"jeu {k} : budget {ici.get(k)} / modele {modele.get(k)}, ecart non explique"
            for k in sorted(set(ici) | set(modele)) if ici.get(k) != modele.get(k) and not ECARTS.get(k)]


def bascule(j, entraxe, distance):
    """Part de rotation seule : jeu j oppose sur deux appuis distants de entraxe, vu a la distance donnee."""
    return deux_paliers(j, entraxe, distance)-demi(j)


def axial(palier, i):
    """Demi-largeur (um) suivant l'axe d'un arbre arrete par ses roulements a gorge, jeu axial tire du jeu radial."""
    return deux_paliers(axial_depuis_radial(JEUX["rlt"][i], BILLE[palier]), 1.0, 0.0, axial=True)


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
    if terme == "pvis":                                  # 608 : jeu axial, transmis tel quel a l'axe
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
    if terme == "c":
        return angulaire(JEUX["courroie_c"][i], v("transmissions", "c_rayon_poulie"), r)
    raise KeyError(terme)


def jeu_angle(terme, i, base=10.0):
    """Inclinaison due aux jeux, en um sur une longueur base (mm)."""
    B, jp, jr = bras(), JEUX["patin"][i], JEUX["rlt"][i]
    return {"pat": lambda: bascule(jp, B["gx"], base)+bascule(jp, B["yx"], base)+bascule(jp, B["zx"], base),
            "roul": lambda: bascule(jr, B["c"], base), "rbp": lambda: bascule(jr, B["bp"], base),
            "rbo": lambda: bascule(jr, B["bo"], base), "rout": lambda: bascule(jr, B["o"], base)}[terme]()


def seuils():
    """Effort minimal qui garde chaque jeu plaque sous F, statique, sans frottement ni dynamique."""
    B = bras()
    h = Z_BP+FACE
    return [
        ("poids centre de la table X (F suivant X)", F*(h-v("guidages", "x_z"))/(B["gx"]/2)),
        ("poids centre de l'ensemble Y (F suivant Y)", F*(h-v("guidages", "y_z"))/(B["yy"]/2)),
        ("poids de l'ensemble Z (F vers le haut)", F),
        ("effort radial, palier avant de la broche piece", F*(1+(FACE-PC1)/B["c"])),
        ("effort radial, palier arriere de la broche piece", F*(FACE-PC1)/B["c"]),
        ("effort radial, palier avant de Bo", F*(1+B["bodep"]/B["bo"])),
        ("effort radial, palier avant de la broche outil", F*(1+B["odep"]/B["o"])),
    ]


def autotest():
    assert not controler_jeux(), controler_jeux()
    assert controler_jeux(dict(JEUX, rlt=(.003, .02, .03)))          # divergence detectee
    assert controler_jeux(dict(JEUX, nouveau=(1, 2, 3)))             # jeu propre au budget sans raison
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
    for t in ("vis", "pvis", "pat", "roul", "rbp", "rbo", "rout"):
        print(t, {(a, bp): [round(jeu(t, a, bp, i), 1) for i in range(3)] for a in "XYZ" for bp in (0, 90)})
    for n, x in seuils():
        print(f"{n} : {x:.1f} N ({x/G:.2f} kg)")
