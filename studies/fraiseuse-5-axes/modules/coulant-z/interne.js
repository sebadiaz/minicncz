/* SPDX-License-Identifier: GPL-3.0-only
   Controle que le harnais cube-200 ne fait pas (broche et coulant contre chariot X et portique, toute la course Z),
   puis essai d'une correction : portique, chariot et coulant recules de dy, broche inchangee (trajectoire d'outil identique),
   colliers relies au coulant par une equerre. Les tests d'origine sont rejoues tels quels.   node interne.js */
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),os=require('node:os');
const BASE=path.join(__dirname,'../../cube-200');
function modele(dy,e=30){
 const mod={exports:{}};
 vm.runInContext(fs.readFileSync(path.join(BASE,'model.js'),'utf8')+`;const __p=pose;pose=function(q,p){const r=__p(q,p);
  if(${dy}){for(const o of r.m){const gantry=['Y','X'].includes(o.g)||(o.g==='Z'&&!/collier|^broche|^nez|^fraise/.test(o.id));
     if(gantry||/^(semelle Y|rail Y|vis Y)/.test(o.id))o.pos=[o.pos[0],o.pos[1]+${dy},o.pos[2]];}
   const gap=${dy}-69;                                  // entre le dos du collier (y=-14) et la face avant du coulant (y=dy-83)
   if(gap>0)for(const id of ['collier broche bas','collier broche haut']){const c=r.m.find(o=>o.id===id);
     r.m.push({id:'equerre '+id,g:'Z',pos:[c.pos[0],c.pos[1]+26+gap/2,c.pos[2]],half:[43,gap/2,12],r:c.r,shape:'box'});}}
  for(const o of r.m)if(o.id.startsWith('patin Z'))o.pos=[o.pos[0],o.pos[1],o.pos[2]+(o.pos[2]>650?1:-1)*(${e}-30)];
  return r;};module.exports.pose=pose;module.exports.overlap=overlap;`,vm.createContext({module:mod}));
 return mod.exports;
}
function interne(M){const res=new Set(),z=[];
 for(let Z=-150;Z<=150;Z+=5){const {m}=M.pose({X:0,Y:0,Z,A:0,C:0});
  const mob=m.filter(o=>/collier|^broche|^nez|moteur Z|support haut|equerre/.test(o.id)),fix=m.filter(o=>/^(patin Z|noix Z|chariot X|patin X|noix X|rail X|vis X|plaque rails|traverse portique)/.test(o.id));
  for(const a of mob)for(const b of fix)if(M.overlap(a,b)){res.add(a.id+' / '+b.id);z.push(370+Z);}}
 return {paires:[...res],pointe:z.length?[Math.min(...z),Math.max(...z)]:null,etat:res.size?'FAIL':'PASS'};
}
function harnais(M){
 const lancer=s=>{let res;const d=fs.mkdtempSync(path.join(os.tmpdir(),'cz-'));
  vm.runInNewContext(fs.readFileSync(path.join(BASE,s),'utf8'),{require:n=>n==='./model'?M:n==='node:fs'?{...fs,writeFileSync:(f,v)=>{if(f.endsWith('.json'))res=JSON.parse(v)}}:require(n),__dirname:d,console:{log(){}},process:{exit(){}}});
  fs.rmSync(d,{recursive:true});return res};
 const a=lancer('analyse.js'),b=lancer('check_path.js');
 return [a.rotation.free+'/'+a.rotation.total,a.travel.free+'/'+a.travel.total,a.surface.reduce((n,f)=>n+f.free,0)+'/605',a.coordinated.free+'/'+a.coordinated.total,b.free+'/'+b.total];
}
// interpenetration broche / coulant (independante de la course)
const chevauche=M=>{const {m}=M.pose({X:0,Y:0,Z:0,A:0,C:0});const b=m.find(o=>o.id==='broche'),c=m.find(o=>o.id==='coulant Z');return M.overlap(b,c)};
const out=[];
for(const dy of [0,45,80]){const M=modele(dy),r={recul_mm:dy,broche_dans_coulant:chevauche(M),interne:interne(M)};r.harnais=harnais(M).join(' ');out.push(r);
 console.log(dy,'broche dans coulant',r.broche_dans_coulant,r.interne.etat,r.interne.paires.length,JSON.stringify(r.interne.pointe),r.interne.paires.slice(0,3).join(' ; '),'|',r.harnais);}
for(const e of [50,75,100]){const M=modele(80,e),r={recul_mm:80,demi_ecart_patins_mm:e,interne:interne(M),harnais:harnais(M).join(' ')};out.push(r);console.log('80 patins',e,r.interne.etat,r.interne.paires.join(' ; '),'|',r.harnais);}
fs.writeFileSync(path.join(__dirname,'interne.json'),JSON.stringify(out,null,1)+'\n');
