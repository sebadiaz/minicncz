/* SPDX-License-Identifier: GPL-3.0-only
   Plans d'encombrement cotés des plaques et barres à couper, tirés du modèle, et liste de débit.
   node plans.js -> plans/plaques.svg, plans/debit.md. Les perçages de vis ne sont PAS dessinés (brides fournisseur
   non vérifiées) : seuls les contours et les passages du modèle figurent. */
const fs=require('node:fs'),path=require('node:path'),M=require('./model');
const {m}=M.pose(M.home);
/* [nom, identifiant(s) dans le modèle, quantité, matière, passage carré] ; les quatre bandes d'une plaque percée sont réunies */
const L=[['Banc','banc',1,'alu',0],['Semelle A gauche','semelle A -1',1,'acier',0],['Semelle A droite','semelle A 1',1,'acier',0],['Palier A gauche','palier A -1',1,'alu',0],
 ['Palier A droit (avec passage)','palier A 1',1,'alu',50],['Nervure droite','nervure A 1 1',2,'alu',0],['Joue gauche','joue berceau -1',1,'alu',30],['Joue droite','joue berceau 1',1,'alu',0],['Pont du berceau','pont berceau A',1,'alu',40],
 ['Aile du berceau','aile berceau A 1',2,'alu',0],['Fond, rive','fond berceau A rive 1',2,'alu',0],['Fond, bout','fond berceau A bout 1',2,'alu',0],['Flasque moteur C','flasque moteur C',1,'acier',40],
 ['Support d’étrier','support etrier -1',1,'alu',0],['Patte d’étrier','patte etrier -1 1',2,'alu',0],['Colonne de butée','colonne butee A 1',2,'alu',0],['Patte de bride C','patte bride C',1,'acier',0],
 ['Manivelle, bas','manivelle equilibrage',1,'acier',0],['Manivelle, joues','manivelle joue 1',2,'acier',0],['Manivelle, chapeau','manivelle chapeau',1,'acier',0],['Pont d’étrier','pont etrier',1,'acier',0],['Chape de goupille','chape goupille',1,'alu',0],['Bras de vérin','bras verin',1,'acier',0],['Palette','palette',1,'alu',0],['Chariot X','chariot X',1,'alu',0],['Plaque des rails X','plaque rails X',1,'acier',0]];
function boite(id){const l=m.filter(o=>o.id===id||new RegExp('^'+id+' ([abcd]|bas|haut|cote -?1)$').test(o.id));if(!l.length)throw new Error('pièce absente : '+id);
 const lo=[0,1,2].map(k=>Math.min(...l.map(o=>o.pos[k]-o.half[k]))),hi=[0,1,2].map(k=>Math.max(...l.map(o=>o.pos[k]+o.half[k])));return hi.map((v,k)=>+(v-lo[k]).toFixed(1));}
const pieces=L.map(([nom,id,q,mat,trou])=>{const d=boite(id).sort((a,b)=>b-a);return {nom,q,mat,trou,L:d[0],l:d[1],e:d[2]};});
const W=1200,C=4,CW=W/C,CH=230;
const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${CH*Math.ceil(pieces.length/C)}" font-family="system-ui,Arial" font-size="12" fill="#163245"><rect width="100%" height="100%" fill="#fff"/>`+
 pieces.map((p,i)=>{const s=Math.min(220/p.L,140/p.l),w=p.L*s,h=p.l*s,x=i%C*CW+(CW-w)/2,y=Math.floor(i/C)*CH+50+(140-h)/2,X=i%C*CW,Y=Math.floor(i/C)*CH;
  return `<rect x="${X+2}" y="${Y+2}" width="${CW-4}" height="${CH-4}" fill="none" stroke="#cdd9df"/><text x="${X+10}" y="${Y+20}" font-weight="700">${p.nom} × ${p.q}</text><text x="${X+10}" y="${Y+36}">${p.mat}, épaisseur ${p.e}</text>
<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#dde7ec" stroke="#163245"/>${p.trou?`<rect x="${x+w/2-p.trou*s/2}" y="${y+h/2-p.trou*s/2}" width="${p.trou*s}" height="${p.trou*s}" fill="#fff" stroke="#163245"/><text x="${x+w/2}" y="${y+h/2+4}" text-anchor="middle">□${p.trou}</text>`:''}
<text x="${x+w/2}" y="${y+h+14}" text-anchor="middle">${p.L}</text><text x="${x-6}" y="${y+h/2}" text-anchor="end">${p.l}</text>`;}).join('')+'</svg>';
fs.mkdirSync(path.join(__dirname,'plans'),{recursive:true});fs.writeFileSync(path.join(__dirname,'plans/plaques.svg'),svg);
const kg=p=>p.L*p.l*p.e*(p.mat==='alu'?2.7e-6:7.85e-6);
fs.writeFileSync(path.join(__dirname,'plans/debit.md'),'# Liste de débit (générée par `node plans.js`)\n\nContours seulement ; [plan coté](plaques.svg). À ajouter : poteau de vérin en tube acier 60 × 60 × 4, longueur 520 ; tube acier 40 × 5, longueur 140 (arbre A). Dimensions en mm. Masse brute calculée, densités supposées.\n\n| Pièce | Qté | Matière | L | l | e | Passage | kg (total) |\n|---|---:|---|---:|---:|---:|---|---:|\n'+
 pieces.map(p=>`| ${p.nom} | ${p.q} | ${p.mat} | ${p.L} | ${p.l} | ${p.e} | ${p.trou?'carré '+p.trou:''} | ${(p.q*kg(p)).toFixed(2)} |`).join('\n')+'\n');
(async()=>{const dir=process.argv[2];if(!dir)return;const {chromium}=require('playwright'),b=await chromium.launch(),p=await b.newPage({viewport:{width:W,height:CH*Math.ceil(pieces.length/C)}});await p.setContent('<body style="margin:0">'+svg);await p.screenshot({path:path.join(dir,'plans.png')});await b.close();})();
