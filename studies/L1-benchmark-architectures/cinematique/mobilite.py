#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Mobilite : Grubler-Kutzbach + rang du systeme de fermeture (torseurs), et rang relatif outil/piece."""
import numpy as np
from tripode import *
def tw_R(axis, pt): w=axis/np.linalg.norm(axis); return np.r_[w, np.cross(pt, w)]
def tw_P(d): return np.r_[0,0,0, d/np.linalg.norm(d)]
def S(pt): return [tw_R(e, pt) for e in np.eye(3)]
def U(pt, a1, a2): return [tw_R(a1, pt), tw_R(a2, pt)]

def mobility(nbodies, joints):
    """corps 0 = bati. joints = (i,j,[torseurs]). Inconnues : torseurs des corps + vitesses articulaires."""
    nf = sum(len(t) for _,_,t in joints); nv = 6*(nbodies-1)
    M = np.zeros((6*len(joints), nv+nf)); c = nv
    for k,(i,j,T) in enumerate(joints):
        r = slice(6*k, 6*k+6)
        if j: M[r, 6*(j-1):6*j] += np.eye(6)
        if i: M[r, 6*(i-1):6*i] -= np.eye(6)
        for t in T: M[r, c] = -t; c += 1
    u,s,vt = np.linalg.svd(M); rank = int((s > 1e-9*s[0]).sum())
    null = vt[rank:].T
    gk = 6*(nbodies-len(joints)-1) + nf
    return gk, M.shape[1]-rank, null

def tripod(kind, theta=np.radians(17), psi=np.radians(37), z=170.0):
    q,B,A,R,p = ik(z, theta, psi, kind="RPS" if kind=="3-RPS" else "PRS")
    J=[]; n=2  # 0 bati, 1 plateforme
    for i,f in enumerate(AZ):
        if kind=="3-PRS":
            s,r=n,n+1; n+=2
            J += [(0,s,[tw_P(Z)]), (s,r,[tw_R(tang(f),B[i])]), (r,1,S(A[i]))]
        elif kind=="3-RPS":
            s,r=n,n+1; n+=2
            J += [(0,s,[tw_R(tang(f),B[i])]), (s,r,[tw_P(A[i]-B[i])]), (r,1,S(A[i]))]
        else:  # 3-UPS
            s,r=n,n+1; n+=2
            d=A[i]-B[i]
            J += [(0,s,U(B[i], tang(f), np.cross(d,tang(f)))), (s,r,[tw_P(d)]), (r,1,S(A[i]))]
    if kind=="3-UPS+PU":
        c=n; n+=1
        J += [(0,c,[tw_P(Z)]), (c,1,U(p, np.array([1.,0,0]), R@np.array([0,1.,0])))]
    gk, m, null = mobility(n, J)
    V = null[0:6,:]  # torseurs plateforme
    u,s,_ = np.linalg.svd(V); r=int((s>1e-9).sum())
    return gk, m, r, u[:,:r]

def rank(cols, tol=1e-8):
    s = np.linalg.svd(np.column_stack(cols), compute_uv=False); return int((s>tol*s[0]).sum())

def task_matrix(cols, ptool, utool, n):
    """Projette les torseurs relatifs (outil/piece) : vitesse pointe (3) + omega perp. a l'axe (2) [+ roulis]."""
    e1 = np.cross(utool, [0,1,0] if abs(utool[1])<0.9 else [1,0,0]); e1/=np.linalg.norm(e1); e2=np.cross(utool,e1)
    T=[]
    for t in cols:
        w,v0=t[:3],t[3:]; vp=(v0+np.cross(w,ptool))/100.0
        x=np.r_[vp, e1@w, e2@w]
        if n==6: x=np.r_[x, utool@w]
        T.append(x)
    return T

if __name__=="__main__":
    print("== Mobilite tripodes (posture theta=17 deg, psi=37 deg) ==")
    for k in ["3-PRS","3-RPS","3-UPS+PU"]:
        gk,m,r,_ = tripod(k)
        print(f"{k:9s} G-K={gk:2d}  noyau total={m:2d}  rang torseurs plateforme={r}")
    print("\n== Rang relatif outil/piece ==")
    I=np.eye(3); x,y,z=I
    ptip=np.array([3.,2.,100.])
    def report(name, cols, u):
        r5=rank(task_matrix(cols,ptip,u,5)); r6=rank(task_matrix(cols,ptip,u,6)); n=len(cols)
        print(f"{name:44s} act={n}  rang5={r5} red5={n-r5}  rang6={r6} red6={n-r6}")
    # relatif = torseur outil - torseur piece ; signe sans effet sur le rang
    for tilt in [0,30]:
        B=rot(y,np.radians(tilt))@z
        report(f"A XYZ+B+C  (B={tilt} deg)", [tw_P(x),tw_P(y),tw_P(z),tw_R(y,np.array([0,0,150.])),tw_R(z,np.zeros(3))], B)
    for th in [0,30]:
        _,_,_,VO = tripod("3-PRS", np.radians(th), 0.4)
        O=[VO[:,i] for i in range(3)]
        u = rot(y,np.radians(th))@z
        report(f"B XY+3-PRS, sans C (theta={th})", [tw_P(x),tw_P(y)]+O, u)
        report(f"B XY+3-PRS+C        (theta={th})", [tw_P(x),tw_P(y)]+O+[tw_R(z,np.zeros(3))], u)
        # C : second tripode, miroir et decale ; C porte par le plateau P.
        # Posture generique pour le seul calcul de rang : les deux cotes ne sont pas raccordes geometriquement.
        M=np.diag([1.,-1,-1]); off=np.array([10.,5,400])
        def mirror(t):
            w=M@t[:3]; return np.r_[w, M@t[3:] + np.cross(off,w)]
        _,_,_,VP = tripod("3-PRS", np.radians(th)/2, 2.0)
        P=[mirror(VP[:,i]) for i in range(3)]
        report(f"C XY+2x3-PRS+C      (theta={th})", [tw_P(x),tw_P(y)]+O+P+[tw_R(z,np.array([0,0,100.]))], u)
    report("D X,Z,C (tel que decrit, sans Y)", [tw_P(x),tw_P(z),tw_R(z,np.zeros(3))], x)
    report("D X,Y,Z,C (variante avec Y)", [tw_P(x),tw_P(y),tw_P(z),tw_R(z,np.zeros(3))], x)
