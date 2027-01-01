# SPDX-License-Identifier: GPL-3.0-only
"""Côté pièce complet (géométrie r6) avec la raideur de TORSION de l'entraînement A introduite dans les éléments finis :
premier mode avec le brut monté, et flexion au coin. Un entraînement à gauche = second ressort au palier gauche.
python3 modes.py -> resultats/modes.json   (Gmsh + CalculiX, mailles 22 mm, contacts collés)"""
import json
import math
from pathlib import Path
import numpy as np

ICI = Path(__file__).resolve().parent
R6 = ICI.parent/"cube-200-r6"
from commun import fem, M   # noqa: E402

# kN.m/rad PAR CÔTÉ (droit, gauche) ; None = palier libre en rotation ; "rigide" = référence
CAS = {"A rigide": ("rigide", None), "1 x taille 32, hypothèse r6 (33,5)": (33.5, None), "1 x taille 32, K1 fabricant (67)": (67, None),
       "1 x taille 40, moitié du K1 (65)": (65, None), "1 x taille 40, K1 fabricant (130)": (130, None),
       "2 x taille 32 (33,5)": (33.5, 33.5), "2 x taille 32 (67)": (67, 67), "2 x taille 40 (65)": (65, 65), "2 x taille 40 (130)": (130, 130)}


def calcule(k_d, k_g, A, brut=200, h=22, corrige=True, **kw):
    """Le mailleur échoue parfois sur des surfaces courbes confondues : on essaie des tailles voisines et on la consigne."""
    for maille in (h, h-1, h+1.5, h-2.5):
        try:
            return dict(_calcule(k_d, k_g, A, brut, maille, corrige, **kw), maille=maille)
        except Exception as e:
            if maille == h-2.5 or not any(m in str(e) for m in ("PLC", "jacobian", "intersect", "overlapping")):
                raise


def _calcule(k_d, k_g, A, brut, h, corrige, **kw):
    l, mats = M.piece(R6, A=A, C=0, brut=brut, corrige=corrige, **kw)
    S = M.solides(R6, A=A, C=0, brut=brut)
    if k_d != "rigide":                                      # anneau Ø60/100 x 8 : K = G J / L
        J = math.pi*(100**4-60**4)/32
        j = list(mats["jA"])
        j[6] = k_d*1e6*8/J
        mats["jA"] = tuple(j)
    if k_g:                                                  # anneau du palier gauche : K = 4 pi L G / (1/ri² - 1/ro²)
        o = S["roulement A 6008"]
        ri, ro, L = o["di"]/2, o["demi"][0], 2*o["demi"][2]
        r = list(mats["rAg"])
        r[4] = k_g*1e6*(1/ri**2-1/ro**2)/(4*math.pi*L)
        mats["rAg"] = tuple(r)
    m = fem.Modele(l, h, materiaux=dict(fem.ISO, **mats), courbure=24)
    fix = m.noeuds("^semelle A", lambda V: V[:, 2] < .01)
    o = S["brut témoin"]
    R = np.array(o["R"]).T
    p = m.proche(tuple(np.array(o["pos"])+R @ np.array(o["demi"])), 3.1, "^brut")
    return dict(mode_Hz=round(m.frequences(fix, 2)[0], 1), um_par_N=round(M.norme(M.flexion(m, fix, p)), 3))


if __name__ == "__main__":
    import verif
    out = dict(statut="SIMULATION sur HYPOTHÈSES de raideur ; contacts collés ; aucune mesure", brut_200={}, autres_bruts={})
    for nom, (kd, kg) in CAS.items():
        out["brut_200"][nom] = {str(A): calcule(kd, kg, A) for A in (0, -90)}
        print(nom, out["brut_200"][nom], flush=True)
    for c in (50, 100):
        out["autres_bruts"][str(c)] = {nom: calcule(*CAS[nom], 0, brut=c) for nom in ("1 x taille 32, hypothèse r6 (33,5)", "2 x taille 32 (33,5)")}
        print(c, out["autres_bruts"][str(c)], flush=True)
    out["avec_le_defaut_r6"] = {n: calcule(*CAS[n], 0, corrige=False) for n in ("A rigide", "1 x taille 32, hypothèse r6 (33,5)")}
    out["roulements_A_rigide_x100"] = dict(nominal=calcule("rigide", None, 0), palier_gauche=calcule("rigide", None, 0, organes=dict(M.ORGANES, radA=M.ORGANES["radA"]*100)),
                                            basculement_sortie_reducteur=calcule("rigide", None, 0, km=M.KM_REDUCTEUR*100))
    out["maillage_16"] = {n: calcule(*CAS[n], 0, h=16) for n in ("1 x taille 32, hypothèse r6 (33,5)", "2 x taille 40 (130)")}
    out["empreinte"] = verif.empreinte("modes")
    (ICI/"resultats/modes.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)+"\n")
