#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Geometrie parametrique : courroies GT2, poulies, longueurs de rail, chariot a quatre patins. mm, N, N/um.
Aucune CAO. `python3 -B geometrie.py` lance l'autotest (dont les defauts injectes)."""
import math
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"conventions"))
import jeux

PAS = 2.0                                      # GT2
# FORMATS SUPPOSES, a verifier sur fiche : aucune de ces longueurs ni aucun de ces nombres de dents n'est source.
BOUCLES = (110, 122, 140, 158, 160, 180, 200, 220, 240, 250, 260, 280, 300, 320, 336, 350, 370, 400)
RAILS = (100, 150, 200, 250, 300, 350, 400)


# --- courroies ---------------------------------------------------------------------------------------------------
def rayon(z):
    """Rayon primitif d'une poulie de z dents."""
    if z != int(z) or z < 10:
        raise ValueError(f"nombre de dents invalide : {z}")
    return z*PAS/(2*math.pi)


def longueur(c, z1, z2):
    """Longueur primitive d'une courroie ouverte (non croisee), entraxe c."""
    r1, r2 = rayon(z1), rayon(z2)
    d = abs(r1-r2)
    if c <= d:
        raise ValueError("entraxe inferieur a la difference des rayons")
    return 2*math.sqrt(c*c-d*d) + math.pi*(r1+r2) + 2*d*math.asin(d/c)


def entraxe(L, z1, z2):
    """Entraxe exact pour une boucle de longueur L ; L doit etre un nombre entier de dents."""
    if abs(L/PAS-round(L/PAS)) > 1e-9:
        raise ValueError(f"boucle de {L} mm : nombre de dents non entier")
    bas, haut = abs(rayon(z1)-rayon(z2))+1e-6, L/2
    if longueur(bas, z1, z2) > L:
        raise ValueError("boucle trop courte")
    for _ in range(80):
        m = (bas+haut)/2
        bas, haut = (m, haut) if longueur(m, z1, z2) < L else (bas, m)
    return (bas+haut)/2


def dents_en_prise(c, z1, z2):
    """Dents engagees sur la petite poulie."""
    petit = min(z1, z2)
    return petit*(math.pi-2*math.asin(abs(rayon(z1)-rayon(z2))/c))/(2*math.pi)


def course_tendeur(L, z1, z2, tension, EA, ecart_L, joue):
    """(retrait, avance) de l'entraxe autour de l'entraxe theorique, mm.
    retrait : boucle courte (-ecart_L) et passage d'une joue de hauteur `joue` sur une demi-poulie (majorant) ;
    avance : boucle longue (+ecart_L) et allongement elastique tension.L/EA."""
    c = entraxe(L, z1, z2)
    pente = 2*math.sqrt(1-((rayon(z1)-rayon(z2))/c)**2)          # dL/dc
    return (ecart_L+math.pi*joue)/pente, (ecart_L+tension*L/EA)/pente


def largeur_poulie(m=3.0, courroie=6.0, jeu=1.0, joue=1.0, bord=1.5):
    """Largeur totale et abscisse de la vis de moyeu, vis HORS denture : joue|denture|joue|bord|vis|bord."""
    denture = courroie+jeu
    return 2*joue+denture+2*bord+m, 2*joue+denture+bord+m/2


DEMI_MOTEUR = 21.15                            # demi-carre d'un NEMA 17 (42,3)


def rayon_admissible(c, retrait, garde=2.0):
    """Rayon exterieur maximal d'un disque ou secteur coaxial a la poulie menee et place dans la tranche du corps
    moteur, moteur recule au bout de sa lumiere. Seul obstacle traite : ce corps ; le reste est NOT RUN."""
    return c-retrait-DEMI_MOTEUR-garde


def controle_disque(R, c, retrait, garde=2.0):
    m = rayon_admissible(c, retrait, garde)
    return [] if R <= m+1e-9 else [f"rayon {R:.1f} > {m:.1f} : rencontre le corps du moteur"]


def controle_courroie(c, z1, z2, L, x_vis, m, lumiere, besoin, joue=1.5, courroie=6.0, joue_l=1.0):
    """Defauts d'un montage : liste vide = coherent. lumiere, besoin : (retrait, avance)."""
    d = []
    n = longueur(c, z1, z2)/PAS
    if abs(n-round(n)) > 0.05 or abs(longueur(c, z1, z2)-L) > 0.1:
        d.append(f"longueur {2*n:.2f} mm pour une boucle de {L}")
    if x_vis-m/2 < joue_l+courroie+1.0:
        d.append("vis de moyeu sous la courroie")
    if any(a < b-1e-9 for a, b in zip(lumiere, besoin)):
        d.append(f"course de tendeur insuffisante : {lumiere} pour {besoin}")
    if c < rayon(z1)+rayon(z2)+2*joue+1:
        d.append("poulies en contact")
    if dents_en_prise(c, z1, z2) < 6:
        d.append("moins de 6 dents en prise")
    return d


