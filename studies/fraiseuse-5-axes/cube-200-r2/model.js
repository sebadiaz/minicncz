/* SPDX-License-Identifier: GPL-3.0-only
   MiniCNCZ cube 200 : XYZ sur outil (portique mobile), AC sur pièce fixe, mm/degrés.
   Modèle géométrique conservateur, non dimensionné pour usinage.
   Révision 2 : portique reculé de D, patins Z écartés, berceau A/C corrigé. Révision 1 : ../cube-200 (inchangée). */
const P={pivotZ:280,tipZ:370,limitX:200,limitY:200,limitZ:150,limitA:110,stockD:200,stockW:200,stockL:200,stockKind:'box',tableD:300,fixtureTop:-100,toolLength:25};
const D=80;   // recul du portique derriere la broche
const I=[[1,0,0],[0,1,0],[0,0,1]],rad=d=>d*Math.PI/180;
const add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),mul=(a,k)=>a.map(v=>v*k),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const apply=(r,v)=>r.reduce((s,a,i)=>add(s,mul(a,v[i])),[0,0,0]),compose=(a,b)=>b.map(v=>apply(a,v));
const rx=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[1,0,0],[0,c,s],[0,-s,c]]};
const ry=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[c,0,-s],[0,1,0],[s,0,c]]};
const rz=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[c,s,0],[-s,c,0],[0,0,1]]};
const home={X:0,Y:0,Z:150,A:0,C:0};
function pose(q,p=P){
 const x=q.X,y=q.Y,z=p.tipZ+q.Z,pivot=[0,0,p.pivotZ],a=rx(q.A),c=compose(a,rz(q.C));const m=[];
 const origins={F:[0,0,0],A:pivot,C:pivot,Y:[0,y+40+D,0],X:[x,y+40+D,0],Z:[x,y+40+D,z]};
 const rot={F:I,A:a,C:c,Y:I,X:I,Z:I};
 function box(id,g,center,size,color,localR=I,shape='box'){
  let r=rot[g];m.push({id,g,pos:add(origins[g],apply(r,center)),half:mul(size,.5),r:compose(r,localR),color,shape,collisionR:shape!=='cyl'?undefined:g==='C'?a:g==='A'&&center[1]===0&&center[2]===0?localR:undefined});
 }
 const cyl=(id,g,center,d,l,color,localR=I)=>box(id,g,center,[d,d,l],color,localR,'cyl');
 const steel='#97a7b3',rail='#cbd8e1',dark='#3e5164',base='#344853',blue='#2c749b',aCol='#d29a3d',cCol='#278f85',stock='#ddba68',rubber='#26313e';
 // Static bed, double supported A trunnion. Stock centre coincides with tilt axis.
 box('banc','F',[0,80,-12],[820,860,24],base);
 for(let s of [-1,1]){
  box('semelle A '+s,'F',[s*230,0,12],[84,168,24],steel);
  box('palier A '+s,'F',[s*230,0,148],[60,132,248],dark);
  cyl('roulement A '+s,'F',[s*230,0,p.pivotZ],76,44,steel,ry(90));
  cyl('arbre A '+s,'A',[s*215,0,0],40,50,steel,ry(90));
  box('joue berceau '+s,'A',[s*181,0,-80],[36,140,241],aCol);      // caisson, entoure le tourillon
  cyl('arbre A rallonge '+s,'A',[s*273,0,0],40,66,steel,ry(90));
  cyl('disque frein A '+s,'A',[s*272,0,0],160,8,steel,ry(90));
  box('support etrier '+s,'F',[s*272,0,97],[28,40,194],dark);
  for(const t of [-1,1]){box('patte etrier '+s+' '+t,'F',[s*272+t*9,0,200],[10,30,12],dark);
   box('plaquette '+s+' '+t,'F',[s*272+t*9,0,p.pivotZ-62],[10,30,24],'#b54545');}
 }
 cyl('flasque A','F',[256,0,p.pivotZ],65,14,steel,ry(90));
 cyl('poulie A','A',[296,0,0],150,20,'#c98',ry(90));
 box('moteur A','F',[278,122,p.pivotZ-200],[56,76,57],rubber);
 box('support moteur A','F',[278,122,26],[56,76,52],dark);
 box('moteur C','A',[100,118,-198],[57,57,60],rubber);
 box('patte bride C','A',[0,121.5,-181],[50,63,12],steel);
 box('bride plateau C','A',[0,168,-160],[50,30,34],'#b54545');
 box('traverse berceau A','A',[0,0,-201],[398,180,60],aCol);
 cyl('corps motorisation C','A',[0,0,-210],180,46,cCol);
 cyl('palier C','A',[0,0,-173],180,28,steel);
 cyl('plateau C','C',[0,0,-155],p.tableD,20,cCol);
 box('interface de fixation','C',[0,0,-122.5],[180,180,45],steel);
 if(p.stockKind==='cyl')cyl('brut témoin','C',[0,0,p.fixtureTop+p.stockL/2],p.stockD,p.stockL,stock);
 else box('brut témoin','C',[0,0,p.fixtureTop+p.stockL/2],[p.stockD,p.stockW,p.stockL],stock);
 // Y rails fixed on the bed; a rigid moving portal carries X and Z.
 for(let s of [-1,1]){
  box('semelle Y '+s,'F',[s*350,40+D,5],[42,692,10],dark);
  box('rail Y '+s,'F',[s*350,40+D,16],[22,680,22],rail);
  cyl('vis Y '+s,'F',[s*350+(s>0?32:-32),40+D,18],14,680,steel,rx(90));
  box('moteur Y '+s,'F',[s*350+(s>0?32:-32),-326+D,30],[48,44,48],rubber);
  box('patte moteur Y '+s,'F',[s*350+(s>0?32:-32),-326+D,5],[52,50,10],steel);
  box('pied portique '+s,'Y',[s*350,0,46],[86,180,30],blue);
  for(let t of [-1,1])box('patin Y '+s+' '+t,'Y',[s*350,t*65,25],[44,42,30],blue);
  box('noix Y '+s,'Y',[s*350+(s>0?32:-32),0,29],[30,35,34],steel);
  box('montant portique '+s,'Y',[s*350,60,365],[60,112,610],dark);
 }
 box('traverse portique','Y',[0,60,650],[760,100,150],dark);
 box('plaque rails X','Y',[0,4,650],[640,12,126],steel);
 for(let t of [-1,1])box('rail X '+t,'Y',[0,-8,650+t*38],[620,14,18],rail);
 cyl('vis X','Y',[0,-9,650],14,620,steel,ry(90));
 box('moteur X','Y',[330,-9,650],[42,52,52],rubber);
 box('support moteur X','Y',[328,6,650],[54,22,56],steel);
 // X carriage bearing the fixed Z guide blocks. Z is a reciprocating ram on these blocks.
 box('chariot X','X',[0,-18,650],[160,20,134],blue);
 for(let s of [-1,1])for(let t of [-1,1])box('patin X '+s+' '+t,'X',[s*54,-8,650+t*38],[40,26,34],blue);
 box('noix X','X',[0,-9,650],[34,30,30],steel);
 for(let s of [-1,1])for(let t of [-1,1])box('patin Z '+s+' '+t,'X',[s*46,-33,650+t*50],[34,24,34],blue);
 box('noix Z fixe','X',[0,-33,650],[32,28,38],steel);
 box('coulant Z','Z',[0,-60,290],[102,46,440],blue);
 for(let s of [-1,1])box('rail Z sur coulant '+s,'Z',[s*46,-35,295],[18,14,450],rail);
 cyl('vis Z sur coulant','Z',[0,-33,295],14,450,steel);
 box('support haut Z','Z',[0,-45,522],[92,62,18],steel);
 box('moteur Z sur coulant','Z',[0,-33,552],[46,46,44],rubber);
 box('collier broche bas','Z',[0,-40-D,70],[86,52,24],dark);
 box('collier broche haut','Z',[0,-40-D,128],[86,52,24],dark);
 cyl('broche','Z',[0,-40-D,98],62,120,steel);
 cyl('nez de broche','Z',[0,-40-D,32],26,14,dark);
 for(const h of [70,128])box('equerre broche '+h,'Z',[0,-88.5,h],[86,11,24],dark);
 cyl('fraise','Z',[0,-40-D,p.toolLength/2],6,p.toolLength,'#cfb26b');
 return {m,pivot,a,c,tip:[x,y,z]};
}
function overlap(a,b,clear=0){
 if(a.collisionR)a={...a,r:a.collisionR};if(b.collisionR)b={...b,r:b.collisionR};
 const d=sub(b.pos,a.pos);if(Math.hypot(...d)>Math.hypot(...a.half)+Math.hypot(...b.half)+2*clear)return false;
 for(let v of [...a.r,...b.r,...a.r.flatMap(u=>b.r.map(w=>cross(u,w)))]){
  let n=Math.hypot(...v);if(n<1e-9)continue;v=mul(v,1/n);
  const reach=o=>o.r.reduce((s,w,i)=>s+Math.abs(dot(w,v))*(o.half[i]+clear/2),0);
  if(Math.abs(dot(d,v))>=reach(a)+reach(b)-1e-7)return false;
 }return true;
}
function collision(q,p=P,allowContact=false){
 const {m}=pose(q,p),hits=[];const group=(...g)=>m.filter(o=>g.includes(o.g));const fixed=group('F'),a=group('A'),c=group('C'),tool=group('Y','X','Z');
 function pair(a,b){if(overlap(a,b))hits.push(a.id+' / '+b.id)}
 for(const o of group('A','C')) for(const f of fixed){
  if(o.id.startsWith('arbre A')&&(f.id.startsWith('palier A')||f.id.startsWith('roulement A')||f.id==='flasque A'))continue;pair(o,f);
 }
 for(const o of c.filter(o=>o.id!=='plateau C'))for(const b of a)pair(o,b);
 for(const o of tool)for(const b of group('A','C')){
  if(o.id==='fraise'&&b.id==='brut témoin'&&allowContact)continue;pair(o,b);
 }
 // Fixed station/bed vs moving gantry; exclude the intended interfaces of Y guides & screw/nut.
 for(const o of tool)for(const f of fixed){
  if(o.g==='Y'&&(o.id.startsWith('patin Y')||o.id.startsWith('noix Y'))&&(f.id.startsWith('rail Y')||f.id.startsWith('vis Y')||f.id.startsWith('semelle Y')))continue;
  if(o.g==='Y'&&o.id.startsWith('pied portique')&&(f.id.startsWith('rail Y')||f.id.startsWith('vis Y')||f.id.startsWith('semelle Y')))continue;
  pair(o,f);
 }
 // Z ram vs gantry beam itself; moving rails/patins/nut engage purposely and excluded on X group.
 for(const o of group('Z'))for(const b of group('Y').filter(o=>['traverse portique','plaque rails X'].includes(o.id)))pair(o,b);
  // Tete mobile contre chariot X et portique (absent de la revision 1). Guidages Z et noix : contacts voulus.
 const tete=group('Z').filter(o=>/^(broche|nez|fraise|collier|equerre|moteur Z|support haut)/.test(o.id));
 for(const o of tete)for(const b of group('X','Y'))pair(o,b);
 // Broche contre coulant : interpenetration interdite.
 pair(m.find(o=>o.id==='broche'),m.find(o=>o.id==='coulant Z'));
 // Plateau C contre le berceau (le palier et son logement le portent).
 for(const b of a.filter(o=>!['corps motorisation C','palier C'].includes(o.id)))pair(c.find(o=>o.id==='plateau C'),b);
 return [...new Set(hits)];
}
function linked(q,p=P){let {m}=pose(q,p);let seen=new Set([0]),todo=[0];while(todo.length){let i=todo.pop();for(let j=0;j<m.length;j++)if(!seen.has(j)&&overlap(m[i],m[j],.25)){seen.add(j);todo.push(j)}}return m.filter((o,i)=>!seen.has(i)).map(o=>o.id)}
function inside(q,p=P){return Math.abs(q.X)<=p.limitX+1e-7&&Math.abs(q.Y)<=p.limitY+1e-7&&Math.abs(q.Z)<=p.limitZ+1e-7&&Math.abs(q.A)<=p.limitA+1e-7&&Number.isFinite(q.C)}
function inverse(A,C,point,p=P){const v=apply(compose(rx(A),rz(C)),point);return {X:v[0],Y:v[1],Z:p.pivotZ+v[2]-p.tipZ,A,C}}
function access(A,C,point,p=P,normal=null){let q=inverse(A,C,point,p),hits=inside(q,p)?collision(q,p,true):['hors course'];if(normal&&apply(compose(rx(A),rz(C)),normal)[2]<=1e-8)hits.push('surface non orientée vers outil');
 let approach=false,pathHits=[];if(!hits.length){approach=true;let n=Math.max(16,Math.ceil(Math.abs(p.limitZ-q.Z)/3));for(let i=0;i<=n;i++){let k={...q,Z:p.limitZ+(q.Z-p.limitZ)*i/n};let h=collision(k,p,i===n);if(h.length){approach=false;pathHits=h;break}}}return {q,inside:inside(q,p),free:!hits.length,approach,hits,pathHits}}
function near(a,b){return Math.hypot(...sub(a,b))<1e-7}
function coordinated(t,p=P){const A=-20-25*Math.sin(t*2*Math.PI),C=t*360,point=[40,30,100],q=inverse(A,C,point,p);q.Z+=15;return {q,point}}
function cornerWaypoints(p=P){
 const cases=[[0,0,[100,100,100]],[0,0,[-100,-100,100]],[-90,0,[100,-100,-100]],[-90,0,[-100,-100,100]],[-90,180,[100,100,-100]],[-90,270,[100,100,-100]],[-90,90,[-100,-100,-100]]];
 let way=[{...home}];for(let [A,C,pt] of cases){let prev=way[way.length-1],loc=inverse(A,C,pt,p);way.push({...prev,Z:150});way.push({...home,A:prev.A,C:prev.C});way.push({...home,A,C});way.push({...loc,Z:150});way.push({...loc,Z:loc.Z+1});way.push({...loc,Z:150})}
 let last=way[way.length-1];way.push({...home,A:last.A,C:last.C});way.push({...home});return way;
}
if(typeof module!=='undefined')module.exports={P,home,pose,collision,access,inverse,inside,linked,coordinated,cornerWaypoints};

