#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Coherence des etudes de modules : format des solutions.csv, statuts, et matrice studies/modules/README.md."""
import csv
import re
import sys
from pathlib import Path
RACINE = Path(__file__).resolve().parents[1]
MODULES = ("guidages-transmissions", "metrologie", "porte-piece", "tete-porte-outil")   # format commun FORMAT.md
STATUTS = ("CANDIDATE", "ECARTEE", "BLOCKED")


def colonnes(texte):
    return max(re.findall(r"`([a-z_A-Z0-9,\s]+)`", texte), key=len).replace("\n", "").replace(" ", "").split(",")


def controle(etudes, matrice, attendues):
    """etudes : {module: lignes}. Une matrice qui porte une solution ecartee ou inconnue echoue."""
    err, statut = [], {}
    for module, lignes in etudes.items():
        if len(lignes) < 4:
            err.append(f"{module} : moins de quatre solutions")
        for r in lignes:
            manque = [c for c in attendues if not (r.get(c) or "").strip()]
            if manque:
                err.append(f"{module}/{r.get('id')} : champs vides {manque}")
            if (r.get("statut") or "").split()[:1] not in [[s] for s in STATUTS]:
                err.append(f"{module}/{r.get('id')} : statut {r.get('statut')!r}")
            if r.get("cout_eur") != "INCONNU":
                err.append(f"{module}/{r.get('id')} : cout sans fiche ouverte")
            statut[r.get("id")] = (r.get("statut") or "").split()[0] if r.get("statut") else ""
    portees = re.findall(r"\*\*([A-Z]+-?\d+[A-Z]?)\*\*", matrice)
    if not portees:
        err.append("matrice : aucune solution portee")
    for p in portees:
        if statut.get(p) not in ("CANDIDATE", "BLOCKED"):
            err.append(f"matrice : {p} portee mais statut {statut.get(p)}")
    return err


def main():
    d = RACINE/"studies"/"modules"
    att = colonnes((d/"FORMAT.md").read_text())
    et = {p.parent.name: list(csv.DictReader(p.open(newline=""))) for p in (d/m/"solutions.csv" for m in MODULES)}
    mat = (d/"README.md").read_text()
    err = controle(et, mat, att)
    # defauts injectes : chacun doit etre vu
    une = {k: [dict(r) for r in v] for k, v in et.items()}
    for cle, val in (("statut", "RETENUE"), ("raideur_N_um_central", ""), ("cout_eur", "12")):
        m = {k: [dict(r) for r in v] for k, v in une.items()}
        m["porte-piece"][0][cle] = val
        assert len(controle(m, mat, att)) > len(err), cle
    assert len(controle(et, mat+" **PB0**", att)) > len(err) and len(controle(et, "", att)) > len(err)
    print("\n".join(err) or f"modules : PASS ({sum(map(len, et.values()))} solutions, defauts injectes vus)")
    return bool(err)


if __name__ == "__main__":
    sys.exit(main())
