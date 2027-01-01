# SPDX-License-Identifier: GPL-3.0-only
"""Dépouillement du banc réducteur : raideur en torsion, jeu et hystérésis, à partir d'un CSV de mesures.
python3 depouillement.py mesures.csv [rayon_charge_m rayon_mesure_mm]
Colonnes : cycle, masse_kg (totale accrochée), cote (+1/-1, 0 si rien), comparateur_mm, entree_mm (témoin du blocage, à 100 mm).
Refuse (code 1) toute série incomplète ou incohérente : un résultat douteux n'est pas un résultat."""
import csv
import math
import sys

G = 9.81
R_CHARGE, R_MESURE = 0.300, 250.0      # m et mm ; valeurs nominales, passer les valeurs MESURÉES en arguments
T_MAX, T1 = 40.0, 29.0                 # N.m ; T1 : seuil fabricant taille 32 (extrait, non vérifié)
MASSES = [1.70, 3.40, 6.80, 9.00, 13.60]
CYCLES = 3
DERIVE_MM, ENTREE_MM, DISPERSION_PCT, DISPERSION_JEU = .010, .050, 15, .15
# attendu : 0, montée +, descente, 0, montée -, descente, 0
SEQUENCE = [0.0]+[s*m for s in (1, -1) for m in MASSES+MASSES[::-1][1:]+[0.0]]
# premier mode côté pièce, brut de 200 (module A, éléments finis) : kN.m/rad par côté -> Hz
MODES_1 = [(33.5, 32.7), (67, 42.2)]
MODES_2 = [(33.5, 42.6), (67, 52.3), (130, 60.1)]


def lire(chemin, r_charge=R_CHARGE):
    out = []
    with open(chemin, newline="") as h:
        for r in csv.DictReader(h):
            m, cote = float(r["masse_kg"]), int(r["cote"])
            if cote not in (-1, 0, 1) or m < 0 or (cote == 0) != (m == 0):
                raise ValueError("ligne incohérente : masse %s, côté %s" % (m, cote))
            out.append(dict(cycle=int(r["cycle"]), m=m*cote, T=m*cote*G*r_charge,
                            y=float(r["comparateur_mm"]), e=float(r["entree_mm"])))
    return out


def pente(pts):
    n = len(pts)
    mx, my = sum(p[0] for p in pts)/n, sum(p[1] for p in pts)/n
    sxx = sum((p[0]-mx)**2 for p in pts)
    a = sum((p[0]-mx)*(p[1]-my) for p in pts)/sxx
    return a, my-a*mx


