/* SPDX-License-Identifier: GPL-3.0-only
   Équilibrage de A : vérin à gaz en COMPRESSION ancré au-dessus de l'axe, maneton sous l'axe. Rappel vers A = 0.
   Force choisie par brut dans une liste (0 = vérin retiré). Progressivité et frottement SUPPOSÉS.
   node calc/equilibrage.js -> resultats/equilibrage.json */
const fs=require('node:fs'),path=require('node:path'),M=require('../model'),PR=require('../params'),MA=require('./masses');
const h=PR.HYP,{bras:rm,ancrage:da}=PR.GEOM.verin,rad=a=>a*Math.PI/180,arr=(v,n=1)=>+v.toFixed(n),TAILLES=[50,100,200];
const ANGLES=Array.from({length:45},(_,i)=>-110+5*i);
const longueur=A=>Math.sqrt(rm*rm+da*da+2*rm*da*Math.cos(rad(A)));                 // mm
const LMAX=longueur(0),LMIN=longueur(110);
const force=(F1,A)=>F1*(1+h.verinProgressivite*(h.verinEtendu_mm-longueur(A))/h.verinCourse_mm);      // N ; F1 = force vérin étendu
const couple_verin=(F1,A)=>F1?force(F1,A)*rm*da*Math.sin(rad(A))/longueur(A)/1000:0; // N.m, dirigé vers A = 0
const frottement=(F1,A)=>F1?h.verinFrottement_N*rm*da*Math.abs(Math.sin(rad(A)))/longueur(A)/1000:0;
/* couple de gravité (N.m, positif vers A croissant), vérin retiré du modèle : il ne fait pas partie du berceau */
const gravite=(c,A)=>MA.couple(A,M.brut(c));
/* le vérin rappelle vers 0 : il s'oppose à une gravité qui écarte de 0 */
const residuel=(c,F1,A)=>{const g=gravite(c,A),s=Math.sign(A)||1;return Math.abs(g-s*Math.abs(couple_verin(F1,A)));};
const pire=(c,F1)=>Math.max(...ANGLES.map(A=>residuel(c,F1,A)+frottement(F1,A)));
function calcul(){
 const bruts={};for(const c of TAILLES){let F=0,e=1e9;for(const f of h.verinForces_N){const v=pire(c,f);if(v<e){e=v;F=f;}}
  bruts[c]={force_N:F,gravite_max_Nm:arr(Math.max(...ANGLES.map(A=>Math.abs(gravite(c,A))))),residuel_max_Nm:arr(e),
   /* si on laisse le réglage d'un autre brut : erreur de manipulation */
   avec_le_reglage_200_Nm:null};}
 for(const c of TAILLES)bruts[c].avec_le_reglage_200_Nm=arr(pire(c,bruts[200].force_N));
 return {statut:'CALCUL ; progressivité, frottement et catalogue de forces supposés',bras_mm:rm,ancrage_mm:da,
  longueur_mm:{A0:arr(LMAX),A110:arr(LMIN),course:arr(LMAX-LMIN)},
  verin_requis:{longueur_etendue_min_mm:Math.ceil(LMAX+5),longueur_comprimee_max_mm:Math.floor(LMIN-5),course_min_mm:Math.ceil(LMAX-LMIN+10),reference:'ACE GS-15-150 : étendu 347, comprimé 197 (entraxe estimé), 40 à 400 N'},
  angles_deg:ANGLES,residuel_par_angle_Nm:Object.fromEntries(TAILLES.map(c=>[c,ANGLES.map(A=>arr((Math.sign(A)||1)*(Math.abs(couple_verin(bruts[c].force_N,A)))-gravite(c,A),2))])),bruts};}
module.exports={calcul,gravite,couple_verin,longueur};
if(require.main===module){const r=calcul();fs.writeFileSync(path.join(__dirname,'../resultats/equilibrage.json'),JSON.stringify(r)+'\n');console.log(r.longueur_mm,r.verin_requis,r.bruts);}
