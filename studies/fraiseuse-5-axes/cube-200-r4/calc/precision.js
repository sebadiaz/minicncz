/* SPDX-License-Identifier: GPL-3.0-only
   Budget d'erreur au coin du brut, r3 et r4 avec la MÊME méthode (flexion par éléments finis). Contributions hors
   structure : HYPOTHÈSES d'ordre de grandeur. node calc/precision.js */
const fs=require('node:fs'),path=require('node:path'),PR=require('../params'),C=require('../criteres.json');
const R=(...n)=>JSON.parse(fs.readFileSync(path.join(__dirname,...n),'utf8'));
const ST=R('../resultats/structure.json'),AC=R('../resultats/accessible.json'),TR=R('../resultats/transmissions.json'),T3=R('../../cube-200-r3/resultats/transmissions.json');
const h=PR.HYP,arr=(v,n=0)=>+v.toFixed(n),um=(rad,r)=>rad*r*1e6,am=a=>a/60*Math.PI/180;
/* mouvement perdu et erreur de transmission au coin, µm */
const TRANS={r3:{A:T3.A.jeu_au_coin_um,C:T3.C.jeu_au_coin_um,errA:um(.09/21.538*Math.PI/180,h.rayonCoin),errC:um(.09/6.222*Math.PI/180,h.rayonC)},
 r4:{A:um(am(h.hysteresis_arcmin),h.rayonCoin),C:um(am(h.hysteresis_arcmin),h.rayonC),errA:um(am(.5),h.rayonCoin),errC:um(am(.5),h.rayonC)}};
const MACHINE={dessine:{'vis X, Y, Z : jeu (C7 non préchargées)':35,'vis : pas C7 sur 200 mm':35,'équerrage et alignement':30,'dilatation (2 K)':18,'faux-rond broche et fraise':10,'roulements':5},
 ameliore:{'vis préchargées':5,'pas de vis compensé':8,'équerrage mesuré et compensé':10,'dilatation (1 K)':9,'faux-rond broche et fraise':8,'roulements':5}};
const rss=t=>Math.sqrt(Object.values(t).reduce((s,v)=>s+v*v,0));
function termes(rev,cas,mode){const t=TRANS[rev],S=ST.revisions[rev],p=Object.values(S.pesanteur_um.piece_par_A);
 const o={...MACHINE[cas],'pesanteur (variation avec A)':cas==='dessine'?Math.max(...p)-Math.min(...p):.3*(Math.max(...p)-Math.min(...p))};
 /* 3+2 : axe serré après approche dans le même sens, le mouvement perdu est en grande partie absorbé (25 % supposé) */
 const k=mode==='indexe'?.25:1;o['mouvement perdu A']=k*t.A;o['mouvement perdu C']=k*t.C;
 const codeur=cas==='ameliore';       // un codeur en sortie corrige l'erreur de position, PAS le mouvement perdu ni l'élasticité
 o['erreur de transmission A']=codeur?um(.002*Math.PI/180,h.rayonCoin):t.errA;o['erreur de transmission C']=codeur?um(.002*Math.PI/180,h.rayonC):t.errC;
 return o;}
function calcul(){const sc=[];
 for(const rev of ['r3','r4'])for(const cas of ['dessine','ameliore'])for(const mode of ['indexe','continu'])for(const F of C.efforts_etudies_N){
  const t=termes(rev,cas,mode),g=rss(t),d=AC.revisions[rev][mode].um_par_N_pire*F,dc=ST.revisions[rev][mode].um_par_N*F;
  sc.push({revision:rev,cas,mode,effort_N:F,flexion_um:arr(d),reste_um_rss:arr(g),total_um:arr(d+g),total_si_pires_positions_combinees_um:arr(dc+g)});}
 const cibles=Object.entries(C.precision_au_coin_um).map(([nom,c])=>{const o={nom,cible_um:c};
  for(const rev of ['r3','r4'])for(const cas of ['dessine','ameliore'])for(const mode of ['indexe','continu']){
   const g=rss(termes(rev,cas,mode)),k=AC.revisions[rev][mode].um_par_N_pire;o[rev+'_'+cas+'_'+mode+'_effort_max_N']=c>g?arr((c-g)/k,1):0;}
  return o;});
 return {note:'flexion = pire configuration XYZAC réellement atteignable (accessible.json) ; total = flexion + somme quadratique du reste',termes:{r4_dessine_continu:termes('r4','dessine','continu'),r4_dessine_indexe:termes('r4','dessine','indexe'),r4_ameliore_indexe:termes('r4','ameliore','indexe')},scenarios:sc,cibles};}
module.exports={calcul};
if(require.main===module){const r=calcul();fs.writeFileSync(path.join(__dirname,'../resultats/precision.json'),JSON.stringify(r,null,1)+'\n');console.log(JSON.stringify(r.cibles),JSON.stringify(r.scenarios.filter(s=>s.effort_N===50)));}
