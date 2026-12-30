#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Interferences de la variante a colonne fixe, visserie comprise : objets calcules au repos, puis deplaces aux butees
(27 poses : X, Y, Z au debut, au milieu, a la fin). Angles a zero. Code 1 si defaut. Apres cad/simple/controle.py."""
import itertools
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ICI = Path(__file__).resolve().parent
CAD = ICI.parents[1]/"cad"/"simple"
sys.path.insert(0, str(CAD))
import controle as C

SCAD, CACHE = CAD/"colonne_fixe.scad", ICI/"cache"
NEUFS = ["socle", "table", "vis_table", "rondelles_socle"]
ABSENTS = ("cable_barreau", "porte_barreau", "vis_barreau", "arbre", "z_molette_motorise")
OBJ = [o for o in C.OBJ if C.attendu(o, "fraisage") and o not in ABSENTS]+NEUFS
REPOS = dict(px=-90, py=0, pz=215)          # pz : meme sens que dans simple.scad (le fichier retire 8)
LIMITES = dict(px=(-105, -50, 6), py=(-10, 20, 51), pz=(178, 229, 280))
XMOB = ("chariot", "douilles", "ecrous", "ressort", "visserie_c")
PIECE = ("berceau vis_berceau corps_broche poulie_c roulements_c bague_c porte_pince brut vis_pivot_bp vis_blocage_c vis_poulie "
         "goupille_bp").split()
TETE = ("support_outil retenue_ecrous retenue_corniere cable_perceuse collier_inox vis_support goupille_bo collier_outil "
        "vis_collier bague perceuse outil").split()


def deplacement(o, q):
    dx, dy, dz = (q[k]-REPOS[k] for k in ("px", "py", "pz"))
    axe, _, nom = o.partition("_")
    if o in PIECE or (axe == "x" and nom in XMOB):
        return (dx, -dy, 0)
    if axe == "x" or (axe == "y" and nom in XMOB) or o in ("table", "vis_table"):
        return (0, -dy, 0)
    if o in TETE or (axe == "z" and nom in XMOB):
        return (0, 0, dz)
    return (0, 0, 0)


def compile_un(o):
    r = subprocess.run(["openscad", "-q", "-o", str(CACHE/f"{o}.stl"), "-D", f'quel="{o}"', "-D", f'brut="{CAD/"cache"/"natif"}"', str(SCAD)],
                       capture_output=True, text=True)
    if r.returncode and "empty" not in r.stderr:
        sys.exit(f"{o} : {r.stderr[-300:]}")
    return "empty" not in r.stderr


ADMIS = C.admis


def piece_contre_tete(a, b):
    return {a in PIECE, b in PIECE} == {True, False} and {a in TETE, b in TETE} == {True, False}


def admis(a, b):
    # vis a bois dans la table ou la planche ; l'outil dans le brut
    # piece contre tete : meme position relative que la reference (verifie par --reference), pas un defaut de la variante
    if piece_contre_tete(a, b):
        return True
    return ADMIS(a, b) or {a, b} in ({"x_visserie", "table"}, {"outil", "brut"})


def main():
    CACHE.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        ok = list(ex.map(compile_un, OBJ))
    absents = [o for o, k in zip(OBJ, ok) if not k and o not in ("z_butees", "y_butees", "x_butees", "c_moteur", "c_pignon", "c_courroie")]
    S = {o: C.solide(CACHE/f"{o}.stl") for o, k in zip(OBJ, ok) if k}
    C.admis = admis
    vus = {}
    for v in itertools.product(*LIMITES.values()):
        q = dict(zip(LIMITES, v))
        P = {o: s.translate(deplacement(o, q)) for o, s in S.items()}
        for a, b, vol in C.interferences(P):
            if vol > vus.get((a, b), (0, None))[0]:
                vus[a, b] = (vol, q)
    print(f"{len(S)} objets, 27 poses ; absents : {absents or 'aucun'}")
    for (a, b), (vol, q) in sorted(vus.items()):
        print(f"  {a} / {b} : {vol} mm3, px {q['px']} py {q['py']} pz {q['pz']}")
    # la preuve : aux memes poses, piece contre tete touche pareil dans la reference (memes objets, memes deplacements relatifs)
    R = {}
    for o in PIECE+TETE:
        if o in S:
            r = subprocess.run(["openscad", "-q", "-o", str(CACHE/f"ref_{o}.stl"), "-D", 'piece="machine"', "-D", f'quel="{o}"', "-D", f'brut="{CAD/"cache"/"natif"}"', str(CAD/"simple.scad")], capture_output=True, text=True)
            R[o] = C.solide(CACHE/f"ref_{o}.stl")
    pire = 0.0
    for v in itertools.product(*LIMITES.values()):
        q = dict(zip(LIMITES, v))
        d = [q[k]-REPOS[k] for k in ("px", "py", "pz")]
        for a in (o for o in PIECE if o in S):
            for b in (o for o in TETE if o in S):
                var = (S[a].translate((d[0], -d[1], 0)) ^ S[b].translate((0, 0, d[2]))).volume()
                ref = (R[a].translate((d[0], 0, 0)) ^ R[b].translate((0, d[1], d[2]))).volume()
                pire = max(pire, abs(var-ref))
    print(f"piece contre tete, variante moins reference : ecart maximal {pire:.1f} mm3 sur 27 poses")
    vus_ref = pire > 30
    print("PASS" if not vus and not absents and not vus_ref else "FAIL")
    return bool(vus or absents or vus_ref)


if __name__ == "__main__":
    sys.exit(main())