def choisir(c_vise, tol, menees, motrices, rapport, boucles=BOUCLES):
    """Tous les (|ecart|, z menee, z motrice, boucle, entraxe) dans la fenetre d'entraxe et de rapport."""
    res = []
    for a in menees:
        for b in motrices:
            if not rapport[0] <= a/b <= rapport[1]:
                continue
            for L in boucles:
                try:
                    c = entraxe(L, a, b)
                except ValueError:
                    continue
                if abs(c-c_vise) <= tol and dents_en_prise(c, a, b) >= 6 and c >= rayon(a)+rayon(b)+4:
                    res.append((abs(c-c_vise), a, b, L, c))
    return sorted(res)


# --- rails et chariot --------------------------------------------------------------------------------------------
def longueur_rail(entraxe_patins, long_patin, course, marge=2.0):
    """(longueur minimale, format suppose superieur ou None)."""
    L = entraxe_patins+long_patin+course+2*marge
    return L, next((r for r in RAILS if r >= L), None)


class Chariot:
    """Quatre patins en (+-ls/2, +-lt/2, 0) ; axes : s course, t transverse, n normale au plan des rails.
    Chaque patin tient n et t ; la vis tient s au point `vis`. outil : point de coupe ; tout en mm."""

    def __init__(self, ls, lt, outil, vis):
        self.outil, self.vis = np.array(outil, float), np.array(vis, float)
        q = [(a*ls/2, b*lt/2, 0.0) for a in (1, -1) for b in (1, -1)]
        self.lignes = np.array([self.ligne(p, e) for p in q for e in ((0, 0, 1), (0, 1, 0))])

    @staticmethod
    def ligne(p, e):
        """Deplacement au point p dans la direction e = ligne . (translation, rotation)."""
        return np.concatenate([np.array(e, float), np.cross(np.array(p, float), np.array(e, float))])

    def jeu(self, J):
        """Demi-largeur (um) au point de coupe selon s, t, n : pire cas sur toutes les positions compatibles avec
        un jeu total J a chaque patin (programme lineaire) ; la vis est sans jeu ici."""
        A = np.vstack([self.lignes, -self.lignes])
        b = np.full(len(A), jeux.demi(J))
        res = []
        for e in np.eye(3):
            r = linprog(-self.ligne(self.outil, e), A_ub=A, b_ub=b, A_eq=[self.ligne(self.vis, (1, 0, 0))],
                        b_eq=[0.0], bounds=[(None, None)]*6)
            if r.status != 0:
                raise ValueError("chariot non tenu : " + r.message)
            res.append(-r.fun)
        return np.array(res)

    def _K(self, k):
        gv = self.ligne(self.vis, (1, 0, 0))
        return k*self.lignes.T @ self.lignes + 1e6*np.outer(gv, gv)

    def raideur(self, k):
        """Raideur (N/um) au point de coupe selon s, t, n ; k = raideur d'un patin ; vis supposee rigide."""
        S = np.linalg.inv(self._K(k))
        return np.array([1/(g @ S @ g) for g in (self.ligne(self.outil, e) for e in np.eye(3))])

    def decollement(self, poids, g, direction):
        """Effort au point de coupe (N, direction la plus defavorable parmi +-s, +-t, +-n) qui annule la charge
        normale d'un patin plaque par le seul poids. Patins d'egale raideur."""
        K = np.linalg.inv(self._K(40.0))
        normales = self.lignes[::2]
        f0 = normales @ K @ (poids*self.ligne(g, direction))
        return min(float(np.min(np.abs(f0)/np.maximum(np.abs(normales @ K @ self.ligne(self.outil, e)), 1e-12)))
                   for e in np.eye(3))


# --- autotest ----------------------------------------------------------------------------------------------------
def _longueur_polygone(c, r1, r2, n=20000):
    """Verification independante : perimetre de l'enveloppe convexe de deux cercles."""
    from scipy.spatial import ConvexHull
    a = np.linspace(0, 2*math.pi, n, endpoint=False)
    p = np.vstack([np.c_[r1*np.cos(a), r1*np.sin(a)], np.c_[c+r2*np.cos(a), r2*np.sin(a)]])
    return ConvexHull(p).area                                    # en 2D, `area` est le perimetre


