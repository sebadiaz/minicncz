/* SPDX-License-Identifier: GPL-3.0-only */
const fs=require('node:fs'),path=require('node:path'),M=require('./model'),w=M.cornerWaypoints(),keys=['X','Y','Z','A','C'];let n=0,fail=[];
for(let i=0;i<w.length-1;i++){let a=w[i],b=w[i+1];let steps=Math.max(1,...keys.map(k=>Math.ceil(Math.abs(b[k]-a[k])/5)));for(let j=0;j<=steps;j++){let q=Object.fromEntries(keys.map(k=>[k,a[k]+(b[k]-a[k])*j/steps]));let h=M.collision(q);n++;if(h.length||!M.inside(q))fail.push({i,j,q,h})}}
let result={segments:w.length-1,total:n,free:n-fail.length,fail};fs.writeFileSync(path.join(__dirname,'corners-path.json'),JSON.stringify(result,null,2)+'\n');console.log(result);if(fail.length)process.exit(1)
