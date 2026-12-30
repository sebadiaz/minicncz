#!/usr/bin/env python3
"""Budget d'erreur par cote des pièces témoins (docs/11). Aucune valeur n'est mesurée.

Unités : µm, demi-largeur, ramenés dans l'unité de la cote (diamètre : effet radial x2).
Codes : 0 table complète (ne vaut PAS acceptation) ; 2 table incomplète ;
        avec --strict, 1 si une cote n'est pas PASS.
"""
import math
import sys

INCONNU = "inconnu"

# id: (libellé, bas, haut, statut, famille, correction par passe d'essai mesurée)
# famille : P = positionnement, R = répétabilité, U = usinage ; correction : oui/partiel/non
# bas/haut : sources L10 budget-erreur.md (revue) sauf mention ; valeurs machine (rayon/position).
T = {
    "fl_t":   ("flèche 5 N, tournage/alésage, normale", 45, 123, "simulation+H", "U", "partiel"),
    "fl_f":   ("flèche 5 N, fraisage, normale", 37.1, 123, "simulation+H", "U", "partiel"),
    "fl_x":   ("flèche, direction non publiée", None, None, INCONNU, "U", "partiel"),
    "vis":    ("jeu vis/écrou X/Y/Z", 5, 150, "H", "R", "partiel"),
    "c":      ("jeu courroie C (52-260 à r=30, ramené à r=15)", 26, 130, "calcul sur H", "R", "partiel"),
    "roul":   ("jeu des roulements", 10, 60, "H", "R", "non"),
    "th_m":   ("thermique machine", 20, 100, "ordre de grandeur", "R", "partiel"),
    "th_p":   ("thermique pièce, alpha.L.dT (2-10 K)", "th", "th", "calcul sur H", "R", "partiel"),
    "fr":     ("faux-rond broche outil", 10, 50, "H", "U", "partiel"),
    "geo":    ("géométrie et pivots", 20, 50, "H", "P", "partiel"),
    "grav":   ("gravité (masses supposées)", 17, 17, "calcul sur H", "P", "oui"),
    "pas":    ("pas de vis et micropas", 5, 50, "H", "P", "partiel"),
    "orig":   ("origine outil, repose cartouche", 10, 50, "H", "R", "oui"),
    "r_out":  ("rayon/diamètre d'outil", 5, 25, "H", "P", "oui"),
    "usure":  ("usure d'outil", 2, 10, "H", "U", "partiel"),
    "hpte":   ("hauteur de pointe", 0, 2, "H", "P", "oui"),
    "serr":   ("serrage, déformation pièce", 0, 5, "H", "U", "partiel"),
    "bav":    ("bavure, rugosité", 2, 10, "H", "U", "non"),
    "flu":    ("fluage, perte de précharge", None, None, INCONNU, "R", "non"),
    "vib":    ("vibrations", None, None, INCONNU, "U", "non"),
    "repr":   ("reprise 3 mors, radial (diamétral : coaxialité)", 50, 100, "H", "R", "non"),
    "repr_z": ("reprise, appui axial de la face arrière", None, None, INCONNU, "R", "partiel"),
    "foret":  ("foret : dérive, battement, taille (non modélisé)", None, None, INCONNU, "U", "non"),
    "ang":    ("indexage/jeu angulaire Bp", None, None, INCONNU, "R", "partiel"),
    "rbec":   ("rayon de bec réel de l'outil", None, None, INCONNU, "U", "non"),
}
COMMUN = ["th_m", "flu", "vib", "bav", "serr"]
TOUR = COMMUN + ["vis", "roul", "geo", "grav", "pas", "orig", "usure", "hpte"]
FRAISE = COMMUN + ["vis", "roul", "geo", "grav", "pas", "orig", "usure", "r_out", "fr"]
PERCE = FRAISE + ["foret", "fl_x"]
# Termes sans objet, avec raison : tout terme doit être soit appliqué, soit écarté ici.
SO_TOUR = {"fl_f": "tournage", "c": "C tourne en continu", "fr": "outil fixe ; surface coaxiale à la broche",
           "r_out": "arête fixe, incluse dans l'origine", "repr": "même serrage",
           "repr_z": "même serrage", "foret": "pas de foret", "ang": "Bp = 0", "rbec": "pas un rayon"}

def so(termes, base=None):
    d = {k: "opération ou direction non concernée" for k in T if k not in termes}
    d.update({k: v for k, v in (base or {}).items() if k not in termes})
    return d

def cote(cid, nom, nominal, typ, tol, termes, alpha=None, base=None):
    """typ : 'diam' (effet radial x2), 'lin', 'ang'. tol : 50 = ±0,05 de docs/11, None = non fixée."""
    return dict(id=cid, nom=nom, nominal=nominal, typ=typ, tol=tol, termes=termes,
                so=so(termes, base), alpha=alpha)

LAITON, ALU = 19e-6, 23e-6  # /K, hypothèses de nuance
def dia(cid, nom, n, a, tol=50):
    return cote(cid, nom, n, "diam", tol, TOUR + ["fl_t", "th_p"], a, SO_TOUR)
