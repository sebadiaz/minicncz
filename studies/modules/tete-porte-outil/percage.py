#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Effort de percage, a importer par les autres modules :  effort_percage(D, f, matiere, niveau) -> dict.
F = c.kc.(D-d0)/2.f ; kc = kc11.h^-mc ; h = f/2.sin(59 deg) ; M = kc.f.(D^2-d0^2)/8. mm, mm/tr, N, N.m.
kc11, mc : extraits non verifies ; c : HYPOTHESE. Extrapole sous h = 0,05 mm ; usure et copeau minimal ignores.
Au-dela de EFFORT_FINITION (5 N, ADR-002) le resultat est une SENSIBILITE, jamais un cas admis."""
import math
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"conventions"))
from hypotheses import EFFORT_FINITION      # noqa: E402

KC = {"laiton": (780.0, 0.28), "alu": (800.0, 0.25)}
S59 = math.sin(math.radians(59))
COEF = (0.5*S59, 0.63, S59)                 # favorable (formule des sources), central (L4), defavorable (arete centrale x 2)


def kc(h, matiere):
    k, m = KC[matiere]
    return k*h**-m


def effort_percage(D, f, matiere="laiton", niveau=1, d0=0.0):
    if not (0 <= d0 < D and f > 0):
        raise ValueError("0 <= d0 < D et f > 0 exiges")
    k = kc(f/2*S59, matiere)
    F = COEF[niveau]*k*(D-d0)/2*f
    ok = F <= EFFORT_FINITION
    return dict(poussee_N=F, couple_Nm=k*f*(D*D-d0*d0)/8000, admis=ok, statut="cas admis" if ok else "SENSIBILITE")


def diametre_max(F, f, matiere="laiton", niveau=1):
    return F/effort_percage(1.0, f, matiere, niveau)["poussee_N"]


if __name__ == "__main__":
    for D, f, al, la in ((1, .01, 7, 8), (3, .05, 67, 74), (8, .1, 300, 320)):     # table des sources
        for m, v in (("alu", al), ("laiton", la)):
            assert abs(effort_percage(D, f, m, 0)["poussee_N"]-v) < 0.06*v+0.5
    assert abs(effort_percage(2, .01, "alu", 1)["poussee_N"]-20) < 1                # L4
    assert effort_percage(0.4, .01)["admis"] and not effort_percage(3, .01)["admis"]
    print("percage : PASS ; laiton Ø3 f 0,01 :", effort_percage(3, .01))
