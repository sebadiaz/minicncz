/* SPDX-License-Identifier: GPL-3.0-only
   MiniCNCZ cube 200, révision 5 : axe de basculement A SOUS le plateau ; réducteurs harmoniques sur A et C. XYZ sur outil (portique mobile), AC sur pièce, mm/degrés.
   Modèle de boîtes, cylindres et tubes ; NON validé pour la fabrication. r4 (pivot au centre du brut) : ../cube-200-r4 (inchangée).
   Les cotes partagées viennent de params.js. */
var PRM=typeof require==='function'?require('./params'):{DATA,GEOM,HYP};
const DP=PRM.GEOM.d,S=DP+145;          // S : remontée de toute la pile C par rapport à r4 (dessus du plateau de -145 à +d)
const DX=PRM.GEOM.joueX-170.5;          // resserrement des joues et de tout ce qui les suit
const TIP0=PRM.GEOM.pivotZ+85+DP,HP=TIP0-370; // pointe à Z = 0 ; décalage en hauteur du portique (r4 : 420 - 370)
const LY=230+DP,RY=2*LY+260;                // course Y de chaque côté : suit la hauteur du brut ; longueur des rails Y
const P={pivotZ:PRM.GEOM.pivotZ,tipZ:TIP0,limitX:200,limitY:LY,limitZ:175,limitA:110,stockD:200,stockW:200,stockL:200,stockKind:'box',tableD:PRM.GEOM.plateau,fixtureTop:DP+15,toolLength:25};
const Z0=P.fixtureTop+P.stockL/2;        // centre du brut au-dessus de l'axe A
const D=PRM.GEOM.recul,E12=12,XM=PRM.GEOM.montantX;   // XM : demi-écartement des montants (moteur A en porte-à-faux)
/* Pile coaxiale de l'axe C (repère du berceau, z sous le pivot) : [nom, Ø int, Ø ext, z bas, z haut, groupe]. Vérifiée par test.js. */
const COAX=[
 ['plateau C',0,PRM.GEOM.plateau,-160+S,-145+S,'C'],
 ['reducteur C sortie',0,100,-176+S,-160+S,'C'],
 ['reducteur C stator',0,142,-202+S,-176+S,'A']];
