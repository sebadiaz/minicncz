#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Premier axe : fiches-axe.csv, tenue a la main, est comparee au dessin (code 1 si une quantite differe). Ensuite :
2-machine-manuelle.csv (tout, axe compris) et 3-motorisation.csv (en plus), comptees dans le dessin, references.csv. Arret si un article du dessin est inconnu de
correspondance.csv ; les articles sans reference trouvee sont affiches."""
import csv
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
ICI = Path(__file__).resolve().parent
# article du dessin -> ligne(s) de references.csv
REF = {r["dessin"]: r["ids"].split() for r in csv.DictReader(open(ICI/"correspondance.csv"))}
RF = {r["id"]: r for r in csv.DictReader(open(ICI/"references.csv"))}
# non dessine mais necessaire
PLUS = {"axe": {"rondelle M5 (Ø10) sous vis a bois": 6, "vis M8 x 50, pour le banc": 2, "ecrou M8, fourni avec les vis M8 x 50": 4,
                "plat acier ou alu 200 x 30 x 5 a 10, pour le banc": 1, "panneau bois 18 mm, 350 x 200 au moins": 1, "filament PLA, kg": 1},
        "machine": {"rondelle M5 (Ø10) sous vis a bois": 12, "cable acier 2 mm": 1, "serre-cable 2 mm": 3, "vis M8 x 100 a filetage partiel, arbre T2": 1, "vis M6 x 80 a filetage partiel, arbre T1": 1, "bague d'arret ou entretoise Ø6 x 8 a 14 x 8": 1, "bague d'arret Ø8, entretoise T2": 1, "panneau bois 18 mm, 400 x 420 au moins": 1, "filament PLA, kg": 3, "jeu de pinces ER32": 1},
        "moteurs": {"vis M3 x 10": 16}}


def fiches_axe(c):
    """Quantites de fiches-axe.csv contre le dessin, puis sous-totaux verifies par groupe."""
    F = {r["id"]: r for r in csv.DictReader(open(ICI/"fiches-axe.csv"))}
    ecarts, vu = [], Counter()
    for a, q in c.items():
        for i in REF.get(a, []):
            vu[i] += q
    for i, q in vu.items():
        if i != "C06" and i != "A16" and (i not in F or int(F[i]["quantite"]) != q):
            ecarts.append(f"{i} : dessin {q}, fiche {F[i]['quantite'] if i in F else 'absente'}")
    for g in ("COMPOSANT", "CONSOMMABLE", "BANC", "OUTIL"):
        L = [r for r in F.values() if r["groupe"] == g]
        ok = [r for r in L if r["statut"] == "VERIFIE_CASTORAMA"]
        n = sum(float(r["prix_lot_eur"].split()[0]) for r in ok if r["besoin"] == "necessaire")
        f = sum(float(r["prix_lot_eur"].split()[0]) for r in ok if r["besoin"] != "necessaire")
        print(f"axe, {g:11} {len(L):2} lignes, {len(ok):2} verifiees : {n:6.2f} EUR necessaires, {f:5.2f} facultatifs ; {len(L)-len(ok):2} lignes sans prix verifie")
    return ecarts


LOTS = {("2-machine-manuelle.csv", "C01"): 3, ("2-machine-manuelle.csv", "Z03"): 2, ("2-machine-manuelle.csv", "Z05"): 2, ("2-machine-manuelle.csv", "A13b"): 2}     # sinon un lot suffit


def compte(**v):
    d = [x for k, w in v.items() for x in ("-D", f"{k}={w}" if w == "true" else f'{k}="{w}"')]
    r = subprocess.run(["openscad", "-o", "/dev/stdout", "--export-format", "echo", *d, str(ICI.parent/"simple.scad")], capture_output=True, text=True)
    return Counter(re.findall(r'"STD;[^;]*;(.*)"', r.stdout))


def ecrit(nom, c):
    manque, tot, n_ok, L = [], 0.0, 0, []
    for a, q in sorted(c.items()):
        ids = REF.get(a, [])
        if a not in REF:
            sys.exit(f"article absent de correspondance.csv : {a}")
        if not ids or any(i not in RF for i in ids):
            manque.append(a)
        rs = [RF[i] for i in ids if i in RF] or [{}]
        for r in rs:
            ok = r.get("statut") == "VERIFIE_CASTORAMA"
            L.append([a, q, r.get("id", ""), r.get("enseigne", ""), r.get("titre_lu", ""), r.get("prix_lot_eur", ""), r.get("url", ""),
                      "VERIFIE le "+r["date"] if ok else "SANS REFERENCE : a chercher" if not r else "NON VALIDE : a ouvrir a la main", r.get("caracteristique_manquante", "")])
    with (ICI/nom).open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["article", "quantite", "ref", "enseigne", "titre_lu", "prix_du_lot_eur", "url", "statut", "a_verifier"], *L])
    vus = {}
    for l in L:
        if l[7].startswith("VERIFIE"):
            vus[l[6]] = max(vus.get(l[6], 0), float(l[5].replace(",", "."))*LOTS.get((nom, l[2]), 1))
    print(f"{nom} : {len(c)} articles, {sum(c.values())} pieces ; {len(vus)} lots Castorama verifies = {sum(vus.values()):.2f} EUR ; total complet INCONNU")
    return manque


def main():
    axe = compte(piece="axe")+Counter(PLUS["axe"])
    a, b, m = compte(), compte(mode="tournage"), compte(motorise="true")
    ecarts = fiches_axe(axe)
    manque = ecrit("2-machine-manuelle.csv", (a | b)+Counter(PLUS["machine"]))+ecrit("3-motorisation.csv", (m-a)+Counter(PLUS["moteurs"]))
    if manque:
        print("sans reference :", " ; ".join(sorted(set(manque))))
    if ecarts:
        print("ECART dessin / fiches :", " ; ".join(ecarts))
    return bool(ecarts)


if __name__ == "__main__":
    sys.exit(main())
