/* SPDX-License-Identifier: GPL-3.0-only
   MiniCNCZ conventional XYZAC — geometric study, not production drawings. mm/degrees */
const P={pivotZ:220,tipZ:280,limitX:100,limitY:100,limitZ:100,limitA:110,stockD:160,stockW:160,stockL:80,stockKind:'box',fixtureZ:40,plateD:200,toolLength:20};
const I=[[1,0,0],[0,1,0],[0,0,1]], rad=d=>d*Math.PI/180;
const add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),mul=(a,k)=>a.map(v=>v*k),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const apply=(r,v)=>r.reduce((s,a,i)=>add(s,mul(a,v[i])),[0,0,0]), compose=(a,b)=>b.map(v=>apply(a,v));
const rx=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[1,0,0],[0,c,s],[0,-s,c]]};
const ry=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[c,0,-s],[0,1,0],[s,0,c]]};
const rz=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[c,s,0],[-s,c,0],[0,0,1]]};
const home={X:0,Y:0,Z:95,A:0,C:0};
function pose(q,p=P){
 const x=q.X,y=q.Y,z=p.tipZ+q.Z,pivot=[x,y,p.pivotZ],a=rx(q.A),c=compose(a,rz(q.C));const m=[];
 const origins={F:[0,0,0],Y:[0,y,0],X:[x,y,0],A:pivot,C:pivot,Z:[0,137,z+p.toolLength-20]};
 const rot={F:I,Y:I,X:I,A:a,C:c,Z:I};
 function box(id,g,center,size,color,material='metal',localR=I,shape='box'){
  let r=rot[g];m.push({id,g,pos:add(origins[g],apply(r,center)),half:mul(size,.5),r:compose(r,localR),color,material,shape,collisionR:g==='C'&&shape==='cyl'?a:undefined});
 }
 const cyl=(id,g,center,d,l,color,material='metal',localR=I)=>box(id,g,center,[d,d,l],color,material,localR,'cyl');
 const steel='#97a7b3',rail='#cbd8e1',dark='#3e5164',base='#344853',blue='#2c749b',aCol='#d29a3d',cCol='#278f85',stock='#ddba68',rubber='#26313e';
 // Rigid fixed portal and bed, envelopes for structural sections (not solid purchased profiles).
 box('banc','F',[0,0,-12],[820,620,24],base);
 for(let s of [-1,1]){
  box('pied '+s,'F',[s*360,209,17],[66,108,34],dark);
  box('montant '+s,'F',[s*360,209,215],[50,88,390],dark);
  box('équerre '+s,'F',[s*360,181,55],[72,70,78],dark);
 }
 box('traverse fixe','F',[0,209,394],[770,88,300],dark);
 box('plaque support Z','F',[0,159,394],[155,12,300],steel);
 for(let s of [-1,1]){
  box('rail Z '+s,'F',[s*48,147,394],[16,12,300],rail);
  box('rail Y '+s,'F',[s*145,0,11],[18,440,22],rail);
  box('semelle Y '+s,'F',[s*145,0,3],[34,448,6],dark);
 }
 cyl('vis Y','F',[0,0,14],10,440,steel,'metal',rx(90));
 box('moteur Y','F',[0,-239,24],[42,44,42],rubber);
 cyl('vis Z','F',[0,147,394],10,300,steel);
 box('moteur Z','F',[0,147,565],[42,42,42],rubber);
 box('support moteur Z','F',[0,153,544],[58,52,10],steel);
 // First linear slide (Y), second slide (X).
 box('chariot Y','Y',[0,0,32],[572,220,16],blue);
 for(let s of [-1,1])for(let t of [-1,1])box('patin Y '+s+' '+t,'Y',[s*145,t*74,19],[38,38,26],blue);
 for(let s of [-1,1]){
  box('rail X '+s,'Y',[0,s*74,47],[560,18,14],rail);
  box('semelle X '+s,'Y',[0,s*74,40],[560,32,8],dark);
 }
 cyl('vis X','Y',[0,0,48],10,560,steel,'metal',ry(90));
 box('moteur X','Y',[290,0,48],[38,42,42],rubber);
 box('noix Y','Y',[0,0,20],[26,36,26],steel);
 box('plateau X','X',[0,0,61],[380,220,14],blue);
 for(let s of [-1,1])for(let t of [-1,1])box('patin X '+s+' '+t,'X',[s*145,t*74,48],[38,38,24],blue);
 box('noix X','X',[0,0,53],[28,26,28],steel);
 // A horizontal trunnion: two bearings on both ends, with the C subassembly inside.
 for(let s of [-1,1]){
  box('semelle A '+s,'X',[s*140,0,75],[66,108,14],steel);
  box('palier A '+s,'X',[s*140,0,152],[48,112,140],dark);
  cyl('roulement A '+s,'X',[s*140,0,p.pivotZ],58,36,steel,'metal',ry(90));
  cyl('arbre A '+s,'A',[s*126,0,0],32,40,steel,'metal',ry(90));
 }
 cyl('drive A','X',[181,0,p.pivotZ],70,48,rubber,'metal',ry(90));
 box('berceau A','A',[0,0,-20],[224,110,50],aCol);
 // Two central C volumes, integrated motor below the platter. Platter and stock rotate together.
 cyl('corps motorisation C','A',[0,0,-26],130,48,cCol);
 cyl('collet C','A',[0,0,1],112,14,steel);
 cyl('plateau C','C',[0,0,12],p.plateD,10,cCol);
 cyl('montage pièce','C',[0,0,(17+p.fixtureZ)/2],Math.min(p.plateD*.72,p.stockD*1.1),p.fixtureZ-17,steel);
 if(p.stockKind==='flange'){
  cyl('brut pied','C',[0,0,p.fixtureZ+5],20,10,stock);
  cyl('brut col','C',[0,0,p.fixtureZ+15],14,10,stock);
  cyl('brut collerette','C',[0,0,p.fixtureZ+23],30,6,stock);
 }else if(p.stockKind==='box')box('brut témoin','C',[0,0,p.fixtureZ+p.stockL/2],[p.stockD,p.stockW||p.stockD,p.stockL],stock);else cyl('brut témoin','C',[0,0,p.fixtureZ+p.stockL/2],p.stockD,p.stockL,stock);
 // Z slide, spindle vertical; S speed is NOT a machining position axis.
 box('chariot Z','Z',[0,2,114],[132,20,76],blue);
 for(let s of [-1,1])for(let t of [-1,1])box('patin Z '+s+' '+t,'Z',[s*48,9,114+t*22],[32,24,32],blue);
 box('noix Z','Z',[0,10,114],[26,24,32],steel);
 box('support broche','Z',[0,-70,94],[100,135,30],blue);
 cyl('broche','Z',[0,-137,86],52,104,steel);
 cyl('nez de broche','Z',[0,-137,29],26,18,dark);
 cyl('fraise','Z',[0,-137,10-(p.toolLength-20)/2],6,p.toolLength,'#cfb26b');
 return {m,pivot,a,c,tip:[0,0,z]};
}
function overlap(a,b,clear=0){
 if(a.collisionR)a={...a,r:a.collisionR};if(b.collisionR)b={...b,r:b.collisionR};
 const d=sub(b.pos,a.pos);
 if(Math.hypot(...d)>Math.hypot(...a.half)+Math.hypot(...b.half)+2*clear)return false;
 for(let v of [...a.r,...b.r,...a.r.flatMap(u=>b.r.map(w=>cross(u,w)))]){
  let n=Math.hypot(...v);if(n<1e-9)continue;v=mul(v,1/n);
  const reach=o=>o.r.reduce((s,w,i)=>s+Math.abs(dot(w,v))*(o.half[i]+clear/2),0);
  if(Math.abs(dot(d,v))>=reach(a)+reach(b)-1e-7)return false;
 }return true;
}
function collision(q,p=P,allowContact=false){
 const {m}=pose(q,p),hits=[];
 function pair(a,b){if(overlap(a,b))hits.push(a.id+' / '+b.id)}
 const inGroups=(...g)=>m.filter(o=>g.includes(o.g));
 const fixed=inGroups('F'),station=fixed.filter(o=>!o.id.includes('rail Y')&&!o.id.includes('semelle Y')&&o.id!=='vis Y'&&o.id!=='moteur Y');
 // X and Y stages vs portal. Y-slide mating blocks/screw are excluded only at their interface.
 for(const a of inGroups('X','Y','A','C'))for(const b of station)pair(a,b);
 for(const a of inGroups('Z'))for(const b of inGroups('X','Y','A','C')){
   if(a.id==='fraise'&&((allowContact===true&&b.id.startsWith('brut'))||allowContact===b.id))continue;
   pair(a,b);
 }
 for(const a of inGroups('A','C'))for(const b of inGroups('X','Y')){
   if(a.id.startsWith('arbre A')&&(b.id.startsWith('palier A')||b.id.startsWith('roulement A')))continue;
   pair(a,b);
 }
 // Independent C assembly vs A body: mounted platter C and collet intentionally mate.
 for(const a of inGroups('C').filter(o=>o.id!=='plateau C'))for(const b of inGroups('A'))pair(a,b);
 // Spindle assembly vs fixed column; exclude Z slide/rail carriage mating, not the spindle itself.
 for(const a of inGroups('Z').filter(o=>['support broche','broche','nez de broche','fraise'].includes(o.id)))for(const b of fixed.filter(o=>o.id!=='moteur Z'))pair(a,b);
 return [...new Set(hits)];
}
function linked(q,p=P){let {m}=pose(q,p);let seen=new Set([0]),todo=[0];while(todo.length){let i=todo.pop();for(let j=0;j<m.length;j++)if(!seen.has(j)&&overlap(m[i],m[j],.25)){seen.add(j);todo.push(j)}}return m.filter((o,i)=>!seen.has(i)).map(o=>o.id)}
function inside(q,p=P){return Math.abs(q.X)<=p.limitX+1e-7&&Math.abs(q.Y)<=p.limitY+1e-7&&Math.abs(q.Z)<=p.limitZ+1e-7&&Math.abs(q.A)<=p.limitA+1e-7&&Number.isFinite(q.C)}
function inverse(A,C,point,p=P){
 const r=compose(rx(A),rz(C)),v=apply(r,point);
 return {X:-v[0],Y:-v[1],Z:p.pivotZ+v[2]-p.tipZ,A,C};
}
function contactPoint(q,point,p=P){const o=pose(q,p);return add(o.pivot,apply(o.c,point))}
function access(A,C,point,p=P,normal=null,target=true){
 const q=inverse(A,C,point,p);let hits=inside(q,p)?collision(q,p,target):['hors course'];
 if(normal&&apply(compose(rx(A),rz(C)),normal)[2]<=1e-8)hits.push('surface non orientée vers outil');
 let approach=false,pathHits=[];if(!hits.length){approach=true;let n=Math.max(16,Math.ceil(Math.abs(p.limitZ-q.Z)));for(let i=0;i<=n;i++){let k={...q,Z:p.limitZ+(q.Z-p.limitZ)*i/n};let h=collision(k,p,i===n?target:false);if(h.length){approach=false;pathHits=h;break}}}
 return {q,inside:inside(q,p),free:!hits.length,approach,hits,pathHits};
}
// Simultaneous geometric following demonstration, 15 mm above a point on top of T1.
function coordinated(t,p=P){
 const A=-18-15*Math.sin(t*2*Math.PI),C=t*360,point=[7,3,p.fixtureZ+p.stockL],q=inverse(A,C,point,p);q.Z+=15;return {q,point};
}
function near(a,b){return Math.hypot(...sub(a,b))<1e-7}
function tests(){
 const t=[],check=(name,v)=>{if(!v)throw Error(name);t.push(name)};
 check('pose neutre libre',collision(home).length===0);
 check('continuité neutre',linked(home).length===0);
 check('X/Y déplacent pièce sans broche',near(pose({...home,X:10,Y:10}).tip,pose(home).tip));
 check('Z déplace broche sans pièce',near(pose({...home,Z:70}).pivot,pose(home).pivot));
 const v=[3,5,50],q=inverse(-45,70,v);check('TCP inverse géométrique',near(contactPoint(q,v),pose(q).tip));
 check('enveloppe du plateau circulaire indépendante de C',near(pose({...home,C:0}).m.find(o=>o.id==='plateau C').collisionR[0],pose({...home,C:45}).m.find(o=>o.id==='plateau C').collisionR[0]));
 check('C indépendant de A',near(pose({...home,C:90}).m.find(o=>o.id==='berceau A').pos,pose(home).m.find(o=>o.id==='berceau A').pos));
 for(let X of [-100,100])for(let Y of [-100,100])check('courses XY: '+X+','+Y,collision({...home,X,Y,Z:100},{...P,stockD:25,stockL:15,stockKind:'cyl'}).length===0);
 const r=P.stockD/2,zz=P.fixtureZ+P.stockL/2;
 for(let [name,A,C,point,n] of [['face',0,0,[0,0,P.fixtureZ+P.stockL],[0,0,1]],['radial +Y',-90,180,[0,r,zz],[0,1,0]],['radial -Y',-90,0,[0,-r,zz],[0,-1,0]],['radial +X',-90,270,[r,0,zz],[1,0,0]],['radial -X',-90,90,[-r,0,zz],[-1,0,0]]])check('accès '+name,access(A,C,point,P,n).approach);
 const disk={...P,stockD:200,stockL:30,stockKind:'cyl'};
 check('disque Ø200 face libre',access(0,0,[0,0,P.fixtureZ+30],disk,[0,0,1]).approach);
 const cube={...P,stockD:200,stockW:200,stockL:200,stockKind:'box'};
 check('cube 200 hors course',!access(0,0,[0,0,P.fixtureZ+200],cube,[0,0,1]).inside);
 check('cube 200 collision détectée',collision(home,cube).some(v=>v.includes('brut')));
 return t;
}
if(typeof module!=='undefined')module.exports={P,home,pose,collision,access,inverse,inside,linked,tests,contactPoint,coordinated};