const I=[[1,0,0],[0,1,0],[0,0,1]],rad=d=>d*Math.PI/180;
const add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),mul=(a,k)=>a.map(v=>v*k),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const apply=(r,v)=>r.reduce((s,a,i)=>add(s,mul(a,v[i])),[0,0,0]),compose=(a,b)=>b.map(v=>apply(a,v));
const rx=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[1,0,0],[0,c,s],[0,-s,c]]};
const ry=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[c,0,-s],[0,1,0],[s,0,c]]};
const rz=d=>{let c=Math.cos(rad(d)),s=Math.sin(rad(d));return [[c,s,0],[-s,c,0],[0,0,1]]};
const home={X:0,Y:0,Z:175,A:0,C:0};
function pose(q,p=P){
 const x=q.X,y=q.Y,z=p.tipZ+q.Z,pivot=[0,0,p.pivotZ],a=rx(q.A),c=compose(a,rz(q.C));const m=[];
 const origins={F:[0,0,0],A:pivot,C:pivot,Y:[0,y+40+D,0],X:[x,y+40+D,0],Z:[x,y+40+D,z]};
 const rot={F:I,A:a,C:c,Y:I,X:I,Z:I};
 function box(id,g,center,size,color,localR=I,shape='box',extra){
  let r=rot[g];m.push({id,g,pos:add(origins[g],apply(r,center)),half:mul(size,.5),r:compose(r,localR),color,shape,
   collisionR:shape==='box'?undefined:id==='reducteur A stator'?compose(a,localR):g==='C'?a:g==='A'&&center[1]===0&&center[2]===0?localR:undefined,...extra});
 }
 const cyl=(id,g,center,d,l,color,localR=I,extra)=>box(id,g,center,[d,d,l],color,localR,'cyl',extra);
 const tube=(id,g,center,di,d,l,color,localR=I,extra)=>box(id,g,center,[d,d,l],color,localR,'tube',{di,...extra});
 const steel='#97a7b3',rail='#cbd8e1',dark='#3e5164',base='#344853',blue='#2c749b',aCol='#d29a3d',cCol='#278f85',stock='#ddba68',rubber='#26313e',pou='#c9a277',red='#b54545',joint='#222222',cart='#7fa7c4';
 const carter={carter:true};
 /* ---- banc, paliers A ---- */
 box('banc','F',[0,80,-12],[880,RY+180,24],base);
 box('semelle A -1','F',[-231-DX,0,12],[62,168,24],steel);
 box('palier A -1','F',[-230-DX,0,(24+p.pivotZ+50)/2],[60,132,p.pivotZ+26],dark);
 for(let s of [-1,1]){const bas=Math.min(-260+S,-60);box('joue berceau '+s,'A',[s*PRM.GEOM.joueX,0,(bas+75)/2],[15,140,75-bas],aCol);}
 tube('roulement A 6008','F',[-230-DX,0,p.pivotZ],40,68,15,'#e8edf1',ry(90));
 tube('couvercle A -1','F',[-262.5-DX,0,p.pivotZ],44,92,5,steel,ry(90));
 tube('entretoise A -1','F',[-248.75-DX,0,p.pivotZ],40,48,22.5,steel,ry(90));
 cyl('arbre A -1','A',[-243-DX,0,0],40,130,steel,ry(90));                  // x -283 à -178
 /* ---- axe A : réducteur harmonique (son roulement de sortie est le palier droit), moteur frein coaxial ---- */
 cyl('reducteur A sortie','A',[186+DX,0,0],100,16,'#cfd6dc',ry(90));
 cyl('reducteur A stator','F',[207+DX,0,p.pivotZ],PRM.DATA.reducteur.d,26,'#8295a3',ry(90),{ref:PRM.DATA.reducteur.ref});
 box('palier A 1','F',[227.5+DX,0,(12+p.pivotZ+80)/2],[15,170,p.pivotZ+68],dark);
 box('semelle A 1','F',[265+DX,0,6],[130,190,12],steel);
 for(const t of [-1,1])box('nervure A 1 '+t,'F',[277.5+DX,t*80,136],[85,10,248],dark);
 box('moteur A','F',[279+DX,0,p.pivotZ],[88,57,57],rubber,I,'box',{ref:PRM.DATA.moteur.A.ref});
 /* ---- frein, butées, référencement ---- */
 cyl('disque frein A -1','A',[-276-DX,0,0],160,8,steel,ry(90));
 box('support etrier -1','F',[-276-DX,0,(p.pivotZ-86)/2],[28,120,p.pivotZ-86],dark);
 for(const t of [-1,1]){box('patte etrier -1 '+t,'F',[-276-DX+t*9,0,p.pivotZ-80],[10,30,12],dark);
  box('plaquette -1 '+t,'F',[-276-DX+t*9,0,p.pivotZ-62],[10,30,24],red);}
 box('doigt butee A','A',[-268-DX,0,88],[8,16,16],red);
 cyl('vis serrage frein','F',[-287-DX,-22,p.pivotZ-80],12,14,red,rx(90));      // serrage manuel du 3+2
 for(const t of [-1,1]){box('butee A '+t,'F',[-267-DX,t*71.2,p.pivotZ-51.7],[8,16,16],red);
  box('colonne butee A '+t,'F',[-267-DX,t*71.2,(p.pivotZ-59.7)/2],[8,14,p.pivotZ-59.7],dark);
  box('pied butee A '+t,'F',[-267-DX,t*71.2,8],[8,20,16],dark);}
 /* ---- équilibrage : vérin à gaz à traction ---- */
 box('manivelle equilibrage','A',[-313-DX,0,-35],[10,30,100],steel);
 cyl('maneton equilibrage','A',[-324-DX,0,-70],14,12,steel,ry(90));
 box('patte verin','F',[-325-DX,0,(p.pivotZ-220)/2],[12,30,p.pivotZ-220],dark);
 {const pin=add([0,0,p.pivotZ],apply(a,[-325-DX,0,-70])),pied=[-325-DX,0,p.pivotZ-220],d=sub(pin,pied),L=Math.hypot(...d),u=mul(d,1/L),ang=Math.atan2(-u[1],u[2])*180/Math.PI;
  box('verin corps','F',add(pied,mul(u,40)),[14,14,80],'#7a8a3a',rx(ang));
  box('verin tige','F',add(pied,mul(u,(70+L)/2)),[7,7,L-70],steel,rx(ang));}
 /* ---- axe C : réducteur harmonique sous le plateau ---- */
 for(const [id,di,d,z0,z1,g] of COAX){const h=z1-z0,zc=(z0+z1)/2;
  cyl(id,g,[0,0,zc],d,h,id==='plateau C'?cCol:g==='C'?'#cfd6dc':'#8295a3',I,id==='reducteur C stator'?{ref:PRM.DATA.reducteur.ref}:{});}
 box('flasque moteur C','A',[0,0,-215+S],[70,70,6],steel);
 box('moteur C','A',[0,0,-256.25+S],[57,57,76.5],rubber,I,'box',{ref:PRM.DATA.moteur.C.ref});
 /* ---- traverse : pont, deux ailes, fond ouvert au droit du moteur (plaques, sans usinage) ---- */
 const lp=2*(PRM.GEOM.joueX-7.5),lb=PRM.GEOM.joueX-7.5-40;
 box('pont berceau A','A',[0,0,-207+S],[lp,240,10],aCol);
 for(const t of [-1,1]){box('aile berceau A '+t,'A',[0,t*100,-232+S],[lp,10,40],aCol);
  box('fond berceau A rive '+t,'A',[0,t*80,-256+S],[lp,80,8],aCol);
  box('fond berceau A bout '+t,'A',[t*(40+lb/2),0,-256+S],[lb,80,8],aCol);}
 /* ---- serrage manuel de C (3+2), pincé sur le bord du plateau, côté +X : symétrique pour ±A ---- */
 const xb=PRM.GEOM.plateau/2;
 box('patte bride C','A',[xb+3,0,-184+S],[30,50,36],steel);
 box('bride plateau C dos','A',[xb+13,0,-157+S],[20,50,38],red);
 box('bride plateau C mors haut','A',[xb-1,0,-142.5+S],[8,50,5],red);
 box('bride plateau C mors bas','A',[xb-1,0,-163+S],[8,50,6],red);
 cyl('vis serrage C','A',[xb+1,0,-136+S],8,8,red);
 /* ---- montage pièce : palette posée sur le plateau (4 vis par dessous), 4 vis M8 dans le dessous du brut ---- */
 const haut=p.fixtureTop-DP-15;                   // rehausse des petits bruts : la broche passe sous leur arête basse
 for(const a of [-1,1])for(const b of [-1,1]){
  cyl('vis palette '+a+' '+b,'C',[a*55,b*55,DP-18],10,6,'#59656e');
  if(p.stockD>=100&&haut<=.1)cyl('vis cube '+a+' '+b,'C',[a*40,b*40,DP+4],13,8,'#59656e');}
 box('palette','C',[0,0,DP+7.5],[130,130,15],'#b9c6cf');

 if(haut>.1){const w=Math.min(40,.8*p.stockD);box('rehausse','C',[0,0,DP+15+haut/2],[w,w,haut],steel);}
 if(p.stockKind==='cyl')cyl('brut témoin','C',[0,0,p.fixtureTop+p.stockL/2],p.stockD,p.stockL,stock);
 else box('brut témoin','C',[0,0,p.fixtureTop+p.stockL/2],[p.stockD,p.stockW,p.stockL],stock);
 // Y rails fixed on the bed; a rigid moving portal carries X and Z.
 for(let s of [-1,1]){
  box('semelle Y '+s,'F',[s*XM,40+D,5],[42,RY+12,10],dark);
  box('rail Y '+s,'F',[s*XM,40+D,21],[22,RY,22],rail);
  cyl('vis Y '+s,'F',[s*XM+(s>0?32:-32),40+D,18],14,RY,steel,rx(90));
  box('moteur Y '+s,'F',[s*XM+(s>0?32:-32),40+D-RY/2-30,30],[48,44,48],rubber);
  box('patte moteur Y '+s,'F',[s*XM+(s>0?32:-32),40+D-RY/2-30,5],[52,50,10],steel);
  box('pied portique '+s,'Y',[s*XM,E12,47],[86,240,30],blue);
  for(let t of [-1,1])box('patin Y '+s+' '+t,'Y',[s*XM,t*95+E12,25],[44,42,30],blue);
  box('noix Y '+s,'Y',[s*XM+(s>0?32:-32),E12,29],[30,35,34],steel);
  box('montant portique '+s,'Y',[s*XM,60+E12,(60+670+HP)/2],[60,120,610+HP],dark);     // tube acier 120 x 60 x 4
 }
 for(const t of [-1,1])box('traverse portique '+t,'Y',[0,70+E12,650+HP+t*30],[2*XM+60,120,60],dark);  // 2 tubes acier 120 x 60 x 4
 box('plaque rails X','Y',[0,11+E12,650+HP],[660,12,126],steel);
 for(let t of [-1,1])box('rail X '+t,'Y',[0,-5+E12,650+HP+t*38],[640,20,18],rail);
 cyl('vis X','Y',[30,-9+E12,650+HP],14,760,steel,ry(90));
 box('moteur X','Y',[431,-9+E12,650+HP],[42,52,52],rubber);
 box('support moteur X','Y',[408,9+E12,650+HP],[30,28,56],steel);
 // X carriage bearing the fixed Z guide blocks. Z is a reciprocating ram on these blocks.
 box('chariot X','X',[0,-15,665+HP],[190,12,176],blue);
 for(let s of [-1,1])for(let t of [-1,1])box('patin X '+s+' '+t,'X',[s*70,-8+E12,650+HP+t*38],[40,26,34],blue);
 box('noix X','X',[0,-9+E12,650+HP],[34,22,30],steel);
 for(let s of [-1,1])for(let t of [-1,1])box('patin Z '+s+' '+t,'X',[s*46,-33,665+HP+t*70],[34,24,34],blue);
 box('noix Z fixe','X',[0,-34,665+HP],[32,26,38],steel);
 box('coulant Z','Z',[0,-65,295],[102,36,530],blue);
 for(let s of [-1,1])box('rail Z sur coulant '+s,'Z',[s*46,-40,297.5],[18,14,537],rail);
 cyl('vis Z sur coulant','Z',[0,-36,304],14,548,steel);
 box('support haut Z','Z',[0,-45,569],[92,62,18],steel);
 box('moteur Z sur coulant','Z',[0,-33,606],[57,57,56],rubber);      // 23HS22-2804D-B200 : moteur + frein = 88
 box('frein Z','Z',[0,-33,650],[57,57,32],'#b54545');          // a manque de courant, integre a l'arriere du moteur
 box('collier broche bas','Z',[0,-40-D,70],[86,52,24],dark);
 box('collier broche haut','Z',[0,-40-D,128],[86,52,24],dark);
 cyl('broche','Z',[0,-40-D,98],62,120,steel);
 cyl('nez de broche','Z',[0,-40-D,32],26,14,dark);
 for(const h of [70,128])box('equerre broche '+h,'Z',[0,-88.5,h],[86,11,24],dark);
 cyl('fraise','Z',[0,-40-D,p.toolLength/2],6,p.toolLength,'#cfb26b');
 return {m,pivot,a,c,tip:[x,y,z]};
}
/* bruts étudiés (cube de côté c) et rehausse sous les petits, pour que la broche passe sous leur arête basse */
const REHAUSSE={50:40,100:25,200:0};
const brut=c=>({...P,stockD:c,stockW:c,stockL:c,fixtureTop:P.fixtureTop+REHAUSSE[c]});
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
  if(starts(o,'arbre A')&&starts(f,'palier A','roulement A','couvercle A','entretoise A'))continue;
  if(o.id==='maneton equilibrage'&&f.id==='verin tige')continue;pair(o,f);
 }
 // Pile coaxiale de l'axe C : exclue ici, contrôlée en (rayon, z) par test.js.
 for(const o of c)for(const b of a)if(!(COAXIAL.has(o.id)&&COAXIAL.has(b.id)))pair(o,b);
 for(const o of tool)for(const b of group('A','C')){if(o.id==='fraise'&&b.id==='brut témoin'&&allowContact)continue;pair(o,b);}
 for(const o of tool)for(const f of fixed){
  if(o.g==='Y'&&starts(o,'patin Y','noix Y','pied portique')&&starts(f,'rail Y','vis Y','semelle Y'))continue;
  pair(o,f);
 }
 for(const o of group('Z'))for(const b of group('Y').filter(o=>/^(traverse portique|plaque rails X)/.test(o.id)))pair(o,b);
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
const fixeOk=(o,f)=>!(/^(arbre A|reducteur A sortie|maneton|manivelle)/.test(o.id)&&/^(palier A|roulement A|couvercle A|entretoise A|reducteur A stator|verin)/.test(f.id))&&!(/^disque/.test(o.id)&&/^(patte etrier|plaquette)/.test(f.id));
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
function coordinated(t,p=P){const A=-20-25*Math.sin(t*2*Math.PI),C=t*360,point=[40,30,Z0+100],q=inverse(A,C,point,p);q.Z+=15;return {q,point}}
function cornerWaypoints(p=P){
 const cases=[[0,0,[100,100,100]],[0,0,[-100,-100,100]],[-90,0,[100,-100,-100]],[-90,0,[-100,-100,100]],[-90,180,[100,100,-100]],[-90,270,[100,100,-100]],[-90,90,[-100,-100,-100]]];
 const L=p.limitZ;let way=[{...home}];for(let [A,C,c] of cases){let prev=way[way.length-1],loc=inverse(A,C,[c[0],c[1],c[2]+Z0],p);way.push({...prev,Z:L});way.push({...home,A:prev.A,C:prev.C});way.push({...home,A,C});way.push({...loc,Z:L});way.push({...loc,Z:loc.Z+1});way.push({...loc,Z:L})}
 let last=way[way.length-1];way.push({...home,A:last.A,C:last.C});way.push({...home});return way;
}
if(typeof module!=='undefined')module.exports={P,brut,REHAUSSE,Z0,COAX,separation,distanceMin,apply,compose,rx,rz,add,sub,mul,dot,home,pose,overlap,collision,access,inverse,inside,linked,coordinated,cornerWaypoints};