def autotest():
    for z1, z2, L in ((60, 16, 200), (80, 16, 260), (36, 24, 160), (20, 20, 200)):
        c = entraxe(L, z1, z2)
        assert abs(longueur(c, z1, z2)-L) < 1e-6
        assert abs(_longueur_polygone(c, rayon(z1), rayon(z2))-L) < 1e-3
    assert abs(entraxe(200, 20, 20)-80) < 1e-6                   # poulies egales : c = (L - z.pas)/2
    assert abs(dents_en_prise(80, 20, 20)-10) < 1e-9
    # la courroie C de L10 : 199,3 mm a 60 mm d'entraxe (revue L10)
    assert abs(longueur(60, 60, 16)-199.3) < 0.05
    # chariot : cas calculables a la main. Hauteur h au-dessus des rails, vis dans leur plan
    ch = Chariot(60, 70, (0, 0, 182), (0, 0, 0))
    s, t, n = ch.jeu(0.01)
    assert abs(s-182*10/60) < 1e-6                               # tangage : J/ls . h
    assert abs(t-(5+182*10/70)) < 1e-6                           # translation + roulis
    assert abs(n-5) < 1e-6
    # en porte-a-faux le long de l'axe : doit redonner la formule commune des deux paliers
    assert abs(Chariot(60, 70, (130, 0, 0), (0, 0, 0)).jeu(0.01)[1]-jeux.deux_paliers(0.01, 60, 100)) < 1e-6
    ks, kt, kn = ch.raideur(40)
    assert abs(kt-1/(1/160+182**2/(40*70**2))) < 1e-3 and abs(kn-160) < 1e-6 and abs(ks-40*60**2/182**2) < 1e-2
    # poids centre W, effort F lateral a la hauteur h : bascule quand F.h = W.lt/2 ; effort selon s : W.ls/2
    d = Chariot(60, 60, (0, 0, 182), (0, 0, 0)).decollement(30, (0, 0, 50), (0, 0, -1))
    assert abs(d-30*30/182) < 1e-3
    assert longueur_rail(60, 45.4, 100) == (209.4, 250)
    ret, av = course_tendeur(200, 60, 16, 40, 1e4, 0.5, 1.5)
    c = entraxe(200, 60, 16)
    assert 0 < av < ret and abs(longueur(c+av, 60, 16)-200-0.5-0.8) < 0.02

    # defauts injectes : chacun doit etre vu, et lui seul
    w, x = largeur_poulie()
    bon = dict(c=c, z1=60, z2=16, L=200, x_vis=x, m=3.0, lumiere=(3.5, 1.5), besoin=(ret, av))
    assert controle_courroie(**bon) == []
    for mutation, mot in ((dict(c=60.0), "longueur"), (dict(c=c+1), "longueur"), (dict(x_vis=5.0), "vis de moyeu"),
                          (dict(lumiere=(0.0, 0.0)), "tendeur"), (dict(lumiere=(3.5, 0.2)), "tendeur")):
        vu = controle_courroie(**dict(bon, **mutation))
        assert len(vu) == 1 and mot in vu[0], (mutation, vu)
    c2 = entraxe(92, 40, 12)
    assert any("contact" in t for t in controle_courroie(c2, 40, 12, 92, x, 3.0, (9, 9), (1, 1)))
    c3 = entraxe(158, 60, 12)
    assert any("6 dents" in t for t in controle_courroie(c3, 60, 12, 158, x, 3.0, (9, 9), (1, 1)))
    # disque R55 et secteur R65 de la premiere version, contre les moteurs de Bo et de Bp : refuses
    for L, R in ((240, 55.0), (240, 65.0), (240, 45.0), (260, 55.0), (260, 65.0)):
        cc = entraxe(L, 80, 16)
        re, _ = course_tendeur(L, 80, 16, 20, 5e3, 0.5, 1.5)
        assert controle_disque(R, cc, re) and not controle_disque(rayon_admissible(cc, re), cc, re), (L, R)
    for faux in (lambda: rayon(81.68), lambda: entraxe(270.9, 80, 16), lambda: entraxe(110, 80, 16),
                 lambda: Chariot(0, 70, (0, 0, 100), (0, 0, 0)).jeu(0.01), lambda: ch.jeu(-0.01)):
        try:
            faux()
        except ValueError:
            continue
        raise AssertionError("entree absurde acceptee")
    print("autotest geometrie : PASS (17 defauts ou entrees absurdes refuses)")


if __name__ == "__main__":
    autotest()
