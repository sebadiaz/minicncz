#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""SC01b : mobilites restantes et surabondance, par le rang des equations de liaison (corps rigides), dans plusieurs etats.
Chaque liaison ne bloque que ce qu'elle bloque vraiment : une douille guide en travers, jamais en long."""
import csv
import sys
from pathlib import Path
import numpy as np
from machine import croix, rot, YC, HC, PB, OF, EP, BR, REPOS

AXES = {"X": 200, "Y": 150, "Z": 200}


class Meca:
    def __init__(self):
        self.c, self.eq = {}, []

    def corps(self, *n):
        for a in n:
            self.c.setdefault(a, len(self.c))

    def lie(self, a, b, p, R, t, r, nom):
        """Bloque, au point p, les translations t et rotations r (indices 0 1 2 dans le repere R)."""
        self.corps(*[x for x in (a, b) if x != "SOL"])
        p = np.array(p, float)
        for k in t:
            self.eq.append((nom, a, b, np.r_[R[:, k], np.cross(p, R[:, k])]/1))
        for k in r:
            self.eq.append((nom, a, b, np.r_[0, 0, 0, R[:, k]]*30))

    def helice(self, a, b, p, e, pas, nom):
        """Vis-ecrou : translation relative = pas/2pi x rotation relative."""
        p = np.array(p, float)
        self.eq.append((nom, a, b, np.r_[e, np.cross(p, e)-pas/2/np.pi*e]))

    def matrice(self, sauf=()):
        L = []
        for nom, a, b, v in self.eq:
            if any(nom.startswith(s) for s in sauf):
                continue
            l = np.zeros(6*len(self.c))
            for c, s in ((a, -1), (b, 1)):
                if c != "SOL":
                    l[6*self.c[c]:6*self.c[c]+6] += s*v
            L.append(l)
        return np.array(L)

    def etat(self, sauf=(), voulu=None, titre=""):
        A = self.matrice(sauf)
        s = np.linalg.svd(A)[1]
        rg = int((s > 1e-7*s[0]).sum())
        mob = 6*len(self.c)-rg
        N = np.linalg.svd(A)[2][rg:]
        mv = sorted({c for c, i in self.c.items() if np.abs(N[:, 6*i:6*i+6]).max(initial=0) > 1e-6})
        return [titre, mob, voulu, len(A)-rg, "PASS" if mob == voulu else "FAIL", " ".join(mv) if len(mv) < 14 else f"{len(mv)} corps"]


