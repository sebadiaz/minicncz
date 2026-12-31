/* SPDX-License-Identifier: GPL-3.0-only
   Rejoue analyse.js et check_path.js de cube-200, INCHANGES, avec le modele augmente des lots de composants.js.
   node check_composants.js            tous les cas ; resultats dans composants.json */
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),os=require('node:os');
const BASE=path.join(__dirname,'../../cube-200'),LOTS=require('./composants');
function modele(noms){
 const mod={exports:{}};
 const patch=`
 const __p=pose;pose=function(q,p){p=p||P;const r=__p(q,p),m=r.m;
  const O={F:[0,0,0],A:r.pivot,C:r.pivot},R={F:I,A:r.a,C:r.c};
  const box=(id,g,c,s,shape)=>{const local=g==='F'?[c[0],c[1],c[2]+P.pivotZ]:c;m.push({id,g,pos:add(O[g],apply(R[g],local.map(v=>typeof v==='function'?v():v))),half:mul(s,.5),r:R[g],shape:'box'})};
  const h={box,ry:1,cyl:(id,g,c,d,l)=>box(id,g,c,[l,d,d])};
  for(const n of __noms)__lots[n](m,h);return r;};module.exports.pose=pose;module.exports.overlap=overlap;`;
 const ctx=vm.createContext({module:mod,__noms:noms,__lots:LOTS,console});
 vm.runInContext(fs.readFileSync(path.join(BASE,'model.js'),'utf8')+patch,ctx);
 return mod.exports;
}
function lancer(script,M){
 const d=fs.mkdtempSync(path.join(os.tmpdir(),'cc-'));let res,code=0;
 const fsx={...fs,writeFileSync:(n,v)=>{if(String(n).endsWith('.json'))res=JSON.parse(v)}};
 const req=n=>n==='./model'?M:n==='node:fs'?fsx:require(n);
 vm.runInNewContext(fs.readFileSync(path.join(BASE,script),'utf8'),{require:req,__dirname:d,console:{log(){}},process:{exit:c=>{code=c}},Math,JSON,Object,Number,Set});
 fs.rmSync(d,{recursive:true});return res;
}
const C='berceau corrige',R='tourillons prolonges';
const cas=[[],[C],[C,'freins A'],[C,'entrainement A par courroie'],[C,'moteur C'],[C,'bride C'],[C,'mors lateraux'],
 [C,R,'freins A','entrainement A par courroie','moteur C','bride C']];                 // dernier cas = configuration retenue
const out=[];
for(const noms of cas){
 const M=modele(noms),a=lancer('analyse.js',M),b=lancer('check_path.js',M);
 const s={lots:noms.join(' + ')||'reference',rotation:a.rotation.free+'/'+a.rotation.total,xy:a.travel.free+'/'+a.travel.total,
  approches:a.surface.reduce((n,f)=>n+f.free,0)+'/'+a.surface.reduce((n,f)=>n+f.total,0),coordonne:a.coordinated.free+'/'+a.coordinated.total,parcours:b.free+'/'+b.total};
 s.etat=['rotation','xy','approches','coordonne','parcours'].every(k=>{const [x,y]=s[k].split('/');return x===y})?'PASS':'FAIL';
 const h=[...a.rotation.fail,...a.travel.fail].map(v=>v.hits).concat(a.surface.flatMap(f=>f.fail.map(v=>v.hits+'; '+v.pathHits)),b.fail.map(v=>v.h.join('; ')));
 s.paires=[...new Set(h.join('; ').split('; ').filter(Boolean))].slice(0,6);
 out.push(s);console.log(Object.values(s).join(' | '));
}
// Controle que le harnais ne fait pas : plateau C contre les pieces du berceau (groupe A), tous lots sans mors.
{const M=modele(cas.at(-1));let n=0,bad=new Set();for(let A=-110;A<=110;A+=10){const {m}=M.pose({X:0,Y:0,Z:150,A,C:0});const p=m.find(o=>o.id==='plateau C');
 for(const o of m.filter(o=>o.g==='A'&&o.id!=='cylinder'))if(!['corps motorisation C','palier C'].includes(o.id)){n++;if(M.overlap({...p,r:p.collisionR||p.r},o))bad.add(o.id);}}
 out.push({lots:'plateau C contre berceau (hors palier)',paires:[...bad],essais:n,etat:bad.size?'FAIL':'PASS'});console.log(JSON.stringify(out.at(-1)));}
if(out.at(-2).etat!=='PASS'||out.at(-1).etat!=='PASS')process.exitCode=1;             // les mors lateraux restent un FAIL documente
fs.writeFileSync(path.join(__dirname,'composants.json'),JSON.stringify(out,null,1)+'\n');
