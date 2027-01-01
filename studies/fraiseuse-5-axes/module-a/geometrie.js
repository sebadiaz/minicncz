/* SPDX-License-Identifier: GPL-3.0-only
   Implantation paramétrique à DEUX entraînements : le côté droit de la r6 est reflété à gauche, le disque passe en
   sandwich entre la joue et la sortie du réducteur, l'étrier le suit. Contrôle d'encombrement seulement (boîtes et
   cylindres) : pas un assemblage terminé.  node geometrie.js -> resultats/geometrie.json */
const fs=require('node:fs'),path=require('node:path');
const M=require('../cube-200-r6/model');
const PARAMS={ /* diamètre et longueur du réducteur : taille 32 = fiche r6 ; taille 40 = HYPOTHÈSE */
 'taille 32':{d:142,L:42},'taille 40 (encombrement supposé)':{d:170,L:50}};
const RETIRE=/^(semelle A -1|palier A -1|roulement A|couvercle A|entretoise A|moyeu A -1|arbre A -1|disque A -1|frein secours|manivelle|maneton|verin|patte verin|bras verin|vis de detente|axe verin)/;
const ETRIER=/^(support etrier|pont etrier|patte etrier|plaquette|vis serrage frein|molette|chape goupille|goupille)/;
const CHAINE=/^(reducteur A|palier A 1|adaptateur A|semelle A 1|moteur A|nervure A 1)/;
function monte(q,{d,L},brut){const p=M.brut(brut),{m}=M.pose(q,p),zp=M.P.pivotZ,J=m.find(o=>o.id==='joue berceau 1'),ext=J.pos[0]+J.half[0];
 const l=m.filter(o=>!RETIRE.test(o.id)&&!CHAINE.test(o.id)).map(o=>ETRIER.test(o.id)?{...o,pos:[o.pos[0]+15,o.pos[1],o.pos[2]]}:o);
 const ref=m.filter(o=>CHAINE.test(o.id)),dx=L-42,disque=m.find(o=>o.id==='disque A -1'),e=2*disque.half[2];
 const droite=ref.map(o=>{const c={...o,pos:[...o.pos],half:[...o.half],neuf:true};
  if(o.id.startsWith('reducteur A stator')){c.half=[d/2,d/2,o.half[2]+dx/2];c.pos[0]+=dx/2;}
  else if(!o.id.startsWith('reducteur A sortie'))c.pos[0]+=dx;
  if(/^palier A 1 cote/.test(o.id))c.pos[1]=Math.sign(o.pos[1])*(d/2+14);return c;});
 const gauche=droite.map(o=>{const c={...o,id:o.id+' G',pos:[-o.pos[0]-e,o.pos[1],o.pos[2]]};
  return c;});
 const dis={...disque,pos:[-(ext+e/2),disque.pos[1],disque.pos[2]],neuf:true};
 return [...l,...droite,...gauche,dis];}
const paire=(a,b)=>M.overlap(a,b,.01);
function controle(v){const collisions=new Map();let poses=0;
 const note=(k,q)=>{if(!collisions.has(k))collisions.set(k,q);};
 const neuf=o=>o.neuf&&o.g!=='A';
 for(const brut of [50,100,200])for(let A=-110;A<=110;A+=5)for(let C=0;C<360;C+=10){const l=monte({...M.home,A,C},v,brut);poses++;
  const mob=l.filter(o=>o.g==='A'||o.g==='C'),fixes=l.filter(neuf);
  for(const a of mob)for(const f of fixes){if(/^disque|^reducteur A sortie/.test(a.id)&&/^(reducteur A stator|palier A|adaptateur)/.test(f.id))continue;
   if(/^disque/.test(a.id))continue;if(paire(a,f))note(a.id+' / '+f.id,{A,C,brut});}}
 /* portique et tête contre les pièces fixes nouvelles, aux extrêmes des courses */
 for(const X of [-M.P.limitX,0,M.P.limitX])for(const Y of [-M.P.limitY,0,M.P.limitY])for(const Z of [-M.P.limitZ,0,M.P.limitZ]){if(M.collision({...M.home,X,Y,Z},M.brut(200)).length)continue;        // pose déjà interdite sur la r6
   const l=monte({...M.home,X,Y,Z},v,200);poses++;
  for(const a of l.filter(o=>o.g==='Y'||o.g==='X'||o.g==='Z'))for(const f of l.filter(neuf))if(paire(a,f))note(a.id+' / '+f.id,{X,Y,Z});}
 return {poses,collisions:[...collisions].map(([paire,pose])=>({paire,pose}))};}
const out={statut:'CONTRÔLE D’ENCOMBREMENT en boîtes ; non monté, non relu',non_places:['équilibrage (vérin ou ressort)','frein de retenue sur le berceau','passage des câbles (l’arbre gauche creux disparaît)','vis et centrages du disque en sandwich'],
 variantes:Object.fromEntries(Object.entries(PARAMS).map(([n,v])=>[n,controle(v)]))};
fs.writeFileSync(path.join(__dirname,'resultats/geometrie.json'),JSON.stringify(out,null,1)+'\n');
for(const [n,v] of Object.entries(out.variantes))console.log(n,v.poses,v.collisions.length,v.collisions.slice(0,12).map(c=>c.paire+' '+JSON.stringify(c.pose)));
