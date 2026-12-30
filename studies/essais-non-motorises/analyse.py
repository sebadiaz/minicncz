#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Lit une fiche de mesure, applique le critere fixe dans studies/modules/README.md, rend PASS / FAIL / INDETERMINE / NOT RUN.
    python3 -B analyse.py                    toutes les fiches de fiches/ (code 0 si elles sont lisibles, 4 sinon)
    python3 -B analyse.py fiches/GT-T2.csv   une fiche : code 0 PASS, 1 FAIL, 2 INDETERMINE, 3 NOT RUN, 4 fiche illisible
    python3 -B analyse.py --autotest         donnees SYNTHETIQUES seulement, jamais ecrites dans fiches/
    python3 -B analyse.py --fiches           recree les fiches vides ; refuse d'ecraser une fiche qui contient une lecture
Python seul, sans module a installer. Regle : v + W <= seuil -> PASS ; v - W > seuil -> FAIL ; sinon INDETERMINE.
W = U (incertitude de mesure, k = 2) + t95.s/racine(n) quand v est une moyenne. U > seuil/4 -> INDETERMINE d'office."""
import csv
import io
import math
import statistics as st
import sys
import tempfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
G0 = 9.81
COL = ("essai,date,operateur,revision_montage,instrument,etalonnage,emt_um,temperature_C,chaine,phase,serie,numero,etape,sens,"
       "charge_N_prevue,masse_pesee_g,reference_um,lecture_um,remarque").split(",")
OBLIGATOIRES = ("date", "operateur", "revision_montage", "instrument", "etalonnage", "emt_um", "temperature_C")
CLE = ("chaine", "phase", "serie", "numero", "etape")
T95 = (6.314, 2.920, 2.353, 2.132, 2.015, 1.943, 1.895, 1.860, 1.833, 1.812, 1.796, 1.782, 1.771, 1.761, 1.753, 1.746, 1.740,
       1.734, 1.729)                         # unilateral 95 %, 1 a 19 degres de liberte ; au-dela : derniere valeur, prudent
N_CYCLES, N_BLANC, ECART_T = 10, 5, 2.0      # justification : dimensionnement.py ; ecart de temperature admis dans une serie, K
MINUTES = (1, 10, 60, 240, 480, 1440)
C_T2, C_T1, C_PP = (0, 18, 36, 0, -18, -36, 0), (0, 10, 30, 50, 0, -10, -30, -50, 0), (0, 5, 0, -5, 0)
MONTEE = (0, 5, 10, 15, 20, 25, 30, 35, 36, 40, 45, 50, 55, 60)     # 36 N ajoute : un pas de 5 N seul ne le voit pas


# ------------------------------------------------------------------ plan des fiches
def cycles(ch, phase, serie, n, charges):
    return [(ch, phase, serie, i+1, k, q) for i in range(n) for k, q in enumerate(charges)]


def rapport(ch):                             # etape 0 sans cale, etape 1 avec cale ; l'epaisseur va dans reference_um
    return [(ch, "rapport", "cale", i+1, k, 0) for i in range(5) for k in (0, 1)]


def poses(ch, phase, serie, n, etapes=(0,)):
    return [(ch, phase, serie, i+1, k, 0) for i in range(n) for k in etapes]