def analyser(lignes, r_mesure=R_MESURE):
    if not lignes or not all(math.isfinite(p[c]) for p in lignes for c in ("m", "T", "y", "e")):
        raise ValueError("fichier vide ou valeurs non numériques")
    cycles = sorted({p["cycle"] for p in lignes})
    if len(cycles) < CYCLES:
        raise ValueError("moins de %d cycles" % CYCLES)
    if max(abs(p["e"]) for p in lignes) > ENTREE_MM:
        raise ValueError("le blocage d'entrée a bougé de plus de %.2f mm à 100 mm" % ENTREE_MM)
    res, zeros = [], []
    for c in cycles:
        cyc = [p for p in lignes if p["cycle"] == c]
        if len(cyc) != len(SEQUENCE) or any(abs(p["m"]-w) > .15 or (w == 0) != (p["m"] == 0) for p, w in zip(cyc, SEQUENCE)):
            raise ValueError("cycle %d : la suite des charges n'est pas celle du protocole (%d lignes attendues)" % (c, len(SEQUENCE)))
        n = len(MASSES)*2                                      # indice du zéro entre les deux sens
        zeros.append((cyc[0]["y"], cyc[n]["y"], cyc[-1]["y"]))
        if abs(cyc[-1]["y"]-cyc[0]["y"]) > DERIVE_MM:          # même état (retour du côté -) : doit revenir au même point
            raise ValueError("cycle %d : le zéro final ne revient pas au zéro initial : glissement" % c)
        k, b, hyst = {}, {}, []
        for s in (1, -1):
            pts = [(p["T"]*s, p["y"]*s) for p in cyc if 4.5 <= p["T"]*s <= T1*1.05]
            a, b[s] = pente(pts)                               # montée et descente ensemble : le frottement se compense
            if a <= 0:
                raise ValueError("cycle %d : le comparateur ne suit pas la charge (signe ou montage)" % c)
            k[s] = r_mesure/a/1000                             # kN.m/rad
            branche = [p for p in cyc if p["m"]*s > 0]
            for i in range(len(MASSES)-1):
                hyst.append(abs(branche[-1-i]["y"]-branche[i]["y"]))
        arcmin = lambda mm: mm/r_mesure*180/math.pi*60
        jeu = arcmin(b[1]+b[-1])                               # écart des deux droites extrapolées à couple nul
        if jeu < -.15:
            raise ValueError("cycle %d : jeu négatif (%.2f') : glissement ou zéro modifié" % (c, jeu))
        res.append(dict(cycle=c, k_plus=k[1], k_moins=k[-1], jeu_arcmin=max(jeu, 0.0),
                        hysteresis_arcmin=arcmin(max(hyst))))
    z = [v for t in zeros for v in t]
    if len(set(z)) == 1 and max(x["hysteresis_arcmin"] for x in res) > 0:
        raise ValueError("tous les zéros sont identiques malgré une hystérésis : comparateur remis à zéro en cours d'essai ?")
    for i in range(3):                                         # même zéro (initial, médian, final) d'un cycle à l'autre
        if max(t[i] for t in zeros)-min(t[i] for t in zeros) > DERIVE_MM:
            raise ValueError("les zéros dérivent d'un cycle à l'autre : glissement")
    jeux = [x["jeu_arcmin"] for x in res]
    if max(jeux)-min(jeux) > DISPERSION_JEU:
        raise ValueError("jeu dispersé de %.2f' entre cycles : montage à revoir" % (max(jeux)-min(jeux)))
    k = [x[n] for x in res for n in ("k_plus", "k_moins")]
    disp = 100*(max(k)-min(k))/(sum(k)/len(k))
    if disp > DISPERSION_PCT:
        raise ValueError("raideurs dispersées de %.0f %% : montage à revoir" % disp)
    return dict(cycles=res, k_min=min(k), k_moyen=sum(k)/len(k), dispersion_k_pct=disp,
                jeu_max_arcmin=max(x["jeu_arcmin"] for x in res), hysteresis_max_arcmin=max(x["hysteresis_arcmin"] for x in res))


def interpole(table, k):
    """Hz ; None hors de la table (on n'extrapole pas)."""
    for (a, fa), (b, fb) in zip(table, table[1:]):
        if a <= k <= b:
            return fa+(fb-fa)*(k-a)/(b-a)
    return None


def decision(r):
    k = r["k_min"]
    out = []
    for nom, t in (("un réducteur", MODES_1), ("deux réducteurs", MODES_2)):
        f = interpole(t, k)
        if f is None:
            out.append("%s : raideur hors de la plage calculée (%.1f kN.m/rad), refaire le calcul aux éléments finis" % (nom, k))
        else:
            out.append("%s : environ %.0f Hz (%s)" % (nom, f, "atteint 50 Hz avec 5 Hz de marge" if f >= 55 else "n'atteint pas 50 Hz avec une marge utile"))
    out.append("jeu %.2f' : %s" % (r["jeu_max_arcmin"],
               "un seul côté envisageable" if r["jeu_max_arcmin"] <= .33 else "il faut supprimer le jeu (précharge à deux côtés ou serrage)"))
    out.append("hystérésis de frottement %.2f' : à ajouter à l'erreur de position, aucune précharge ne la supprime" % r["hysteresis_max_arcmin"])
    return out


if __name__ == "__main__":
    try:
        rc = float(sys.argv[2]) if len(sys.argv) > 2 else R_CHARGE
        rm = float(sys.argv[3]) if len(sys.argv) > 3 else R_MESURE
        r = analyser(lire(sys.argv[1], rc), rm)
    except (ValueError, KeyError, IndexError, OSError) as e:
        print("REFUSÉ :", e)
        sys.exit(1)
    for x in r["cycles"]:
        print("cycle %(cycle)d : K+ %(k_plus).1f  K- %(k_moins).1f kN.m/rad  jeu %(jeu_arcmin).2f'  hystérésis %(hysteresis_arcmin).2f'" % x)
    print("K minimal %.1f kN.m/rad, dispersion %.0f %%" % (r["k_min"], r["dispersion_k_pct"]))
    print("\n".join(decision(r)))
