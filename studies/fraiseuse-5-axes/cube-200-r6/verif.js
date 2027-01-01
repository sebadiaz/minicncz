/* SPDX-License-Identifier: GPL-3.0-only
   Contrôles propres à la r6, par module. Même règle que ../cube-200-r4/verif.js : absent ou incomplet = jamais vrai. */
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const M=require('./model'),PR=require('./params'),VF=require('../cube-200-r4/verif');
const empreinte=()=>crypto.createHash('sha256').update(['model.js','params.js','calc/assemblage.py','calc/couples.js','calc/equilibrage.js','fem/machine.py','fem/fem.py','fem/etude.py','calc/precision.js','calc/efforts.js','calc/collisions.js','verif.js'].map(n=>fs.readFileSync(path.join(__dirname,n))).join('\0')).digest('hex').slice(0,16);
/* MODULE liaisons : pile coaxiale de l'axe C, en (rayon, z). Toute pièce tournante (C) doit être disjointe des pièces A. */
function coaxiale(extra=[]){const {m}=M.pose(M.home);
 const noms=['adaptateur C','reducteur C stator','reducteur C sortie','plateau C','moteur C'];
 const l=[...noms.map(n=>m.find(o=>o.id===n)).filter(Boolean),...extra];const fautes=[];
 for(const a of l)for(const b of l){if(a.g!=='C'||b.g!=='A')continue;
  const dz=Math.min(a.pos[2]+a.half[2],b.pos[2]+b.half[2])-Math.max(a.pos[2]-a.half[2],b.pos[2]-b.half[2]);
  const ra=[a.di?a.di/2:0,a.half[0]],rb=[b.di?b.di/2:0,b.half[0]],dr=Math.min(ra[1],rb[1])-Math.max(ra[0],rb[0]);
  if(dz>.01&&dr>.01)fautes.push(a.id+' / '+b.id);}
 return {pieces:l.length,fautes};}
/* MODULE serrage : couloir de clé devant la vis de bride C, brut monté, à chaque angle de 3+2 et pour chaque brut */
const ANGLES_32=[-90,-45,0,45,90],TAILLES=[50,100,200];
function cle(longueur=60,obstacle=null){const bloques=[];let n=0;
 for(const c of TAILLES)for(const A of ANGLES_32){const p=M.brut(c),{m}=M.pose({...M.home,A},p),v=m.find(o=>o.id==='vis serrage C');if(!v)return {essais:0,bloques:['vis absente']};
  const d=M.apply(M.rx(A),[0,-1,0]),k={...v,id:'cle',pos:M.add(v.pos,M.mul(d,4+longueur/2)),half:[8,8,longueur/2]};n++;
  const o=[...m,...(obstacle?[obstacle(k)]:[])].filter(o=>o.id!=='vis serrage C'&&M.overlap(k,o));if(o.length)bloques.push(c+'/'+A+' : '+o[0].id);}
 return {essais:n,bloques};}
const cleOK=r=>!!r&&r.essais===15&&Array.isArray(r.bloques)&&r.bloques.length===0;
/* MODULE serrage : le disque est rond ; distance radiale exacte (section y-z) entre l'axe et les supports de l'étrier */
function disqueLibre(extra=[]){const {m}=M.pose(M.home),d=m.find(o=>o.id==='disque A -1'),R=d.half[0],zp=M.P.pivotZ;let n=0,min=1e9;
 for(const o of [...m.filter(o=>o.id==='support etrier -1'||o.id==='pont etrier'),...extra]){n++;const dy=Math.max(Math.abs(o.pos[1])-o.half[1],0),dz=Math.max(Math.abs(o.pos[2]-zp)-o.half[2],0);min=Math.min(min,Math.hypot(dy,dz)-R);}
 return {pieces:n,jeu_mm:min};}                    // brut : jamais arrondi avant un seuil
