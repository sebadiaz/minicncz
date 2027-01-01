/* SPDX-License-Identifier: GPL-3.0-only
   Configurations XYZAC réellement atteignables aux huit sommets d'un brut de côté c : face adjacente vers le haut,
   dans les courses, sans collision, descente libre.  node configs.js <dossier du modèle> <c> */
const path=require('node:path'),M=require(path.resolve(process.argv[2],'model.js')),c=+process.argv[3],p=M.brut(c);
const out=[],z0=p.fixtureTop+c/2,h=c/2;
for(const x of [-1,1])for(const y of [-1,1])for(const z of [-1,1]){const pt=[h*x,h*y,z0+h*z];
 for(const A of [-90,-45,0,45,90])for(let C=0;C<360;C+=45){
  for(const n of [[x,0,0],[0,y,0],[0,0,z]]){
   if(M.apply(M.compose(M.rx(A),M.rz(C)),n)[2]<.3)continue;
   const r=M.access(A,C,pt,p,n);
   if(r.approach){const v=M.apply(M.compose(M.rx(A),M.rz(C)),pt);
    out.push({sommet:[x,y,z],A,C,X:r.q.X,Y:r.q.Y,Z:r.q.Z,pos:[v[0],v[1],p.pivotZ+v[2]]});break;}}}}
process.stdout.write(JSON.stringify(out));
