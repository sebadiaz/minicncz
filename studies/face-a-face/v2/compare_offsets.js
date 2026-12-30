/* SPDX-License-Identifier: GPL-3.0-only */
const M=require('./model'),fs=require('node:fs'),path=require('node:path');let results=[];
for(let noseOffset of [0,20,25,30,35,40,45])for(let [id,blankD,blankL] of [['T1',25,15],['T2',30,25]]){
 let p={...M.P,noseOffset,blankD,blankL},free=0,inside=0,approach=0,n=0;
 for(let A of [-90,-60,-30,0,30,60,90])for(let B of [-90,-60,-30,0,30,60,90])for(let C of [0,90,180,270])for(let point of [[-24-noseOffset-blankL,0,0],[-24-noseOffset-blankL/2,blankD/2,0]]){let r=M.access(A,B,C,point,p);n++;if(r.inside)inside++;if(r.inside&&!r.hit.length){free++;if(M.approach({...r.q,free:true},p))approach++}}
 let radial=[-90,90].map(B=>{let r=M.access(0,B,0,[-24-noseOffset-blankL/2,Math.sign(B)*blankD/2,0],p);return {B,ok:r.inside&&!r.hit.length&&M.approach({...r.q,free:true},p),hit:r.hit.join('; ')} });
 let lever=24+noseOffset+blankL/2;
 results.push({id,noseOffset,n,inside,free,approach,radial,lever_mm:lever,angular_displacement_0_1deg_um:lever*Math.PI/1800*1000});
}
fs.writeFileSync(path.join(__dirname,'offsets.json'),JSON.stringify(results,null,2)+'\n');console.table(results.map(v=>({id:v.id,offset:v.noseOffset,free:v.free,approach:v.approach,radialMinus:v.radial[0].ok,radialPlus:v.radial[1].ok,angular_um:v.angular_displacement_0_1deg_um.toFixed(1)})));
