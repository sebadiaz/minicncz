#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Interferences de la machine agrandie, visserie comprise : objets calcules au centre des courses puis deplaces aux butees
(27 positions, angles a zero). Code 1 si defaut. Apres cad/simple/controle.py."""
import itertools
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ICI = Path(__file__).resolve().parent
CAD = ICI.parents[1]/"cad"/"simple"
sys.path.insert(0, str(CAD))
import controle as C

SCAD, CACHE = CAD/"grande.scad", ICI/"cache"
NEUFS = "colonne2 cage rail_chariot rail_douilles rail_bout_av rail_bout_ar rail_tiges rail_vis entretoises".split()
ABSENTS = ("cable_barreau", "porte_barreau", "vis_barreau", "arbre")
OBJ = [o for o in C.OBJ if C.attendu(o, "fraisage") and o not in ABSENTS]+NEUFS
REPOS = dict(px=-90, py=90, pz=270)
LIMITES = dict(px=(-194, -94, 6), py=(-10, 90, 190), pz=(170, 270, 370))
MOB = ("chariot", "douilles", "ecrous", "ressort", "visserie_c")
PIECE = ("berceau vis_berceau corps_broche poulie_c roulements_c bague_c porte_pince brut vis_pivot_bp vis_blocage_c vis_poulie "
         "goupille_bp").split()
TETE = ("support_outil retenue_ecrous retenue_corniere cable_perceuse collier_inox vis_support goupille_bo collier_outil "
        "vis_collier bague perceuse outil").split()
COLONNE = "colonne0 colonne1 colonne2 tirants plaques_colonne entretoises retenue_fixe rail_chariot rail_douilles".split()
ADMIS = C.admis


def deplacement(o, q):
    dx, dy, dz = (q[k]-REPOS[k] for k in ("px", "py", "pz"))
    axe, _, nom = o.partition("_")
    if o in PIECE or (axe == "x" and nom in MOB):
        return (dx, 0, 0)
    if o in TETE or (axe == "z" and nom in MOB):
        return (0, dy, dz)
    if o in COLONNE or axe == "z" or (axe == "y" and nom in MOB):
        return (0, dy, 0)
    return (0, 0, 0)


def admis(a, b):
    p = {a, b}
    if p & set(PIECE) and p & set(TETE):                               # outil pousse dans le porte-piece : limite d'usage, comme la reference
        return True
    return ADMIS(a, b) or p in ({"cage", "planche"}, {"rail_vis", "cage"}, {"outil", "brut"}, {"y_visserie", "planche"}, {"x_visserie", "planche"})


def compile_un(o):
    r = subprocess.run(["openscad", "-q", "-o", str(CACHE/f"{o}.stl"), "-D", f'quel="{o}"', "-D", f'brut="{CACHE/"natif"}"', str(SCAD)],
                       capture_output=True, text=True)
    if r.returncode and "empty" not in r.stderr:
        sys.exit(f"{o} : {r.stderr[-300:]}")
    return "empty" not in r.stderr


def main():
    CACHE.mkdir(exist_ok=True)
    (CACHE/".gitignore").write_text("*\n")
    # la colonne agrandie a deux trous de plus : modele imprime a part
    natif = CACHE/"natif"
    natif.mkdir(exist_ok=True)
    for f in (CAD/"cache"/"natif").glob("*.stl"):
        (natif/f.name).write_bytes(f.read_bytes())
    subprocess.run(["openscad", "-q", "-o", str(natif/"colonne.stl"), "-D", "TROUS_38=[73]", "-D", 'piece="colonne"', "-D", 'sens="natif"', str(CAD/"simple.scad")], check=True, capture_output=True)
    with ThreadPoolExecutor(4) as ex:
        ok = list(ex.map(compile_un, OBJ))
    absents = [o for o, k in zip(OBJ, ok) if not k and not o.endswith(("butees",))]
    S = {o: C.solide(CACHE/f"{o}.stl") for o, k in zip(OBJ, ok) if k}
    C.admis = admis
    vus = {}
    for v in itertools.product(*LIMITES.values()):
        q = dict(zip(LIMITES, v))
        for a, b, vol in C.interferences({o: s.translate(deplacement(o, q)) for o, s in S.items()}):
            if vol > vus.get((a, b), (0,))[0]:
                vus[a, b] = (vol, q)
    print(f"{len(S)} objets, 27 positions ; absents : {absents or 'aucun'}")
    for (a, b), (vol, q) in sorted(vus.items()):
        print(f"  {a} / {b} : {vol} mm3, px {q['px']} py {q['py']} pz {q['pz']}")
    print("PASS" if not vus and not absents else "FAIL")
    return bool(vus or absents)


if __name__ == "__main__":
    sys.exit(main())
