#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Modele simplifie de faisabilite : ressorts en serie, souplesses L10 en cache (souplesses_l10.json).
Aucune mesure. Les facteurs des variantes sont des HYPOTHESES posees a priori (favorable, central, defavorable),
non derivees d'une CAO et non ajustees apres lecture des resultats. Code de sortie non nul : erreur d'execution ou cache perime (refus, aucune valeur affichee)."""
import itertools, json, re, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from empreintes import empreintes, versions  # noqa: E402

ICI = Path(__file__).resolve().parent
D = json.loads((ICI/"souplesses_l10.json").read_text())
actuel = empreintes(D.get("importes", []))
perime = sorted(f for f in set(actuel) | set(D["empreintes"]) if actuel.get(f) != D["empreintes"].get(f))
if versions() != D.get("versions"):
    perime.append(f"versions des outils : cache {D.get('versions')}, ici {versions()}")
if perime:
    sys.exit("REFUS : cache perime, relancer extraire.py (CalculiX, environ 4 min).\n  " + "\n  ".join(perime))
F, CIBLE = 5.0, 15.0                     # N (exigence ADR-002), um (critere C8, proposition)
NIV = ("bas", "moyen", "haut")

IMPRIMES = ("table X + montants", "berceau", "table Y", "chariot Z", "tete")
GUIDES = ("guidage X + vis", "guidage Y + vis", "guidage Z + vis")
ROUL = ("roulements Bp + blocage", "roulements Bo + blocage")
TUBES = ("colonne tube 80x40", "embase tube 150x50")
INTERF = ("fixation pied colonne", "serrage mandrin", "porte-outil dans la tete")
C_, BR = ("axe C",), ("broche piece 6806", "broche outil", "barre d'alesage")
ACHATS = GUIDES+ROUL+TUBES+BR+C_


def evalue(n, ech={}, f=F, cle="indexe_6016"):
    """Pire pose : (norme um, composante normale um, pose). ech : facteur de souplesse par element."""
    best, bn = (0.0, None), 0.0
    for p in D["variantes"][cle][n]:
        C = sum(np.array(c)*ech.get(nm, 1.0) for nm, c in p["el"])
        d = f*1000*max(0.0, np.linalg.eigvalsh((C+C.T)/2)[-1])
        bn = max(bn, f*1000*np.linalg.norm(C.T @ p["n"]))
        if best[1] is None or d > best[0]:
            best = (d, p)
    return best[0], bn, best[1]


def fx(noms, k):
    return {n: k for n in noms}


def compose(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out[k] = out.get(k, 1.0)*v
    return out


connus = {nm for p in D["variantes"]["indexe_6016"]["moyen"] for nm, _ in p["el"]}
assert set(IMPRIMES+ACHATS+INTERF) >= connus, connus-set(IMPRIMES+ACHATS+INTERF)
# controle de reproduction de L10 (sortie_raideur.txt) : chaque operation, chaque niveau, norme et normale
txt = (ICI.parent/"L10-tour-fraiseuse"/"sortie_raideur.txt").read_text()
bloc = txt.split("L10 C 60/16 + frein indexe\n")[1].split("PIRE")[0]
refs = {(m, o): [float(x) for x in re.findall(r"\d+\.\d+", reste)]
        for m, o, reste in re.findall(r"^  (\S+)\s+(\S+)\s+(bas.*)$", bloc, re.M)}
for i, n in enumerate(NIV):
    calc = {}
    for p in D["variantes"]["indexe_6016"][n]:
        C = sum(np.array(c) for _, c in p["el"]); k = (p["mode"], p["op"].split()[0])
        d, dn = F*1000*np.linalg.eigvalsh((C+C.T)/2)[-1], F*1000*np.linalg.norm(C.T @ p["n"])
        a, b = calc.get(k, (0, 0)); calc[k] = (max(a, d), max(b, dn))
    assert set(calc) == set(refs), (set(calc), set(refs))
    for k, (d, dn) in calc.items():
        assert abs(d-refs[k][2*i]) < 0.06 and abs(dn-refs[k][2*i+1]) < 0.06, (n, k, d, dn, refs[k])
print(f"reproduction L10 : {len(refs)} operations x 3 niveaux, norme et normale, ecart < 0,06 um")

print("== 1. Maillons a la pire pose (projection sur la direction la pire ; somme = total), um sous 5 N [simulation+H]")
P = {n: evalue(n) for n in NIV}
for n in NIV:
    d, dn, p = P[n]
    print(f"  {n}: {p['mode']}/{p['op']} total {d:.1f}, normale max (toutes poses) {dn:.1f}")
contrib = {}
for n in NIV:
    p = P[n][2]
    C = sum(np.array(c) for _, c in p["el"]); u = np.linalg.eigh((C+C.T)/2)[1][:, -1]
    for nm, c in p["el"]:
        contrib.setdefault(nm, {})[n] = F*1000*u @ np.array(c) @ u
for nm, c in sorted(contrib.items(), key=lambda t: -t[1]["moyen"]):
    print(f"  {nm:28s}" + "".join(f" {n} {c.get(n, 0):6.2f}" for n in NIV) + f"  ({100*c['moyen']/P['moyen'][0]:4.1f} %)")
print(f"  raideur requise a l'outil {F/CIBLE:.3f} N/um ; L10 moyen {F/P['moyen'][0]:.3f} N/um ; facteur {P['moyen'][0]/CIBLE:.1f}")
print(f"  effort admissible pour {CIBLE:.0f} um : " + ", ".join(f"{n} {F*CIBLE/P[n][0]:.2f} N" for n in NIV))
par_mode = {}
for p in D["variantes"]["indexe_6016"]["moyen"]:
    C = sum(np.array(c) for _, c in p["el"])
    a, b = par_mode.get(p["mode"], (0, 0))
    par_mode[p["mode"]] = (max(a, F*1000*np.linalg.eigvalsh((C+C.T)/2)[-1]), max(b, F*1000*np.linalg.norm(C.T @ p["n"])))
print("  par mode (norme, normale) :", {k: (round(float(a), 1), round(float(b), 1)) for k, (a, b) in par_mode.items()})

COTES = {"piece (C, broche, mandrin, berceau, Bp)": ("axe C", "broche piece 6806", "serrage mandrin", "berceau",
                                                   "roulements Bp + blocage"),
         "outil (tete, Bo, porte-outil, barre)": ("tete", "roulements Bo + blocage", "porte-outil dans la tete",
                                                  "broche outil", "barre d'alesage")}
COTES["bati et guidages"] = tuple(k for k in contrib if not any(k in g for g in COTES.values()))
for k, g in COTES.items():
    print(f"  cote {k:42s}" + "".join(f" {n} {sum(contrib[x][n] for x in g if x in contrib):5.1f}" for n in NIV))

# pire composante normale : meme decomposition additive
pn = max(D["variantes"]["indexe_6016"]["moyen"], key=lambda p: np.linalg.norm(sum(np.array(c) for _, c in p["el"]).T @ p["n"]))
C = sum(np.array(c) for _, c in pn["el"]); v = C.T @ pn["n"]; u = v/np.linalg.norm(v)
part = sorted(((F*1000*u @ np.array(c).T @ pn["n"], nm) for nm, c in pn["el"]), reverse=True)
print(f"  pire composante normale : {pn['mode']}/{pn['op']} {F*1000*np.linalg.norm(v):.1f} um ; " +
      ", ".join(f"{nm} {x:.1f}" for x, nm in part[:7]))

print("\n== 2. Planchers : groupe rendu INFINIMENT rigide, um bas/moyen/haut : norme (normale)")
GROUPES = {
    "reference L10": (),
    "pieces imprimees rigides": IMPRIMES,
    "achats ideaux (guides, roulements, tubes, broche, C)": ACHATS,
    "interfaces rigides (pied, mandrin, porte-outil)": INTERF,
    "axe C rigide seul": C_,
    "imprimees + axe C rigides": IMPRIMES+C_,
    "imprimees + achats ideaux (restent interfaces)": IMPRIMES+ACHATS,
    "achats + interfaces (restent imprimees)": ACHATS+INTERF,
}
for nom, g in GROUPES.items():
    r = [evalue(n, fx(g, 0.0)) for n in NIV]
    print(f"  {nom:54s}" + " / ".join(f"{x[0]:5.1f} ({x[1]:5.1f})" for x in r))

print("\n== 3. Poids des hypotheses : une levee a la fois, puis combinaisons (moyen, norme ; normale)")
LEVEES = {   # nom : (facteurs, effort)
    "effort 2 N": ({}, 2.0),
    "pieces imprimees x10 plus raides (metal)": (fx(IMPRIMES, 0.1), F),
    "axe C x10 plus raide": (fx(C_, 0.1), F),
    "interfaces serrees x3 plus raides": (fx(INTERF, 1/3), F),
    "roulements+guides+broche x3 plus raides": (fx(GUIDES+ROUL+BR, 1/3), F),
}
for k, (e, f) in LEVEES.items():
    d, dn, _ = evalue("moyen", e, f)
    print(f"  {k:44s}{d:6.1f} ({dn:5.1f})")
print("  memes amplitudes (x3 sur un seul levier, moyen, norme) :")
for k, (e, f) in {"effort / 3": ({}, F/3), "pieces imprimees": (fx(IMPRIMES, 1/3), F), "axe C": (fx(C_, 1/3), F),
                  "interfaces": (fx(INTERF, 1/3), F), "roulements+guides+broche": (fx(GUIDES+ROUL+BR, 1/3), F)}.items():
    print(f"    {k:28s}{evalue('moyen', e, f)[0]:6.1f}")
print("  interfaces x3, bas :", round(float(evalue("bas", fx(INTERF, 1/3))[0]), 1))
print("  combinaisons minimales atteignant 15 um (norme) :")
ok = []
for r in range(1, len(LEVEES)+1):
    for combo in itertools.combinations(LEVEES, r):
        if any(set(s) <= set(combo) for s in ok):
            continue
        e = compose(*[LEVEES[k][0] for k in combo]); f = min(LEVEES[k][1] for k in combo)
        res = [evalue(n, e, f)[0] for n in NIV]
        if res[1] <= CIBLE:
            ok.append(combo)
            print(f"    {' + '.join(combo)} : bas/moyen/haut {res[0]:.1f}/{res[1]:.1f}/{res[2]:.1f}")
print("  PLA module moitie (remplissage, scenario S1 L10) :", round(float(evalue("moyen", fx(IMPRIMES, 2.0))[0]), 1))

print("\n== 4. Variantes : facteurs HYPOTHESES, NOT RUN comme architectures ; sans cumul (meilleur facteur par maillon)")
# A : sans pied de colonne ni porte-outil (bras differents). B : matrices par elements finis de la V2 de L10, sans
# facteur. C : blocage de Bp et Bo seulement, jamais un axe d'avance. E (C x3) retiree : aucun principe mecanique.
BRAS = ("table X + montants", "berceau", "tete", "broche piece 6806", "serrage mandrin")
# (favorable, central, defavorable)
VAR = {
    "A bras de levier x0,65/0,75/0,9 (souplesse au carre)": [(BRAS, (0.42, 0.56, 0.81))],
    "B montants + bras de berceau epaissis (V2, EF)": [],
    "C blocage mecanique Bp et Bo (hors avance)": [(ROUL, (0.3, 0.5, 0.8))],
    "D inserts et appuis metalliques aux interfaces": [(INTERF, (0.3, 0.5, 0.8))],
    "F pieces structurales en metal (exception REQ-04)": [(IMPRIMES, (0.1, 0.2, 0.33))],
}
lettres = {k[0]: k for k in VAR}
# C ne bloque que des axes constants pendant chaque operation
for mode_op in {(p["mode"], p["op"]) for p in D["variantes"]["indexe_6016"]["moyen"]}:
    e = np.array([p["e"] for p in D["variantes"]["indexe_6016"]["moyen"] if (p["mode"], p["op"]) == mode_op])
    bouge = [a for a, amp in zip(("X", "Y", "Z", "Bp", "Bo", "C"), np.ptp(e, axis=0)) if amp > 1e-6]
    assert "Bp" not in bouge and "Bo" not in bouge, (mode_op, bouge)


def meilleur(noms, i):
    out = {}
    for v in noms:
        for g, k in VAR[v]:
            for x in g:
                out[x] = min(out.get(x, 1.0), k[i])
    return out


def variante(noms, i, n, extra={}):
    """Meilleur gain unique par maillon : soit un facteur sur L10, soit la matrice V2 (si B), jamais le produit."""
    ech = meilleur(noms, i)
    base = D["variantes"]["indexe_6016"][n]
    if lettres["B"] in noms:
        poses = []
        for p, q in zip(base, D["variantes"]["V2"][n]):
            v2 = dict(q["el"])
            poses.append(dict(p, el=[[nm, c if nm in ech or np.trace(v2[nm]) >= np.trace(c) else v2[nm]]
                                     for nm, c in p["el"]]))
        D["variantes"]["_tmp"] = {n: poses}
    else:
        D["variantes"]["_tmp"] = {n: base}
    return evalue(n, compose(ech, extra), cle="_tmp")


def ligne(nom, noms):
    r = [variante(noms, i, n) for i, n in ((2, "bas"), (1, "moyen"), (0, "haut"))]
    fm = " / ".join(f"{F*CIBLE/x[0]:.1f}" for x in r)
    print(f"  {nom:52s}" + " / ".join(f"{x[0]:5.1f} ({x[1]:5.1f})" for x in r) + f"   effort pour 15 um : {fm} N")


print("  colonnes : defavorable / central / favorable")
ligne("reference L10", [])
for k in VAR:
    ligne(k, [k])
ligne("A+B+C+D (impression conservee)", [lettres[x] for x in "ABCD"])
ligne("A+B+C+D+F (metal)", [lettres[x] for x in "ABCDF"])
for x in "ABCD":
    ligne(f"  A a D sans {x}", [lettres[y] for y in "ABCD" if y != x])
print("  contre-exemple idealise (achats et interfaces infiniment rigides, imprimees avec A et B, central) :",
      round(float(variante([lettres["A"], lettres["B"]], 1, "moyen", fx(ACHATS+INTERF, 0.0))[0]), 1), "um")
for r in (0.9, 0.85, 0.8, 0.75, 0.7):
    d = evalue("moyen", fx(BRAS, r*r))[0]
    print(f"  A seule, rapport de bras {r} : {d:.1f} um")

print("\n== Information : L10 en C 14/8 moyen", round(float(evalue("moyen", cle="L10_148")[0]), 1), "um")
print("== Ordre de grandeur 1er mode, f=sqrt(k/m)/2pi, masse effective 0,5 a 2 kg [H] :",
      [round(float(np.sqrt(F/P['moyen'][0]*1e6/m)/2/np.pi)) for m in (0.5, 2.0)], "Hz")
