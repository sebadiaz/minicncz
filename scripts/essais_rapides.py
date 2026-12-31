#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Assertions rapides par module, sur les parametres et la GEOMETRIE de la reference figee L10 (mm).
Codes : 0 PASS, 1 FAIL (y compris si aucune assertion n'a ete faite), 3 BLOCKED. Aucune lecture de motif dans un
texte. Un module dont un defaut est connu et ouvert DOIT sortir en FAIL."""
import sys
from pathlib import Path
import numpy as np
import manifold3d as mf
sys.dont_write_bytecode = True
RACINE = Path(__file__).resolve().parents[1]


class Scene:
    """Solides (maillages a la demande) et vis d'une configuration. Les tests en injectent d'artificielles."""

    def __init__(self, solides, vis, matiere=None, corps=None):
        self._s, self.vis = dict(solides), list(vis)
        self.matiere, self.corps = matiere or {}, corps or {}

    def noms(self):
        return list(self._s)

    def solide(self, nom):
        s = self._s[nom]
        if callable(s):
            s = self._s[nom] = s()
        return s


def reference(mode="fraisage"):
    """Scene de la CAO L10."""
    for d in ("cad/l10", "studies/L10-tour-fraiseuse"):
        sys.path.insert(0, str(RACINE/d))
    import l10
    import trimesh
    M = l10.M

    def maillage(f, nom):
        def construit():
            v, fa, n = M.maille(f, 6.0, 48)
            t = trimesh.Trimesh(v, fa, process=True)
            trimesh.repair.fix_normals(t)
            assert n == 1 and t.is_watertight, (nom, n)
            return mf.Manifold(mf.Mesh(np.array(t.vertices, np.float32), np.array(t.faces, np.uint32)))
        return construit
    P = l10.pieces(tetes=False, mode=mode)
    return Scene({n: maillage(p[2], n) for n, p in P.items()}, l10.vis,
                 {n: p[1] for n, p in P.items()}, {n: p[0] for n, p in P.items()})


def sommets(solide):
    return np.array(solide.to_mesh().vert_properties)[:, :3]


def boite(solide):
    b = np.array(solide.bounding_box())
    return b[:3], b[3:]


def cyl(p, d, long, r, ri=0.0):
    """Cylindre (ou anneau) d'axe d, de base p."""
    c = mf.Manifold.cylinder(long, r, r, 48)
    if ri:
        c -= mf.Manifold.cylinder(long, ri, ri, 48)
    d = np.array(d, float)
    i = int(np.argmax(np.abs(d)))
    s = float(np.sign(d[i]))
    rot = {0: (0, 90*s, 0), 1: (-90*s, 0, 0), 2: (0 if s > 0 else 180, 0, 0)}[i]
    return c.rotate(rot).translate(tuple(float(x) for x in p))


def porte_piece(s):
    res = []
    tetes = [v for v in s.vis if v.nom.startswith("mandrin")]
    res.append((len(tetes) >= 3, f"{len(tetes)} vis de mandrin"))
    for v in tetes:
        ri, r = 0.5*v.m+0.2, 0.5*v.m+1.2
        matiere = (cyl(v.p, v.d, 8.0, r, ri) ^ s.solide("nez")).volume() / (np.pi*(r*r-ri*ri))
        res.append((matiere >= 2.95, f"{v.nom} : {matiere:.1f} mm de matiere sous la tete (>= 3)"))
    e = s.solide("entretoise_c")
    bas, haut = boite(e)
    tranche = mf.Manifold.cube((200, 200, float(haut[2]-bas[2]-2)), False).translate((-100, -100, float(bas[2]+1)))
    jeu = np.hypot(*sommets(e)[:, :2].T).min() - np.hypot(*sommets(s.solide("nez") ^ tranche)[:, :2].T).max()
    res.append((-0.01 <= jeu <= 0.11, f"jeu radial entretoise/nez {jeu:.2f} mm (<= 0.1)"))
    return res


def tete(s):
    vis = [v for v in s.vis if v.nom.startswith("cart_po")]
    o, t = s.solide("porte_outil"), s.solide("tete")
    axe = sum(boite(o))[:2]/2                                 # axe propre de la cartouche
    tourne = o.translate((-float(axe[0]), -float(axe[1]), 0)).rotate((0, 0, 10.0)).translate((float(axe[0]), float(axe[1]), 0))
    d = [np.array(v.d, float) for v in vis]
    base = (o ^ t).volume()
    return [
        (len(vis) >= 2, f"{len(vis)} vis de blocage du porte-outil"),
        ((o.translate((0, 0, 1.0)) ^ t).volume() - base > 1, "butee axiale : 1 mm vers le haut rencontre la tete"),
        ((tourne ^ t).volume() - base > 1, "anti-rotation : 10 degres autour de son axe rencontrent la tete"),
        (any(-0.87 < np.dot(a, b) < 0.5 for a in d for b in d), "serrages entre 60 et 150 degres l'un de l'autre"),
    ]


def longueur(c, r1, r2):
    a = np.arcsin((r1-r2)/c)
    return 2*np.sqrt(c**2-(r1-r2)**2) + np.pi*(r1+r2) + 2*a*(r1-r2)


# courroie : poulie menee, poulie motrice, axe de rotation, prefixe des vis moteur, piece qui porte le moteur
COURROIES = dict(C=("poulie_c", "poulie_c_moteur", 2, "mc", "berceau"),
                 Bp=("poulie_bp", "poulie_bp_moteur", 1, "mbp", "montant_avant"),
                 Bo=("poulie_bo", "poulie_bo_moteur", 1, "mbo", "chariot_z"),
                 broche=("poulie_broche", "poulie_775", 2, "m775", "tete"))


def transmissions(s):
    res = []
    for nom, (a, b, axe, prefixe, support) in COURROIES.items():
        plan = [i for i in range(3) if i != axe]
        (c1, r1), (c2, r2) = [(((bas+haut)/2)[plan], float((haut-bas)[plan].max())/2)
                              for bas, haut in (boite(s.solide(a)), boite(s.solide(b)))]
        entraxe = float(np.linalg.norm(c2-c1))
        dents = longueur(entraxe, r1, r2)/2.0                       # GT2 : pas 2 mm
        res.append((abs(dents-round(dents)) <= 0.1, f"courroie {nom} : {2*dents:.1f} mm, {dents:.2f} dents (+- 0.1)"))
        sens = np.zeros(3)
        sens[plan] = (c2-c1)/entraxe
        vis = [v for v in s.vis if v.nom.startswith(prefixe) and v.nom[len(prefixe):].isdigit()]
        coulisse = bool(vis)
        for v in vis:                                               # lumiere : la vis glisse de +-1 mm sans matiere
            noyau = cyl(np.array(v.p)+0.1*np.array(v.d), v.d, v.L-0.2, 0.4*v.m)
            avant = (noyau ^ s.solide(support)).volume()
            piece = s.solide(support)
            travers = np.cross(sens, np.array(v.d, float))
            coulisse &= (cyl(v.p, v.d, v.L, 0.4*v.m+2.0, 0.4*v.m+0.6) ^ piece).volume() > 1     # la vis traverse le support
            coulisse &= all((noyau.translate(tuple(k*sens)) ^ piece).volume() - avant < 0.5 for k in (-1.0, 1.0))
            coulisse &= any((noyau.translate(tuple(k*travers)) ^ piece).volume() - avant > 0.5 for k in (-1.5, 1.5))
        res.append((coulisse, f"courroie {nom} : moteur reglable de +-1 mm ({len(vis)} vis dans {support})"))
    return res


def guidages(s, courses, poses, garde=2.0):
    """courses : {axe: (min, max)} ; poses : assemblage.poses. Chaque patin reste dans son rail avec la marge."""
    patins = [n for n in s.noms() if n.startswith("patin_")]
    res = [(bool(patins), f"{len(patins)} patins")]
    hors = set()
    for x in courses["x"]:
        for y in courses["y"]:
            for z in courses["z"]:
                T = poses(0, 0, x, y, z, 0)
                for n in patins:
                    rail, i = "rail_" + n[6:8], "xyz".index(n[6])
                    (a, b), (r0, r1) = [boite(s.solide(k).transform(T[s.corps[k]][:3].tolist())) for k in (n, rail)]
                    if a[i]-garde < r0[i]-1e-6 or b[i]+garde > r1[i]+1e-6:
                        hors.add(n)
    res.append((not hors, f"patins hors de leur rail aux courses {courses} + {garde} mm : {sorted(hors)}"))
    return res


def bati_guidages(s):
    import operations as O
    import montage_l10 as ML
    pts = np.array([e[2][:3] for m in ("fraisage", "tournage", "alesage") for e in O.sequence(m)] + [ML.POSE_OUTIL])
    res = guidages(s, {a: (float(pts[:, i].min()), float(pts[:, i].max())) for i, a in enumerate("xyz")}, O.A.poses)
    pla = [n for n in s.noms() if s.matiere.get(n) == "pla"]
    trop = {n: float((boite(s.solide(n))[1]-boite(s.solide(n))[0]).max()) for n in pla}
    trop = {n: round(v, 1) for n, v in trop.items() if v > 140.01}
    res.append((bool(pla) and not trop, f"{len(pla)} pieces PLA <= 140 mm ; depassements {trop}"))
    return res


def interfaces(s, valeurs, tol=0.1):
    """valeurs : {nom: (attendu, pieces, 'centre' ou 'taille', axe)}, repere machine ; la CAO fait foi."""
    res = []
    for nom, (attendu, pieces, grandeur, axe) in valeurs.items():
        b = [boite(s.solide(n)) for n in pieces]
        bas, haut = min(x[0]["xyz".index(axe)] for x in b), max(x[1]["xyz".index(axe)] for x in b)
        reel = float((bas+haut)/2 if grandeur == "centre" else haut-bas)
        res.append((abs(reel-attendu) <= tol, f"{nom} : interface {attendu:.2f}, CAO {reel:.2f}"))
    return res


def valeurs_interfaces():
    """Interfaces de statut S (reprises de L10) mesurables sur une boite englobante."""
    sys.path.insert(0, str(RACINE/"cad"/"modules"))
    import interfaces as I
    I.controle()
    v = I.v
    bp, bo = v("porte_piece", "bp_z"), v("tete", "bo_z")
    (b1, b2), (o1, o2), (z1, z2) = v("porte_piece", "broche_paliers_z"), v("porte_outil", "broche_paliers"), v("guidages", "z_patins_dz")
    d = {
        "pivot Bp z": (bp, ["roulement_bp_av"], "centre", "z"), "pivot Bo z": (bo, ["roulement_bo_av"], "centre", "z"),
        "palier broche haut": (bp+b1, ["roulement_c1"], "centre", "z"), "palier broche bas": (bp+b2, ["roulement_c0"], "centre", "z"),
        "palier outil bas": (bo-o1, ["roulement_o0"], "centre", "z"), "palier outil haut": (bo-o2, ["roulement_o1"], "centre", "z"),
        "palier Bo avant y": (v("tete", "bo_paliers_porte_a_faux")[0], ["roulement_bo_av"], "centre", "y"),
        "palier Bo arriere y": (v("tete", "bo_paliers_porte_a_faux")[1], ["roulement_bo_ar"], "centre", "y"),
        "embase z": (v("bati", "embase_z"), ["embase_tube_150x50"], "centre", "z"),
        "colonne y": (v("bati", "colonne_y"), ["tube_colonne_80x40"], "centre", "y"),
        "montant arriere y": (v("porte_piece", "montant_demi_y"), ["montant_arriere"], "centre", "y"),
        "montant largeur": (v("porte_piece", "montant_section")[0], ["montant_arriere"], "taille", "x"),
        "montant epaisseur": (v("porte_piece", "montant_section")[1], ["montant_arriere"], "taille", "y"),
        "patins X x": (v("guidages", "x_patins")[0], ["patin_xad"], "centre", "x"),
        "patins X y": (v("guidages", "x_patins")[1], ["patin_xbd"], "centre", "y"),
        "patins X z": (v("guidages", "x_z"), ["patin_xad"], "centre", "z"),
        "vis X z": (v("guidages", "x_vis_z"), ["vis_x"], "centre", "z"),
        "patins Y x": (v("guidages", "y_patins")[0], ["patin_yda"], "centre", "x"),
        "patins Y z": (v("guidages", "y_z"), ["patin_yda"], "centre", "z"),
        "vis Y z": (v("guidages", "y_vis_z"), ["vis_y"], "centre", "z"),
        "patins Z x": (v("guidages", "z_patins_x"), ["patin_zd_bas"], "centre", "x"),
        "patin Z bas": (bo+z1, ["patin_zd_bas"], "centre", "z"), "patin Z haut": (bo+z2, ["patin_zd_haut"], "centre", "z"),
        "vis Z x": (v("guidages", "z_vis_x"), ["vis_z"], "centre", "x"),
        "logement cartouche": (v("tete", "logement_d"), ["cartouche_outil"], "taille", "x"),
        "poulie C diametre": (2*v("transmissions", "c_rayon_poulie"), ["poulie_c"], "taille", "x"),
        "patins Y entraxe": (2*v("guidages", "y_patins")[1]+45.0, ["patin_yda", "patin_ydb"], "taille", "y"),
        "longueur mandrin": (v("porte_piece", "volume_mandrin")[1], ["mandrin"], "taille", "z"),
    }
    return d


def juge(lignes):
    """Aucune assertion = FAIL : un test vide ne passe pas."""
    for ok, texte in lignes:
        print("ok    " if ok else "ECHEC ", texte)
    if not lignes:
        print("ECHEC  aucune assertion executee")
    return 0 if lignes and all(ok for ok, _ in lignes) else 1


MODULES = {"porte-piece": (porte_piece, "fraisage"), "tete": (tete, "tournage"),
           "transmissions": (transmissions, "fraisage"), "bati-guidages": (bati_guidages, "fraisage")}

if __name__ == "__main__":
    if sys.argv[1] == "securite":
        print("revue qualifiee requise (C12) : hors de portee d'un test")
        sys.exit(3)
    if sys.argv[1] == "interfaces":
        sys.exit(juge(interfaces(reference(), valeurs_interfaces())))
    controle, mode = MODULES[sys.argv[1]]
    sys.exit(juge(controle(reference(mode))))
