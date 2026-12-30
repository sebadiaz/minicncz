#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Tests de montage de L10 : reprend ceux de L9 (vis, demontage, retenues, vis T8). Code de sortie 1 si FAIL.
Usage : montage_l10.py [fraisage|tournage|alesage]."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ICI = Path(__file__).parent
sys.path.insert(0, str(ICI.parent/"L9-grande")); sys.path.insert(0, str(ICI))
import montage as N            # noqa: E402  (installe L9)
import controle as C           # noqa: E402  (puis L10, qui modifie la liste des vis)

l10 = C.l10
SOUPLES = ("courroie_", "cable_")          # posees en dernier : hors demontage et retenue
SERRES = ("brut",)
PIECES = {}                         # tenu par les mors (frottement), pas par une vis : non prouve ici

def changement_outil(objs, course=100):
    """Sortie de la cartouche par le BAS, chariots a X=+80 et Z=62 (dans les rails), courroie et vis retirees."""
    T = C.A.poses(0, 0, 80, 0, 62)
    P = {n: m.transform(T[PIECES[n][0]][:3].tolist()) for n, m in objs.items() if not n.startswith("courroie_")}
    bloc = [n for n in ("cartouche_outil", "arbre_outil", "fraise", "bague_o0", "bague_o1", "poulie_broche",
                        "roulement_o0", "roulement_o1", "porte_outil", "barreau", "barre") if n in P]
    autres = [n for n in P if n not in bloc]
    genes = set()
    for d in range(1, course+1, 1):
        for a in bloc:
            o = P[a].translate((0.0, 0.0, -float(d)))
            genes |= {(a, b) for b in autres if N.coupe(o, P[b]) > 1}
    return sorted(genes)


def outil_libre(objs, vis):
    """Une cartouche d'outil doit etre bloquee DANS LA TETE : porter les vis de son propre outil ne la retient pas."""
    return [(n, "aucune vis vers la tete") for n in ("cartouche_outil", "porte_outil")
            if n in objs and not any(v.b == "tete" and v.presse == n for v in vis)]


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "fraisage"
    P = C.charge(mode, tetes=False)
    PIECES.update(P)
    objs = {n: p[2] for n, p in P.items()}
    toutes = list(N.V.VIS)
    N.V.VIS[:] = [v for v in toutes if v.b in objs and (v.a is None or v.a in objs) and (v.presse is None or v.presse in objs)]
    print(f"mode {mode} : {len(objs)} solides, {len(N.V.VIS)} vis ({len(toutes)-len(N.V.VIS)} sans objet dans ce mode)")
    N.pieces_mat = {n: p[1] for n, p in P.items()}
    T = C.A.poses(0, 0, 0, 0, N.LEVE)
    leves = {n: m.transform(T[P[n][0]][:3].tolist()) for n, m in objs.items()}
    # les courroies sont posees APRES toutes les vis ; leur pose et leur tension ne sont pas verifiees (pas de tendeur)
    sans = lambda d: {n: m for n, m in d.items() if not n.startswith("courroie_")}
    e = N.verifie_vis(sans(objs), sans(leves), {n: p[0] for n, p in P.items()})
    print(f"vis en defaut : {len(e)}")
    for n, pb in e:
        print(f"  {n}: {' ; '.join(pb)}")
    rig = {n: m for n, m in leves.items() if not n.startswith(SOUPLES+SERRES)}
    repos = [(a, b) for a in rig for b in rig if a < b and N.coupe(rig[a], rig[b]) > 1]
    print(f"recouvrements au repos : {len(repos)} {repos}")
    coinces, ordre = N.demontage(rig)
    print(f"demontage par translation : {len(ordre)} sorties, {len(coinces)} coincees {coinces}")
    lib = N.retenues(rig) + outil_libre(rig, N.V.VIS)
    print(f"pieces sans vis et non captives : {len(lib)} {lib}")
    ax = N.axes_de_vis(objs)
    print(f"vis T8 : {len(ax)} defaut {ax}")
    ch = changement_outil(objs)
    print(f"changement d'outil par le bas (X=80, Z=62, 100 mm) : {len(ch)} obstacle {ch[:6]}")
    ok = not (e or repos or coinces or lib or ax or ch)
    print("VERDICT :", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
