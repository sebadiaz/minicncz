#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Effort dans les tiges et couple aux vis T8 sous 30 N au point de coupe (statique, sans le poids)."""
import sys
import numpy as np
sys.dont_write_bytecode = True
import machine as mc  # noqa: E402

PAS, RENDEMENT = 8.0, 0.30        # vis T8x8, ecrou laiton : HYPOTHESE
tige = axial = 0.0
for g in range(0, 91, 15):
    for dx, dy in [(x, y) for x in (-15, 0, 15) for y in (-10, 0, 10)]:
        pP, R, T0, W, pO = mc.pose_machine(g, dx, dy)
        for p in (pP, pO):
            P, u, q = mc.resout(mc.GEO, R, p)
            coupe = R @ [0, 0, mc.H]
            G = np.array([np.r_[u[i], np.cross(P[i]-p, u[i])] for i in range(6)]).T
            Gi = np.linalg.inv(G) @ np.vstack([np.eye(3), np.column_stack([np.cross(coupe, e) for e in np.eye(3)])])
            f = 30*np.linalg.norm(Gi, axis=1)
            tige = max(tige, f.max()); axial = max(axial, (f*np.abs(u[:, 2])).max())
couple = axial*PAS/1000/(2*np.pi*RENDEMENT)
print(f"effort maximal dans une tige : {tige:.0f} N ; effort sur une vis : {axial:.0f} N ; couple : {couple:.2f} N.m")
print(f"resolution d une vis : {PAS/200/16*1000:.1f} um par micro-pas (200 pas, 1/16)")
