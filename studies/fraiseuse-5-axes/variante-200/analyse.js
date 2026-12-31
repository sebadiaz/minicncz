/* SPDX-License-Identifier: GPL-3.0-only */
const fs=require('node:fs'),path=require('node:path'),M=require('./model');
const out=(name,v)=>fs.writeFileSync(path.join(__dirname,name),v);
const csv=a=>[Object.keys(a[0]).join(','),...a.map(r=>Object.values(r).map(v=>'"'+String(v).replaceAll('"','""')+'"').join(','))].join('\n')+'\n';
let tests=M.tests(),rows=[],freq={};
for(let X of [-100,-50,0,50,100])for(let Y of [-100,-50,0,50,100])for(let Z of [-100,-50,0,50,100])for(let A of [-110,-90,-60,-30,0,30,60,90,110])for(let C of [0,45,90,135,180,225,270,315]){
 let q={X,Y,Z,A,C},hits=M.collision(q);
 rows.push({...q,free:!hits.length,hits:hits.join('; ')});for(let h of hits)freq[h]=(freq[h]||0)+1;
}
out('poses.csv',csv(rows));
let operations=[];
for(let [id,d,l] of [['T1',25,15],['T2',30,25]])for(let fixtureZ of [22,30])for(let plateD of [70,90]){
 const p={...M.P,stockD:d,stockL:l,fixtureZ,plateD};let rad=d/2,zz=fixtureZ+l/2;
 for(let [op,A,C,point,normal] of [['face / entrée alésage',0,0,[0,0,fixtureZ+l],[0,0,1]],['radial +Y',90,0,[0,rad,zz],[0,1,0]],['radial -Y',-90,0,[0,-rad,zz],[0,-1,0]],['radial +X',90,90,[rad,0,zz],[1,0,0]],['radial -X',90,270,[-rad,0,zz],[-1,0,0]],['oblique 45°',45,0,[0,rad,zz],[0,1,0]],['angle 110°',110,0,[0,rad,zz],[0,1,0]]]){
  let s=M.access(A,C,point,p,normal);operations.push({id,fixtureZ,plateD,op,...s.q,withinStroke:s.inside,pointFree:s.free,approach:s.approach,hits:s.hits.join('; '),pathHits:s.pathHits.join('; ')});
 }
}
let p={...M.P,stockKind:'flange',stockD:30,stockL:26},undercut=[];
for(let A of [80,90,95,100,105,110])for(let r of [12,14,15]){
 let s=M.access(A,0,[0,r,p.fixtureZ+20],p,[0,0,-1],'brut collerette');
 undercut.push({A,r,...s.q,free:s.free,approach:s.approach,hits:s.hits.join('; '),pathHits:s.pathHits.join('; ')});
}
out('operations.csv',csv(operations));out('undercut.csv',csv(undercut));
let coordinated=[];for(let i=0;i<=120;i++){let {q,point}=M.coordinated(i/120);let h=M.collision(q);coordinated.push({t:i/120,...q,free:M.inside(q)&&!h.length,hits:h.join('; ')});}out('coordinated.csv',csv(coordinated));
let summary={tests,coordinated:{total:coordinated.length,free:coordinated.filter(v=>v.free).length,clearanceZ:15},grid:{total:rows.length,free:rows.filter(v=>v.free).length,blocked:rows.filter(v=>!v.free).length,top:Object.entries(freq).sort((a,b)=>b[1]-a[1]).slice(0,12)},operations:operations.filter(v=>v.plateD===70&&v.fixtureZ===30),comparative:[],undercut};
for(let fixtureZ of [22,30])for(let plateD of [70,90])for(let id of ['T1','T2']){let a=operations.filter(v=>v.fixtureZ===fixtureZ&&v.plateD===plateD&&v.id===id);summary.comparative.push({id,fixtureZ,plateD,total:a.length,approach:a.filter(v=>v.approach).length})}
out('results.json',JSON.stringify(summary,null,2)+'\n');console.log(summary.grid);console.table(summary.comparative);console.table(undercut.map(v=>({A:v.A,r:v.r,free:v.free,approach:v.approach})));
