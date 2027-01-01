/* SPDX-License-Identifier: GPL-3.0-only
   Le coulant Z est derrière la broche (côté +Y) : les deux signes de A ne sont pas équivalents. Couverture des cinq
   faces avec un seul signe.  node calc/sens_de_a.js -> resultats/sens_de_a.json */
const fs=require('node:fs'),path=require('node:path'),M=require('../model');
const CS=[0,90,180,270,45,135,225,315],s=100,z0=M.Z0;
const faces=[['dessus',2,1],['X+',0,1],['X-',0,-1],['Y+',1,1],['Y-',1,-1]],res={};
for(const [nom,as] of [['A_negatif',[0,-45,-90]],['A_positif',[0,45,90]]]){let ok=0,tot=0;
 for(const [,axe,signe] of faces){const [i,j]=[0,1,2].filter(k=>k!==axe);
  for(let a=0;a<=8;a++)for(let b=0;b<=8;b++){const pt=[0,0,0],n=[0,0,0];pt[axe]=signe*s;pt[i]=-s+s*a/4;pt[j]=-s+s*b/4;n[axe]=signe;pt[2]+=z0;tot++;
   if(as.some(A=>CS.some(C=>M.apply(M.compose(M.rx(A),M.rz(C)),n)[2]>=.3&&M.access(A,C,pt,M.P,n).approach)))ok++;}}
 res[nom]=ok+'/'+tot;}
fs.writeFileSync(path.join(__dirname,'../resultats/sens_de_a.json'),JSON.stringify(res,null,1)+'\n');console.log(res);
