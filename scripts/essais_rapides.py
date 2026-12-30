#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Calculs cibles d'un module sur la reference figee L10. Codes : 0 PASS, 1 FAIL, 3 BLOCKED.
Un module dont le defaut est connu et ouvert DOIT sortir en FAIL."""
import re, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
RACINE = Path(__file__).resolve().parents[1]


def cao():
    sys.path.insert(0, str(RACINE/"cad"/"l10"))
    import l10
    return l10


def juge(lignes):
    for ok, texte in lignes:
        print("ok    " if ok else "ECHEC ", texte)
    return 0 if all(ok for ok, _ in lignes) else 1


def porte_piece():
    l10 = cao()
    z_tete = next(v for v in l10.vis if v.nom == "mandrin0").p[2] - l10.Z
    sous = -50.0 - z_tete                               # flasque du nez : face mandrin a Z-50
    src = (RACINE/"cad"/"l10"/"l10.py").read_text()
    ri = float(re.search(r'"entretoise_c".*?18, 16\.5, ([\d.]+)\)', src).group(1))
    rn = float(re.search(r'cyl\(\(0, 0, z-88\), "z", 25, ([\d.]+)\)', src).group(1))
    return juge([(sous >= 3.0, f"matiere sous les tetes de vis du mandrin {sous:.1f} mm (>= 3)"),
                 (0 <= ri-rn <= 0.101, f"jeu radial entretoise/nez {ri-rn:.2f} mm (<= 0.1)")])


def tete():
    l10 = cao()
    d = [np.array(v.d, float) for v in l10.vis if v.nom.startswith("cart_po")]
    oppose = any(np.dot(a, b) < 0.5 for a in d for b in d)       # au moins 60 degres entre deux serrages
    return juge([(len(d) >= 2, f"{len(d)} vis de blocage du porte-outil"),
                 (oppose, "serrages a au moins 60 degres (sinon : ni appui ni anti-rotation)")])


def longueur(c, r1, r2):
    a = np.arcsin((r1-r2)/c)
    return 2*np.sqrt(c**2-(r1-r2)**2) + np.pi*(r1+r2) + 2*a*(r1-r2)


def transmissions():
    l10 = cao()
    src = (RACINE/"cad"/"l10"/"l10.py").read_text()
    for motif in ("(0, 0, Z), 26, (0, 0, Z-80), 8", "(0, 0, ZO), 26, (0, 0, ZO+70), 8", "14.0, (52, 0, 0), 10.0"):
        assert motif in src, f"courroie modifiee dans la CAO, mettre ce test a jour : {motif}"
    courroies = dict(C=(l10.XMOT, l10.R60, l10.R16), Bp=(80, 26, 8), Bo=(70, 26, 8), broche=(52, 14, 10))
    res = []
    for nom, p in courroies.items():
        dents = longueur(*p)/2.0                             # GT2 : pas 2 mm
        res.append((abs(dents-round(dents)) <= 0.1, f"courroie {nom} : {2*dents:.1f} mm, {dents:.2f} dents (entier +- 0.1)"))
    res.append((False, "aucun tendeur ni lumiere de reglage dans la CAO (constat de revue, non calcule)"))
    return juge(res)


def bati_guidages():
    print("aucun calcul rapide : guidages verifies au niveau integration ; raideur de boucle a creer")
    return 3


def metrologie():
    s = (RACINE/"studies"/"L10-tour-fraiseuse"/"sortie_raideur.txt").read_text()
    bloc = s[s.index("\nL10 C 60/16\n"):]
    v = float(re.search(r"PIRE \(norme\) : bas [\d.]+ / moyen ([\d.]+)", bloc).group(1))
    return juge([(v <= 15.0, f"fleche calculee L10 sous 5 N : {v:.0f} um (critere C8 : 15)")])


def securite():
    print("revue qualifiee requise (C12) : hors de portee d'un test")
    return 3


if __name__ == "__main__":
    sys.exit({"porte-piece": porte_piece, "tete": tete, "transmissions": transmissions, "bati-guidages": bati_guidages,
              "metrologie": metrologie, "securite": securite}[sys.argv[1]]())
