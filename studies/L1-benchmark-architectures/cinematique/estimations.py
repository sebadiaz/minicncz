#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Parasites, courses, debattements, conditionnement, percage radial (C), compliance serie."""
import numpy as np
from tripode import *
a=GEO["a"]; D=np.degrees; rd=np.radians
PSI=rd(np.arange(0,360,5))
print("== Parasite 3-PRS/3-RPS : numerique vs a(1-cos th)/2 ==")
err=0
for th in [10,20,30,45]:
    m=0
    for ps in PSI:
        px,py,s=parasite_numeric(rd(th),ps,a); r=np.hypot(px,py); m=max(m,r)
        err=max(err, abs(r-a*(1-np.cos(rd(th)))/2), abs(s))
    print(f"th={th:2d} deg : " + "  ".join(f"a={aa}: {aa*(1-np.cos(rd(th)))/2:5.2f} mm" for aa in [50,75,100]) + f" | num a=75 max={m:.3f}")
print(f"ecart max analytique/numerique (parasite, torsion) = {err:.1e}")
print("signe a psi=0 : px,py =", np.round(parasite_numeric(rd(30),0,a)[:2],4))
for h in [80,100,150]:
    for th in [30,45]:
        v=[]
        for ps in PSI:
            p,R=pose(0,rd(th),ps,a); v.append((p+R@(h*Z))[:2])
        v=np.array(v)
        print(f"h={h} th={th}: course x={np.ptp(v[:,0]):6.1f} y={np.ptp(v[:,1]):6.1f} mm pour compenser la pointe ; + D80 => x={np.ptp(v[:,0])+80:6.1f}")
print("\n== Courses P, debattements, conditionnement (a=75 Rb=120 L=150) ==")
q0,B0,A0,_,_=ik(170,0,0)
rod0=[(A0[i]-B0[i])/150 for i in range(3)]
def wrench(A,B):
    G=[]
    for i,f in enumerate(AZ):
        for u in [(A[i]-B[i])/np.linalg.norm(A[i]-B[i]), tang(f)]: G.append(np.r_[u,np.cross(A[i]-POS,u)])
    return np.array(G)
for tmax in [20,30,35,45]:
    dq=sw=rv=0; cond=[]; qs=[]
    for th in np.linspace(0,rd(tmax),10):
        for ps in PSI:
            q,B,A,R,p=ik(170,th,ps); qs+=list(q-q0)
            for i,f in enumerate(AZ):
                rod=(A[i]-B[i])/150
                sw=max(sw, D(np.arccos(np.clip((R.T@rod)@rod0[i],-1,1))))
                rv=max(rv, D(abs(np.arccos(rod[2])*np.sign(radial(f)@rod)-np.arccos(rod0[i][2])*np.sign(radial(f)@rod0[i]))))
            # q_dot = J (dz, a*dtx, a*dty)
            x=np.array([170,th*np.cos(ps),th*np.sin(ps)])
            def f_(x): return ik(x[0],np.hypot(x[1],x[2]),np.arctan2(x[2],x[1]))[0]
            J=np.column_stack([(f_(x+1e-5*e)-f_(x-1e-5*e))/2e-5 for e in np.eye(3)])/np.array([1,a,a])
            cond.append(np.linalg.cond(J))
    print(f"th<={tmax}: course P (inclinaison seule) {np.ptp(qs):6.1f} mm ; rotule max {sw:4.1f} deg ; pivot R max {rv:4.1f} deg ; cond(J) {min(cond):.2f}..{max(cond):.2f}")
q,*_=ik(170,rd(25),rd(70)); x=fk(q,[160,0.1,0.1])
print("aller-retour IK/FK, erreur :", np.abs(x-[170,rd(25)*np.cos(rd(70)),rd(25)*np.sin(rd(70))]).max())

print("\n== C : percage radial, partage 45/45, C=180 deg, point a r=10 mm ==")
M=np.diag([1.,-1,-1])
for h in [80,100,150]:
    pP,RP=pose(0,rd(45),0,a)
    zw=RP@Z; er=RP@rot(Z,np.pi)@np.array([1.,0,0])
    target=pP+RP@(h*Z)+10*er
    # plateau O dans son repere miroir ; chercher psi tel que l'axe outil = -er
    loc=M@(-er); psO=np.arctan2(loc[1],loc[0]); thO=np.arccos(loc[2])
    pO,RO=pose(0,thO,psO,a); tip=M@(pO+RO@(h*Z))
    assert np.allclose(M@RO@Z,-er,atol=1e-9)
    d=target-tip
    print(f"h={h}: th_O={D(thO):.1f} ; glissieres x={d[0]:7.1f} y={d[1]:6.1f} mm ; ecartement des plans de pivot={d[2]:.1f} mm")
print("foret radial de 8 mm a 45/45 : avance relative = (x, z) combines, 5.7 mm chacun")

print("\n== Compliance au point outil, HYPOTHESE k=10 N/um par actionneur et par contrainte tangentielle, F=100 N ==")
k=10e3  # N/mm
def comp(th,ps,h):
    global POS
    q,B,A,R,p=ik(170,th,ps); POS=p+R@(h*Z)
    G=wrench(A,B)
    kk=[]
    for i in range(3):
        cg=abs((A[i]-B[i])[2])/150
        kk+=[k/cg**2, k]  # actionneur vertical de raideur k ramene sur la tige : k/u_z^2
    K=G.T@np.diag(kk)@G
    return np.linalg.inv(K)[:3,:3], np.linalg.svd(G/np.array([1,1,1,a,a,a]),compute_uv=False)
for h in [80,100,150]:
    for th in [0,30,45]:
        w=[];s=[]
        for ps in PSI:
            C,sv=comp(rd(th),ps,h); w.append(np.linalg.eigvalsh(C)[-1]); s.append(sv[-1]/sv[0])
        one=max(w)*100*1000
        print(f"h={h} th={th:2d}: 1 tripode {one:6.1f} um ; 2 identiques en serie {2*one:6.1f} um ; sigma_min/max(G) {min(s):.3f}")

print("\n== Percage/meplats : divers ==")
print("corde d'un meplat sur piece D12, profondeur 1 mm : %.2f mm"%(2*np.sqrt(1*(12-1))))
print("vitesse C interpolation polaire v=5 mm/s : "+", ".join(f"r={r} mm: {5/r*60/(2*np.pi):.0f} tr/min" for r in [0.5,2,20]))
