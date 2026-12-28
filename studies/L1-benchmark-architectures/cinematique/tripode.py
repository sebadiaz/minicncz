#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""L1 MiniCNCZ - modeles cinematiques hors ligne (mm, rad, N). Geometries = HYPOTHESES."""
import numpy as np
AZ = np.radians([0, 120, 240])
Z = np.array([0, 0, 1.0])
def radial(p): return np.array([np.cos(p), np.sin(p), 0])
def tang(p): return np.array([-np.sin(p), np.cos(p), 0])
def skew(v): return np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
def rot(axis, t):
    K = skew(axis/np.linalg.norm(axis)); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def Rtt(theta, psi):
    """Inclinaison theta dans l'azimut psi, torsion nulle."""
    return rot(np.array([-np.sin(psi), np.cos(psi), 0]), theta)
GEO = dict(a=75.0, Rb=120.0, L=150.0)   # HYPOTHESE pour pieces <= D80

def parasite_numeric(theta, psi, a):
    """Resout n_i.(p + R a_i)=0 pour (px,py,torsion) par Newton."""
    x = np.zeros(3)
    def f(x):
        R = Rtt(theta, psi) @ rot(Z, x[2]); p = np.array([x[0], x[1], 0])
        return np.array([tang(q) @ (p + R @ (a*radial(q))) for q in AZ])
    for _ in range(30):
        J = np.column_stack([(f(x+1e-6*e)-f(x-1e-6*e))/2e-6 for e in np.eye(3)])
        x -= np.linalg.solve(J, f(x))
    assert np.max(np.abs(f(x))) < 1e-9
    return x

def pose(z, theta, psi, a):
    px, py, sig = parasite_numeric(theta, psi, a)
    return np.array([px, py, z]), Rtt(theta, psi) @ rot(Z, sig)

def ik(z, theta, psi, g=GEO, kind="PRS"):
    """Retourne q (course P pour PRS, longueur jambe pour RPS), B, A, R, p."""
    p, R = pose(z, theta, psi, g["a"]); q=[]; B=[]; A=[]
    for f in AZ:
        Ai = p + R @ (g["a"]*radial(f)); d = radial(f) @ Ai - g["Rb"]
        if kind == "PRS":
            qi = Ai[2] - np.sqrt(g["L"]**2 - d*d); Bi = g["Rb"]*radial(f)+qi*Z
        else:
            Bi = g["Rb"]*radial(f); qi = np.linalg.norm(Ai-Bi)
        q.append(qi); B.append(Bi); A.append(Ai)
    return np.array(q), B, A, R, p

def fk(q, x0, g=GEO):
    x = np.array(x0, float)  # (z, tx, ty)
    def f(x):
        th = np.hypot(x[1], x[2]); ps = np.arctan2(x[2], x[1])
        return ik(x[0], th, ps, g)[0]-q
    for _ in range(30):
        J = np.column_stack([(f(x+1e-6*e)-f(x-1e-6*e))/2e-6 for e in np.eye(3)])
        dx = np.linalg.solve(J, f(x)); x -= dx
        if np.linalg.norm(dx) < 1e-10: break
    return x
