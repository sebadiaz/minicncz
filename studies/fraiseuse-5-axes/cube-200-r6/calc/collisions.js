/* SPDX-License-Identifier: GPL-3.0-only
   Balayage A/C avec distance minimale et raffinement, carte d'accessibilité du brut, tailles de brut, longueur d'outil.
   Distance = séparation SAT (minorant de la distance vraie, donc prudent).  node calc/collisions.js */
const fs=require('node:fs'),path=require('node:path'),M=require('../model');
const out=(n,v)=>fs.writeFileSync(path.join(__dirname,'../resultats',n),v),arr=(v,n=1)=>+v.toFixed(n);
function balayage(){
 const vus=new Map();let n=0,min={d:1e9},collisions=[];
 const essai=(A,C)=>{const k=A+'/'+C;if(vus.has(k))return vus.get(k);const q={...M.home,A,C},h=M.collision(q),d=distanceMin(q);n++;vus.set(k,d.d);
  if(h.length)collisions.push({A,C,h});if(d.d<min.d)min={...d,A,C};return d.d;};
 for(let A=-110;A<=110;A+=5)for(let C=0;C<360;C+=10)essai(A,C);
 const base=vus.size;
 const serres=[...vus].filter(([,d])=>d<15).sort((a,b)=>a[1]-b[1]).slice(0,200);   // raffinement près des passages serrés
 for(const [k] of serres){const [A,C]=k.split('/').map(Number);for(const dA of [-2,-1,0,1,2])for(const dC of [-4,-2,0,2,4]){const a=A+dA;if(Math.abs(a)<=110)essai(a,(C+dC+360)%360);}}
 return {grille_base_attendue:45*36,grille_base_evaluee:base,poses:n,dont_raffinage_sous_mm:15,collisions:collisions.length,exemples:collisions.slice(0,5),distance_min_mm:min.d,poses_evaluees:[...vus.keys()],empreinte:require('../verif').empreinte(),paire:[min.a,min.b],pose:{A:min.A,C:min.C}};}
/* accessibilité : un point est accessible si au moins une orientation A/C met sa normale vers le haut et laisse descendre l'outil */
const AS=[0,-45,45,-90,90],CS=[0,90,180,270,45,135,225,315];
function atteindre(pt,n,p){for(const A of AS)for(const C of (A===0?[0,45]:CS)){
  if(M.apply(M.compose(M.rx(A),M.rz(C)),n)[2]<.3)continue;const r=M.access(A,C,pt,p,n);if(r.approach)return r.q;}return null;}
function carte(p=M.P,pas=25){
 const s=[p.stockD/2,p.stockW/2,p.stockL/2],z0=p.fixtureTop+s[2],lignes=[],courses={X:[0,0],Y:[0,0],Z:[0,0]};
 const faces=[['dessus',2,1],['dessous',2,-1],['X+',0,1],['X-',0,-1],['Y+',1,1],['Y-',1,-1]],N=Math.round(p.stockD/pas);
 for(const [nom,axe,signe] of faces){const [i,j]=[0,1,2].filter(k=>k!==axe);
  for(let a=0;a<=N;a++)for(let b=0;b<=N;b++){const pt=[0,0,0],n=[0,0,0];pt[axe]=signe*s[axe];pt[i]=-s[i]+2*s[i]*a/N;pt[j]=-s[j]+2*s[j]*b/N;n[axe]=signe;pt[2]+=z0;
   const bord=(a===0||a===N)+(b===0||b===N),q=atteindre(pt,n,p);
   if(q)for(const k of 'XYZ')courses[k]=[Math.min(courses[k][0],q[k]),Math.max(courses[k][1],q[k])];
   lignes.push({face:nom,x:pt[0],y:pt[1],z:pt[2],type:['face','arete','sommet'][bord],A:q?q.A:'',C:q?q.C:'',accessible:!!q});}}
 const res={};for(const [nom] of faces){const l=lignes.filter(v=>v.face===nom);res[nom]={points:l.length,accessibles:l.filter(v=>v.accessible).length};}
 const sommets=[];for(const x of [-1,1])for(const y of [-1,1])for(const z of [-1,1]){const c=lignes.filter(v=>v.type==='sommet'&&v.x===x*s[0]&&v.y===y*s[1]&&v.z===z0+z*s[2]);
  sommets.push({sommet:[x,y,z],accessible:c.some(v=>v.accessible)});}
 return {faces:res,sommets,courses_utilisees_mm:Object.fromEntries(Object.entries(courses).map(([k,v])=>[k,v.map(x=>arr(x,0))])),lignes};}
