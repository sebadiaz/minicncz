/* SPDX-License-Identifier: GPL-3.0-only
   Stabilité du bâti (centre de gravité total contre les quatre appuis du banc) et comparaison r3 / r4 / r5 des
   grandeurs lues dans chaque modèle. Masses par densités : ordre de grandeur.  node calc/comparaison.js */
const fs=require('node:fs'),path=require('node:path'),ICI=__dirname,MA=require('./masses');
function mesure(rev){const M=require(path.join(ICI,'../..',rev,'model.js')),P=M.P,L=P.limitY;
 const banc=M.pose(M.home).m.find(o=>o.id==='banc'),ap={x:[banc.pos[0]-banc.half[0],banc.pos[0]+banc.half[0]],y:[banc.pos[1]-banc.half[1],banc.pos[1]+banc.half[1]]};
 let marge=1e9,haut=0,masse=0;
 for(const Y of [-L,0,L])for(const A of [-110,0,110])for(const X of [-P.limitX,0,P.limitX]){const {m}=M.pose({...M.home,X,Y,A});let w=0,s=[0,0,0];
  for(const o of m){const k=MA.masse(o);w+=k;s=M.add(s,M.mul(o.pos,k));}const c=M.mul(s,1/w);masse=w;haut=Math.max(haut,c[2]+24);
  marge=Math.min(marge,c[0]-ap.x[0],ap.x[1]-c[0],c[1]-ap.y[0],ap.y[1]-c[1]);}
 const {m}=M.pose(M.home),o=n=>m.find(x=>x.id.startsWith(n)),dim=x=>x?x.half.map(v=>Math.round(2*v)).join(' × '):'—';
 return {revision:rev,masse_totale_estimee_kg:+masse.toFixed(0),cg_hauteur_max_mm:+haut.toFixed(0),marge_au_bord_du_banc_mm:+marge.toFixed(0),
  /* accélération horizontale qui décollerait un appui : g x marge / hauteur */
  acceleration_de_bascule_m_s2:+(9.81*marge/haut).toFixed(1),courses_mm:[2*P.limitX,2*P.limitY,2*P.limitZ].join(' × '),
  banc_mm:dim(banc),plateau_mm:dim(o('plateau C')),joue_mm:dim(o('joue berceau')),rail_Y_mm:dim(o('rail Y')),coulant_mm:dim(o('coulant Z'))};}
const r=['cube-200-r3','cube-200-r4','cube-200-r5'].map(mesure);
fs.writeFileSync(path.join(ICI,'../resultats/comparaison.json'),JSON.stringify({statut:'CALCUL géométrique, masses par densités supposées',revisions:r},null,1)+'\n');console.table(r);
