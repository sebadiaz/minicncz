#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Campagne EF des supports de vis -> resultats.csv (une ligne par calcul, reprise possible). Phases :
  python3 -B etude.py controle | optimise | compare | convergence | sensibilite | yz | ecrou | contraintes
Chaque ligne est une SIMULATION sur hypotheses. Un seul ccx a la fois. Dossier temporaire : TMPDIR."""
import csv
import math
import sys
import tempfile
import time
from pathlib import Path
import ef
ICI = Path(__file__).resolve().parent
SORTIE = ICI/"resultats.csv"
MASSE = 26.0                                                      # g, PLA plein ou PLA + aluminium, +-2 %
# meme budget de recherche : epaisseur de semelle balayee, l'autre epaisseur regle la masse
SEMELLES = {("actuel", 20.0): (4.5, 5.5, 6.5), ("nervure", 20.0): (4.5, 5.5, 6.5), ("caisson", 20.0): (4.5, 5.5, 6.5),
            ("hybride", 20.0): (1.5, 2.0), ("actuel", 12.0): (5.5, 7.0, 8.5), ("nervure", 12.0): (7.5, 8.5, 9.5),
            ("caisson", 12.0): (6.0, 7.5, 8.5), ("hybride", 12.0): (1.5, 2.0)}
BORNES = {"actuel": (16.5, 34.0), "nervure": (1.5, 10.0), "caisson": (1.5, 6.5), "hybride": (17.0, 34.0)}
CHAMPS = ("phase,forme,axe_h_mm,semelle_mm,p_mm,maille_mm,noeuds,masse_g,E_MPa,couches,peau_mm,remplissage,kn_N_mm3,serrage,"
          "vis_kb,souplesse_x_um_N,souplesse_y_um_N,souplesse_z_um_N,bascule_urad_N,appui_ouvert,note").split(",")


def lignes():
    return list(csv.DictReader(SORTIE.open(encoding="utf-8"))) if SORTIE.exists() else []


def ecrit(**k):
    neuf = not SORTIE.exists()
    with SORTIE.open("a", newline="", encoding="utf-8") as g:
        w = csv.DictWriter(g, CHAMPS, lineterminator="\n")
        if neuf:
            w.writeheader()
        w.writerow({c: k.get(c, "") for c in CHAMPS})
    print(" ".join(str(v) for v in k.values()), flush=True)


def fait(phase, forme, h, tb, note, maille):
    return any((r["phase"], r["forme"], float(r["axe_h_mm"]), float(r["semelle_mm"]), r["note"], float(r["maille_mm"])) ==
               (phase, forme, h, tb, note, maille) for r in lignes())


def cas(phase, forme, h, tb, dos, maille=3.5, E=ef.E_PLA[1], axe=0, peau=None, dens=None, kn=ef.KN[1], serrage=1.0,
        kb=1.0, dirs=(0, 1, 2), F=(45.0, 10.0, 10.0), colle=False, note="", S=None, p=None):
    if fait(phase, forme, h, tb, note, maille):
        return S
    if S is None:
        p = p or (0.0 if forme in ("L10", "Y_L10", "Z_L10", "Y", "Z") else ef.regle(forme, h, MASSE, tb, BORNES[forme]))
        S = ef.fabrique(forme, h, p, maille, tb)
        S.p = p
    m, g = S.materiaux(E, axe, peau, dens)
    s, t, o = S.souplesses(m, kn, {q: serrage*v for q, v in ef.SERRAGE.items()}, dos, F, dirs, colle, kb)
    v = dict(zip(dirs, s))
    ecrit(phase=phase, forme=forme, axe_h_mm=h, semelle_mm=tb, p_mm=round(S.p, 2), maille_mm=maille, noeuds=len(S.X), masse_g=round(g, 2),
          E_MPa=E, couches="xyz"[axe] if axe is not None else "iso", peau_mm=peau or "", remplissage=dens or "", kn_N_mm3=kn, serrage=serrage, vis_kb=kb,
          **{f"souplesse_{'xyz'[d]}_um_N": f"{v[d]:.4f}" for d in dirs}, bascule_urad_N=f"{t:.2f}", appui_ouvert="/".join(f"{q:.2f}" for q in o), note=note)
    return S


def meilleure(forme, h):
    r = [q for q in lignes() if q["phase"] == "optimise" and q["forme"] == forme and float(q["axe_h_mm"]) == h]
    return float(min(r, key=lambda q: float(q["souplesse_x_um_N"]))["semelle_mm"])


FORMES = [(f, h) for f, h in SEMELLES]


def optimise(d):
    for (f, h), tbs in SEMELLES.items():
        for tb in tbs:
            cas("optimise", f, h, tb, d, dirs=(0,))


def compare(d):
    cas("compare", "L10", 20.0, 4.0, d, maille=2.5)
    cas("compare", "L10", 20.0, 4.0, d, maille=2.5, F=(5.0, 5.0, 5.0), note="5 N")
    for f, h in FORMES:
        cas("compare", f, h, meilleure(f, h), d, maille=3.0)


def main():
    with tempfile.TemporaryDirectory(prefix="supports-vis-") as td:
        for q in sys.argv[1:]:
            t = time.time()
            globals()[q](Path(td))
            print(f"phase {q} : {time.time()-t:.0f} s", flush=True)


if __name__ == "__main__":
    main()
