#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Interfaces entre modules, en mm et degres. Aucune geometrie detaillee, aucune cote validee.
Statuts : E exigence, H hypothese, C calcul sur hypotheses, S source du depot, ND non defini.
Repere : x gauche-droite, y arriere, z haut ; z = 0 dessus de l'embase. L10 reste la reference NON validee."""
from dataclasses import dataclass


@dataclass(frozen=True)
class P:
    v: object          # valeur (mm, deg, N) ; None si ND
    statut: str
    note: str = ""


COMMUN = dict(
    effort_N=P(5.0, "E", "ADR-002"),
    piece_d=P(30.0, "E", "T2"), piece_l=P(25.0, "E", "T2"),
    course_x=P((-50.0, 50.0), "C", "enveloppe demandee par les poses de comparaison, -45..49"), course_y=P((-25.0, 25.0), "H"), course_z=P((-30.0, 30.0), "H"),
    bp=P((0.0, 90.0), "S", "L10"), bo=P((-30.0, 30.0), "S", "L10"),
    enveloppe_fdm=P(140.0, "H", "Tronxy X1 non mesuree"),
)
BATI = dict(                      # vers guidages, metrologie
    embase_z=P(-25.0, "S", "fibre neutre du tube 150x50, L10"),
    colonne_y=P(135.0, "S", "L10"), colonne_pied_z=P(50.0, "S", "L10"),
    portique_demi_entraxe=P(120.0, "H", "degage berceau + course Y ; collision NOT RUN"),
    portique_x=P(75.0, "H"), traverse_z=P(365.0, "H", "au-dessus du coulant Z"),
)
GUIDAGES = dict(                  # entraxes d'appui des patins
    x_patins=P((30.0, 35.0), "S", "demi-entraxes x, y ; L10"), x_z=P(18.0, "S"), x_vis_z=P(30.0, "S", "axe de vis, repere machine, L10"),
    y_patins=P((55.0, 24.0), "S", "demi-entraxes x, y"), y_z=P(8.0, "S"), y_vis_z=P(19.0, "S"),
    z_patins_x=P(25.0, "S"), z_patins_dz=P((-28.0, 35.0), "S", "relatif au pivot Bo"), z_vis_x=P(62.0, "S"),
)
PORTE_PIECE = dict(               # vers guidages (montants), transmissions (C, Bp), tete (volume balaye)
    bp_z=P(175.0, "S", "pivot Bp, L10"), bp_demi_entraxe=P(51.25, "S", "centres des 6806 a y = -51 et 51,5"),
    montant_demi_y=P(59.0, "S"), montant_section=P((70.0, 22.0), "S", "x, y"), montant_pied_z=P(43.0, "S"),
    berceau_bras_y=P(40.0, "S"), berceau_bras_section=P((36.0, 12.0), "S", "x, y"),
    berceau_fond_z=P(-72.0, "S", "relatif au pivot Bp"), berceau_fond_section=P((52.0, 32.0), "S", "x, z"),
    broche_paliers_z=P((-59.5, -84.5), "S", "centres des 2 x 6806, relatif au pivot"),
    mandrin_appui_z=P(-10.0, "S", "serrage, relatif au pivot"),
    face_finie_z=P(25.0, "S", "T2, relatif au pivot"),
    volume_mandrin=P((50.0, 45.0), "H", "diametre x longueur ; aucune fiche ouverte"),
)
TETE = dict(                      # vers guidages (chariot Z), porte-outil, transmissions (Bo, broche)
    bo_z=P(255.0, "S", "pivot Bo, L10"),
    bo_paliers_porte_a_faux=P((51.0, 88.5), "S", "y des centres de paliers, tete en porte-a-faux (L10)"),
    bo_demi_entraxe_berceau=P(46.0, "H", "paliers opposes, de part et d'autre de la cartouche"),
    corps_section=P((56.0, 60.0), "H", "section exterieure"), logement_d=P(40.0, "S", "cartouche"),
    chariot_section=P((56.0, 56.0), "S"), z_guide_y=P(107.0, "S"),
    bras_berceau_outil_section=P((36.0, 12.0), "H", "x, y ; identique au berceau piece"),
)
PORTE_OUTIL = dict(               # vers tete (logement), transmissions (broche)
    pointe_sous_bo=P(80.0, "S", "L10"), pointe_sous_pivot_bec=P(25.0, "H", "variante pivot pres du bec"),
    appui_au_dessus_bo=P(25.0, "S", "serrage de la cartouche"),
    broche_paliers=P((21.0, -31.0), "S", "le long de l'axe, depuis le pivot"),
    fraise=P((6.0, 30.0), "H", "diametre, sortie"), barre=P((4.0, 28.0), "H", "diametre, sortie"),
    barreau=P((8.0, 8.0), "S", "section"),
)
TRANSMISSIONS = dict(
    c_rayon_poulie=P(19.1, "C", "60 dents GT2"), c_rapport=P(3.75, "S", "ADR-003 propose"),
    freins_bp_bo=P(True, "H", "orientation bloquee pendant la coupe"),
    frein_c_indexe=P(True, "H", "couple de freinage non calcule"),
)
METROLOGIE = dict(
    reference_bati=P(None, "ND", "face d'appui sur l'embase, a definir"),
    reference_piece=P(None, "ND", "face et alesage du nez ou du mandrin"),
    reference_outil=P(None, "ND", "origine pointe d'outil et hauteur de bec"),
)
MODULES = dict(commun=COMMUN, bati=BATI, guidages=GUIDAGES, porte_piece=PORTE_PIECE, tete=TETE,
               porte_outil=PORTE_OUTIL, transmissions=TRANSMISSIONS, metrologie=METROLOGIE)


def v(module, nom):
    p = MODULES[module][nom]
    assert p.v is not None, f"interface non definie : {module}.{nom}"
    return p.v


def controle():
    for m, d in MODULES.items():
        for k, p in d.items():
            assert p.statut in ("E", "H", "C", "S", "ND"), (m, k)
            assert (p.v is None) == (p.statut == "ND"), (m, k)
    # le berceau tient entre les montants, la tete en paliers opposes contient la cartouche
    assert v("porte_piece", "berceau_bras_y") < v("porte_piece", "bp_demi_entraxe") < v("porte_piece", "montant_demi_y")
    assert v("tete", "bo_demi_entraxe_berceau") > v("tete", "logement_d")/2
    assert v("bati", "portique_demi_entraxe") > v("porte_piece", "montant_demi_y") + v("commun", "course_y")[1]


if __name__ == "__main__":
    controle()
    for m, d in MODULES.items():
        print(m, len(d), "parametres,", sum(p.statut == "ND" for p in d.values()), "non definis")
