/* SPDX-License-Identifier: GPL-3.0-only
   Controle de montage, en plus de analyse.js : TOUTES les paires de boites, a des poses extremes outil retire,
   interpenetration de plus de 0,5 mm. Seuls les contacts nommes ci-dessous sont admis (guidages, arbres dans leurs
   paliers, pieces d'un meme assemblage). Verifie aussi que chaque patin reste entierement sur son rail.
   node check_montage.js */
const fs=require('node:fs'),path=require('node:path'),M=require('./model');
const ADMIS=[                                                          // [motif, motif, raison]
 [/^patin Y/,/^rail Y|^semelle Y|^pied portique|^noix Y/,'guidage Y'],[/^noix Y/,/^vis Y|^pied portique|^rail Y/,'entrainement Y'],
 [/^patin X/,/^rail X|^chariot X|^noix X/,'guidage X'],[/^noix X/,/^vis X|^chariot X|^rail X/,'entrainement X'],
 [/^patin Z/,/^rail Z|^chariot X|^coulant Z|^noix Z|^patin X|^noix X/,'guidage Z'],[/^noix Z/,/^vis Z|^chariot X|^coulant Z|^noix X|^patin X/,'entrainement Z'],
 [/^rail Z|^vis Z/,/^coulant Z|^support haut|^moteur Z/,'monte sur le coulant'],[/^support haut/,/^coulant Z|^moteur Z/,'assemblage Z'],
 [/^arbre A/,/^roulement A|^palier A|^flasque A|^joue|^disque|^poulie|^traverse berceau/,'arbre A'],[/^roulement A/,/^palier A|^flasque A/,'logement'],
 [/^joue/,/^traverse berceau/,'berceau'],[/^traverse berceau/,/^corps motorisation C|^palier C|^moteur C|^patte bride/,'logements dans la traverse (A DESSINER)'],
 [/^corps motorisation C/,/^palier C|^moteur C/,'groupe C'],[/^palier C/,/^plateau C|^moteur C/,'groupe C'],
 [/^bride/,/^plateau C|^patte bride/,'mors de bride'],[/^plateau C/,/^interface/,'fixation'],[/^interface/,/^brut/,'fixation'],
 [/^collier|^equerre/,/^broche|^coulant Z|^rail Z|^equerre|^collier/,'tete'],[/^broche/,/^nez/,'tete'],[/^nez/,/^fraise/,'tete'],
 [/^flasque A/,/^palier A|^drive/,'flasque'],[/^support etrier/,/^banc|^patte etrier/,'etrier'],[/^patte etrier/,/^plaquette/,'etrier'],
 [/^semelle|^palier A|^support/,/^banc|^semelle/,'pose sur le banc'],[/^patte moteur Y/,/^moteur Y|^banc|^semelle Y/,'moteur Y'],
 [/^plaque rails X/,/^traverse portique|^rail X|^support moteur X|^montant/,'portique'],[/^montant portique/,/^traverse portique|^pied portique|^support moteur X/,'portique'],
 [/^support moteur X/,/^traverse portique|^moteur X|^vis X/,'moteur X'],[/^moteur X/,/^vis X/,'moteur X'],[/^moteur Y/,/^vis Y/,'moteur Y'],
  [/^rail Y/,/^semelle Y/,'rail pose'],
 [/^arbre relais/,/^support arbre relais|^poulie relais/,'arbre relais'],[/^support arbre relais/,/^banc/,'pose'],[/^moteur A/,/^platine moteur A|^flasque moteur A|^pignon moteur A/,'moteur A'],
 [/^platine moteur A/,/^flasque moteur A|^colonne moteur A/,'support A'],[/^flasque moteur A/,/^colonne moteur A/,'support A'],[/^colonne moteur A/,/^banc/,'pose'],
 [/^courroie A2/,/^poulie A|^poulie relais petite/,'courroie'],[/^courroie A1/,/^poulie relais grande|^pignon moteur A/,'courroie'],
 [/^manivelle/,/^arbre A|^maneton/,'manivelle'],[/^maneton/,/^cable maneton/,'cable accroche'],[/^cable/,/^poulie equilibrage|^ressort|^cable/,'cable'],
 [/^axe poulie/,/^poulie equilibrage|^mat poulie/,'poulie'],[/^mat poulie/,/^banc/,'pose'],[/^ancrage ressort/,/^banc|^ressort/,'pose'],
 [/^arbre C/,/^plateau C|^palier C|^traverse berceau|^corps motorisation C|^poulie C/,'axe C dans le palier et son logement'],
 [/^poulie C|^pignon C|^courroie C/,/^traverse berceau|^corps motorisation C|^palier C|^courroie C|^poulie C|^pignon C/,'transmission C logee (A DESSINER)'],
 [/^moteur C/,/^pignon C|^courroie C/,'moteur C'],[/^frein Z/,/^moteur Z|^vis Z|^support haut/,'frein sur la vis']];
const admis=(a,b)=>ADMIS.some(([x,y])=>(x.test(a)&&y.test(b))||(x.test(b)&&y.test(a)));
const poses=[M.home];
for(const X of [-200,0,200])for(const Y of [-200,0,200])poses.push({X,Y,Z:150,A:0,C:0});
for(const Z of [-150,0])for(const X of [-200,200])poses.push({X,Y:200,Z,A:0,C:0});
for(const A of [-110,-90,-45,45,90,110])for(const C of [0,45,90,180])poses.push({...M.home,A,C});
const vus={};
for(const q of poses){const {m}=M.pose(q);
 for(let i=0;i<m.length;i++)for(let j=i+1;j<m.length;j++){const a=m[i],b=m[j];
  if(admis(a.id,b.id)||(a.g===b.g&&a.id.slice(0,6)===b.id.slice(0,6)))continue;
  if(M.overlap(a,b,-0.5)){const k=[a.id,b.id].sort().join(' / ');vus[k]=vus[k]||q;}}}
// patins sur leurs rails, aux deux bouts de course
const hors=[];
for(const [patin,rail,axe,cle,lim] of [['patin X','rail X',0,'X',200],['patin Y','rail Y',1,'Y',200],['patin Z','rail Z',2,'Z',150]])
 for(const v of [-lim,0,lim]){const {m}=M.pose({X:0,Y:0,Z:150,A:0,C:0,[cle]:v});
  for(const p of m.filter(o=>o.id.startsWith(patin))){const d=o=>[o.pos[axe]-o.half[axe],o.pos[axe]+o.half[axe]],[a,b]=d(p);
   if(!m.filter(o=>o.id.startsWith(rail)).some(r=>{const [c,e]=d(r);return a>=c-1e-6&&b<=e+1e-6&&Math.abs(r.pos[(axe+1)%3]-p.pos[(axe+1)%3])<80}))hors.push(p.id+' a '+cle+'='+v);}}
const res={poses:poses.length,interpenetrations:Object.keys(vus).sort(),patins_hors_rail:hors};
res.etat=res.interpenetrations.length||hors.length?'FAIL':'PASS';
fs.writeFileSync(path.join(__dirname,'montage.json'),JSON.stringify(res,null,1)+'\n');console.log(res);
