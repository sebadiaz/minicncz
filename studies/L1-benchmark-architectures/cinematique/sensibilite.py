#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Sensibilite de la compliance et du debattement a la geometrie (HYPOTHESES), h=100 mm, F=100 N, k=10 N/um."""
import numpy as np
from tripode import *
def run(a,Rb,L,th):
    g=dict(a=a,Rb=Rb,L=L); k=10e3; worst=0; sw=0
    _,B0,A0,_,_=ik(0,0,0,g)
    for ps in np.radians(np.arange(0,360,5)):
        _,B,A,R,p=ik(0,th,ps,g); P=p+R@(100*Z); G=[]; kk=[]
        for i,f in enumerate(AZ):
            u=(A[i]-B[i])/L
            G+=[np.r_[u,np.cross(A[i]-P,u)], np.r_[tang(f),np.cross(A[i]-P,tang(f))]]; kk+=[k/u[2]**2,k]
            sw=max(sw,np.degrees(np.arccos(np.clip((R.T@u)@((A0[i]-B0[i])/L),-1,1))))
        G=np.array(G); C=np.linalg.inv(G.T@np.diag(kk)@G)[:3,:3]
        worst=max(worst,np.linalg.eigvalsh(C)[-1])
    return worst*1e5, sw
for a in [60,75,100]:
    for d in [0,45]:
        for L in [150,220]:
            out=[]
            for t in [0,30,45]:
                w,s=run(a,a+d,L,np.radians(t)); out.append(f"th={t}: {w:6.1f} um, rotule {s:4.1f} deg")
            print(f"a={a} Rb={a+d} L={L} | "+" | ".join(out))
