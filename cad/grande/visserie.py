#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Liste unique des vis : elle perce les trous (grande.py) et sert aux tests de montage (montage.py). mm.
p = appui de la tete (ou surface d'entree d'une vis sans tete), d = sens de vissage, m = diametre, L = longueur.
a = piece serree sous la tete (None : vis sans tete), b = piece filetee, presse = piece bloquee par la pointe,
avant = prefixes des pieces pas encore posees quand on visse ('*' : on visse a l'etabli, a et b seuls),
perce = pieces traversees par un passage d'outil ou un lamage."""
from collections import namedtuple

Vis = namedtuple("Vis", "nom p d m L a b presse avant perce")
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
mX, mY, mZ = (-1, 0, 0), (0, -1, 0), (0, 0, -1)


def liste(ZP, ZO, XM, BAS):
    L = []

    def v(nom, p, d, m, lg, a, b, presse=None, avant=(), perce=()):
        L.append(Vis(nom, p, d, m, lg, a, b, presse, avant, perce))

    carre = [(i, j) for i in (-1, 1) for j in (-1, 1)]
    # ---- moteurs (M3, plaque de 4) ----
    for k, (i, j) in enumerate(carre):
        u, w = 15.5*i, 15.5*j
        v(f"mx{k}", (XM-4, u, 30+w), X, 3, 8, "support_moteur_x", "moteur_x", avant=("table", "patin", "vis", "montant", "berceau"))
        v(f"my{k}", (u, 211, 19+w), Y, 3, 8, "support_moteur_y", "moteur_y", avant=("table", "patin", "vis", "tube"))
        v(f"mz{k}", (62+u, 115+w, 134), mZ, 3, 8, "palier_moteur_z", "moteur_z", avant=("vis", "chariot", "patin_z"))
        v(f"mbo{k}", (u, 52, ZO+70+w), Y, 3, 8, "chariot_z", "moteur_bo", avant=("poulie", "tete"))
        v(f"mbp{k}", (u, -84, ZP-80+w), mY, 3, 8, "montant_avant", "moteur_bp", avant=("poulie", "berceau", "tourillon"),
          perce=("montant_avant",))
        v(f"mc{k}", (50+u, w, ZP-99), Z, 3, 8, "berceau", "moteur_c", avant=("*",))
    for k, i in enumerate((-1, 1)):
        v(f"m775{k}", (52+14.5*i, 0, ZO+41), mZ, 3, 8, "tete", "moteur_broche_775", avant=("*",))
    # ---- rails, patins ----
    for s, y in (("a", -35), ("b", 35)):
        for k, x in enumerate((-150, -50, 50, 150)):
            v(f"rx{s}{k}", (x, y, 14), mZ, 3, 10, f"rail_x{s}", "platine_x", avant=("table", "patin", "vis", "moteur", "support", "montant", "berceau"),
              perce=(f"rail_x{s}",))
    for s, x in (("g", -55), ("d", 55)):
        for k, y in enumerate((72, 137, 202)):
            v(f"ry{s}{k}", (x, y, 4), mZ, 3, 10, f"rail_y{s}", "embase_tube_150x50", avant=("table", "patin", "vis", "moteur", "support", "tube"),
              perce=(f"rail_y{s}",))
    for s, x in (("g", -25), ("d", 25)):
        for k, z in enumerate((160, 260, 360)):
            v(f"rz{s}{k}", (x, 111, z), Y, 3, 10, f"rail_z{s}", "tube_colonne_80x40", avant=("*",), perce=(f"rail_z{s}",))
    for s, y in (("a", -35), ("b", 35)):
        for t, x in (("g", -30), ("d", 30)):
            for k, (i, j) in enumerate(carre):
                v(f"px{s}{t}{k}", (x+10*i, y+10*j, 43), mZ, 3, 26, "table_x", f"patin_x{s}{t}",
                  avant=("montant", "berceau", "rail", "platine", "embase"), perce=("table_x",))
    for s, x in (("g", -55), ("d", 55)):
        for t, y in (("a", 113.5), ("b", 161.5)):
            for k, (i, j) in enumerate(carre):
                v(f"py{s}{t}{k}", (x+10*i, y+10*j, 35), mZ, 3, 28, "table_y", f"patin_y{s}{t}",
                  avant=("tube", "rail", "embase"), perce=("table_y",))
    for s, x in (("g", -25), ("d", 25)):
        for t, dz in (("bas", -28), ("haut", 35)):
            for k, (i, j) in enumerate(carre):
                v(f"pz{s}{t}{k}", (x+10*i, 92, ZO+dz+10*j), Y, 3, 16, "chariot_z", f"patin_z{s}_{t}",
                  avant=("tete", "moteur", "roulement", "poulie", "rail", "tube", "rondelle"), perce=("chariot_z",))
    # ---- assemblages de structure (M4) ----
    for k, (i, j) in enumerate(carre):
        v(f"platine{k}", (60*i, 54*j, 10), mZ, 4, 18, "platine_x", "embase_tube_150x50",
          avant=("table", "patin", "montant", "berceau", "rail_x", "vis"))
    for k, i in enumerate((-1, 1)):
        for s, y in (("montant_avant", -59), ("montant_arriere", 59)):
            v(f"{s}{k}", (25*i, y, 37), Z, 4, 36, "table_x", s, avant=("*",), perce=("table_x",))   # tete noyee
        v(f"colonne{k}", (25*i, 107, 50), Y, 4, 14, "table_y", "tube_colonne_80x40",
          avant=("table_x", "montant", "berceau", "chariot", "patin_z", "rail_z", "vis", "palier", "moteur"))
        v(f"smx{k}", (145, 24*i, 14), mZ, 3, 10, "support_moteur_x", "platine_x", avant=("table", "patin", "vis"))
        v(f"smy{k}", (28.5*i, 195, 4), mZ, 3, 10, "support_moteur_y", "embase_tube_150x50", avant=("table", "patin", "vis", "tube"))
    for k, z in enumerate((108, 124)):
        v(f"palier{k}", (46, 145, z), mX, 4, 12, "palier_moteur_z", "tube_colonne_80x40", avant=("chariot", "vis", "moteur", "table"),
          perce=("palier_moteur_z",))
    for k, i in enumerate((-1, 1)):                                  # tourillon avant, depuis l'interieur
        v(f"tav{k}", (11*i, -34, ZP), mY, 3, 12, "berceau", "tourillon_avant", avant=("*",))
    v("axe_bo", (0, 96, ZO), mY, 5, 16, "rondelle_bo", "tete", avant=("tube", "table", "rail", "patin", "palier", "moteur_z", "vis", "embase"))
    for k, i in enumerate((-1, 1)):                                  # piece vissee au plateau par dessous
        v(f"piece{k}", (19*i, 0, ZP+BAS-6), Z, 3, 12, "plateau_piece", "piece", avant=("*",))
    # ---- vis sans tete : freins et arrets ----
    v("frein_bp_haut", (0, 62, ZP+25), mZ, 5, 10.5, None, "montant_arriere", "berceau")
    v("frein_bp_cote", (35, 62, ZP), mX, 5, 20.5, None, "montant_arriere", "berceau")
    v("frein_bo_bas", (0, 68, ZO-28), Z, 5, 13.5, None, "chariot_z", "tete")
    v("frein_bo_cote", (-28, 68, ZO), X, 5, 13.5, None, "chariot_z", "tete")
    v("cart_piece", (-26, 0, ZP-60), X, 3, 6, None, "berceau", "cartouche_piece")
    v("cart_outil", (-28, 0, ZO+5), X, 3, 8, None, "tete", "cartouche_outil")
    v("plateau", (-14.5, 0, ZP-19.5), X, 3, 4.95, None, "plateau_piece", "arbre_c")
    for n, z, s in (("bague_c0", ZP-93, "arbre_c"), ("bague_c1", ZP-28, "arbre_c"), ("bague_o0", ZO-28, "arbre_outil"),
                    ("bague_o1", ZO+37, "arbre_outil")):
        v(n, (-9, 0, z), X, 3, 2.95, None, n, s)
    for n, p, d, lg, s in (("poulie_bp_moteur", (0, -77, ZP-72), mZ, 5.4, "moteur_bp"),
                           ("poulie_bo_moteur", (0, 42, ZO+78), mZ, 5.4, "moteur_bo"),
                           ("poulie_bp", (26, -77, ZP), mX, 10.9, "tourillon_avant"),
                           ("poulie_bo", (0, 42, ZO-26), Z, 11.5, "tete"),
                           ("poulie_c", (-14, 0, ZP-107.5), X, 7.9, "arbre_c"),
                           ("poulie_c_moteur", (50, 8, ZP-107.5), mY, 5.4, "moteur_c"),
                           ("poulie_broche", (-14, 0, ZO+48.5), X, 7.9, "arbre_outil"),
                           ("poulie_775", (62, 0, ZO+48.5), mX, 7.4, "moteur_broche_775")):
        v(n, p, d, 3, lg, None, n, s)
    v("fraise", (-9.5, 0, ZO-45), X, 3, 6.55, None, "arbre_outil", "fraise", avant=("piece",))
    # ecrous T8, paliers d'extremite des vis et leurs bagues
    for k, i in enumerate((-1, 1)):
        v(f"nx{k}", (58.5, 8*i, 30), mX, 3, 10, "ecrou_x", "table_x", avant=("montant", "berceau"))
        v(f"ny{k}", (8*i, 86.5, 19), Y, 3, 10, "ecrou_y", "table_y", avant=("table_x", "montant", "berceau", "patin_x", "rail", "palier", "rlt", "bv_", "vis", "platine", "embase", "couv"))
        v(f"nz{k}", (62+8*i, 115, ZO-15.5), Z, 3, 10, "ecrou_z", "chariot_z",
          avant=("vis", "moteur", "coupleur", "palier", "rlt", "bv_", "couv", "table", "montant", "berceau"))
        v(f"bx{k}", (-153, 20*i, 14), mZ, 3, 10, "palier_x", "platine_x", avant=("table", "montant", "berceau"))
        v(f"by{k}", (19.5*i, 63.5, 4), mZ, 3, 10, "palier_y", "embase_tube_150x50", avant=("table", "montant", "berceau", "patin"))
        v(f"cx{k}", (-160, 11*i, 30), X, 3, 8, "couv_x", "palier_x")
        v(f"cy{k}", (11*i, 58, 19), Y, 3, 8, "couv_y", "palier_y", avant=("rail_x", "patin", "table", "montant", "berceau"))
        v(f"cz{k}", (62+11*i, 115, 352), mZ, 3, 8, "couv_z", "palier_vis_z", avant=("chariot", "bv_z"))
    for k, z in enumerate((334, 344)):
        v(f"bz{k}", (46, 145, z), mX, 4, 12, "palier_vis_z", "tube_colonne_80x40", avant=(), perce=("palier_vis_z",))
    for n, p, d, s in (("bv_x1", (-163.5, -7, 30), Y, "vis_x"), ("bv_x2", (-144.5, -7, 30), Y, "vis_x"),
                       ("bv_y1", (-7, 54.5, 19), X, "vis_y"), ("bv_y2", (-7, 70.2, 19), X, "vis_y"),
                       ("bv_z1", (69, 115, 355.5), mX, "vis_z"), ("bv_z2", (69, 115, 338.5), mX, "vis_z")):
        v(n, p, d, 3, 2.98, None, n, s)
    # accouplements 5/8 : un frein sur la vis, un sur l'arbre moteur
    for n, p1, p2, d, vis_, mot in (("coupleur_x", (XM-27, -9.5, 30), (XM-17, -9.5, 30), Y, "vis_x", "moteur_x"),
                                    ("coupleur_y", (-9.5, 188, 19), (-9.5, 198, 19), X, "vis_y", "moteur_y"),
                                    ("coupleur_z", (71.5, 115, 157), (71.5, 115, 147), mX, "vis_z", "moteur_z")):
        v(n+"_v", p1, d, 3, 5.45, None, n, vis_)
        v(n+"_m", p2, d, 3, 6.95, None, n, mot)
    return L
