/* SPDX-License-Identifier: GPL-3.0-only
   Couple signé autour de A (N.m, positif vers A croissant) restant après équilibrage, pour r3 à r6, tel que chaque
   révision est dessinée. node calc/couples.js  (JSON sur la sortie) */
const path=require('node:path'),fs=require('node:fs');
const dir=r=>path.join(__dirname,'../../cube-200-'+r),rad=a=>a*Math.PI/180,A=[-90,-45,0,45,90];
const out={};
/* frottement du vérin (même force supposée partout) : hystérésis, comptée dans le sens défavorable */
const H=require('../params').HYP,avec=(v,F,a,rm,da,s)=>{const d=F?H.verinFrottement_N*rm*da*Math.abs(Math.sin(rad(a)))/Math.sqrt(rm*rm+da*da+s*2*rm*da*Math.cos(rad(a))):0;return (Math.sign(v)||1)*(Math.abs(v)+d);};
for(const r of ['r3','r4']){const MA=require(dir(r)+'/calc/masses'),e=JSON.parse(fs.readFileSync(dir(r)+'/resultats/transmissions.json')).equilibrage;
 out[r]={200:Object.fromEntries(A.map(a=>[a,avec(MA.couple(a)+e.sens*e.force_N*.08*.25*Math.sin(rad(a))/Math.sqrt(.08**2+.25**2+2*.08*.25*Math.cos(rad(a))),e.force_N,a,.08,.25,1)]))};}
{const MA=require(dir('r5')+'/calc/masses'),M=require(dir('r5')+'/model.js'),e=JSON.parse(fs.readFileSync(dir('r5')+'/resultats/transmissions.json'));
 const F=e.ressort?.force_N??155,sens=Math.sign(MA.couple(90,M.brut(200)));
 out.r5={200:Object.fromEntries(A.map(a=>[a,avec(MA.couple(a,M.brut(200))-sens*F*.07*.22*Math.sin(rad(a))/Math.sqrt(.07**2+.22**2-2*.07*.22*Math.cos(rad(a))),F,a,.07,.22,-1)]))};}
{const E=require('./equilibrage'),r=E.calcul();out.r6={};
 for(const c of [50,100,200])out.r6[c]=Object.fromEntries(A.map(a=>[a,avec(E.gravite(c,a)-Math.sign(a)*Math.abs(E.couple_verin(r.bruts[c].force_N,a)),r.bruts[c].force_N,a,.06,.25,1)]));
 /* vérin absent avec le brut de 200 : oubli ou panne */
 out.r6_sans_verin={200:Object.fromEntries(A.map(a=>[a,E.gravite(200,a)]))};}
console.log(JSON.stringify(out));