def plan(essai):
    """Lignes (chaine, phase, serie, numero, etape, charge en N)."""
    L = "levier"
    if essai == "GT-T2":
        p = rapport(L)+cycles(L, "blanc", "blanc", N_BLANC, C_T2)
        p += [(L, "jeu_simple", f"pos{a}", b+1, k, q) for a in (1, 2, 3) for b in range(4) for k, q in enumerate((10, -10))]
        p += cycles(L, "cycle", "V2", N_CYCLES, C_T2)
        return p+[(L, "montee", f"V2{s}", i, k, q*(1 if s == "+" else -1)) for i in (1, 2, 3) for s in "+-" for k, q in enumerate(MONTEE)]
    if essai in ("GT-T1", "PP-T1"):
        c, s = (C_T1, "transverse") if essai == "GT-T1" else (C_PP, "PB1")
        p = rapport(L)+cycles(L, "blanc", "blanc", N_BLANC, c)+cycles(L, "cycle", s, N_CYCLES, c)
        return p+(cycles(L, "cycle20", s, 3, (0, 20, 0, -20, 0)) if essai == "PP-T1" else [])
    if essai == "GT-T4-T5":
        B = "bras400"
        p = rapport(L)+poses(L, "blanc", "relecture", 10)+poses(L, "serrage", "vide", 10, (0, 1))
        for a in (0, 45, 90):
            p += poses(L, "goupille", f"angle{a}", 10)
        p += rapport(B)+[(B, "blanc", "derive", 1, m, 0) for m in MINUTES]
        return p+[(B, "derive", s, i, m, q) for s, q in (("Bo", 22.5), ("Bp", 32.5)) for i in (1, 2, 3) for m in MINUTES]
    if essai == "E1":
        p = []
        for a in "XYZ":                      # le levier est deplace a chaque axe : rapport et relecture refaits
            p += rapport(L+a)+poses(L+a, "blanc", "relecture", 10)+poses(L+a, "pose", "TPO-1", 20)
        return p
    raise KeyError(essai)


ESSAIS = ("GT-T2", "GT-T1", "GT-T4-T5", "E1", "PP-T1")


def fiche_vide(essai):
    r = []
    for ch, ph, s, n, k, q in plan(essai):
        r.append({**dict.fromkeys(COL, ""), "essai": essai, "chaine": ch, "phase": ph, "serie": s, "numero": str(n), "etape": str(k),
                  "sens": "+" if q > 0 else "-" if q < 0 else "0", "charge_N_prevue": f"{q:g}"})
    return r


def ecrire(chemin, lignes):
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COL, lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


# ------------------------------------------------------------------ lecture
class Illisible(Exception):
    pass


def nombre(x):
    v = float(x.strip().replace(",", "."))
    if not math.isfinite(v):
        raise ValueError(x)
    return v


def lire(chemin):
    with open(chemin, newline="", encoding="utf-8-sig") as f:
        texte = f.read()
    sep = ";" if texte.split("\n", 1)[0].count(";") > 5 else ","       # tableur francais
    r = csv.DictReader(io.StringIO(texte), delimiter=sep)
    if r.fieldnames != COL:
        raise Illisible("en-tetes differents du modele")
    lignes = list(r)
    if not lignes:
        raise Illisible("plan de mesure absent")
    if any(None in l or None in l.values() for l in lignes):
        raise Illisible("nombre de colonnes variable")
    e = {l["essai"] for l in lignes}
    if len(e) != 1 or not e <= set(ESSAIS):
        raise Illisible(f"essai inconnu ou melange : {sorted(e)}")
    return e.pop(), lignes


