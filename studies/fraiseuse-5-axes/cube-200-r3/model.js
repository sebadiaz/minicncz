/* SPDX-License-Identifier: GPL-3.0-only
   MiniCNCZ cube 200, révision 3. XYZ sur outil (portique mobile), AC sur pièce, mm/degrés.
   Modèle de boîtes, cylindres et tubes ; NON validé pour la fabrication. r2 : ../cube-200-r2 (inchangée).
   Les cotes partagées viennent de params.js. */
var PRM=typeof require==='function'?require('./params'):{DATA,GEOM,HYP,E,MOT};
const H=PRM.GEOM.pivotZ-280;            // rehausse du pivot par rapport à r2 (moteur C sous le plateau)
const P={pivotZ:PRM.GEOM.pivotZ,tipZ:370+H,limitX:200,limitY:200,limitZ:150,limitA:110,stockD:200,stockW:200,stockL:200,stockKind:'box',tableD:300,fixtureTop:-100,toolLength:25,
 regA1:0,regA2:0,regC:0};           // réglages des tendeurs, mm
const D=PRM.GEOM.recul,E12=12;           // E12 : recul du portique pour loger le chariot X entre les patins
/* Pile coaxiale de l'axe C (repère du berceau, z sous le pivot) : [nom, Ø int, Ø ext, z bas, z haut, groupe]. Vérifiée par test.js. */
const COAX=[
 ['plateau C',0,300,-165,-145,'C'],
 ['jupe anti-copeaux',184,190,-185,-165,'C'],
 ['bossage de centrage',0,PRM.DATA.rb8016.epaulements[1][0],-173,-165,'C'],
 ['moyeu C',0,80,-189,-173,'C'],
 ['RB8016 bague int',80,97,-189,-173,'C'],
 ['RB8016 bague ext',99,120,-189,-173,'A'],
 ['couvercle C',PRM.DATA.rb8016.epaulements[1][1],180,-173,-168,'A'],
 ['logement C',120,180,-189,-173,'A'],
 ['fond de logement C',PRM.DATA.rb8016.epaulements[1][1],180,-193,-189,'A'],
 ['bride interne C',40,PRM.DATA.rb8016.epaulements[1][0],-195,-189,'C'],
 ['bout d arbre C',0,40,-231,-195,'C']];
