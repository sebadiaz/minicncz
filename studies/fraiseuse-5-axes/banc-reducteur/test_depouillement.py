# SPDX-License-Identifier: GPL-3.0-only
"""Le dépouillement retrouve des valeurs connues sur des données FABRIQUÉES (jeu et frottement), et refuse les séries fausses."""
import math
import os
import tempfile
import depouillement as D


def serie(K=45.0, jeu=1.0, frottement=0.0, cycles=3, arrondi=.001, masses=None):
    e = jeu/60*math.pi/180*D.R_MESURE/2                        # demi-jeu, mm
    f = frottement/(K*1000)*D.R_MESURE                         # demi-largeur due au frottement, mm
    l = []
    for c in range(1, cycles+1):
        prec, signe = 0.0, -1                                  # état de départ : on revient du côté -
        for i, m in enumerate(D.SEQUENCE):
            T = m*D.G*D.R_CHARGE
            if m:
                signe = 1 if m > 0 else -1
                sens = 1 if abs(m) > prec else -1              # montée ou descente
                y = T/(K*1000)*D.R_MESURE+signe*e-signe*sens*f
            else:
                y = signe*(e+f)
            prec = abs(m)
            l.append(dict(cycle=c, m=m, T=T, y=round(y/arrondi)*arrondi, e=0.0))
    return l


def refuse(l, quoi):
    try:
        D.analyser(l)
    except (ValueError, IndexError):
        return
    raise AssertionError("faux positif : "+quoi)


if __name__ == "__main__":
    for K, j, fr in ((33.5, 1.0, 0), (67, .2, 0), (120, 2.0, 0), (67, 0.0, 5.0), (45, 1.0, 3.0)):
        r = D.analyser(serie(K, j, fr))
        assert abs(r["k_moyen"]/K-1) < .03 and abs(r["jeu_max_arcmin"]-j) < .08, (K, j, fr, r)
    D.analyser(serie(67, 0.0, 0.0))                           # réducteur parfait : ne doit pas être refusé
    bon = serie()
    D.analyser(bon)
    n = len(D.SEQUENCE)
    glisse = [dict(x, y=x["y"]+.03*(x["cycle"]-1)) for x in bon]
    mou = [dict(x, y=x["y"]*(1.6 if x["cycle"] == 2 else 1)) for x in bon]
    cas = {"fichier vide": [], "deux cycles": serie(cycles=2), "un seul sens": [x for x in bon if x["T"] >= 0],
           "couple maximal non atteint": [x for x in bon if abs(x["T"]) < 35],
           "cycle sans descente": [x for i, x in enumerate(bon) if not 6 <= i % n <= 9],
           "zéro final manquant": bon[:2*n-1]+bon[2*n:],
           "60 N.m": [dict(x, m=x["m"]*1.5, T=x["T"]*1.5) for x in bon],
           "comparateur à l'envers": [dict(x, y=-x["y"]) for x in bon],
           "zéros recalés": [dict(x, y=0.0) if x["m"] == 0 else x for x in serie(45, 1.0, 3.0)],
           "saut de zéro au milieu du cycle 1": [dict(x, y=x["y"]-.05) if 11 <= i < n else x for i, x in enumerate(bon)],
           "jeu différent d'un cycle à l'autre": [dict(x, y=x["y"]+(.03 if x["m"] > 0 else -.03 if x["m"] < 0 else 0)) if x["cycle"] == 2 else x for x in bon],
           "glissement": glisse, "raideurs dispersées": mou,
           "blocage d'entrée qui cède": [dict(x, e=.2 if x["T"] < -30 else 0.0) for x in bon]}
    for quoi, l in cas.items():
        refuse(l, quoi)
    for ligne in ("1,5.0,0,0,0", "1,0,1,0,0", "1,1.7,2,0,0"):          # masse et côté incohérents
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".csv") as h:
            h.write("cycle,masse_kg,cote,comparateur_mm,entree_mm\n"+ligne+"\n")
        try:
            D.lire(h.name)
            raise AssertionError("faux positif : "+ligne)
        except ValueError:
            pass
        finally:
            os.unlink(h.name)
    assert D.interpole(D.MODES_1, 20) is None and D.interpole(D.MODES_2, 200) is None
    print("dépouillement : 5 cas retrouvés (données fabriquées, avec frottement), %d refus vérifiés" % (len(cas)+3))
