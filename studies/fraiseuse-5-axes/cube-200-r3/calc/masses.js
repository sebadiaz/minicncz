/* SPDX-License-Identifier: GPL-3.0-only
   Masses, centres de gravité et inerties tirés des volumes du modèle. HYPOTHÈSE de densité et de remplissage,
   sauf masses constructeur (poulies, RB 8016). */
const M=require('../model'),PR=require('../params');
const ALU=2.7e-6,ACIER=7.85e-6;                                     // kg/mm3
const FIXE=[[/^RB8016 bague int/,PR.DATA.rb8016.masse/2],[/^RB8016 bague ext/,PR.DATA.rb8016.masse/2],
 [/^poulie A$/,PR.DATA.poulie.P112_25.masse],[/^poulie C$/,PR.DATA.poulie.P112_15.masse],[/^pignon C$/,PR.DATA.poulie.P18_15.masse],
 [/^pignon moteur A/,PR.DATA.poulie.P18_15.masse],[/^poulie relais petite/,PR.DATA.poulie.P26_25.masse],[/^poulie relais grande/,PR.DATA.poulie.P90_15.masse],
 [/^moteur [AC]$/,1.1],[/^ecrou KMT8/,PR.DATA.kmt8.masse]];                     // moteurs 1,1 kg : hypothèse
const REGLE=[[/^joue/,ALU,.51],[/^arbre|^disque|^bout d arbre|vis /,ACIER,1],[/^courroie/,1.2e-6,1],[/^carter/,ALU,1],[/^brut/,ALU,1],[/^verin/,ACIER,.4],[/.*/,ALU,1]];
function volume(o){const [x,y,z]=o.half.map(v=>2*v);return o.shape==='cyl'?Math.PI*x*x/4*z:o.shape==='tube'?Math.PI*(x*x-o.di*o.di)/4*z:x*y*z;}
function masse(o){const f=FIXE.find(([r])=>r.test(o.id));if(f)return f[1];const [,rho,k]=REGLE.find(([r])=>r.test(o.id));return volume(o)*rho*k;}
/* inertie propre d'un solide autour d'un axe unitaire u (repère monde), kg·m² */
function inertie(o,u){const m=masse(o),[a,b,c]=o.half.map(v=>2*v/1000),loc=o.r.map(v=>M.dot(v,u));
 let I;if(o.shape==='box')I=[m*(b*b+c*c)/12,m*(a*a+c*c)/12,m*(a*a+b*b)/12];
 else{const R=a/2,ri=(o.di||0)/2000,t=m*(3*(R*R+ri*ri)+c*c)/12;I=[t,t,m*(R*R+ri*ri)/2];}
 return I.reduce((s,v,i)=>s+v*loc[i]**2,0);}
/* pièces en mouvement avec A (groupes A et C) */
function berceau(q,p=M.P){const {m}=M.pose(q,p);let M0=0,S=[0,0,0],IA=0,IC=0;const pivot=[0,0,p.pivotZ];const items=[];
 const axeC=M.apply(M.rx(q.A),[0,0,1]);
 for(const o of m.filter(o=>o.g==='A'||o.g==='C')){const w=masse(o),r=M.sub(o.pos,pivot);items.push({id:o.id,g:o.g,m:w,r});
  M0+=w;S=M.add(S,M.mul(r,w));IA+=inertie(o,[1,0,0])+w*((r[1]/1000)**2+(r[2]/1000)**2);
  if(o.g==='C'){const rp=M.sub(r,M.mul(axeC,M.dot(r,axeC)));IC+=inertie(o,axeC)+w*(Math.hypot(...rp)/1000)**2;}}
 return {masse:M0,cg:M.mul(S,1/M0),IA,IC,items};}
/* couple de gravité autour de A (N·m, signé) */
function couple(A,p=M.P){const b=berceau({...M.home,A},p);return -b.masse*9.81*b.cg[1]/1000;}
module.exports={masse,inertie,berceau,couple};
