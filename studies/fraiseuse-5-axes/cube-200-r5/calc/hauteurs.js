/* SPDX-License-Identifier: GPL-3.0-only
   Comparaison des géométries (hauteur de pivot, architecture) avec les mêmes harnais. Un processus par géométrie.
   node calc/hauteurs.js -> resultats/hauteurs.json */
const fs=require('node:fs'),path=require('node:path'),{spawnSync}=require('node:child_process');
const CAS=[['lateraux',20],['lateraux',40],['lateraux',60],['lateraux',100],['compact',105]];
if(process.argv[2]==='un'){
 const M=require('../model'),C=require('./collisions'),MA=require('./masses'),PR=require('../params');
 let n=0,ko=0,min=1e9;for(let A=-110;A<=110;A+=5)for(let K=0;K<360;K+=10){n++;const q={...M.home,A,C:K};if(M.collision(q).length)ko++;min=Math.min(min,M.distanceMin(q).d);}
 const c=C.carte(),cinq=Object.entries(c.faces).filter(([f])=>f!=='dessous');
 let couple=0,plein={};for(let A=0;A<=110;A+=5){const t=Math.abs(MA.couple(A));if(t>couple)couple=t;}
 const b=MA.berceau(M.home),brut=b.items.find(o=>o.id==='brut témoin');
 let way=M.cornerWaypoints(),np=0,fail=0;for(let i=0;i<way.length-1;i++){const a=way[i],z=way[i+1],s=Math.max(1,...'XYZAC'.split('').map(k=>Math.ceil(Math.abs(z[k]-a[k])/5)));
  for(let j=0;j<=s;j++){const q=Object.fromEntries('XYZAC'.split('').map(k=>[k,a[k]+(z[k]-a[k])*j/s]));np++;if(M.collision(q).length||!M.inside(q))fail++;}}
 let bas=1e9;for(let A=-110;A<=110;A+=5)for(let K=0;K<360;K+=15){const {m}=M.pose({...M.home,A,C:K});for(const o of m.filter(o=>o.g==='A'||o.g==='C'))bas=Math.min(bas,o.pos[2]-o.r.reduce((s,w,i)=>s+Math.abs(w[2])*o.half[i],0));}
 const petits=[50,100].map(C.taille);
 console.log(JSON.stringify({bruts_50_100:petits.map(t=>t.admis?'oui':t.approches_5_faces+' '+t.faces_carte).join(' ; '),variante:PR.GEOM.variante,d_mm:PR.GEOM.d,joueX_mm:PR.GEOM.joueX,rotation:(n-ko)+'/'+n,jeu_min_mm:+min.toFixed(1),
  faces:cinq.reduce((s,[,v])=>s+v.accessibles,0)+'/'+cinq.reduce((s,[,v])=>s+v.points,0),sommets:c.sommets.filter(s=>s.accessible).length+'/8',
  parcours_coins:(np-fail)+'/'+np,couple_gravite_max_Nm:+couple.toFixed(1),masse_tournante_kg:+b.masse.toFixed(1),hauteur_cg_mm:+b.cg[2].toFixed(0),IA_kg_m2:+b.IA.toFixed(2),
  garde_sous_brut_et_berceau_mm:+bas.toFixed(0),courses_utilisees_mm:c.courses_utilisees_mm,limites_mm:[M.P.limitX,M.P.limitY,M.P.limitZ]}));
}else{
 const res=CAS.map(([v,d])=>{const r=spawnSync(process.execPath,[__filename,'un'],{env:{...process.env,R5_VARIANTE:v,R5_D:String(d)},encoding:'utf8',maxBuffer:1e8});
  if(r.status)throw new Error(r.stderr);return JSON.parse(r.stdout.trim().split('\n').pop());});
 fs.writeFileSync(path.join(__dirname,'../resultats/hauteurs.json'),JSON.stringify({statut:'CALCUL géométrique et masses sur densités supposées',cas:res},null,1)+'\n');console.table(res.map(r=>({...r,courses_utilisees_mm:JSON.stringify(r.courses_utilisees_mm),limites_mm:r.limites_mm.join()})));
}