class Fiche:
    """Valeurs brutes indexees ; defauts : liste de ce qui manque ou ne se lit pas (jamais ignore en silence)."""

    def __init__(s, essai, lignes):
        s.essai, s.x, s.f, s.ref, s.t, s.defauts, vus, s.emt = essai, {}, {}, {}, {}, [], set(), {}
        remplies = [l for l in lignes if l["lecture_um"].strip()]
        s.vide = not remplies
        syn = ["SYNTHETIQUE" in l["remarque"].upper() for l in remplies]
        s.synthetique = any(syn)
        if s.synthetique and not all(syn):
            raise Illisible("donnees synthetiques et reelles melangees")
        prevu = {p[:5]: p[5] for p in plan(essai)}
        for l in lignes:
            try:
                c = (l["chaine"], l["phase"], l["serie"], int(l["numero"]), int(l["etape"]))
            except ValueError:
                raise Illisible("numero ou etape non entier") from None
            if c in vus:
                raise Illisible(f"ligne en double {c}")
            vus.add(c)
            if not l["lecture_um"].strip():
                continue
            q = prevu.get(c, prevu.get(c[:3]+(1, c[4])))     # numeros supplementaires admis (prolongation)
            if q is None:
                raise Illisible(f"ligne hors plan {c}")
            manque = [k for k in OBLIGATOIRES if not l[k].strip()]
            try:
                x, emt, t = nombre(l["lecture_um"]), nombre(l["emt_um"] or "nan"), nombre(l["temperature_C"] or "nan")
                f = 0.0
                if not q and l["masse_pesee_g"].strip() and nombre(l["masse_pesee_g"]):
                    raise ValueError                          # masse sur une ligne a charge nulle
                if q:
                    f = math.copysign(nombre(l["masse_pesee_g"] or "nan")*G0/1000, q)
                    if abs(f-q) > max(.02*abs(q), .1):
                        s.defauts.append(f"{c} : charge {f:.2f} N au lieu de {q:g}")
                        continue
                if c[1] == "rapport" and c[4] == 1:
                    s.ref[c] = nombre(l["reference_um"] or "nan")
                if emt <= 0:
                    raise ValueError
            except ValueError:
                s.defauts.append(f"{c} : valeur absente ou illisible {manque}")
                continue
            if manque:
                s.defauts.append(f"{c} : champs vides {manque}")
                continue
            s.x[c], s.f[c] = x, f
            s.emt[c[0]] = max(emt, s.emt.get(c[0], 0))
            s.t.setdefault(c[:4] if "derive" in c[1:3] else c[:3], []).append(t)
        s.defauts += [f"{c} : lecture absente" for c in prevu if c not in s.x and not any(str(c) in d for d in s.defauts)]
        s.defauts += [f"{k} : temperature varie de {max(v)-min(v):.1f} K (> {ECART_T:g})" for k, v in s.t.items() if max(v)-min(v) > ECART_T]

    def serie(s, ch, phase, serie):
        """{numero: {etape: (lecture, force)}} limitee aux numeros complets selon le plan."""
        att = {p[4] for p in plan(s.essai) if p[:3] == (ch, phase, serie)}
        d = {}
        for c, x in s.x.items():
            if c[:3] == (ch, phase, serie):
                d.setdefault(c[3], {})[c[4]] = (x, s.f[c])
        return {n: e for n, e in sorted(d.items()) if set(e) == att}

    def amplification(s, ch):
        """(rapport lecture / deplacement, incertitude type relative), d'apres les cales."""
        r = []
        for n, e in s.serie(ch, "rapport", "cale").items():
            ref = s.ref.get((ch, "rapport", "cale", n, 1), 0)
            if ref > 0:
                r.append(((e[1][0]-e[0][0])/ref, ref))
        if len(r) < 5:
            return None
        a = st.mean(x for x, _ in r)
        if a < .5:
            return None
        cale = 2.0/math.sqrt(3)/min(x for _, x in r)          # H : epaisseur de cale connue a +/- 2 um
        return a, math.hypot(st.stdev([x for x, _ in r])/math.sqrt(len(r))/a, cale)


