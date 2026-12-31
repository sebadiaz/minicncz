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
 [/^arbre A/,/^roulement A|^palier A|^couvercle A|^entretoise A|^ecrou|^joue|^disque|^poulie A|^aile|^pont/,'arbre A'],
 [/^roulement A/,/^palier A|^couvercle A|^entretoise A|^ecrou/,'logement A'],[/^couvercle A|^entretoise A/,/^palier A|^ecrou/,'logement A'],
 [/^joue/,/^pont|^aile|^fond berceau/,'berceau'],[/^pont|^traverse logement/,/^aile|^pont|^fond de logement|^logement|^patte bride|^traverse logement/,'traverse fabriquee'],
 [/^colonnette C/,/^pont|^platine moteur C|^aile|^traverse logement/,'support moteur C'],[/^platine moteur C/,/^moteur C|^pignon C|^vis blocage moteur C|^vis tension C|^colonnette/,'platine C'],
 [/^vis tension C/,/^platine moteur C|^joue berceau 1|^tete vis tension C/,'vis en traction, percage de la joue'],[/^tete vis tension C/,/^joue berceau 1/,'tete logee'],
 [/^fond berceau/,/^aile|^joue|^fond berceau/,'fond visse'],
 [/^graisseur/,/^logement C/,'graisseur visse'],[/^patte bride/,/^bride plateau|^pont|^couvercle C|^logement C/,'patte'],[/^bride plateau C/,/^bride plateau C/,'etrier de bride'],
 [/^plateau C/,/^interface/,'fixation'],[/^interface/,/^palette|^vis palette/,'fixation'],[/^palette/,/^brut|^vis palette/,'fixation'],
 [/^bout d arbre C/,/^poulie C/,'poulie sur son arbre'],[/^pignon C/,/^moteur C|^courroie C/,'moteur C'],[/^poulie C/,/^courroie C/,'courroie C'],
 [/^collier|^equerre/,/^broche|^coulant Z|^rail Z|^equerre|^collier/,'tete'],[/^broche/,/^nez/,'tete'],[/^nez/,/^fraise/,'tete'],
 [/^support etrier/,/^banc|^patte etrier/,'etrier'],[/^patte etrier/,/^plaquette/,'etrier'],[/^doigt butee/,/^disque frein/,'doigt sur le disque'],
 [/^butee A/,/^colonne butee/,'butee'],[/^colonne butee/,/^pied butee/,'butee'],[/^pied butee/,/^banc/,'pose'],
 [/^ecrou/,/^palier A/,'alesage du palier'],[/^patte carter A/,/^patte carter A|^carter A/,'support carter'],
 [/^semelle|^palier A|^support|^patte verin|^patte carter/,/^banc|^semelle/,'pose sur le banc'],[/^patte moteur Y/,/^moteur Y|^banc|^semelle Y/,'moteur Y'],
 [/^plaque rails X/,/^traverse portique|^rail X|^support moteur X|^montant/,'portique'],[/^montant portique/,/^traverse portique|^pied portique|^support moteur X/,'portique'],
 [/^support moteur X/,/^traverse portique|^moteur X|^vis X/,'moteur X'],[/^moteur X/,/^vis X/,'moteur X'],[/^moteur Y/,/^vis Y/,'moteur Y'],[/^rail Y/,/^semelle Y/,'rail pose'],
 [/^arbre relais/,/^roulement relais|^logement relais|^poulie relais|^platine relais|^bride logement relais/,'arbre relais (traverse la lumiere de la platine)'],
 [/^roulement relais/,/^logement relais|^bride logement relais/,'logement (bride alesee)'],[/^logement relais/,/^platine relais|^bride logement relais/,'coulisseau'],[/^bride logement relais/,/^platine relais|^vis tension A2|^vis blocage relais/,'coulisseau'],
 [/^platine relais/,/^pied platine relais|^butee vis A2|^vis tension A2|^contre-ecrou A2/,'platine'],[/^pied platine relais/,/^banc/,'pose'],
 [/^butee vis A2|^contre-ecrou A2/,/^vis tension A2/,'tension A2'],
 [/^moteur A/,/^platine moteur A|^pignon moteur A/,'moteur A'],[/^platine moteur A/,/^pied platine moteur A|^pignon moteur A/,'equerre A'],
 [/^pied platine moteur A/,/^banc|^vis blocage moteur A|^vis tension A1/,'coulisse A'],[/^butee vis A1|^contre-ecrou A1/,/^vis tension A1|^banc/,'tension A1'],
 [/^courroie A2/,/^poulie A|^poulie relais petite/,'courroie'],[/^courroie A1/,/^poulie relais grande|^pignon moteur A/,'courroie'],
 [/^carter A/,/^carter A|^patte carter A/,'carter'],
 [/^manivelle/,/^arbre A|^maneton/,'manivelle'],[/^maneton/,/^verin tige/,'verin accroche'],[/^verin corps/,/^verin tige|^patte verin/,'verin'],
 [/^frein Z/,/^moteur Z|^vis Z|^support haut/,'frein sur la vis']];
