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
 [/^arbre A/,/^roulement A|^palier A|^couvercle A|^entretoise A|^joue|^disque/,'arbre A'],
 [/^roulement A/,/^palier A|^couvercle A|^entretoise A/,'logement A'],[/^couvercle A|^entretoise A/,/^palier A/,'logement A'],
 [/^joue/,/^pont|^aile|^fond berceau|^reducteur A sortie/,'berceau'],[/^pont/,/^aile|^reducteur C stator|^flasque moteur C|^patte bride/,'pont'],
 [/^aile/,/^fond berceau/,'fond visse'],[/^fond berceau/,/^fond berceau/,'fond'],[/^flasque moteur C/,/^moteur C/,'moteur C'],
 [/^reducteur A stator/,/^reducteur A sortie|^palier A/,'reducteur A'],[/^palier A/,/^moteur A|^nervure A|^semelle A/,'support A'],[/^nervure A/,/^semelle A/,'support A'],
 [/^patte bride/,/^patin frein|^vis serrage C|^pont/,'bride radiale'],[/^patin frein C/,/^plateau C/,'patin sur le chant'],
 [/^palette/,/^plateau C|^vis palette/,'fixation'],[/^vis palette/,/^plateau C/,'vis traversante'],
 [/^palette|^brut/,/^brut|^vis cube|^palette/,'bridage du cube'],
 [/^collier|^equerre/,/^broche|^coulant Z|^rail Z|^equerre|^collier/,'tete'],[/^broche/,/^nez/,'tete'],[/^nez/,/^fraise/,'tete'],
 [/^support etrier/,/^banc|^pont etrier|^chape goupille/,'colonnettes'],[/^pont etrier/,/^patte etrier/,'chape'],[/^patte etrier/,/^plaquette|^vis serrage frein/,'chape'],[/^vis serrage frein/,/^molette|^plaquette/,'vis'],[/^chape goupille/,/^goupille/,'goupille'],
 [/^butee A/,/^colonne butee/,'butee'],[/^colonne butee/,/^pied butee/,'butee'],[/^pied butee/,/^banc/,'pose'],[/^doigt butee/,/^disque A/,'doigt sur le disque'],
 [/^moyeu A/,/^joue|^disque A|^arbre A/,'moyeu boulonné'],[/^arbre A/,/^joue/,'passage'],[/^arbre A/,/^manivelle/,'bride fendue'],[/^arbre A/,/^frein secours/,'moyeu du frein'],
 [/^frein secours A/,/^couvercle A|^palier A/,'flasque sur le couvercle'],
 [/^adaptateur A/,/^reducteur A|^palier A|^moteur A/,'arbre d’entree'],[/^adaptateur C/,/^reducteur C|^flasque moteur C|^moteur C|^pont/,'arbre d’entree'],
 [/^bras verin/,/^patte verin|^axe verin|^vis de detente/,'potence du verin'],[/^axe verin/,/^verin corps|^verin tige/,'articulation'],[/^patte verin/,/^banc/,'pose'],
 [/^semelle|^palier A|^support|^patte verin/,/^banc|^semelle/,'pose sur le banc'],[/^patte moteur Y/,/^moteur Y|^banc|^semelle Y/,'moteur Y'],
 [/^plaque rails X/,/^traverse portique|^rail X|^support moteur X|^montant/,'portique'],[/^montant portique/,/^traverse portique|^pied portique|^support moteur X/,'portique'],
 [/^support moteur X/,/^traverse portique|^moteur X|^vis X/,'moteur X'],[/^moteur X/,/^vis X/,'moteur X'],[/^moteur Y/,/^vis Y/,'moteur Y'],[/^rail Y/,/^semelle Y/,'rail pose'],
 [/^manivelle/,/^arbre A|^maneton/,'manivelle'],[/^maneton/,/^verin tige/,'verin accroche'],[/^verin corps/,/^verin tige/,'verin'],
 [/^frein Z/,/^moteur Z|^vis Z|^support haut/,'frein sur la vis']];