# ------------------------------------------------------------------ grandeurs par cycle (um a la lecture)
def hysteresis(e):
    """Zero apres charge + moins moyenne des zeros encadrants apres charge - : elimine une derive lineaire."""
    n = len(e)-1
    return e[n//2][0]-(e[0][0]+e[n][0])/2


def crete(e, nominal):
    """Ecart entre +nominal et -nominal, ramene a la charge nominale."""
    n = len(e)-1
    p, m = e[n//2-1], e[n-1]
    return (p[0]-m[0])*2*nominal/(p[1]-m[1]) if p[1] != m[1] else math.nan


def crete_blanc(e, nominal):
    n = len(e)-1
    return e[n//2-1][0]-e[n-1][0]


def jeu_extrapole(e):
    """GT-T1 : droites 30-50 N de chaque branche prolongees a zero ; leur ecart est le jeu, meme si le poids recentre au repos."""
    a = lambda i, j: e[i][0]-abs(e[i][1])*(e[j][0]-e[i][0])/(abs(e[j][1])-abs(e[i][1]))
    return a(2, 3)-a(6, 7)


# ------------------------------------------------------------------ decision
def verdict(v, W, U, S, complet, peut_echouer_incomplet):
    """complet : toutes les mesures prevues. Une etendue ou un saut ne peut que croitre avec plus de mesures."""
    if v is None or U is None:
        return "INDETERMINE"
    if v-W > S and (complet or peut_echouer_incomplet):
        return "FAIL"
    if not complet or U > S/4:
        return "INDETERMINE"
    return "PASS" if v+W <= S else "FAIL" if v-W > S else "INDETERMINE"


class Critere:
    def __init__(s, nom, v, W, U, S, n, attendu, monotone=False):
        s.nom, s.v, s.W, s.U, s.S, s.n, s.attendu = nom, v, W, U, S, n, attendu
        s.verdict = verdict(v, W, U, S, n >= attendu, monotone)
        s.motif = ("donnees insuffisantes" if v is None or U is None or n < attendu else
                   "mesure insuffisante (U > seuil/4)" if U > S/4 else "zone grise") if s.verdict == "INDETERMINE" else ""

    def texte(s):
        f = lambda x: "  -  " if x is None else f"{x:5.1f}"
        return (f"   {s.verdict:12s}{s.nom:52s} v {f(s.v)}  W {f(s.W)}  U {f(s.U)}  seuil {s.S:4.1f} um  n {s.n}/{s.attendu}"
                + (f"  [{s.motif}]" if s.motif else ""))


def incertitude(F, ch, v, blanc, facteur=1.0):
    a = F.amplification(ch)
    if a is None or blanc is None or v is None:
        return None
    return 2*math.sqrt((facteur*F.emt[ch]/a[0])**2/3+(a[1]*v)**2+blanc**2)


def sur_cycles(F, ch, serie, nom, S, stat, stat_b=None, facteur=1.0):
    a, d, b = F.amplification(ch), F.serie(ch, "cycle", serie), F.serie(ch, "blanc", "blanc")
    v = W = U = None
    if a and len(d) >= 2 and len(b) >= N_BLANC:
        h = [facteur*stat(e)/a[0] for e in d.values()]
        hb = [facteur*(stat_b or stat)(e)/a[0] for e in b.values()]
        v = abs(st.mean(h))
        U = incertitude(F, ch, v, math.hypot(st.mean(hb), st.stdev(hb)/math.sqrt(len(hb))), facteur)
        W = U+T95[min(len(h)-2, 18)]*st.stdev(h)/math.sqrt(len(h))
    return Critere(nom, v, W, U, S, len(d), N_CYCLES)


def etendue(F, ch, phase, serie, nom, S, n):
    """Pose : une lecture ; serrage : lecture apres moins lecture avant (deux fois plus de lectures dans l'etendue)."""
    a, d, b = F.amplification(ch), F.serie(ch, phase, serie), F.serie(ch, "blanc", "relecture")
    v = U = None
    if a and len(d) >= 2 and len(b) >= 10:
        x = [(e[1][0]-e[0][0] if 1 in e else e[0][0])/a[0] for e in d.values()]
        v = max(x)-min(x)
        lectures = 4 if phase == "serrage" else 2
        U = incertitude(F, ch, v, math.sqrt(lectures)*st.stdev(e[0][0]/a[0] for e in b.values()))
    return Critere(nom, v, U, U, S, len(d), n, True)


def analyser(F):
    """(criteres, informations)."""
    c, info, L = [], [], "levier"
    a = F.amplification(L)
    if F.essai == "GT-T2":
        c.append(sur_cycles(F, L, "V2", "hysteresis a zero, cycles +/-36 N", 10, hysteresis))
        b, v, U, prem, n = F.serie(L, "blanc", "blanc"), None, None, None, 0
        # montees : une montee interrompue apres un saut garde sa valeur de preuve ; elle compte comme incomplete
        for s, signe in (("V2+", 1), ("V2-", -1)):
            for i in (1, 2, 3):
                e = {k: (F.x[(L, "montee", s, i, k)], abs(F.f[(L, "montee", s, i, k)])) for k in range(len(MONTEE)) if (L, "montee", s, i, k) in F.x}
                n += set(range(9)) <= set(e)
                for k in range(1, len(MONTEE)):
                    if a and k in e and k-1 in e:
                        pas = signe*(e[k][0]-e[k-1][0])/a[0]
                        if k <= 8:
                            v = max(pas, v or 0.0)
                        if pas > 10:
                            prem = min(prem or 99, e[k][1])
        if v is not None and len(b) >= N_BLANC:
            hb = [hysteresis(e)/a[0] for e in b.values()]
            U = incertitude(F, L, v, math.hypot(st.mean(hb), math.sqrt(2)*st.stdev(hb)))
        c.append(Critere("plus grand saut entre deux paliers jusqu'a 36 N", v, U, U, 10, n, 6, True))
        info.append("premier saut > 10 um vu a "+(f"{prem:.0f} N" if prem else "aucune charge lue"))
        j = [abs(e[0][0]-e[1][0])/a[0] for p in (1, 2, 3) for e in F.serie(L, "jeu_simple", f"pos{p}").values()] if a else []
        if j:
            info.append(f"ecrou simple, jeu axial total : {min(j):.0f} a {max(j):.0f} um sur {len(j)} positions (information)")
    elif F.essai == "GT-T1":
        c.append(sur_cycles(F, L, "transverse", "ecart au retour a zero, crete a crete", 10, hysteresis))
        c.append(sur_cycles(F, L, "transverse", "ecart +50/-50 N (25 um = 4 N/um)", 25, lambda e: crete(e, 50), lambda e: crete_blanc(e, 50)))
        j = sur_cycles(F, L, "transverse", "jeu extrapole a charge nulle (garde-fou)", 10, jeu_extrapole, hysteresis)
        if j.verdict == "FAIL":              # garde-fou, pas un critere de la matrice : il interdit PASS sans prononcer FAIL
            j.verdict, j.motif = "INDETERMINE", "jeu cache par le poids : retour a zero non probant"
        c.append(j)
    elif F.essai == "PP-T1":
        c.append(sur_cycles(F, L, "PB1", "fleche sous 5 N, demi-ecart +5/-5 N", 5, lambda e: crete(e, 5), lambda e: crete_blanc(e, 5), .5))
        d = F.serie(L, "cycle20", "PB1")
        if d and c[0].v:
            v20 = abs(st.mean(crete(e, 20) for e in d.values()))/2/a[0]
            info.append(f"rapport 20 N / 5 N : {v20/c[0].v:.2f}, attendu 3,5 a 4,5 ; information : U du rapport trop grande pour decider")
    elif F.essai == "GT-T4-T5":
        c.append(etendue(F, L, "serrage", "vide", "decalage au serrage, etendue sur 10", 10, 10))
        c += [etendue(F, L, "goupille", f"angle{x}", f"goupille a {x} deg, etendue sur 10 poses", 10, 10) for x in (0, 45, 90)]
        d = [(e[1][0]-e[0][0])/a[0] for e in F.serie(L, "serrage", "vide").values()] if a else []
        if d:
            info.append(f"decalage moyen au serrage {st.mean(d):+.1f} um (information : a corriger ou re-mesurer)")
        B = "bras400"
        ab, bl = F.amplification(B), F.serie(B, "blanc", "derive")
        ecart = lambda e: max(abs(x[0]-e[1][0]) for x in e.values())/ab[0]
        for s in ("Bo", "Bp"):
            r = F.serie(B, "derive", s)
            v = max(ecart(e) for e in r.values()) if r and ab else None
            U = incertitude(F, B, v, ecart(bl[1])) if bl and ab else None
            c.append(Critere(f"glissement en 24 h, couple de {s}, pire essai", v, U, U, 5, len(r), 3, True))
    elif F.essai == "E1":
        c += [etendue(F, L+x, "pose", "TPO-1", f"repose axe {x}, etendue sur 20 poses", 20, 20) for x in "XYZ"]
    return c, info


def conclure(F):
    if F.vide:
        return "NOT RUN", [], []
    c, info = analyser(F)
    v = [x.verdict for x in c]
    if "FAIL" in v:
        g = "FAIL"
    elif "INDETERMINE" in v or F.defauts:    # toute donnee manquante interdit PASS
        g = "INDETERMINE"
    else:
        g = "PASS"
    return g, c, info


def rapport_fiche(chemin):
    essai, lignes = lire(chemin)
    F = Fiche(essai, lignes)
    g, c, info = conclure(F)
    print(f"{essai} : {g}" + (" [DONNEES SYNTHETIQUES : aucune valeur de preuve]" if F.synthetique else ""))
    for x in c:
        print(x.texte())
    for i in info:
        print("   info        "+i)
    if not F.vide and F.defauts:
        print(f"   {len(F.defauts)} defaut(s) de fiche ; premiers : "+" | ".join(F.defauts[:3]))
    return g


# ------------------------------------------------------------------ autotest, donnees synthetiques
def synthese(essai, hyst=1.0, souplesse=.05, jeu=0.0, sigma=.3, saut_a=None, derive=1.0, dispersion=1.0, souffle=.2, amp=5.0, emt=2.0):
    """Remplit le plan par un modele connu. SYNTHETIQUE. hyst, jeu, derive, dispersion en um ; souplesse en um/N."""
    import random
    al = random.Random(20261230)
    r, dernier, pose = fiche_vide(essai), 0, {}
    for l in r:
        q, ph, k = float(l["charge_N_prevue"]), l["phase"], int(l["etape"])
        cle = (l["chaine"], ph, l["serie"], l["numero"])
        y = al.gauss(0, souffle)
        if ph == "rapport":
            l["reference_um"] = "100" if k else ""
            y = 100.0*k+al.gauss(0, .1)
        elif ph in ("cycle", "cycle20", "montee", "jeu_simple"):
            dernier = q or dernier
            s = (dernier > 0)-(dernier < 0)
            y += souplesse*q+s*hyst/2+(jeu/2*((q > 0)-(q < 0)) if abs(q) > 2 else 0)+al.gauss(0, sigma)
            y += 150*((q > 0)-(q < 0)) if ph == "jeu_simple" or (saut_a and abs(q) > saut_a) else 0
        elif ph == "derive":
            y += derive*math.log(k+1)/math.log(1441)
        elif ph in ("pose", "goupille") or (ph == "serrage" and k == 1):
            y += pose.setdefault(cle, al.gauss(0, dispersion))
        l.update(date="2026-01-01", operateur="autotest", revision_montage="r0", instrument="fictif", etalonnage="fictif", emt_um=str(emt),
                 temperature_C="20", masse_pesee_g=f"{abs(q)*1000/G0:.1f}" if q else "", lecture_um=f"{y*amp:.2f}", remarque="SYNTHETIQUE")
    return r


def autotest():
    def essaie(essai, retouche=None, **k):
        l = synthese(essai, **k)
        if retouche:
            retouche(l)
        with tempfile.TemporaryDirectory() as d:
            ecrire(Path(d)/"x.csv", l)
            e, l2 = lire(Path(d)/"x.csv")
        F = Fiche(e, l2)
        assert F.vide or F.synthetique
        return conclure(F)
    def attend(v, essai, retouche=None, **k):
        g, c, _ = essaie(essai, retouche, **k)
        assert g == v, (essai, k, g, [x.texte() for x in c])
    def efface(phase, champ="lecture_um", nombre_lignes=1):
        def f(l):
            for x in [x for x in l if x["phase"] == phase][:nombre_lignes]:
                x[champ] = ""
        return f
    def change(champ, valeur, phase=None):
        def f(l):
            next(x for x in l if phase in (None, x["phase"]))[champ] = valeur
        return f
    def masse_fausse(l):
        next(x for x in l if x["phase"] == "cycle" and x["masse_pesee_g"])["masse_pesee_g"] = "100"
    bons = {"GT-T2": {}, "GT-T1": dict(souplesse=.1), "PP-T1": dict(souplesse=.4), "GT-T4-T5": {}, "E1": dict(dispersion=2.0)}
    mauvais = {"GT-T2": [dict(hyst=20), dict(saut_a=24)], "GT-T1": [dict(hyst=20), dict(souplesse=.4)], "PP-T1": [dict(souplesse=1.6)],
               "GT-T4-T5": [dict(derive=9), dict(dispersion=8)], "E1": [dict(dispersion=12)]}
    gris = {"GT-T2": dict(hyst=9.8), "GT-T1": dict(hyst=9.8), "PP-T1": dict(souplesse=.98), "GT-T4-T5": dict(derive=4.9)}
    phase = {"GT-T2": "cycle", "GT-T1": "cycle", "PP-T1": "cycle", "GT-T4-T5": "goupille", "E1": "pose"}
    for e in ESSAIS:
        attend("PASS", e, **bons[e])
        for m in mauvais[e]:
            attend("FAIL", e, **m)
        if e in gris:
            attend("INDETERMINE", e, **{**bons[e], **gris[e]})
        attend("INDETERMINE", e, efface(phase[e]), **bons[e])                       # une lecture manquante
        attend("INDETERMINE", e, efface(phase[e], "etalonnage"), **bons[e])         # instrument sans etalonnage
        attend("INDETERMINE", e, efface("rapport"), **bons[e])                      # amplification non prouvee
        attend("INDETERMINE", e, efface("blanc"), **bons[e])                        # pas d'essai a blanc complet
        attend("INDETERMINE", e, change("temperature_C", "25", phase[e]), **bons[e])
        attend("INDETERMINE", e, **{**bons[e], "amp": 1.0, "emt": 30.0})            # instrument trop grossier : jamais PASS
        attend("NOT RUN", e, lambda l: [x.update(lecture_um="") for x in l])
        assert conclure(Fiche(e, fiche_vide(e)))[0] == "NOT RUN"
    attend("INDETERMINE", "GT-T1", jeu=15, souplesse=.05, hyst=0)                    # jeu referme par le poids : retour nul, pas PASS
    attend("INDETERMINE", "GT-T2", emt=12)                                          # v + W tient, mais U > seuil/4
    def prolonge(l):
        l += [{**x, "numero": str(int(x["numero"])+10)} for x in l if x["phase"] == "cycle"]
    attend("PASS", "GT-T2", prolonge)                                               # prolongation a 20 cycles admise
    attend("PASS", "GT-T2", saut_a=38)                                              # un saut apres 36 N est admis
    attend("INDETERMINE", "GT-T2", masse_fausse)          # mauvaise masse
    attend("INDETERMINE", "GT-T2", change("masse_pesee_g", "500", "cycle"))          # masse sur une ligne a charge nulle
    attend("FAIL", "E1", efface("pose"), dispersion=12)                             # l'etendue ne peut que croitre
    attend("INDETERMINE", "GT-T1", efface("cycle"), hyst=20)                        # une moyenne incomplete ne conclut pas
    for retouche in (change("remarque", ""), change("essai", "autre"), change("numero", "x"), change("phase", "inconnue"),
                     lambda l: l.append(dict(l[0]))):
        try:
            essaie("GT-T2", retouche)
        except Illisible:
            continue
        raise AssertionError("fiche incoherente acceptee")
    assert abs(hysteresis({0: (0, 0), 1: (9, 5), 2: (2+3, 0), 3: (0, -5), 4: (4, 0)})-3) < 1e-9    # derive lineaire eliminee
    print("autotest analyse : PASS (donnees SYNTHETIQUES : cas bons, mauvais, gris, manquants, vides, incoherents)")


def main(a):
    if "--autotest" in a:
        autotest()
        return 0
    if "--fiches" in a:
        for e in ESSAIS:
            p = ICI/"fiches"/f"{e}.csv"
            if p.exists() and any(l["lecture_um"].strip() for l in csv.DictReader(p.open(newline="", encoding="utf-8-sig"))):
                print(f"{p.name} contient des lectures : non ecrasee")
                return 4
        for e in ESSAIS:
            ecrire(ICI/"fiches"/f"{e}.csv", fiche_vide(e))
        return 0
    codes = []
    for p in a or [ICI/"fiches"/f"{e}.csv" for e in ESSAIS]:
        try:
            codes.append({"PASS": 0, "FAIL": 1, "INDETERMINE": 2, "NOT RUN": 3}[rapport_fiche(p)])
        except (Illisible, OSError, UnicodeDecodeError) as x:
            print(f"{p} : fiche illisible ({x})")
            codes.append(4)
    return codes[0] if len(a) == 1 else 4 if 4 in codes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