def lon(cid, nom, n, a, tol=50):
    return cote(cid, nom, n, "lin", tol, TOUR + ["fl_x", "th_p", "repr_z"], a, SO_TOUR)

COTES = [
    dia("T1-D25", "Ø25", 25, LAITON),
    lon("T1-L15", "longueur 15", 15, LAITON),
    dia("T1-A6", "alésage Ø6", 6, LAITON),
    dia("T1-ED", "épaulement, diamètre", None, LAITON, None),
    lon("T1-EL", "épaulement, longueur", None, LAITON, None),
    cote("T1-ER", "épaulement, rayon de raccord", None, "lin", None, ["rbec", "usure"]),
    dia("T2-D30", "Ø30", 30, ALU),
    lon("T2-L25", "longueur 25", 25, ALU),
    dia("T2-A8", "alésage Ø8", 8, ALU),
    cote("T2-MD", "méplats, distance à l'axe", None, "lin", None, FRAISE + ["fl_f"]),
    cote("T2-ML", "méplats, longueur", None, "lin", None, FRAISE + ["fl_x"]),
    cote("T2-MA", "méplats, position angulaire (en µm à r=15)", None, "lin", None, FRAISE + ["fl_x", "c"]),
    cote("T2-PD", "perçage radial, diamètre", None, "lin", None, ["foret", "fl_x", "fr", "usure", "vib", "bav", "roul"]),
    cote("T2-PP", "perçage radial, position", None, "lin", None, PERCE + ["c"]),
    cote("T2-PZ", "perçage radial, profondeur", None, "lin", None, PERCE),
    cote("T2b-ANG", "perçage oblique, angle 45°", 45, "ang", None, ["ang", "foret", "flu", "vib"]),
    cote("T2b-PD", "perçage oblique, diamètre", None, "lin", None, ["foret", "fl_x", "fr", "usure", "vib", "bav", "roul"]),
    cote("T2b-PP", "perçage oblique, position", None, "lin", None, PERCE + ["c", "ang"]),
    cote("T2b-PZ", "perçage oblique, profondeur", None, "lin", None, PERCE + ["ang"]),
    cote("G-COAX1", "coaxialité, même serrage (diamétral)", None, "diam", None, COMMUN + ["roul", "fl_t"]),
    cote("G-COAX2", "coaxialité après reprise (diamétral)", None, "diam", None, COMMUN + ["roul", "fl_t", "repr"]),
    cote("G-PERP", "perpendicularité face/axe", None, "lin", None, COMMUN + ["roul", "geo", "fl_x", "repr_z"]),
]
ATTENDUES = 22
U_BAS, U_HAUT = 10, 25  # incertitude élargie supposée : cible revue / quart de la largeur ±0,05

def verifier(cotes, termes):
    err = []
    if len(cotes) != ATTENDUES or len({c["id"] for c in cotes}) != len(cotes):
        err.append("liste des cotes incomplète ou dupliquée")
    for c in cotes:
        if not c["termes"]:
            err.append(f"{c['id']} : aucun terme")
        for k in set(c["termes"]) - set(termes):
            err.append(f"{c['id']} : terme {k} sans définition")
        for k in set(termes) - set(c["termes"]) - set(c["so"]):
            err.append(f"{c['id']} : terme {k} ni chiffré, ni inconnu, ni écarté")
        for k in set(c["termes"]) & set(termes):
            _, b, h, st, fam, cor = termes[k]
            if st == INCONNU:
                ok = b is None and h is None
            elif b == "th":
                ok = bool(c["alpha"]) and (c["nominal"] is not None or c["tol"] is None)
            else:
                ok = isinstance(b, (int, float)) and isinstance(h, (int, float)) and 0 <= b <= h
            if not ok or fam not in "PRU" or cor not in ("oui", "partiel", "non"):
                err.append(f"{c['id']} : terme {k} mal défini")
    return err

def valeurs(c, ids):
    """(bas, haut) des termes chiffrés et liste des inconnus. Un inconnu n'est jamais un zéro."""
    vals, inc = [], []
    for k in ids:
        _, b, h, st, _, _ = T[k]
        if st == INCONNU:
            inc.append(k)
        elif b == "th":
            if c["nominal"] is None:
                inc.append(k)
            else:
                v = c["alpha"] * c["nominal"] * 1000
                vals.append((v * 2, v * 10))
        else:
            f = 2 if c["typ"] == "diam" and k != "repr" else 1
            vals.append((b * f, h * f))
    return vals, inc

def sommes(vals):
    return tuple(f([v[i] for v in vals]) for i in (0, 1)
                 for f in (lambda x: math.hypot(*x), sum))  # quad bas, pire bas, quad haut, pire haut

def juger(vals, inc, tol):
    """FAIL : même la convention la plus favorable (quadratique, bas, U=10) dépasse."""
    if tol is None:
        return "BLOCKED"
    qb, _, _, ph = sommes(vals)
    if qb > tol - U_BAS:
        return "FAIL"
    if inc or ph > tol - U_HAUT:
        return "BLOCKED"
    return "PASS"