def machine():
    m, I = Meca(), np.eye(3)
    b0 = np.array([0, YC, HC], float)
    zc = REPOS["pz"]-OF-HC
    QZ = np.array([[0, 1, 0], [0, 0, -1], [-1, 0, 0]], float)                 # repere direct
    place = {"X": (I, np.array([-219., 0, 0]), REPOS["px"]+149, "SOL"), "Y": (rot(2, -90), np.array([0., YC-75+240, 0]), 95, "SOL"), "Z": (QZ, b0+[0, -40, 295], 295-zc-70, "colonne")}
    for t, (Q, o, c, bati) in place.items():
        W = lambda *p: Q@np.array(p, float)+o
        C, E = 70+c, 70+AXES[t]
        m.lie(bati, f"{t}.bout_moteur", W(35, 0, 0), Q, (0, 1, 2), (0, 1, 2), f"{t}.pieds")
        m.lie(bati, f"{t}.bout_palier", W(E+10, 0, 0), Q, (0, 1, 2), (0, 1, 2), f"{t}.pieds")
        for s in (-1, 1):
            g = f"{t}.tige{s:+d}"
            m.lie(f"{t}.bout_moteur", g, W(54, 32*s, 24), Q, (0, 1, 2), (0, 1, 2), f"{t}.blocage tige moteur")
            m.lie(f"{t}.bout_palier", g, W(E+9, 32*s, 24), Q, (0, 1, 2), (0, 1, 2), f"{t}.blocage tige palier")
            for a in (-1, 1):
                m.lie(g, f"{t}.chariot", W(C+24.9*a, 32*s, 24), Q, (1, 2), (), f"{t}.douilles")
        v = f"{t}.vis"
        m.lie(f"{t}.bout_moteur", v, W(47, 0, 24), Q, (1, 2), (), f"{t}.608 moteur")
        m.lie(f"{t}.bout_moteur", v, W(56, 0, 24), Q, (1, 2), (), f"{t}.608 moteur")
        m.lie(f"{t}.bout_moteur", v, W(52, 0, 24), Q, (0,), (), f"{t}.bagues")
        m.lie(f"{t}.bout_palier", v, W(E+16, 0, 24), Q, (1, 2), (), f"{t}.608 palier")
        m.helice(f"{t}.chariot", v, W(C-36, 0, 24), Q[:, 0], 2, f"{t}.ecrou fixe")
        m.lie(f"{t}.chariot", f"{t}.ecrou mobile", W(C+30, 0, 24), Q, (1, 2), (0, 1, 2), f"{t}.guides M3")
        m.helice(f"{t}.ecrou mobile", v, W(C+30, 0, 24), Q[:, 0], 2, f"{t}.ecrou mobile")
        m.lie(v, "SOL" if False else f"{t}.bout_moteur", W(52, 0, 24), Q, (), (0,), f"{t}.main sur la molette")
    m.lie("X.chariot", "berceau", (REPOS["px"], 0, HC), I, (0, 1, 2), (0, 1, 2), "vis berceau")
    p = np.array([REPOS["px"], 0, HC+PB], float)
    for s in (-1, 1):
        m.lie("berceau", "corps_broche", p+[0, 30*s, 0], I, (0, 2), (), "pivot berceau M8")
    m.lie("berceau", "corps_broche", p, I, (1,), (), "serrage berceau")
    m.lie("berceau", "corps_broche", p, I, (), (1,), "blocage berceau (goupille, M5)")
    for x in (-36, 14):
        m.lie("corps_broche", "broche", p+[x, 0, 0], I, (1, 2), (), "6004")
    m.lie("corps_broche", "broche", p+[-36, 0, 0], I, (0,), (), "butee broche")
    m.lie("corps_broche", "broche", p, I, (), (0,), "vis de blocage broche")
    m.lie("broche", "piece usinee", p+[76, 0, 0], I, (0, 1, 2), (0, 1, 2), "pince ER32")
    m.lie("Y.chariot", "colonne", b0, I, (0, 1, 2), (0, 1, 2), "tirants")
    s0 = b0+[0, -88, zc]
    m.lie("Z.chariot", "support_outil", s0, I, (0, 1, 2), (0, 1, 2), "vis support")
    m.lie("support_outil", "collier_outil", s0+[0, -EP, OF], I, (0, 1, 2), (0, 2), "pivot outil M8")
    m.lie("support_outil", "collier_outil", s0+[0, -EP, OF], I, (), (1,), "blocage outil (goupille, M5)")
    m.lie("collier_outil", "outil", s0+[0, -EP-BR, OF], I, (0, 1, 2), (0, 1, 2), "serrage collier")
    return m


def main():
    m = machine()
    tout = [f"{t}.main sur la molette" for t in "XYZ"]
    vis = [f"{t}.{e}" for t in "XYZ" for e in ("ecrou",)]
    E = [((), 0, "tout regle, trois molettes tenues"), (("X.main",), 1, "molette X lachee : seul X bouge"), (("Y.main",), 1, "molette Y lachee"), (("Z.main",), 1, "molette Z lachee"),
         (tout, 3, "trois molettes libres"), (("X.ecrou fixe", "X.ecrou mobile"), 2, "X : ecrous otes (chariot coulisse ; ecrou mobile aussi)"),
         (("X.ecrou fixe", "X.ecrou mobile", "X.douilles"), 7, "X : ecrous et douilles otes = chariot libre (6) + ecrou mobile"),
         (("blocage berceau",), 1, "articulation de la piece desserree"), (("blocage outil",), 1, "articulation de l'outil desserree"),
         (("vis de blocage broche",), 1, "broche debloquee : seule la piece tourne"),
         (("X.bagues",), 1, "bagues X desserrees : la vis et le chariot X filent en long"),
         (("X.blocage tige palier",), 0, "une extremite des tiges X desserree : rien ne bouge"),
         (("Z.ecrou fixe", "Z.ecrou mobile"), 2, "Z : ecrous rompus = la tete tombe, guidee (1) + ecrou mobile"), (("Z.bagues",), 1, "Z : bagues desserrees = la tete tombe avec la vis"),
         (("Z.douilles", "Z.ecrou fixe", "Z.ecrou mobile"), 7, "Z : chariot detache = tete libre (6) + ecrou mobile"), (("serrage collier",), 6, "collier d'outil ouvert : l'outil est libre")]
    L = [m.etat(s, v, t) for s, v, t in E]
    for l in L:
        print(*l, sep=" | ")
    # surabondance d'un seul axe, pour savoir ce que l'alignement doit absorber
    un = [e for e in m.eq if e[0].startswith("X.")]
    print("equations par axe :", len(un))
    with open(Path(__file__).parents[1]/"resultats/mobilites.csv", "w", newline="") as h:
        csv.writer(h, lineterminator="\n").writerows([["etat", "mobilites_calculees", "voulues", "liaisons_surabondantes", "Q5", "corps_mobiles"], *L])
    return any(l[4] == "FAIL" for l in L)


if __name__ == "__main__":
    sys.exit(main())