const COAXIAL=new Set(M.COAX.map(c=>c[0]));
const nom=id=>id.replace(/( [+-]?\d+)+$/,'');          // seuls les exemplaires d'une meme piece sont ignores entre eux
const admis=(a,b)=>ADMIS.some(([x,y])=>(x.test(a)&&y.test(b))||(x.test(b)&&y.test(a)));
const poses=[M.home];
for(const X of [-200,0,200])for(const Y of [-200,0,200])poses.push({X,Y,Z:150,A:0,C:0});
for(const Z of [-150,0])for(const X of [-200,200])poses.push({X,Y:200,Z,A:0,C:0});
for(const A of [-110,-90,-45,45,90,110])for(const C of [0,45,90,180])poses.push({...M.home,A,C});
for(const k of ['regA1','regA2','regC'])for(const v of [-6,6])for(const A of [-110,-60,0,60,110])poses.push({...M.home,A,p:{...M.P,[k]:v}});
const vus={};
for(const q of poses){const {m}=M.pose(q,q.p||M.P);
 for(let i=0;i<m.length;i++)for(let j=i+1;j<m.length;j++){const a=m[i],b=m[j];
  if(admis(a.id,b.id)||(a.g===b.g&&nom(a.id)===nom(b.id))||(COAXIAL.has(a.id)&&COAXIAL.has(b.id)))continue;
  if(M.overlap(a,b,-0.5)){const k=[a.id,b.id].sort().join(' / ');vus[k]=vus[k]||q;}}}
// Pièces en mouvement RELATIF : aucune interpénétration de plus de 0,5 mm hors des guidages nommés ici, quoi que dise ADMIS.
const GUIDES=[[/^patin Y/,/^rail Y/],[/^patin X/,/^rail X/],[/^patin Z/,/^rail Z/],[/^noix Y/,/^vis Y/],[/^noix X/,/^vis X/],[/^noix Z/,/^vis Z/],
 [/^arbre A/,/^(roulement A|couvercle A|entretoise A|palier A)/],[/^ecrou/,/^(palier A|roulement A|couvercle A)/],[/^arbre relais/,/^(roulement relais|logement relais|bride logement relais|platine relais)/],
 [/^poulie A/,/^courroie A2/],[/^maneton/,/^verin tige/],[/^poulie C/,/^courroie C/]];
const guide=(a,b)=>GUIDES.some(([x,y])=>(x.test(a)&&y.test(b))||(x.test(b)&&y.test(a)));
const relatif={},groupe=o=>o.g;
for(const q of poses){const {m}=M.pose(q,q.p||M.P);
 for(let i=0;i<m.length;i++)for(let j=i+1;j<m.length;j++){const a=m[i],b=m[j];
  if(groupe(a)===groupe(b)||guide(a.id,b.id)||(COAXIAL.has(a.id)&&COAXIAL.has(b.id)))continue;
  if(M.overlap(a,b,-0.5))relatif[[a.id,b.id].sort().join(' / ')]=1;}}
// patins sur leurs rails, aux deux bouts de course
const hors=[];
for(const [patin,rail,axe,cle,lim] of [['patin X','rail X',0,'X',200],['patin Y','rail Y',1,'Y',200],['patin Z','rail Z',2,'Z',150]])
 for(const v of [-lim,0,lim]){const {m}=M.pose({X:0,Y:0,Z:150,A:0,C:0,[cle]:v});
  for(const p of m.filter(o=>o.id.startsWith(patin))){const d=o=>[o.pos[axe]-o.half[axe],o.pos[axe]+o.half[axe]],[a,b]=d(p);
   if(!m.filter(o=>o.id.startsWith(rail)).some(r=>{const [c,e]=d(r);return a>=c-1e-6&&b<=e+1e-6&&Math.abs(r.pos[(axe+1)%3]-p.pos[(axe+1)%3])<80}))hors.push(p.id+' a '+cle+'='+v);}}
const res={poses:poses.length,interpenetrations:Object.keys(vus).sort(),en_mouvement_relatif:Object.keys(relatif).sort(),patins_hors_rail:hors};
res.etat=res.interpenetrations.length||res.en_mouvement_relatif.length||hors.length?'FAIL':'PASS';
fs.writeFileSync(path.join(__dirname,'montage.json'),JSON.stringify(res,null,1)+'\n');console.log(res);
