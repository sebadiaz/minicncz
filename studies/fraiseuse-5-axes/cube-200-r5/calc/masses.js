/* SPDX-License-Identifier: GPL-3.0-only
   Masses, centres de gravité et inerties des volumes du modèle (densités supposées, masses lues ou de référence
   pour réducteur et moteurs). */
const M=require('../model'),PR=require('../params');
const ALU=2.7e-6,ACIER=7.85e-6;                                     // kg/mm3
// réducteur : 1,0 + 2,2 = 3,2 kg, comme en éléments finis
const FIXE=[[/^reducteur [AC] sortie/,1.0],[/^reducteur [AC] stator/,2.2],[/^moteur C$/,PR.DATA.moteur.C.masse]];   // sortie : part tournante supposée de 3,2 kg
const REGLE=[[/^arbre|^disque|vis |^rehausse|^maneton/,ACIER],[/^carter|^brut/,ALU],[/.*/,ALU]];
function volume(o){const [x,y,z]=o.half.map(v=>2*v);return o.shape==='cyl'?Math.PI*x*x/4*z:o.shape==='tube'?Math.PI*(x*x-o.di*o.di)/4*z:x*y*z;}
function masse(o){const f=FIXE.find(([r])=>r.test(o.id));if(f)return f[1];return volume(o)*REGLE.find(([r])=>r.test(o.id))[1];}
function inertie(o,u){const m=masse(o),[a,b,c]=o.half.map(v=>2*v/1000),loc=o.r.map(v=>M.dot(v,u));
 let I;if(o.shape==='box')I=[m*(b*b+c*c)/12,m*(a*a+c*c)/12,m*(a*a+b*b)/12];
 else{const R=a/2,t=m*(3*R*R+c*c)/12;I=[t,t,m*R*R/2];}
 return I.reduce((s,v,i)=>s+v*loc[i]**2,0);}
function berceau(q,p=M.P){const {m}=M.pose(q,p);let M0=0,S=[0,0,0],IA=0,IC=0;const pivot=[0,0,p.pivotZ],items=[];
 const axeC=M.apply(M.rx(q.A),[0,0,1]);
 for(const o of m.filter(o=>o.g==='A'||o.g==='C')){const w=masse(o),r=M.sub(o.pos,pivot);items.push({id:o.id,g:o.g,m:w,r});
  M0+=w;S=M.add(S,M.mul(r,w));IA+=inertie(o,[1,0,0])+w*((r[1]/1000)**2+(r[2]/1000)**2);
  if(o.g==='C'){const rp=M.sub(r,M.mul(axeC,M.dot(r,axeC)));IC+=inertie(o,axeC)+w*(Math.hypot(...rp)/1000)**2;}}
 return {masse:M0,cg:M.mul(S,1/M0),IA,IC,items};}
function couple(A,p=M.P){const b=berceau({...M.home,A},p);return -b.masse*9.81*b.cg[1]/1000;}
module.exports={masse,inertie,berceau,couple};