/* brut d'une autre taille (cube) : rotation libre outil retiré et cinq faces par les orientations du harnais */
const FACES5=[[0,0,(u,v,h)=>[u,v,h],[0,0,1]],[-90,0,(u,v,h)=>[u,-h,v],[0,-1,0]],[-90,180,(u,v,h)=>[u,h,v],[0,1,0]],[-90,270,(u,v,h)=>[h,u,v],[1,0,0]],[-90,90,(u,v,h)=>[-h,u,v],[-1,0,0]]];
function taille(c){const p=M.brut(c),h=c/2,z0=p.fixtureTop+h;let libres=0,tot=0,ok=0,pts=0;
 for(let A=-110;A<=110;A+=10)for(let C=0;C<360;C+=15){tot++;if(!M.collision({...M.home,A,C},p).length)libres++;}
 for(const [A,C,f,n] of FACES5)for(let i=0;i<=6;i++)for(let j=0;j<=6;j++){const pt=f(-h+c*i/6,-h+c*j/6,h);pt[2]+=z0;pts++;if(M.access(A,C,pt,p,n).approach)ok++;}
 const k=carte(p,c/4),cinq=Object.entries(k.faces).filter(([f])=>f!=='dessous').map(([,v])=>v);
 return {cote_mm:c,rehausse_mm:M.REHAUSSE[c],rotation_libre:libres+'/'+tot,approches_5_faces:ok+'/'+pts,
  faces_carte:cinq.reduce((s,v)=>s+v.accessibles,0)+'/'+cinq.reduce((s,v)=>s+v.points,0),sommets:k.sommets.filter(s=>s.accessible).length+'/8',
  admis:libres===tot&&ok===pts&&cinq.every(v=>v.accessibles===v.points)&&k.sommets.every(s=>s.accessible)};}
function outil(l){const p={...M.P,toolLength:l};let ok=0,n=0;for(const [A,C,f,nn] of FACES5)for(const u of [-100,0,100])for(const v of [-100,0,100]){n++;if(M.access(A,C,M.add(f(u,v,100),[0,0,M.Z0]),p,nn).approach)ok++;}return {longueur_mm:l,approches:ok+'/'+n};}
/* dégagement pour changer d'outil : pointe à Z max au-dessus de tout ce qui tourne */
function changement(amax){let min=1e9;for(let A=-amax;A<=amax;A+=5)for(let C=0;C<360;C+=15){const {m,tip}=M.pose({...M.home,A,C});
  for(const o of m.filter(o=>(o.g==='A'||o.g==='C')&&!o.carter)){const haut=o.pos[2]+o.r.reduce((s,w,i)=>s+Math.abs(w[2])*o.half[i],0);min=Math.min(min,tip[2]-haut);}}return arr(min);}
const {distanceMin}=M;
module.exports={carte,taille,atteindre};
if(require.main===module){
 const b=balayage(),c=carte(),tailles=[50,100,200].map(taille),outils=[15,25,40,60].map(outil),ch=changement(0),chA=changement(110);
 out('accessibilite.csv',Object.keys(c.lignes[0]).join(',')+'\n'+c.lignes.map(l=>Object.values(l).join(',')).join('\n')+'\n');
 const r={balayage:b,faces:c.faces,sommets:c.sommets,courses_utilisees_mm:c.courses_utilisees_mm,tailles,outils,pointe_au_dessus_de_tout_a_Z_max_et_A0_mm:ch,idem_sur_toute_la_course_A_mm:chA};
 out('collisions.json',JSON.stringify(r,null,1)+'\n');console.log(JSON.stringify(r));}
