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
  box('semelle A '+s,'F',[s*231,0,12],[62,168,24],steel);
  box('palier A '+s,'F',[s*230,0,177],[60,132,306],dark);
  cyl('roulement A '+s,'F',[s*230,0,p.pivotZ],76,44,steel,ry(90));
  box('joue berceau '+s,'A',[s*181,0,-80],[36,140,241],aCol);      // caisson, entoure le tourillon
 }
 cyl('arbre A -1','A',[-223,0,0],40,120,steel,ry(90));                 // d'une piece, x -283 a -163
 cyl('arbre A 1','A',[237,0,0],40,148,steel,ry(90));                   // x 163 a 311
 // Frein : disque a gauche, plaquettes sur une fourche.
 cyl('disque frein A -1','A',[-276,0,0],160,8,steel,ry(90));
 box('support etrier -1','F',[-276,0,97],[28,40,194],dark);
 for(const t of [-1,1]){box('patte etrier -1 '+t,'F',[-276+t*9,0,200],[10,30,12],dark);
  box('plaquette -1 '+t,'F',[-276+t*9,0,p.pivotZ-62],[10,30,24],'#b54545');}
 // Equilibrage du pendule : maneton vers le haut a A = 0, cable vers une poulie 200 mm sous l'axe, ressort couche sur le banc.
 box('manivelle equilibrage','A',[-288,0,40],[10,30,110],steel);
 cyl('maneton equilibrage','A',[-297,0,80],14,8,steel,ry(90));
 box('mat poulie equilibrage','F',[-297,28,36],[10,10,72],dark);
 box('axe poulie equilibrage','F',[-297,16,66],[8,34,8],steel);
 cyl('poulie equilibrage','F',[-297,0,66],28,8,steel,ry(90));
 box('cable vertical','F',[-297,-14,45],[4,3,44],'#222222');
 box('ressort equilibrage','F',[-295,-181,20],[18,314,20],'#7a8a3a');
 box('cable horizontal','F',[-297,-18,23],[4,12,4],'#222222');
 box('ancrage ressort','F',[-297,-343,20],[24,14,40],dark);
 {const pin=add([0,0,p.pivotZ],apply(a,[-297,0,80])),dst=[-297,0,p.pivotZ-200],d=sub(pin,dst),L=Math.hypot(...d),u=mul(d,1/L);
  const deb=14.2,fin=L-7.2,ang=Math.atan2(-u[1],u[2])*180/Math.PI;    // cable poulie -> maneton, dans le plan yz
  box('cable maneton','F',add(dst,mul(u,(deb+fin)/2)),[4,3,fin-deb],'#222222',rx(ang));}
 // Reduction A en deux etages de courroie, 15/90 x 15/90.
 const J=[150,110],MOT=[300,110];                                      // (y, z) arbre relais et moteur
 cyl('poulie A','A',[301,0,0],146,20,'#c98',ry(90));
 cyl('poulie relais petite','F',[301,J[0],J[1]],26,20,'#c98',ry(90));
 cyl('poulie relais grande','F',[284,J[0],J[1]],146,12,'#c98',ry(90));
 cyl('pignon moteur A','F',[284,MOT[0],MOT[1]],26,12,'#c98',ry(90));
 cyl('arbre relais','F',[275,J[0],J[1]],12,72,steel,ry(90));
 box('support arbre relais','F',[252,J[0],65],[30,50,130],dark);
 box('moteur A','F',[238,MOT[0],MOT[1]],[76,57,57],rubber);
 box('platine moteur A','F',[277,MOT[0]+42,MOT[1]],[2,40,70],dark);
 box('colonne moteur A','F',[270,MOT[0]+55,73],[16,18,146],dark);
 box('flasque moteur A','F',[277,MOT[0]+25,MOT[1]+31],[2,40,8],dark);
 const brin=(nom,x,c1,r1,c2,r2,larg)=>{for(const k of [-1,1]){       // tangentes exterieures dans le plan yz (monde)
   const dy=c2[0]-c1[0],dz=c2[1]-c1[1],base=Math.atan2(dz,dy),t=base+k*Math.acos((r1-r2)/Math.hypot(dy,dz));
   const p1=[c1[0]+(r1+2.6)*Math.cos(t),c1[1]+(r1+2.6)*Math.sin(t)],p2=[c2[0]+(r2+2.6)*Math.cos(t),c2[1]+(r2+2.6)*Math.sin(t)];
   const vy=p2[0]-p1[0],vz=p2[1]-p1[1],l=Math.hypot(vy,vz);
   box(nom+' '+k,'F',[x,(p1[0]+p2[0])/2,(p1[1]+p2[1])/2],[larg,3,l],'#222222',rx(Math.atan2(-vy,vz)*180/Math.PI));}};
 brin('courroie A2',301,[0,p.pivotZ],73,J,13,15);
 brin('courroie A1',284,J,73,MOT,13,9);
 // Entrainement C : moteur plat decale dans la traverse, courroie sous le palier. Solides de revolution classes en groupe A.
 cyl('arbre C','A',[0,0,-187],60,26,steel);
 cyl('poulie C','A',[0,0,-194],120,10,'#c98');
 box('moteur C','A',[100,100,-219],[57,57,40],rubber);
 cyl('pignon C','A',[100,100,-194],24,10,'#c98');
 for(const k of [-1,1]){const n=[-Math.SQRT1_2*k,Math.SQRT1_2*k],p1=[n[0]*62.6,n[1]*62.6],p2=[100+n[0]*14.6,100+n[1]*14.6],v=[p2[0]-p1[0],p2[1]-p1[1]];
  box('courroie C '+k,'A',[(p1[0]+p2[0])/2,(p1[1]+p2[1])/2,-194],[Math.hypot(...v),3,8],'#222222',rz(Math.atan2(v[1],v[0])*180/Math.PI));}
 box('patte bride C','A',[0,131.5,-181],[50,43,12],steel);
 box('bride plateau C','A',[0,158,-160],[50,30,34],'#b54545');
 box('traverse berceau A','A',[0,0,-201],[398,240,60],aCol);
 cyl('corps motorisation C','A',[0,0,-210],180,46,cCol);
 cyl('palier C','A',[0,0,-173],180,28,steel);
 cyl('plateau C','C',[0,0,-155],p.tableD,20,cCol);
 box('interface de fixation','C',[0,0,-122.5],[180,180,45],steel);
 if(p.stockKind==='cyl')cyl('brut témoin','C',[0,0,p.fixtureTop+p.stockL/2],p.stockD,p.stockL,stock);
 else box('brut témoin','C',[0,0,p.fixtureTop+p.stockL/2],[p.stockD,p.stockW,p.stockL],stock);
 // Y rails fixed on the bed; a rigid moving portal carries X and Z.
 for(let s of [-1,1]){
  box('semelle Y '+s,'F',[s*350,40+D,5],[42,692,10],dark);
  box('rail Y '+s,'F',[s*350,40+D,21],[22,680,22],rail);
  cyl('vis Y '+s,'F',[s*350+(s>0?32:-32),40+D,18],14,680,steel,rx(90));
  box('moteur Y '+s,'F',[s*350+(s>0?32:-32),-330+D,30],[48,44,48],rubber);
  box('patte moteur Y '+s,'F',[s*350+(s>0?32:-32),-330+D,5],[52,50,10],steel);
  box('pied portique '+s,'Y',[s*350,0,47],[86,180,30],blue);
  for(let t of [-1,1])box('patin Y '+s+' '+t,'Y',[s*350,t*65,25],[44,42,30],blue);
  box('noix Y '+s,'Y',[s*350+(s>0?32:-32),0,29],[30,35,34],steel);
  box('montant portique '+s,'Y',[s*350,60,365],[60,112,610],dark);
 }
 box('traverse portique','Y',[0,60,650],[760,100,150],dark);
 box('plaque rails X','Y',[0,11,650],[640,12,126],steel);
 for(let t of [-1,1])box('rail X '+t,'Y',[0,-5,650+t*38],[620,20,18],rail);
 cyl('vis X','Y',[37.5,-9,650],14,695,steel,ry(90));
 box('moteur X','Y',[405,-9,650],[42,52,52],rubber);
 box('support moteur X','Y',[392,6,650],[30,22,56],steel);
 // X carriage bearing the fixed Z guide blocks. Z is a reciprocating ram on these blocks.
 box('chariot X','X',[0,-22,650],[160,12,134],blue);
 for(let s of [-1,1])for(let t of [-1,1])box('patin X '+s+' '+t,'X',[s*54,-8,650+t*38],[40,26,34],blue);
 box('noix X','X',[0,-11,650],[34,30,30],steel);
 for(let s of [-1,1])for(let t of [-1,1])box('patin Z '+s+' '+t,'X',[s*46,-33,650+t*50],[34,24,34],blue);
 box('noix Z fixe','X',[0,-33,650],[32,28,38],steel);
 box('coulant Z','Z',[0,-60,284],[102,46,458],blue);
 for(let s of [-1,1])box('rail Z sur coulant '+s,'Z',[s*46,-35,287.5],[18,14,465],rail);
 cyl('vis Z sur coulant','Z',[0,-36,287.5],14,465,steel);
 box('support haut Z','Z',[0,-45,522],[92,62,18],steel);
 box('moteur Z sur coulant','Z',[0,-33,552],[46,46,44],rubber);
 box('frein Z','Z',[0,-33,592],[57,57,36],'#b54545');          // a manque de courant, sur la vis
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
  if(o.id.startsWith('arbre A')&&(f.id.startsWith('palier A')||f.id.startsWith('roulement A')||f.id==='flasque A'))continue;if(o.id==='poulie A'&&f.id.startsWith('courroie A2'))continue;if(o.id==='maneton equilibrage'&&f.id==='cable maneton')continue;pair(o,f);   // courroie sur sa poulie, cable accroche au maneton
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
 for(const b of a.filter(o=>!['corps motorisation C','palier C','bride plateau C'].includes(o.id)))pair(c.find(o=>o.id==='plateau C'),b);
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
if(typeof module!=='undefined')module.exports={P,home,pose,overlap,collision,access,inverse,inside,linked,coordinated,cornerWaypoints};

