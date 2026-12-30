/* MiniCNCZ — modèle volumique exploratoire, mm/degrés. GPL-3.0-only.
   Les enveloppes sont des parallélépipèdes conservateurs, PAS des composants qualifiés. */
const P = {H:315, X0:100, Z0:180, pivot:135, travel:100, tilt:90, blankD:25, blankL:15, toolReach:25, mode:'milling', noseOffset:25};
const I=[[1,0,0],[0,1,0],[0,0,1]], rad=d=>d*Math.PI/180;
const add=(a,b)=>a.map((v,i)=>v+b[i]), sub=(a,b)=>a.map((v,i)=>v-b[i]);
const mul=(a,k)=>a.map(v=>v*k), dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
// Matrices represented by columns (local axes in world coordinates).
const apply=(r,v)=>r.reduce((s,a,i)=>add(s,mul(a,v[i])),[0,0,0]);
const compose=(a,b)=>b.map(v=>apply(a,v));
const rx=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[1,0,0],[0,c,s],[0,-s,c]]};
const ry=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[c,0,-s],[0,1,0],[s,0,c]]};
const rz=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[c,s,0],[-s,c,0],[0,0,1]]};
const neutral={X:-30,Y:0,Z:0,A:0,B:0,C:0};
function pose(q,p=P){
 const x=p.X0+q.X,y=q.Y,z=p.Z0+q.Z, pivot=[x,y,z+p.pivot];
 const b=rz(q.B), a=compose(b,ry(q.A)), c=compose(a,rx(q.C));
 let m=[];
 function box(id,group,center,size,color,origin=[0,0,0],r=I, solid=true){
   m.push({id,group,pos:add(origin,apply(r,center)),half:mul(size,.5),r,color,solid});
 }
 const fixed=(id,center,size,color)=>box(id,'F',center,size,color);
 const t=p.toolReach-15;
 const X=(id,center,size,color)=>box(id,'X',center,size,color,[x,0,0]);
 const Y=(id,center,size,color)=>box(id,'Y',center,size,color,[x,y,0]);
 const Z=(id,center,size,color)=>box(id,'Z',center,size,color,[x,y,z]);
 const B=(id,center,size,color)=>box(id,'B',center,size,color,pivot,b);
 const A=(id,center,size,color)=>box(id,'A',center,size,color,pivot,a);
 const C=(id,center,size,color)=>box(id,'C',center,size,color,pivot,c);
 fixed('banc',[70,0,-12],[680,540,24],'#64748b');
 fixed('poupée fixe basse',[-155-t,0,p.H/2-20],[130,124,p.H-40],'#3c6476');
 fixed('support broche',[-135-t,0,p.H-28],[126,110,56],'#477e91');
 fixed('broche fraisage',[-94-t,0,p.H],[152,64,64],'#aabec8');
 fixed('porte outil',[-24-t,0,p.H],[18,26,26],'#798891');
 if(p.mode==='turning'){
  fixed('support tournage',[-100,105,(p.H-30)/2],[112,66,p.H-30],'#3c6476');
  fixed('porte barreau',[-64,100,p.H-18],[74,34,36],'#477e91');
  fixed('outil actif (enveloppe)',[-15,100,p.H],[30,8,8],'#ffce67');
 } else fixed('outil actif (enveloppe)',[-p.toolReach/2,0,p.H],[p.toolReach,6,6],'#ffce67');
 for(let s of [-1,1]){
  fixed('rail X '+s,[160,s*155,12],[420,24,24],'#ccd3d8');
  fixed('support rail X '+s,[160,s*155,3],[420,32,6],'#435461');
 }
 fixed('vis X',[160,0,15],[420,10,10],'#8b7b62');
 fixed('moteur X',[390,0,22],[40,42,42],'#384750');
 X('chariot X',[58,0,32],[198,502,16],'#216e9d');
 for(let i of [-15,130]) for(let s of [-1,1])X('patin X '+i+' '+s,[i,s*155,20],[42,40,24],'#3693c5');
 X('noix X',[58,0,19],[24,24,24],'#8b7b62');
 for(let a of [-20,135]){
  X('rail Y '+a,[a,0,47],[22,498,20],'#ccd3d8');
  X('support Y '+a,[a,0,41],[30,498,8],'#435461');
 }
 X('vis Y',[58,0,48],[10,498,10],'#8b7b62');
 X('moteur Y',[58,266,48],[42,40,42],'#384750');
 Y('chariot Y',[60,0,63],[194,328,14],'#3693c5');
 for(let i of [-20,135])for(let s of [-1,1])Y('patin Y '+i+' '+s,[i,s*100,49],[40,42,24],'#217cad');
 Y('noix Y',[58,0,50],[24,24,24],'#8b7b62');
 // Open-sided short elevator. Side guides backed by modeled continuous columns.
 for(let s of [-1,1]) {
  Y('colonne Z '+s,[132,s*151,200],[66,32,260],'#3f596b');
  Y('guidage Z '+s,[107,s*151,200],[20,20,260],'#d2dee6');
  Y('guidage Z bis '+s,[157,s*151,200],[20,20,260],'#d2dee6');
  // intentionally mating slider blocks: excluded only for guide/parent contacts
  Z('patin Z '+s,[132,s*151,20],[72,38,48],'#217cad');
 }
 Y('traverse Z basse',[148,0,64],[48,330,12],'#3f596b');
 Y('traverse Z haute',[148,0,330],[48,330,20],'#3f596b');
 Y('vis Z',[164,0,205],[10,10,250],'#8b7b62');
 Y('moteur Z',[164,0,360],[42,42,40],'#384750');
 Z('tablier Z',[0,0,0],[126,140,16],'#216e9d');
 Z('traverse mobile Z',[126,0,0],[84,264,16],'#216e9d');
 for(let s of [-1,1]) Z('bras tablier '+s,[68,s*63,0],[136,40,16],'#216e9d');
 Z('noix Z',[164,0,14],[26,26,28],'#8b7b62');
 Z('moteur B (hyp.)',[82,84,24],[40,40,40],'#384750');
 // B yaw bearing / A trunnion: volume only, central bearing is intentionally mating.
 B('plateau B',[0,0,-120],[126,126,14],'#b48b44');
 for(let s of [-1,1]) {
  B('joue A '+s,[0,s*58,-59],[44,18,120],'#cc9f51');
  B('tourillon A '+s,[0,s*47,0],[26,12,26],'#e8c67d');
 }
 B('moteur A (hyp.)',[0,82,0],[42,38,42],'#384750');
 A('corps C',[31-p.noseOffset,0,0],[62,56,56],'#439685');
 for(let t of [-1,1])A('arbre A '+t,[3,t*36,0],[18,24,18],'#8798a0');
 A('moteur C compact (hyp.)',[81-p.noseOffset,0,0],[38,50,50],'#254944');
 C('mandrin',[-12-p.noseOffset,0,0],[24,56,56],'#b9cad0');
 C('pièce témoin',[-24-p.noseOffset-p.blankL/2,0,0],[p.blankL,p.blankD,p.blankD],'#df8b42');
 return {m,pivot,b,a,c};
}
// 15 separating axes, clearance >0 expands each half-box. Contact at boundary is not interference.
function overlap(a,b,clear=0){
 const d=sub(b.pos,a.pos);
 if(Math.hypot(...d)>Math.hypot(...a.half)+Math.hypot(...b.half)+2*clear)return false;
 for(let v of [...a.r,...b.r,...a.r.flatMap(u=>b.r.map(w=>cross(u,w)))]){
  let n=Math.hypot(...v);if(n<1e-9)continue;v=mul(v,1/n);
  const reach=o=>o.r.reduce((s,w,i)=>s+Math.abs(dot(w,v))*(o.half[i]+clear/2),0);
  if(Math.abs(dot(d,v))>=reach(a)+reach(b)-1e-7)return false;
 }
 return true;
}
function collision(q,p=P,clear=0){
 const {m}=pose(q,p);
 // Scope: named interfaces. Not a complete machine collision model. Intentionally omit moving guide mating
 // pairs and fixed/F internal contacts; workpiece/cutter contact is evaluated in a separate access check.
 const moving=m.filter(o=>['B','A','C'].includes(o.group));
 const fixed=m.filter(o=>o.group==='F' && o.id!=='outil actif (enveloppe)');
 const obstacles=m.filter(o=>o.group==='Y'||o.group==='Z');
 const hit=[];
 function pair(a,b){if(overlap(a,b,clear))hit.push(a.id+' / '+b.id)}
 for(const a of moving)for(const b of fixed)pair(a,b);
 const cutter=m.find(o=>o.id==='outil actif (enveloppe)');
 for(const a of moving.filter(o=>o.id!=='pièce témoin'))pair(a,cutter);
 for(const a of moving)for(const b of obstacles){
  if(a.id==='plateau B'&&b.id==='tablier Z')continue;
  pair(a,b);
 }
 for(const a of moving.filter(o=>['A','C'].includes(o.group)))
  for(const b of moving.filter(o=>o.group==='B')){
   if(b.id.startsWith('tourillon')&&(a.id==='corps C'||a.id.startsWith('arbre A')))continue;
   pair(a,b);
  }
 for(const a of m.filter(o=>o.group==='Z'||o.group==='Y'||o.group==='X'))
  for(const b of fixed.filter(o=>o.id!=='banc'&&!o.id.includes('rail X')&&o.id!=='vis X'&&o.id!=='moteur X'))pair(a,b);
 // Upper/lower moving platform vs fixed cross-braces on Y; guide/stepper interfaces excluded only when mating.
 for(const a of m.filter(o=>o.group==='Z'&&!o.id.startsWith('patin')&&o.id!=='noix Z'))
  for(const b of m.filter(o=>o.id.startsWith('traverse Z')||o.id==='moteur Z'||o.id.startsWith('colonne Z')||o.id.startsWith('guidage Z')))pair(a,b);
 return [...new Set(hit)];
}
// Inverse positioning for tool point; this only proves a point can be reached, not milling normal or path.
function access(A,B,C,point,p=P){
 const r=compose(compose(rz(B),ry(A)),rx(C)), w=apply(r,point);
 const q={X:-p.X0-w[0],Y:(p.mode==='turning'?100:0)-w[1],Z:p.H-p.Z0-p.pivot-w[2],A,B,C};
 const inside=['X','Y','Z'].every(k=>Math.abs(q[k])<=p.travel+1e-7);
 return {q,inside,hit:inside?collision(q,p):[]};
}
function sweep(p=P){
 const counts={}, examples=[],rows=[];let total=0,free=0;
 for(const X of [-100,-50,0,50,100])for(const Y of [-100,0,100])for(const Z of [-100,-50,0,50,100])
 for(const A of [-90,-60,-30,0,30,60,90])for(const B of [-90,-60,-30,0,30,60,90])for(const C of [0,45,90]){
   let q={X,Y,Z,A,B,C},hit=collision(q,p);
   total++;if(hit.length===0)free++;
   for(const h of hit)counts[h]=(counts[h]||0)+1;
   rows.push({...q,free:hit.length===0,hit:hit.join('; ')});
 }
 let accesses=[];
 for(const a of [-90,-60,-30,0,30,60,90])for(const b of [-90,-60,-30,0,30,60,90])
 for(const c of [0,90,180,270]){
  for(const [name,point]of [['face',[-24-p.noseOffset-p.blankL,0,0]],['diamètre',[-24-p.noseOffset-p.blankL/2,p.blankD/2,0]]]){
   const r=access(a,b,c,point,p);accesses.push({name,A:a,B:b,C:c,...r.q,inside:r.inside,free:r.inside&&!r.hit.length,hit:r.hit.join('; ')});
  }
 }
 return {total,free,counts,rows,accesses};
}
function approach(row,p=P){
 if(!row.free)return false;
 const q={X:row.X,Y:row.Y,Z:row.Z,A:row.A,B:row.B,C:row.C};
 for(let i=0;i<=12;i++){
  const X=60+(q.X-60)*i/12;
  if(collision({...q,X},p).length)return false;
 }return true;
}
function connected(q,p=P){const {m}=pose(q,p);let seen=new Set([0]),todo=[0];while(todo.length){let i=todo.pop();for(let j=0;j<m.length;j++)if(!seen.has(j)&&overlap(m[i],m[j],.2)){seen.add(j);todo.push(j)}}return m.filter((o,i)=>!seen.has(i)).map(o=>o.id)}
function orientationDet(A){return Math.cos(rad(A))}
function turning(p=P){
 p={...p,mode:'turning'};let rows=[];
 for(const portion of [0,.5,1]){
  const q=access(0,0,0,[-24-p.noseOffset-p.blankL+portion*(p.blankL-1),p.blankD/2,0],p).q;
  for(let C=0;C<360;C+=15){let hit=collision({...q,C},p);rows.push({...q,C,portion,free:['X','Y','Z'].every(k=>Math.abs(q[k])<=p.travel)&&!hit.length,hit:hit.join('; ')})}
 }return rows;
}
function tests(){
 const box=(pos,r=I)=>({pos,half:[1,1,1],r});
 function check(name,ok){if(!ok)throw Error(name);return name}
 const near=(a,b)=>Math.hypot(...sub(a,b))<1e-8;
 return [
 check('SAT séparation simple',!overlap(box([0,0,0]),box([3,0,0]))),
 check('SAT pénétration',overlap(box([0,0,0]),box([1,0,0]))),
 check('SAT contact non pénétrant',!overlap(box([0,0,0]),box([2,0,0]))),
 check('SAT rotation et symétrie',overlap(box([0,0,0]),box([1.8,0,0],rz(45)))&&overlap(box([1.8,0,0],rz(45)),box([0,0,0]))),
 check('C indépendant du corps moteur',near(pose({...neutral,C:0}).m.find(o=>o.id.startsWith('moteur C')).pos,pose({...neutral,C:90}).m.find(o=>o.id.startsWith('moteur C')).pos)),
 check('A 90 change X vers -Z',near(apply(ry(90),[1,0,0]),[0,0,-1])),
 check('B 90 change X vers Y',near(apply(rz(90),[1,0,0]),[0,1,0])),
 check('XYZ indépendants',near(sub(pose({...neutral,X:5,Y:7,Z:-9}).pivot,pose({...neutral,X:0,Y:0,Z:0}).pivot),[5,7,-9])),
 check('point inverse reconstruit',(()=>{let point=[-39-P.noseOffset,0,0],v=access(30,60,90,point),o=pose(v.q);return near(add(o.pivot,apply(o.c,point)),[0,0,P.H])})()),
 check('obstacle fixe détecté',collision({...neutral,X:-100,A:0,B:0}).some(s=>s.includes('porte outil')||s.includes('broche fraisage'))),
 check('pose neutre libre dans le modèle',collision(neutral).length===0),
 check('coordonnée du barreau fixe',Math.abs(access(0,0,0,[-39-P.noseOffset,12.5,0],{...P,mode:'turning'}).q.Y-87.5)<1e-8),
 check('contact outil/mandrin non ignoré',collision({...neutral,X:-100}).some(s=>s.includes('outil actif'))),
 check('singularité A ±90',Math.abs(orientationDet(90))<1e-8&&Math.abs(orientationDet(-90))<1e-8&&orientationDet(0)===1),
 check('continuité volumique neutre',connected(neutral).length===0),
 check('continuité volumique inclinée',connected({...neutral,X:55,Z:20,A:60,B:45,C:15}).length===0),
 check('continuité volumique extrêmes',connected({...neutral,X:80,Y:100,Z:100,A:90,B:90,C:45}).length===0&&connected({...neutral,X:80,Y:-100,Z:-100,A:-90,B:-90,C:45}).length===0)
 ];
}

if(typeof module!=='undefined')module.exports={P,neutral,pose,collision,access,sweep,approach,turning,tests,orientationDet,connected};
