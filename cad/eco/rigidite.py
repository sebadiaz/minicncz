# SPDX-License-Identifier: GPL-3.0-only
"""Souplesse à la pointe, en µm/N : formules de poutre sur HYPOTHÈSES. Ordre de grandeur, ni simulation validée ni mesure.
k = raideur d'un galet dans son logement imprimé (inconnue, à mesurer)."""
E, I = 210000.0, (25**4-22**4)/12          # N/mm2, mm4
CAS = dict(souple=1000.0, nominal=3000.0, raide=10000.0)   # N/mm


def souplesse(k):
    a, b = 590-345.0, 75.0                 # porte-à-faux sous la cage basse, écart des cages
    t = {"flexion des deux tubes Z": a*a*(a+b)/(3*E*I*2),
         "galets des guides Z": (((a+b)/b)**2+(a/b)**2)/(2*k),
         "roulis du chariot X sur la poutre": (615-345.0)**2/(k*117.0**2)}
    # poutres X sous un effort en y à la pointe (tip = 345) : le bras de levier charge les deux tubes en sens opposés
    levier = ((635-345.0)/70)**2+((565-345.0)/70)**2
    appui = {1000.0: 1, 3000.0: 2, 10000.0: 4}[k]          # appuis simples (1) à encastrés (4) : liaison aux montants inconnue
    t["flexion des deux poutres X"] = levier*430.0**3/(48*E*I)/appui
    ea_l = 200000*58/160.0                 # tige M10 d'environ 160 mm
    kb = 2/(1/ea_l+2/k)                    # deux bielles, un œil imprimé à chaque bout
    t["blocage de A (bielles, yeux imprimés)"] = 240.0**2/(kb*62.0**2)
    t["chariot Y et basculement"] = 3/k
    t["portique : hauban M10 arrière"] = 1/(2*(200000*58/745)*(190/745)**2)
    return {n: v*1000 for n, v in t.items()}


def main():
    res = {n: souplesse(k) for n, k in CAS.items()}
    lignes = ["| Poste (µm/N) | " + " | ".join("k = %d N/mm" % k for k in CAS.values()) + " |", "|---|" + "---|"*len(CAS)]
    for p in res["nominal"]:
        lignes.append("| %s | " % p + " | ".join("%.1f" % res[c][p] for c in CAS) + " |")
    tot = {c: sum(v.values()) for c, v in res.items()}
    lignes.append("| **Total** | " + " | ".join("**%.0f**" % tot[c] for c in CAS) + " |")
    for f in (5, 10, 20):
        lignes.append("| déformation sous %d N (mm) | " % f + " | ".join("%.2f" % (tot[c]*f/1000) for c in CAS) + " |")
    return "\n".join(lignes), tot


if __name__ == "__main__":
    print(main()[0])