const I=[[1,0,0],[0,1,0],[0,0,1]],rad=d=>d*Math.PI/180;
const add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),mul=(a,k)=>a.map(v=>v*k),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const apply=(r,v)=>r.reduce((s,a,i)=>add(s,mul(a,v[i])),[0,0,0]),compose=(a,b)=>b.map(v=>apply(a,v));
const rx=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[1,0,0],[0,c,s],[0,-s,c]]};
const ry=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[c,0,-s],[0,1,0],[s,0,c]]};
const rz=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[c,s,0],[-s,c,0],[0,0,1]]};
const home={X:0,Y:0,Z:150,A:0,C:0};
function transmissions(p=P){
 const G=PRM.GEOM,E=PRM.E,dz=p.pivotZ-G.J[1],u=[G.J[0]/E.A2,-dz/E.A2];
 const J=[u[0]*(E.A2+p.regA2),p.pivotZ+u[1]*(E.A2+p.regA2)];
 const MOT=[J[0]+Math.sqrt((E.A1+p.regA1)**2-(J[1]-G.J[1])**2),G.J[1]];
 return {J,MOT,u,C:E.C+p.regC};
}
function pose(q,p=P){
 const x=q.X,y=q.Y,z=p.tipZ+q.Z,pivot=[0,0,p.pivotZ],a=rx(q.A),c=compose(a,rz(q.C));const m=[];
 const origins={F:[0,0,0],A:pivot,C:pivot,Y:[0,y+40+D,0],X:[x,y+40+D,0],Z:[x,y+40+D,z]};
 const rot={F:I,A:a,C:c,Y:I,X:I,Z:I};
 function box(id,g,center,size,color,localR=I,shape='box',extra){
  let r=rot[g];m.push({id,g,pos:add(origins[g],apply(r,center)),half:mul(size,.5),r:compose(r,localR),color,shape,
   collisionR:shape==='box'?undefined:g==='C'?a:g==='A'&&center[1]===0&&center[2]===0?localR:undefined,...extra});
 }
 const cyl=(id,g,center,d,l,color,localR=I,extra)=>box(id,g,center,[d,d,l],color,localR,'cyl',extra);
 const tube=(id,g,center,di,d,l,color,localR=I,extra)=>box(id,g,center,[d,d,l],color,localR,'tube',{di,...extra});
 const steel='#97a7b3',rail='#cbd8e1',dark='#3e5164',base='#344853',blue='#2c749b',aCol='#d29a3d',cCol='#278f85',stock='#ddba68',rubber='#26313e',pou='#c9a277',red='#b54545',joint='#222222',cart='#7fa7c4';
 const carter={carter:true};
 /* ---- banc, paliers A ---- */
 box('banc','F',[0,80,-12],[820,860,24],base);
 for(let s of [-1,1]){
  box('semelle A '+s,'F',[s*231,0,12],[62,168,24],steel);
  box('palier A '+s,'F',[s*230,0,(24+p.pivotZ+50)/2],[60,132,p.pivotZ+26],dark);
  box('joue berceau '+s,'A',[s*181,0,-106.5],[36,140,293],aCol);
 }
 tube('roulement A 6008','F',[-230,0,p.pivotZ],40,68,15,'#e8edf1',ry(90));
 tube('roulement A 7008 paire','F',[230,0,p.pivotZ],40,68,30,'#e8edf1',ry(90));
 tube('couvercle A -1','F',[-262.5,0,p.pivotZ],44,92,5,steel,ry(90));
 tube('entretoise A -1','F',[-248.75,0,p.pivotZ],40,48,22.5,steel,ry(90));
 tube('ecrou KMT8','A',[256,0,0],40,65,22,'#5d6b77',ry(90));
 tube('couvercle A 1','F',[269.5,0,p.pivotZ],69,92,5,steel,ry(90));
 cyl('arbre A -1','A',[-223,0,0],40,120,steel,ry(90));
 cyl('arbre A 1','A',[237.5,0,0],40,149,steel,ry(90));                   // x 163 à 312
 /* ---- frein, butées, référencement ---- */
 cyl('disque frein A -1','A',[-276,0,0],160,8,steel,ry(90));
 box('support etrier -1','F',[-276,0,(p.pivotZ-86)/2],[28,120,p.pivotZ-86],dark);
 for(const t of [-1,1]){box('patte etrier -1 '+t,'F',[-276+t*9,0,p.pivotZ-80],[10,30,12],dark);
  box('plaquette -1 '+t,'F',[-276+t*9,0,p.pivotZ-62],[10,30,24],red);}
 box('doigt butee A','A',[-268,0,88],[8,16,16],red);
 for(const t of [-1,1]){box('butee A '+t,'F',[-267,t*71.2,p.pivotZ-51.7],[8,16,16],red);
  box('colonne butee A '+t,'F',[-267,t*71.2,(p.pivotZ-59.7)/2],[8,14,p.pivotZ-59.7],dark);
  box('pied butee A '+t,'F',[-267,t*71.2,8],[8,20,16],dark);}
 /* ---- équilibrage : vérin à gaz à traction ---- */
 box('manivelle equilibrage','A',[-288,0,40],[10,30,110],steel);
 cyl('maneton equilibrage','A',[-299,0,80],14,12,steel,ry(90));
 box('patte verin','F',[-300,0,(H+30)/2],[12,30,H+30],dark);
 {const pin=add([0,0,p.pivotZ],apply(a,[-300,0,80])),pied=[-300,0,H+30],d=sub(pin,pied),L=Math.hypot(...d),u=mul(d,1/L),ang=Math.atan2(-u[1],u[2])*180/Math.PI;
  box('verin corps','F',add(pied,mul(u,85)),[14,14,170],'#7a8a3a',rx(ang));
  box('verin tige','F',add(pied,mul(u,(160+L)/2)),[7,7,L-160],steel,rx(ang));}
 /* ---- transmission A ---- */
 const T=transmissions(p),J=T.J,MOT=T.MOT,XA=PRM.GEOM.X.sortie,XR=PRM.GEOM.X.entree;
 const poulie=(id,g,x,y,z,dp,larg,ref)=>cyl(id,g,[x,y,z],dp+6,larg+6,pou,ry(90),{ref,dp});
 poulie('poulie A','A',XA,0,0,178.26,25,'P112_25');
 poulie('poulie relais petite','F',XA,J[0],J[1],41.38,25,'P26_25');
 poulie('poulie relais grande','F',XR,J[0],J[1],143.24,15,'P90_15');
 poulie('pignon moteur A','F',XR,MOT[0],MOT[1],28.66,15,'P18_15');
 cyl('arbre relais','F',[243.5,J[0],J[1]],20,65,steel,ry(90));                      // x 211 à 276, portées Ø20
 cyl('arbre relais bout','F',[293.5,J[0],J[1]],16,35,steel,ry(90));                   // Ø16 : alésage admis par la PCGT 5M 26S
 for(const [n,xr] of [['int',PRM.GEOM.X.r1],['ext',PRM.GEOM.X.r2]])tube('roulement relais 6004 '+n,'F',[xr,J[0],J[1]],20,42,12,'#e8edf1',ry(90));
 box('logement relais','F',[259.5,J[0],J[1]],[35,56,56],dark);
 // Platine relais : plaque yz, lumières parallèles à la droite pivot-relais (tension A2) ; le logement y est boulonné.
 box('platine relais','F',[239,PRM.GEOM.J[0],(PRM.GEOM.J[1]+75)/2],[6,110,PRM.GEOM.J[1]+75],steel);
 box('pied platine relais','F',[254,PRM.GEOM.J[0],6],[36,130,12],dark);
 {const ang=Math.atan2(T.u[1],T.u[0])*180/Math.PI,at=d=>[J[0]+T.u[0]*d,J[1]+T.u[1]*d];
  box('bride logement relais','F',[243.5,J[0],J[1]],[3,84,84],dark,rx(ang));
  box('vis tension A2','F',[247,...at(-59)],[6,34,6],'#d0d6da',rx(ang));
  box('contre-ecrou A2','F',[247,...at(-72)],[10,5,10],'#59656e',rx(ang));
  box('butee vis A2','F',[247,...at(-81)],[10,10,16],dark,rx(ang));
  for(const k of [-1,1])for(const t of [-1,1]){const o=[T.u[0]*k*34-T.u[1]*t*34,T.u[1]*k*34+T.u[0]*t*34];
   cyl('vis blocage relais '+k+' '+t,'F',[247.5,J[0]+o[0],J[1]+o[1]],10,5,'#59656e',ry(90));}}
 // Platine moteur A : équerre, pied à lumières suivant y (tension A1).
 box('moteur A','F',[161.75,MOT[0],MOT[1]],[76.5,57,57],rubber);
 box('platine moteur A','F',[203,MOT[0],(MOT[1]+36)/2],[6,84,MOT[1]+36],dark);
 box('pied platine moteur A','F',[221,MOT[0],5],[36,84,10],dark);
 for(const k of [-1,1])for(const t of [-1,1])cyl('vis blocage moteur A '+k+' '+t,'F',[221+k*9,MOT[0]+t*30,12.5],10,5,'#59656e');
 box('butee vis A1','F',[221,MOT[0]-66,8],[16,8,16],dark);
 box('vis tension A1','F',[221,MOT[0]-52,6],[6,24,6],'#d0d6da');
 box('contre-ecrou A1','F',[221,MOT[0]-59,6],[10,5,10],'#59656e');
 const brin=(nom,g,x,c1,r1,c2,r2,larg)=>{for(const k of [-1,1]){   // tangentes extérieures dans le plan yz
   const dy=c2[0]-c1[0],dz=c2[1]-c1[1],b0=Math.atan2(dz,dy),t=b0+k*Math.acos((r1-r2)/Math.hypot(dy,dz));
   const p1=[c1[0]+(r1+1.8)*Math.cos(t),c1[1]+(r1+1.8)*Math.sin(t)],p2=[c2[0]+(r2+1.8)*Math.cos(t),c2[1]+(r2+1.8)*Math.sin(t)];
   const vy=p2[0]-p1[0],vz=p2[1]-p1[1],l=Math.hypot(vy,vz);
   box(nom+' '+k,g,[x,(p1[0]+p2[0])/2,(p1[1]+p2[1])/2],[larg,3.6,l],joint,rx(Math.atan2(-vy,vz)*180/Math.PI),'box',{p1:[x,...p1],p2:[x,...p2],courroie:nom});}};
 brin('courroie A2','F',XA,[0,p.pivotZ],89.13,J,20.69,25);
 brin('courroie A1','F',XR,J,71.62,MOT,14.33,15);
 // Carter de l'étage de sortie (le montant de portique passe à x = 320).
 box('carter A face','F',[316,45,p.pivotZ-75],[2,300,362],cart,I,'box',carter);
 box('carter A dessus','F',[296,0,p.pivotZ+107],[38,212,2],cart,I,'box',carter);
 box('patte carter A','F',[304,45,38],[2,20,76],dark);
 box('patte carter A haut','F',[309,45,75],[12,20,4],dark);
 /* ---- axe C : cartouche RB 8016 ---- */
 for(const [id,di,d,z0,z1,g] of COAX){const h=z1-z0,zc=(z0+z1)/2;
  const col=/RB8016/.test(id)?'#e8edf1':id==='plateau C'?cCol:g==='C'?'#3aa89c':'#8295a3';
  (di?tube:(i,g,c,di,d,h,col,R,e)=>cyl(i,g,c,d,h,col,R,e))(id,g,[0,0,zc],di,d,h,col,I,id==='jupe anti-copeaux'?carter:{});}
 cyl('graisseur C','A',[0,-95,-189.5],6,10,'#e0c040',rx(90));
 const cx=T.C;
 cyl('poulie C','C',[0,0,-218],184.3,22,pou,I,{ref:'P112_15',dp:178.26});
 cyl('pignon C','A',[cx,0,-218],34.7,22,pou,I,{ref:'P18_15',dp:28.66});
 box('moteur C','A',[cx,0,-277.25],[57,57,76.5],rubber);
 // Platine moteur C : sous la poulie, sur quatre colonnettes FIXES à l'entraxe nominal, lumières suivant x.
 // Tension par une vis M6 en traction logée dans la joue droite, accessible berceau basculé à ±90°.
 const c0=PRM.E.C;
 box('platine moteur C','A',[cx,0,-235],[58,104,8],steel);
 for(const k of [-1,1])for(const t of [-1,1]){box('colonnette C '+k+' '+t,'A',[c0+k*18,t*46,-217],[10,10,28],steel);
  cyl('vis blocage moteur C '+k+' '+t,'A',[c0+k*18,t*46,-241.5],10,5,'#59656e');}
 box('vis tension C','A',[(cx+29+170)/2,0,-235],[170-cx-29,6,6],'#d0d6da');
 cyl('tete vis tension C','A',[172.5,0,-235],10,5,'#59656e',ry(90));
 for(const k of [-1,1]){const R=89.13+1.8,r=14.33+1.8,t=Math.acos((R-r)/cx),p1=[R*Math.cos(t),k*R*Math.sin(t)],p2=[cx+r*Math.cos(t),k*r*Math.sin(t)],v=[p2[0]-p1[0],p2[1]-p1[1]];
  box('courroie C '+k,'A',[(p1[0]+p2[0])/2,(p1[1]+p2[1])/2,-218],[Math.hypot(...v),3.6,15],joint,rz(Math.atan2(v[1],v[0])*180/Math.PI),'box',{p1:[...p1,-218],p2:[...p2,-218],courroie:'courroie C'});}
 /* ---- traverse fabriquée : pont supérieur ajouré, deux ailes ; carter inférieur ---- */
 for(const t of [-1,1]){box('pont berceau A cote '+t,'A',[0,t*92.5,-198],[398,55,10],aCol);
  box('pont berceau A bout '+t,'A',[t*132,0,-198],[134,130,10],aCol);
  box('aile berceau A '+t,'A',[0,t*115,-228],[398,10,50],aCol);
  box('traverse logement C '+t,'A',[0,t*63,-198],[130,10,10],aCol);}
  // Fond structurel : ferme la section (torsion) ; découpe 73 × 104 pour le moteur C et sa tension.
 box('fond berceau A plein','A',[-54.5,0,-249],[289,240,8],aCol);
 for(const t of [-1,1])box('fond berceau A rive '+t,'A',[126.5,t*86,-249],[73,68,8],aCol);
 box('fond berceau A bout','A',[181,0,-249],[36,240,8],aCol);
 box('patte bride C','A',[0,131.5,-185],[50,50,16],steel);
 box('bride plateau C dos','A',[0,163,-158],[50,20,38],red);
 box('bride plateau C mors haut','A',[0,148,-142],[50,10,5],red);
 box('bride plateau C mors bas','A',[0,148,-169],[50,10,6],red);
 /* ---- montage pièce ---- */
 box('interface de fixation','C',[0,0,-130],[180,180,30],steel);
 box('palette','C',[0,0,-107.5],[180,180,15],'#b9c6cf');
 for(const s of [-1,1]){cyl('vis palette x'+s,'C',[s*92,0,-107.5],10,4,'#59656e',ry(90));cyl('vis palette y'+s,'C',[0,s*92,-107.5],10,4,'#59656e',rx(90));}
 if(p.stockKind==='cyl')cyl('brut témoin','C',[0,0,p.fixtureTop+p.stockL/2],p.stockD,p.stockL,stock);
 else box('brut témoin','C',[0,0,p.fixtureTop+p.stockL/2],[p.stockD,p.stockW,p.stockL],stock);
 // Y rails fixed on the bed; a rigid moving portal carries X and Z.
 for(let s of [-1,1]){
  box('semelle Y '+s,'F',[s*350,40+D,5],[42,692,10],dark);
  box('rail Y '+s,'F',[s*350,40+D,21],[22,680,22],rail);
  cyl('vis Y '+s,'F',[s*350+(s>0?32:-32),40+D,18],14,680,steel,rx(90));
  box('moteur Y '+s,'F',[s*350+(s>0?32:-32),-330+D,30],[48,44,48],rubber);
  box('patte moteur Y '+s,'F',[s*350+(s>0?32:-32),-330+D,5],[52,50,10],steel);
  box('pied portique '+s,'Y',[s*350,E12,47],[86,180,30],blue);
  for(let t of [-1,1])box('patin Y '+s+' '+t,'Y',[s*350,t*65+E12,25],[44,42,30],blue);
  box('noix Y '+s,'Y',[s*350+(s>0?32:-32),E12,29],[30,35,34],steel);
  box('montant portique '+s,'Y',[s*350,60+E12,(60+670+H)/2],[60,112,610+H],dark);
 }
 box('traverse portique','Y',[0,60+E12,650+H],[760,100,150],dark);
 box('plaque rails X','Y',[0,11+E12,650+H],[640,12,126],steel);
 for(let t of [-1,1])box('rail X '+t,'Y',[0,-5+E12,650+H+t*38],[620,20,18],rail);
 cyl('vis X','Y',[37.5,-9+E12,650+H],14,695,steel,ry(90));
 box('moteur X','Y',[405,-9+E12,650+H],[42,52,52],rubber);
 box('support moteur X','Y',[392,6+E12,650+H],[30,22,56],steel);
 // X carriage bearing the fixed Z guide blocks. Z is a reciprocating ram on these blocks.
 box('chariot X','X',[0,-15,650+H],[160,12,134],blue);
 for(let s of [-1,1])for(let t of [-1,1])box('patin X '+s+' '+t,'X',[s*54,-8+E12,650+H+t*38],[40,26,34],blue);
 box('noix X','X',[0,-9+E12,650+H],[34,22,30],steel);
 for(let s of [-1,1])for(let t of [-1,1])box('patin Z '+s+' '+t,'X',[s*46,-33,650+H+t*50],[34,24,34],blue);
 box('noix Z fixe','X',[0,-34,650+H],[32,26,38],steel);
 box('coulant Z','Z',[0,-65,284],[102,36,458],blue);
 for(let s of [-1,1])box('rail Z sur coulant '+s,'Z',[s*46,-40,287.5],[18,14,465],rail);
 cyl('vis Z sur coulant','Z',[0,-36,293],14,476,steel);
 box('support haut Z','Z',[0,-45,522],[92,62,18],steel);
 box('moteur Z sur coulant','Z',[0,-33,559],[57,57,56],rubber);      // 23HS22-2804D-B200 : moteur + frein = 88
 box('frein Z','Z',[0,-33,603],[57,57,32],'#b54545');          // a manque de courant, integre a l'arriere du moteur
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
const COAXIAL=new Set(COAX.map(c=>c[0]));
function collision(q,p=P,allowContact=false){
 const {m}=pose(q,p),hits=[];const group=(...g)=>m.filter(o=>g.includes(o.g));const fixed=group('F'),a=group('A'),c=group('C'),tool=group('Y','X','Z');
 function pair(a,b){if(overlap(a,b))hits.push(a.id+' / '+b.id)}
 const starts=(o,...l)=>l.some(v=>o.id.startsWith(v));
 // Contacts voulus entre le berceau mobile et le bâti : arbres dans leurs roulements et couvercles, courroie sur sa poulie, vérin.
 for(const o of group('A','C'))for(const f of fixed){
  if(starts(o,'arbre A','ecrou KMT8')&&starts(f,'palier A','roulement A','couvercle A','entretoise A'))continue;
  if(o.id==='poulie A'&&f.id.startsWith('courroie A2'))continue;if(o.id==='maneton equilibrage'&&f.id==='verin tige')continue;pair(o,f);
 }
 // Pile coaxiale de l'axe C : exclue ici, contrôlée en (rayon, z) par test.js.
 for(const o of c)for(const b of a)if(!(COAXIAL.has(o.id)&&COAXIAL.has(b.id))&&!(o.id==='poulie C'&&b.id.startsWith('courroie C')))pair(o,b);
 for(const o of tool)for(const b of group('A','C')){if(o.id==='fraise'&&b.id==='brut témoin'&&allowContact)continue;pair(o,b);}
 for(const o of tool)for(const f of fixed){
  if(o.g==='Y'&&starts(o,'patin Y','noix Y','pied portique')&&starts(f,'rail Y','vis Y','semelle Y'))continue;
  pair(o,f);
 }
 for(const o of group('Z'))for(const b of group('Y').filter(o=>['traverse portique','plaque rails X'].includes(o.id)))pair(o,b);
 const tete=group('Z').filter(o=>/^(broche|nez|fraise|collier|equerre|moteur Z|frein Z|support haut)/.test(o.id));
 for(const o of tete)for(const b of group('X','Y'))pair(o,b);
 pair(m.find(o=>o.id==='broche'),m.find(o=>o.id==='coulant Z'));
 return [...new Set(hits)];
}
function separation(a,b){if(a.collisionR)a={...a,r:a.collisionR};if(b.collisionR)b={...b,r:b.collisionR};
 const d=sub(b.pos,a.pos);let best=-1e9;const cross=(u,v)=>[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];
 for(let v of [...a.r,...b.r,...a.r.flatMap(u=>b.r.map(w=>cross(u,w)))]){const n=Math.hypot(...v);if(n<1e-9)continue;v=mul(v,1/n);
  const reach=o=>o.r.reduce((s,w,i)=>s+Math.abs(dot(w,v))*o.half[i],0);best=Math.max(best,Math.abs(dot(d,v))-reach(a)-reach(b));}
 return best;}
/* paires mobiles (A, C) / fixes et tête, hors contacts présents à toutes les poses (arbres, courroie, vérin) */
const fixeOk=(o,f)=>!(/^(arbre A|ecrou|poulie A|maneton|manivelle)/.test(o.id)&&/^(palier A|roulement A|couvercle A|entretoise A|courroie A2|verin)/.test(f.id))&&!(/^disque/.test(o.id)&&/^(patte etrier|plaquette)/.test(f.id));
function distanceMin(q,p=P){const {m}=pose(q,p),mob=m.filter(o=>o.g==='A'||o.g==='C'),autres=m.filter(o=>o.g!=='A'&&o.g!=='C');
 let best={d:1e9};for(const a of mob){const ra=Math.hypot(...a.half);for(const b of autres){
  if(Math.hypot(...sub(a.pos,b.pos))-ra-Math.hypot(...b.half)>best.d||!fixeOk(a,b))continue;const d=separation(a,b);if(d<best.d)best={d,a:a.id,b:b.id};}}
 return best;}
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
if(typeof module!=='undefined')module.exports={P,COAX,separation,distanceMin,transmissions,apply,compose,rx,rz,add,sub,mul,dot,home,pose,overlap,collision,access,inverse,inside,linked,coordinated,cornerWaypoints};

