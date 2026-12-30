/* SPDX-License-Identifier: GPL-3.0-only */
// Accès géométrique orienté de la fraise. Un test ne prouve ni enlèvement de matière, ni profondeur, ni tenue du brut.
const fs=require('node:fs'),path=require('node:path'),M=require('./model');
let rows=[];
for(const [id,d,l] of [['T1',25,15],['T2',30,25]]){
 const p={...M.P,blankD:d,blankL:l};const x=-24-p.noseOffset-l/2;
 const cases=[['face / entrée alésage',0,0,0,[-24-p.noseOffset-l,0,0]],
 ['radial haut via B',0,90,0,[x,d/2,0]],
 ['radial bas via B',0,-90,0,[x,-d/2,0]],
 ['radial dessus via A',-90,0,0,[x,0,d/2]],
 ['radial dessous via A',90,0,0,[x,0,-d/2]],
 ['oblique vers -X / +Y',0,45,0,[x,d/2,0]],
 ['oblique vers -X / -Y',0,-45,0,[x,-d/2,0]]];
 for(const [operation,A,B,C,point]of cases){
  let r=M.access(A,B,C,point,p),free=r.inside&&!r.hit.length;
  rows.push({id,operation,...r.q,withinStroke:r.inside,pointFree:free,approach:M.approach({...r.q,free},p),singularity:Math.abs(M.orientationDet(A))<1e-8,hit:r.hit.join('; ')});
 }
}
fs.writeFileSync(path.join(__dirname,'operations.json'),JSON.stringify(rows,null,2)+'\n');console.table(rows.map(v=>({id:v.id,operation:v.operation,free:v.pointFree,approach:v.approach,singular:v.singularity,hit:v.hit})));
