/* SPDX-License-Identifier: GPL-3.0-only */
const fs=require('node:fs');const path=require('node:path');const M=require('./model');
const out=(name,s)=>fs.writeFileSync(path.join(__dirname,name),s);
const csv=(rows)=>[Object.keys(rows[0]).join(','),...rows.map(r=>Object.values(r).map(v=>'"'+String(v).replaceAll('"','""')+'"').join(','))].join('\n')+'\n';
const tests=M.tests();const grid=M.sweep();out('poses.csv',csv(grid.rows));
let results=[];let allAccess=[],allTurn=[];
for(const toolReach of [15,25,35])for(const [id,blankD,blankL] of [['T1',25,15],['T2',30,25]]){
 const p={...M.P,blankD,blankL,toolReach};let a=[];
 for(let A of [-90,-60,-30,0,30,60,90])for(let B of [-90,-60,-30,0,30,60,90])for(let C of [0,90,180,270])for(let [name,v] of [['face',[-24-p.noseOffset-p.blankL,0,0]],['diamètre',[-24-p.noseOffset-p.blankL/2,p.blankD/2,0]]]){
  let r=M.access(A,B,C,v,p),row={id,toolReach,name,...r.q,inside:r.inside,free:r.inside&&!r.hit.length,hit:r.hit.join('; ')};row.approach=M.approach(row,p);a.push(row);
 }
 allAccess.push(...a);
 const t=M.turning(p).map(v=>({id,toolReach,...v}));allTurn.push(...t);
 results.push({id,toolReach,n:a.length,inside:a.filter(v=>v.inside).length,free:a.filter(v=>v.free).length,approach:a.filter(v=>v.approach).length,face:a.filter(v=>v.name==='face'&&v.approach).length,diameter:a.filter(v=>v.name==='diamètre'&&v.approach).length,turningFree:t.filter(v=>v.free).length,turningTotal:t.length});
}
out('access.csv',csv(allAccess));out('turning.csv',csv(allTurn));
const summary={tests,grid:{total:grid.total,free:grid.free,blocked:grid.total-grid.free,top:Object.entries(grid.counts).sort((a,b)=>b[1]-a[1]).slice(0,20)},results,limits:{singular_A_pm90:true,physical:false,structural:false}};out('results.json',JSON.stringify(summary,null,2)+'\n');console.log(summary);
