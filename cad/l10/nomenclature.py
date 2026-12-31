#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Nomenclature tiree du modele (pieces + liste des vis) -> bom/l10-nomenclature.csv. Echoue si une piece
du modele n'a pas de ligne. Aucune reference n'est admise au sens REQ-11 : aucune fiche ouverte."""
import csv, re, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import l10   # noqa: E402

M = l10.M
# motif -> (designation commerciale, source reperee, motif d'exception a l'impression)
ACHAT = [
    (r"embase_tube", "tube aluminium 150x50x3, 291 mm", "Castorama/Amazon : non cherche", "raideur, rectitude"),
    (r"tube_colonne", "tube aluminium 80x40x3, 350 mm", "Castorama/Amazon : non cherche", "raideur, rectitude"),
    (r"platine_x", "plat aluminium 120x326x10 perce", "non cherche ; percage a faire", "portee 326 mm > 140"),
    (r"rail_[xyz]", "rail MGN12 (X 320, Y 150, Z 230)", "Amazon, extrait", "precision de guidage"),
    (r"patin_", "patin MGN12H", "Amazon, extrait", "precision de guidage"),
    (r"vis_[xyz]", "vis Tr8x2, un filet", "Amazon, extrait", "precision, irreversibilite"),
    (r"ecrou_(?!nez)", "ecrou Tr8x2 a flasque (cotes hypothese)", "Amazon, extrait", "usure"),
    (r"rlt_", "roulement 688", "non trouve sur Amazon", "roulement"),
    (r"roulement_(bp|bo_av|c)", "roulement 6806-2RS", "Amazon, extrait", "roulement"),
    (r"roulement_bo_ar", "roulement 6805-2RS", "non trouve sur Amazon", "roulement"),
    (r"roulement_o", "roulement 6001-2RS", "non cherche", "roulement"),
    (r"moteur_(x|y|z|bp|bo|c)$", "moteur NEMA17 40 N.cm", "fiche tierce seulement", "moteur"),
    (r"moteur_broche", "moteur 775", "Amazon (avec ER11), extrait", "moteur"),
    (r"coupleur_", "accouplement 5/8", "Amazon, extrait", "torsion"),
    (r"(bague_|bv_)", "bague d'arret (longueurs de nez speciales)", "non trouvee : a usiner", "tenue axiale"),
    (r"arbre_outil", "porte-pince / arbre Ø12", "Amazon, extrait (ER11)", "organe tournant"),
    (r"fraise", "fraise Ø6", "non cherche", "outil"),
    (r"nez$", "nez de broche (flasque + arbre Ø30)", "non trouve : piece tournee a sous-traiter", "organe tournant de maintien"),
    (r"mandrin", "mandrin 3 mors Ø50 (ou 63)", "Amazon, extrait ; capacite Ø32 non verifiee", "serrage"),
    (r"poulie_c$", "poulie GT2 60 dents, alesage 20", "Amazon, extrait (alesage 8 trouve)", "dents, usure"),
    (r"poulie_c_moteur", "poulie GT2 16 dents, alesage 5", "non cherche", "dents, usure"),
    (r"courroie_c", "courroie GT2 fermee 200 x 6", "Amazon, extrait", "courroie"),
    (r"courroie_(bp|bo|broche)", "courroie GT2 fermee 6 mm (longueur a figer)", "Amazon, extrait", "courroie"),
    (r"ecrou_nez", "ecrou de broche (filetage a definir, ~M20x1)", "non cherche", "retenue axiale"),
    (r"entretoise_c", "entretoise de roulements Ø30,2/33 x 18", "non trouvee : a usiner", "retenue axiale"),
    (r"porte_outil", "cartouche porte-outil Ø40 (alu)", "piece a sous-traiter", "rigidite, serrage"),
    (r"barreau", "barreau de tournage 8x8", "Amazon (SCLCR 0808), extrait", "outil"),
    (r"barre$", "barre d'alesage carbure Ø4", "Amazon, extrait", "outil"),
    (r"cable_", "(enveloppe de cable, pas une piece)", "-", "-"),
]
IGNORE = r"(H_|piece|brut|cable_)"


def lignes():
    P = {}
    for mode in ("fraisage", "tournage", "alesage"):
        for n, p in l10.pieces(tetes=False, mode=mode).items():
            P[n] = p
    groupes, manquants = {}, []
    for n, (corps, mat, f) in sorted(P.items()):
        if re.match(IGNORE, n):
            continue
        if mat == "pla":
            v, fa, _ = M.maille(f, 8.0, 20)
            dim = "x".join(f"{d:.0f}" for d in (v.max(0)-v.min(0)))
            assert max(v.max(0)-v.min(0)) <= 140.01, (n, dim)
            groupes[("imprime", n, "PLA", "Tronxy X1", "", dim)] = groupes.get(("imprime", n, "PLA", "Tronxy X1", "", dim), 0)+1
            continue
        for motif, des, src, why in ACHAT:
            if re.match(motif, n):
                k = ("achat ou sous-traitance", des, mat, src, why, "")
                groupes[k] = groupes.get(k, 0)+1
                break
        else:
            manquants.append(n)
    for k in list(groupes):                      # deux cartouches : logements de barreau et de barre differents
        if k[1].startswith("cartouche porte-outil"):
            groupes[k] = 2
    vis = Counter()
    for v in l10.G.VIS:
        vis[(f"vis {'sans tete ' if v.a is None else ''}M{v.m} x {v.L:g}",)] += 1
    for (d,), q in sorted(vis.items()):
        groupes[("visserie", d, "acier", "Castorama/Amazon : non cherche", "assemblage", "")] = q
    assert not manquants, f"pieces sans ligne : {manquants}"
    return groupes


if __name__ == "__main__":
    g = lignes()
    sortie = Path(__file__).parents[2]/"bom"/"l10-nomenclature.csv"
    with sortie.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["obtention", "designation", "quantite", "matiere", "source", "exception_impression", "encombrement_mm"])
        for (obt, des, mat, src, why, dim), q in g.items():
            w.writerow([obt, des, q, mat, src, why, dim])
    imp = [k for k in g if k[0] == "imprime"]; autres = [k for k in g if k[0] == "achat ou sous-traitance"]
    print(f"{len(imp)} references imprimees, {len(autres)} references achetees/sous-traitees, "
          f"{sum(1 for k in g if k[0] == 'visserie')} references de visserie ({sum(q for k, q in g.items() if k[0] == 'visserie')} vis)")
    print(f"part de references specifiques imprimees : {100*len(imp)/(len(imp)+6):.0f} % "
          "(les 6 specifiques non imprimees : platine X, nez, porte-outil, bagues speciales, ecrou de nez, entretoise)")
