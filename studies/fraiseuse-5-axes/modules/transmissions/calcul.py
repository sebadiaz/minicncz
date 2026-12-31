#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Couples des axes A, C et retenue Z. CALCUL sur hypotheses : couples moteur et rendements non lus sur fiche."""
import itertools
import json
import math
from pathlib import Path
G = 9.81
# masses pendulaires (kg, m sous l'axe A), sections de la revision 2
M = {"plateau": (3.8, .155), "interface": (3.9, .1225), "palier C": (3.0, .175), "moteur C": (1.0, .219), "traverse 240x60x10": (6.0, .201),
     "joues": (3.3, .080)}
pendule = sum(m*G*d for m, d in M.values())
coupe, accel = 100*.173, 3.5                                    # 100 N au coin ; 200 deg/s2
MOTEUR_A, MOTEUR_C, ETA = 1.9, .6, .85                          # N.m de maintien (fiches StepperOnline lues) ; rendement : hypothese
res = {"couple_pendule_Nm": round(pendule, 1)}
for nom, reste in (("sans equilibrage", 1.0), ("equilibre a 80 %", .2)):
    besoin = 2*(pendule*reste+coupe+accel)                       # critere B3 : 50 % du nominal au plus
    res["A "+nom] = dict(nominal_requis_Nm=round(besoin), reduction_requise=math.ceil(besoin/(MOTEUR_A*ETA)))
res["A reduction retenue"] = dict(etages="15/90 puis 15/90 dents, HTD 5M : 36", nominal_Nm=round(MOTEUR_A*36*ETA))
r = res["A equilibre a 80 %"]["nominal_requis_Nm"]
res["A reduction retenue"]["B3"] = "PASS (hypotheses)" if res["A reduction retenue"]["nominal_Nm"] >= r else "FAIL"
# equilibrage : verin a gaz a traction (force supposee constante) du maneton (rayon rm, vers le haut a A = 0) a une patte du banc, d sous l'axe
rm, d = .08, .25
longueur = lambda A: math.sqrt(rm*rm+d*d+2*rm*d*math.cos(math.radians(A)))
bras = lambda A: rm*d*math.sin(math.radians(A))/longueur(A)          # couple par newton
angles = range(-110, 111, 1)
F = min(range(300, 701, 5), key=lambda f: max(abs(f*bras(a)-pendule*math.sin(math.radians(a))) for a in angles))
ecart = max(abs(F*bras(a)-pendule*math.sin(math.radians(a))) for a in angles)
res["equilibrage"] = dict(type="verin a gaz a traction", force_N=F, maneton_mm=80, ancrage_sous_axe_mm=250, longueur_A0_mm=round(1000*longueur(0)),
                          longueur_A110_mm=round(1000*longueur(110)), course_mm=round(1000*(longueur(0)-longueur(110))),
                          couple_residuel_max_Nm=round(ecart, 1), part_compensee_pct=round(100*(1-ecart/pendule)),
                          hypothese="force constante, sans frottement ; un verin reel a une force croissante et une tolerance")
res["C"] = dict(reduction="HTD 3M 23/115 dents = 5", moteur_Nm=round(MOTEUR_C*5*ETA, 1), acceleration_Nm=1.8, coupe_Nm=14.1,
                verdict="positionnement seulement ; la coupe est tenue par la bride (mode indexe)")
# retenue Z : masse mobile et couple au frein de vis
mz = dict(coulant=5.8, broche=3.0, moteur=1.0, colliers_rails=1.5)
masse, pas = sum(mz.values()), .005
res["Z"] = dict(masse_mobile_kg=round(masse, 1), couple_descente_vis_Nm=round(masse*G*pas*.9/(2*math.pi), 2),
                frein_requis_Nm=round(2*masse*G*pas/(2*math.pi), 2), note="vis supposee reversible, pas 5 mm ; rupture de vis ou d'ecrou NON couverte")
Path(__file__).with_name("couples.json").write_text(json.dumps(res, indent=1)+"\n")
print(json.dumps(res, indent=1))
