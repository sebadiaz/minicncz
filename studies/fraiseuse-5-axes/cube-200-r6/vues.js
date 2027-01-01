/* SPDX-License-Identifier: GPL-3.0-only
   Vues de profil r6 (plan Y-Z, on regarde le long de l'axe A) à 0, 45, 90 et ±110°, outil sur un point réellement usiné.
   node vues.js -> vues/profil.svg et vues/profil.png */
const fs=require('node:fs'),path=require('node:path'),M=require('./model');
const P=M.P,d=P.fixtureTop-15,z0=P.fixtureTop+100;
const cas=[[0,0,[0,0,z0+100],'0° : face du dessus'],[45,0,[0,100,z0+100],'+45° : arête'],[90,0,[0,100,z0],'+90° : face Y+'],[110,0,[0,100,z0],'+110° : butée logicielle'],[-110,0,[0,-100,z0],'−110° : butée logicielle']];
function enveloppe(pts){pts.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const c=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]),demi=l=>{const h=[];for(const p of l){while(h.length>1&&c(h.at(-2),h.at(-1),p)<=0)h.pop();h.push(p);}h.pop();return h;};return [...demi(pts),...demi([...pts].reverse())];}
const W=520,H=640,X=y=>W/2+y*.62,Y=z=>H-30-z*.5;
const panneaux=cas.map(([A,C,pt,titre],i)=>{const r=M.access(A,C,pt,P,null),q=r.q,{m}=M.pose(q);
 const vus=m.filter(o=>!/^(palier A -1|roulement A|couvercle A|entretoise A|disque|support etrier|patte etrier|plaquette|butee|colonne|pied|doigt|manivelle|maneton|verin|patte verin|bras verin|axe verin|arbre A|moyeu A|frein secours|chape goupille|goupille|vis serrage frein|molette|pont etrier|vis de detente|bras verin|axe verin|montant|rail Y|vis Y|semelle Y|patin Y|moteur Y|patte moteur|noix Y|pied portique)/.test(o.id));
 const formes=vus.map(o=>{const pts=[];for(const a of [-1,1])for(const b of [-1,1])for(const c of [-1,1]){let v=o.pos;[a,b,c].forEach((s,k)=>v=M.add(v,M.mul(o.r[k],s*o.half[k])));pts.push([X(v[1]),Y(v[2])]);}
  return {o,x:o.pos[0],pts:enveloppe(pts)};}).sort((a,b)=>b.x-a.x);
 const col=M.collision(q,P,true);if(M.apply(M.compose(M.rx(A),M.rz(C)),i===0?[0,0,1]:[0,pt[1]/100,0])[2]<=0)throw new Error('face non tournée vers l’outil à A='+A);
 return `<g transform="translate(${i%3*W},${Math.floor(i/3)*H})"><rect width="${W}" height="${H}" fill="#fff" stroke="#cdd9df"/>
<text x="14" y="26" font-size="18" font-weight="700">A = ${titre}</text><text x="14" y="48" font-size="13" fill="${col.length||!r.inside?'#b00020':'#1c6b47'}">outil Y ${q.Y.toFixed(0)}, Z ${q.Z.toFixed(0)} : ${col.length?col.length+' collision(s)':r.inside?'sans collision':'hors course'}</text>
<line x1="0" x2="${W}" y1="${Y(0)}" y2="${Y(0)}" stroke="#687" />
${formes.map(f=>`<polygon points="${f.pts.map(p=>p.map(v=>v.toFixed(1)).join()).join(' ')}" fill="${f.o.color}" fill-opacity="${f.o.id==='brut témoin'?.85:f.o.g==='F'?.45:.75}" stroke="#123" stroke-width=".6"/>`).join('')}
<line x1="10" x2="${W-10}" y1="${Y(P.pivotZ)}" y2="${Y(P.pivotZ)}" stroke="#c0392b" stroke-dasharray="7 5"/><circle cx="${X(0)}" cy="${Y(P.pivotZ)}" r="6" fill="#c0392b"/>
<text x="14" y="${Y(P.pivotZ)+18}" font-size="12" fill="#c0392b">axe A (${d} mm sous le dessus du plateau)</text></g>`;}).join('');
const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="${3*W}" height="${2*H}" font-family="system-ui,Arial" fill="#163245">${panneaux}
<g transform="translate(${2*W},${H})"><rect width="${W}" height="${H}" fill="#f4f7f8" stroke="#cdd9df"/>${['Vue suivant l’axe A (plan Y–Z).','Bois : brut de 200. Vert : plateau Ø200.','Or : berceau. Gris transparent : bâti.','Côté gauche de A et axe Y','masqués pour la lisibilité.','Modèle d’encombrement : boîtes','et cylindres, sans câbles.'].map((t,i)=>`<text x="20" y="${60+26*i}" font-size="15">${t}</text>`).join('')}</g></svg>`;
fs.mkdirSync(path.join(__dirname,'vues'),{recursive:true});fs.writeFileSync(path.join(__dirname,'vues/profil.svg'),svg);
(async()=>{const {chromium}=require('playwright'),b=await chromium.launch(),p=await b.newPage({viewport:{width:3*W,height:2*H}});await p.setContent('<body style="margin:0">'+svg);await p.screenshot({path:path.join(__dirname,'vues/profil.png')});await b.close();})();
