/* SPDX-License-Identifier: GPL-3.0-only
   Axes A et C de la r5 : couples de gravité pour chaque brut, ressort d'équilibrage sous l'axe (le centre de gravité
   est AU-DESSUS), accélérations, coupe au rayon réel, frein, perte d'énergie.
   node calc/transmissions.js -> resultats/transmissions.json */
const fs=require('node:fs'),path=require('node:path'),M=require('../model'),PR=require('../params'),MA=require('./masses');
const {DATA:D,HYP:h}=PR,arr=(v,n=1)=>+v.toFixed(n),PI=Math.PI,rad=a=>a*PI/180,am=a=>a/60*PI/180;
const TAILLES=[50,100,200],ANGLES=Array.from({length:45},(_,i)=>-110+5*i);
const RM=.07,DA=.22;                                   // maneton à 70 mm SOUS l'axe, point fixe 220 mm sous l'axe
const bras=A=>RM*DA*Math.sin(rad(A))/Math.sqrt(RM*RM+DA*DA-2*RM*DA*Math.cos(rad(A)));   // m, rappel vers A = 0
/* couple de gravité autour de A (N.m, positif = vers A croissant) ; bruts alu, avec leur rehausse */
const grav=c=>ANGLES.map(a=>MA.couple(a,M.brut(c)));
function equilibrage(){
 const g=Object.fromEntries(TAILLES.map(c=>[c,grav(c)]));
 const signe=Math.sign(g[200][ANGLES.indexOf(90)]);    // sens dans lequel la gravité bascule à +90
 const reste=(c,F)=>Math.max(...ANGLES.map((a,i)=>Math.abs(g[c][i]-signe*F*bras(a))));
 let F=0,pire=1e9;for(let f=0;f<=900;f+=5){const e=Math.max(...TAILLES.map(c=>reste(c,f)));if(e<pire){pire=e;F=f;}}
 /* ressort réglé pour chaque brut, pour comparaison */
 const regle=c=>{let b=[0,1e9];for(let f=0;f<=900;f+=5){const e=reste(c,f);if(e<b[1])b=[f,e];}return b;};
 return {force_N:F,sens:signe,bruts:Object.fromEntries(TAILLES.map(c=>[c,{gravite_max_Nm:arr(Math.max(...g[c].map(Math.abs))),
  residuel_ressort_unique_Nm:arr(reste(c,F)),force_reglee_N:regle(c)[0],residuel_regle_Nm:arr(regle(c)[1])}]))};}
const couple_residuel=(c,A,eq)=>Math.abs(MA.couple(A,M.brut(c))-eq.sens*eq.force_N*bras(A));
/* coin du brut le plus loin de chaque axe (m) */
function rayons(c){const p=M.brut(c),z=p.fixtureTop+c,h2=c/2;return {A:Math.hypot(z,h2*Math.SQRT2)/1000,C:h2*Math.SQRT2/1000};}
function calcul(){
 const eq=equilibrage(),R=D.reducteur,dispo=n=>Math.min(h.couple_moteur_1000_tr_min[n]*R.rapport*h.rendement,R.nominal);
 const k=h.deratageK*D.csf32.K1,bruts={};
 for(const c of TAILLES){const b=MA.berceau(M.home,M.brut(c)),r=rayons(c),F=h.effortSimultane;
  const accA=b.IA*h.alphaA,accC=b.IC*h.alphaC;
  const svcA=eq.bruts[c].residuel_ressort_unique_Nm+F*r.A+accA,svcC=F*r.C+accC;
  const axe=(svc,n,ray)=>({service_Nm:arr(svc),disponible_Nm:arr(dispo(n)),part_du_disponible:arr(svc/dispo(n),2),
   rayon_coin_mm:arr(ray*1000,0),mouvement_perdu_um:arr(am(h.hysteresis_arcmin)*ray*1e6,0),flexion_reducteur_50N_um:arr(F*ray/k*ray*1e6,0),
   momentane_sur_couple_moteur_max:arr(R.momentane/(D.moteur[n].T*R.rapport),2)});
  bruts[c]={masse_tournante_kg:arr(b.masse),cg_au_dessus_de_l_axe_mm:arr(b.cg[2],0),inertie_A_kg_m2:arr(b.IA,2),inertie_C_kg_m2:arr(b.IC,3),
   ...eq.bruts[c],A:axe(svcA,'A',r.A),C:axe(svcC,'C',r.C),
   A_ressort_regle:{service_Nm:arr(eq.bruts[c].residuel_regle_Nm+F*r.A+accA),part_du_disponible:arr((eq.bruts[c].residuel_regle_Nm+F*r.A+accA)/dispo('A'),2)},
   A_sans_ressort:{service_Nm:arr(eq.bruts[c].gravite_max_Nm+F*r.A+accA),part_du_disponible:arr((eq.bruts[c].gravite_max_Nm+F*r.A+accA)/dispo('A'),2)}};}
 const gmax=Math.max(...TAILLES.map(c=>eq.bruts[c].gravite_max_Nm));
 return {statut:'CALCUL sur HYPOTHÈSES (masses par densités, rendement, couple moteur à 1000 tr/min, accélérations)',
  ressort:{force_N:eq.force_N,maneton_mm:RM*1000,entraxe_mm:DA*1000,reference:null},bruts,
  perte_d_energie:{couple_tenu_Nm:2*R.rapport,gravite_max_Nm:gmax,note:'frein moteur (2 N.m) à travers le réducteur ; sans frein la tenue dépend de la réversibilité du réducteur, non mesurée',
   chute_sans_frein_ni_ressort:'le plateau bascule jusqu’en butée à ±110°'}};}
module.exports={calcul,couple_residuel};
if(require.main===module){const r=calcul();fs.writeFileSync(path.join(__dirname,'../resultats/transmissions.json'),JSON.stringify(r,null,1)+'\n');console.log(JSON.stringify(r,null,0));}