const COAXIAL=new Set(M.COAX.map(c=>c[0]));
const nom=id=>id.replace(/( [+-]?\d+)+$/,'');          // seuls les exemplaires d'une meme piece sont ignores entre eux
/* disque rond vu carré par le modèle : paires contrôlées en rayon exact par test.js (verif.disqueLibre) */
ADMIS.push([/^disque A -1$/,/^(support etrier -1|pont etrier)$/,'contrôle radial exact']);
const admis=(a,b)=>ADMIS.some(([x,y])=>(x.test(a)&&y.test(b))||(x.test(b)&&y.test(a)));
const poses=[M.home];
const LY=M.P.limitY;
for(const X of [-200,0,200])for(const Y of [-LY,0,LY])poses.push({X,Y,Z:175,A:0,C:0});
for(const Z of [-175,0])for(const X of [-200,200])poses.push({X,Y:LY,Z,A:0,C:0});
for(const A of [-110,-90,-45,45,90,110])for(const C of [0,45,90,180])poses.push({...M.home,A,C});
const vus={};
for(const q of poses){const {m}=M.pose(q,q.p||M.P);
 for(let i=0;i<m.length;i++)for(let j=i+1;j<m.length;j++){const a=m[i],b=m[j];
  if(admis(a.id,b.id)||(a.g===b.g&&nom(a.id)===nom(b.id))||(COAXIAL.has(a.id)&&COAXIAL.has(b.id)))continue;
  if(M.overlap(a,b,-0.5)){const k=[a.id,b.id].sort().join(' / ');vus[k]=vus[k]||q;}}}
// Pièces en mouvement RELATIF : aucune interpénétration de plus de 0,5 mm hors des guidages nommés ici, quoi que dise ADMIS.
const GUIDES=[[/^patin Y/,/^rail Y/],[/^patin X/,/^rail X/],[/^patin Z/,/^rail Z/],[/^noix Y/,/^vis Y/],[/^noix X/,/^vis X/],[/^noix Z/,/^vis Z/],
 [/^arbre A/,/^(roulement A|couvercle A|entretoise A|palier A|frein secours A)/],[/^moyeu A/,/^disque A/],[/^reducteur A sortie/,/^reducteur A stator/],[/^maneton/,/^verin tige/],[/^axe verin/,/^verin corps/],[/^arbre A/,/^manivelle/],[/^patte etrier/,/^plaquette/],[/^patin frein C/,/^plateau C/]];
const guide=(a,b)=>GUIDES.some(([x,y])=>(x.test(a)&&y.test(b))||(x.test(b)&&y.test(a)));
const relatif={},groupe=o=>o.g;
for(const q of poses){const {m}=M.pose(q,q.p||M.P);
 for(let i=0;i<m.length;i++)for(let j=i+1;j<m.length;j++){const a=m[i],b=m[j];
  if(groupe(a)===groupe(b)||guide(a.id,b.id)||[a.id,b.id].sort().join('|')==='disque A -1|support etrier -1'||[a.id,b.id].sort().join('|')==='disque A -1|pont etrier'||(COAXIAL.has(a.id)&&COAXIAL.has(b.id)))continue;
  if(M.overlap(a,b,-0.5))relatif[[a.id,b.id].sort().join(' / ')]=1;}}
// patins sur leurs rails, aux deux bouts de course
const hors=[];
for(const [patin,rail,axe,cle,lim] of [['patin X','rail X',0,'X',200],['patin Y','rail Y',1,'Y',LY],['patin Z','rail Z',2,'Z',175]])
 for(const v of [-lim,0,lim]){const {m}=M.pose({X:0,Y:0,Z:175,A:0,C:0,[cle]:v});
  for(const p of m.filter(o=>o.id.startsWith(patin))){const d=o=>[o.pos[axe]-o.half[axe],o.pos[axe]+o.half[axe]],[a,b]=d(p);
   if(!m.filter(o=>o.id.startsWith(rail)).some(r=>{const [c,e]=d(r);return a>=c-1e-6&&b<=e+1e-6&&Math.abs(r.pos[(axe+1)%3]-p.pos[(axe+1)%3])<80}))hors.push(p.id+' a '+cle+'='+v);}}
const res={poses:poses.length,interpenetrations:Object.keys(vus).sort(),en_mouvement_relatif:Object.keys(relatif).sort(),patins_hors_rail:hors};
res.etat=res.interpenetrations.length||res.en_mouvement_relatif.length||hors.length?'FAIL':'PASS';
fs.writeFileSync(path.join(__dirname,'montage.json'),JSON.stringify(res,null,1)+'\n');console.log(res);