def evaluer(c, lecture=1):
    """lecture 1 : ±0,05 sur la cote ; lecture 2 : sur la position machine (diamètre : ±0,10).
    Pour une cote sans tolérance, 'si' est le verdict hypothétique, pas le verdict officiel."""
    tol = 50 * (2 if lecture == 2 and c["typ"] == "diam" else 1) if c["typ"] != "ang" else None
    if c["typ"] == "ang":
        vals, inc, plancher, nc = [], list(c["termes"]), [], ["résidu de correction"]
        v2 = []
    else:
        vals, inc = valeurs(c, c["termes"])
        # avec passe, cas le plus favorable : seuls les termes non corrigeables restent
        plancher, nc = valeurs(c, [k for k in c["termes"] if T[k][5] == "non"])
        # sensibilité : aucun crédit aux termes partiellement corrigeables
        v2, _ = valeurs(c, [k for k in c["termes"] if T[k][5] != "oui"])
    mesure = [(U_BAS, U_HAUT)]           # la correction ne vaut pas mieux que la mesure
    sans = juger(vals, inc, tol) if tol else "BLOCKED"
    avec = juger(plancher + mesure, nc + ["résidu de correction"], tol) if tol else "BLOCKED"
    return dict(inc=inc, s=sommes(vals) if vals else None, s2=sommes(v2 + mesure),
                s3=sommes(plancher + mesure), sans=sans, avec=avec)

def main(argv):
    err = verifier(COTES, T)
    if err:
        print("TABLE INCOMPLETE", *err, sep="\n")
        return 2
    print("Termes (µm, machine) : bas-haut, statut, famille, correction")
    for k, (n, b, h, st, fam, cor) in T.items():
        print(f"  {k:7} {n} : {b}-{h} ; {st} ; {fam} ; {cor}")
    print("\n| Cote | ±tol | Quad. bas-haut | Pire cas bas-haut | Passe : plancher quad. / sans crédit partiel | Inconnus | Si ±0,05, L1 sans/avec | L2 sans/avec | Verdict |")
    print("|---|---|---|---|---|---|---|---|---|")
    verdicts = []
    for c in COTES:
        r, r2 = evaluer(c), evaluer(c, 2)
        fixee = c["tol"] is not None
        v = f"sans : {r['sans']} ; avec : {r['avec']}" if fixee else "BLOCKED (tolérance non fixée)"
        verdicts.append(r["avec"] if fixee else "BLOCKED")
        tol = "non fixée" if not fixee else ("50 (L2 100)" if c["typ"] == "diam" else "50")
        if r["s"]:
            qb, pb, qh, ph = r["s"]
            q, p = f"≥{qb:.0f} à {qh:.0f}", f"≥{pb:.0f} à {ph:.0f}"
            a = f"≥{r['s3'][0]:.0f} / ≥{r['s2'][0]:.0f}"
        else:
            q = p = a = "non calculable"
        print(f"| {c['id']} {c['nom']} | {tol} | {q} | {p} | {a} | {', '.join(r['inc'])} | {r['sans']}/{r['avec']} | {r2['sans']}/{r2['avec']} | {v} |")
    print("\nSous-totaux pire cas des termes chiffrés par famille (bas-haut, µm ; P/R/U) :")
    for c in COTES:
        if c["typ"] == "ang":
            continue
        out = []
        for fam in "PRU":
            vals, inc = valeurs(c, [k for k in c["termes"] if T[k][4] == fam])
            s = f"{fam} {sum(v[0] for v in vals):.0f}-{sum(v[1] for v in vals):.0f}" if vals else f"{fam} -"
            out.append(s + (f" (+{len(inc)} inconnu)" if inc else ""))
        print(f"  {c['id']:8} " + " ; ".join(out))
    print("\nTermes écartés (raison) : option --ecartes")
    for c in COTES if "--ecartes" in argv else []:
        print(f"  {c['id']:8} " + " ; ".join(f"{k}: {v}" for k, v in c["so"].items()))
    return 1 if "--strict" in argv and any(v != "PASS" for v in verdicts) else 0

def autotest():
    """Défauts injectés : chacun doit être détecté."""
    c = dict(COTES[0], termes=[k for k in COTES[0]["termes"] if k != "roul"])
    assert verifier([c] + COTES[1:], T)                          # terme oublié
    assert verifier([dict(COTES[0], termes=[])] + COTES[1:], T)  # cote sans terme
    assert verifier(COTES[1:], T)                                # cote retirée
    assert verifier(COTES, dict(T, vis=("x", None, None, "H", "R", "non")))  # valeur absente
    assert verifier(COTES, dict(T, flu=("x", 0, 0, INCONNU, "R", "non")))    # inconnu mis à zéro
    assert juger([(0, 0)], ["flu"], 50) == "BLOCKED"             # inconnu : jamais PASS
    assert juger([(1, 2)], [], 50) == "PASS" and juger([(60, 60)], [], 50) == "FAIL"
    print("autotest : PASS")

if __name__ == "__main__":
    if "--autotest" in sys.argv:
        autotest()
    else:
        sys.exit(main(sys.argv[1:]))