/* MODULE géométrie : dégagement minimal sur une grille fine, trois bruts */
function degagement(){let min=1e9,paire=null,n=0;for(const c of TAILLES)for(let A=-110;A<=110;A+=2)for(let C=0;C<360;C+=10){n++;const x=M.distanceMin({...M.home,A,C},M.brut(c));if(x.d<min){min=x.d;paire=x.a+' / '+x.b;}}
 return {poses:n,min_mm:min,paire};}
/* MODULE géométrie : ±110° sur la même face et au même C (brut 200) */
function symetrie(){const p=M.brut(200),h=100,z0=p.fixtureTop+h,F=[[[1,0,0],(u,v)=>[h,u,v]],[[-1,0,0],(u,v)=>[-h,u,v]],[[0,1,0],(u,v)=>[u,h,v]],[[0,-1,0],(u,v)=>[u,-h,v]],[[0,0,1],(u,v)=>[u,v,h]]];
 const out={};for(const A of [-110,110]){let n=0;for(let C=0;C<360;C+=90)for(const [nn,f] of F)for(const u of [-h,0,h])for(const v of [-h,0,h]){const pt=f(u,v);pt[2]+=z0;if(M.access(A,C,pt,p,nn).approach)n++;}out[A]=n;}return out;}
/* MODULE résultats : structure.json complète et issue du modèle courant */
/* MODULE balayage : les poses de raffinement attendues sont RECALCULÉES ici, et chacune doit figurer dans les résultats */
const SERRE_MM=15,SERRE_MAX=200;
function posesAttendues(distance=(A,C)=>M.distanceMin({...M.home,A,C}).d){const vus=new Map();
 const essai=(A,C)=>{const k=A+'/'+C;if(!vus.has(k))vus.set(k,distance(A,C));};
 for(let A=-110;A<=110;A+=5)for(let C=0;C<360;C+=10)essai(A,C);
 const serres=[...vus].filter(([,d])=>d<SERRE_MM).sort((a,b)=>a[1]-b[1]).slice(0,SERRE_MAX);
 for(const [k] of serres){const [A,C]=k.split('/').map(Number);for(const dA of [-2,-1,0,1,2])for(const dC of [-4,-2,0,2,4])if(Math.abs(A+dA)<=110)essai(A+dA,(C+dC+360)%360);}
 return new Set(vus.keys());}
function balayageComplet(b,emp,attendues){if(!VF.balayage(b,45*36)||b.empreinte!==emp||!Array.isArray(b.poses_evaluees)||!VF.fini(b.distance_min_mm))return false;
 const faites=new Set(b.poses_evaluees);if(faites.size!==b.poses_evaluees.length||faites.size!==b.poses)return false;
 return attendues.size>=45*36&&[...attendues].every(k=>faites.has(k));}
/* seuil sur la valeur BRUTE : seule l'erreur d'arrondi binaire (1e-9) est tolérée, jamais 0,004 mm */
const auMoins=(v,seuil)=>VF.fini(v)&&v>=seuil-1e-9;
const REVS=['r3','r4','r5','r6'],MODES=['continu','indexe','indexe_bride_seule'];
function structureComplete(s,emp){if(!s||s.empreinte!==emp)return false;
 const bloc=b=>!!b&&b.sommets_couverts===8&&b.configurations>0&&MODES.every(m=>b[m]&&VF.positif(b[m].um_par_N_pire))&&b.pesanteur&&['structure_seule_um','torsion_A_seule_um','total_um'].every(k=>VF.positif(b.pesanteur[k]));
 return REVS.every(r=>bloc(s.comparaison_brut_200?.[r]))&&TAILLES.every(c=>bloc(s.r6_par_brut?.[c]));}
const resonance=(k_Nmm_rad,I)=>VF.positif(k_Nmm_rad)&&VF.positif(I)?Math.sqrt(k_Nmm_rad/1000/I)/(2*Math.PI):null;
module.exports={auMoins,posesAttendues,balayageComplet,empreinte,disqueLibre,coaxiale,cle,cleOK,degagement,symetrie,structureComplete,resonance,REVS,MODES,TAILLES};
