/* SPDX-License-Identifier: GPL-3.0-only */
const fs=require('node:fs'),path=require('node:path'),M=require('./model');
const out=(name,v)=>fs.writeFileSync(path.join(__dirname,name),v);
const csv=a=>[Object.keys(a[0]).join(','),...a.map(r=>Object.values(r).map(v=>'"'+String(v).replaceAll('"','""')+'"').join(','))].join('\n')+'\n';
let tests=M.tests(),rows=[],freq={};
for(let X of [-100,-50,0,50,100])for(let Y of [-100,-50,0,50,100])for(let Z of [-100,-50,0,50,100])for(let A of [-110,-90,-60,-30,0,30,60,90,110])for(let C of [0,45,90,135,180,225,270,315]){
 let q={X,Y,Z,A,C},hits=M.collision(q);
 rows.push({...q,free:!hits.length,hits:hits.join('; ')});for(let h of hits)freq[h]=(freq[h]||0)+1;
}
out('poses.csv',csv(rows));let cases=[];
for(let [stockD,stockL,kind] of [[25,15,'cyl'],[120,60,'cyl'],[160,60,'cyl'],[160,80,'box'],[200,30,'cyl'],[200,200,'box']]){
 let p={...M.P,stockD,stockW:stockD,stockL,stockKind:kind},d=stockD/2,zz=p.fixtureZ+stockL/2;
 for(let [op,A,C,pt,n] of [['face',0,0,[0,0,p.fixtureZ+stockL],[0,0,1]],['edge+X',0,0,[d,0,p.fixtureZ+stockL],[0,0,1]],['radial+Y',-90,180,[0,d,zz],[0,1,0]],['radial-Y',-90,0,[0,-d,zz],[0,-1,0]],['radial+X',-90,270,[d,0,zz],[1,0,0]],['radial-X',-90,90,[-d,0,zz],[-1,0,0]],['A+90',90,0,[0,d,zz],[0,1,0]]]){
 let a=M.access(A,C,pt,p,n);cases.push({stockD,stockL,kind,op,...a.q,inside:a.inside,pointFree:a.free,approach:a.approach,hits:a.hits.join('; '),pathHits:a.pathHits.join('; ')});
 }
}
out('access.csv',csv(cases));let coordinated=[];
for(let i=0;i<=120;i++){let {q}=M.coordinated(i/120,M.P),h=M.collision(q);coordinated.push({t:i/120,...q,free:M.inside(q)&&!h.length,hits:h.join('; ')})}
out('coordinated.csv',csv(coordinated));
let summary={tests,grid:{total:rows.length,free:rows.filter(v=>v.free).length,blocked:rows.filter(v=>!v.free).length,top:Object.entries(freq).sort((a,b)=>b[1]-a[1]).slice(0,12)},coordinated:{total:coordinated.length,free:coordinated.filter(v=>v.free).length},cases};out('results.json',JSON.stringify(summary,null,2)+'\n');console.log(summary.grid,summary.coordinated);for(let p of cases.filter(v=>v.stockD>=160)) console.log(p.stockD,p.stockL,p.op,p.approach,p.hits||p.pathHits);
