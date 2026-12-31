/* SPDX-License-Identifier: GPL-3.0-only
   Budget d'erreur au coin, r5 par taille de brut, « dessiné » seulement pour les termes hors structure repris de r4.
   Pesanteur : différence VECTORIELLE par rapport à A = 0 (correction de la revue r4).  node calc/precision.js */
const fs=require('node:fs'),path=require('node:path'),PR=require('../params'),C=require('../criteres.json');
const R=n=>JSON.parse(fs.readFileSync(path.join(__dirname,'../resultats',n),'utf8'));
const h=PR.HYP,arr=(v,n=0)=>+v.toFixed(n),am=a=>a/60*Math.PI/180;
const MACHINE={dessine:{'vis X, Y, Z : jeu (C7 non préchargées)':35,'vis : pas C7 sur 200 mm':35,'équerrage et alignement':30,'dilatation (2 K)':18,'faux-rond broche et fraise':10,'roulements':5},
 ameliore:{'vis préchargées':5,'pas de vis compensé':8,'équerrage mesuré et compensé':10,'dilatation (1 K)':9,'faux-rond broche et fraise':8,'roulements':5}};
const rss=t=>Math.sqrt(Object.values(t).reduce((s,v)=>s+v*v,0));
function calcul(){const ST=R('structure.json'),TR=R('transmissions.json'),bruts={};
 for(const [c,S] of Object.entries(ST.tailles)){const t=TR.bruts[c],o={};
  for(const cas of ['dessine','ameliore'])for(const mode of ['indexe','continu']){
   const rA=t.A.rayon_coin_mm/1000,rC=t.C.rayon_coin_mm/1000,k=mode==='indexe'?.25:1,g=S.pesanteur_um.ecart_max_a_A0;
   const termes={...MACHINE[cas],'pesanteur (écart à A = 0)':cas==='dessine'?g:.3*g,'mouvement perdu A':k*am(h.hysteresis_arcmin)*rA*1e6,'mouvement perdu C':k*am(h.hysteresis_arcmin)*rC*1e6,
    'erreur de transmission A':(cas==='dessine'?am(.5):.002*Math.PI/180)*rA*1e6,'erreur de transmission C':(cas==='dessine'?am(.5):.002*Math.PI/180)*rC*1e6};
   const reste=rss(termes),s=S[mode].um_par_N_pire;
   o[cas+'_'+mode]={termes_um:Object.fromEntries(Object.entries(termes).map(([n,v])=>[n,arr(v,1)])),reste_um_rss:arr(reste),
    total_um:Object.fromEntries(C.efforts_etudies_N.map(F=>[F,arr(s*F+reste)])),
    effort_max_N:Object.fromEntries(Object.entries(C.precision_au_coin_um).map(([n,x])=>[n,x>reste?arr((x-reste)/s,1):0]))};}
  bruts[c]=o;}
 return {note:'flexion = pire configuration XYZAC atteignable ; total = flexion + somme quadratique du reste (supposé)',bruts};}
module.exports={calcul};
if(require.main===module){const r=calcul();fs.writeFileSync(path.join(__dirname,'../resultats/precision.json'),JSON.stringify(r,null,1)+'\n');console.log(JSON.stringify(Object.fromEntries(Object.entries(r.bruts).map(([c,o])=>[c,Object.fromEntries(Object.entries(o).map(([k,v])=>[k,[v.total_um['50'],v.effort_max_N]]))]))));}
