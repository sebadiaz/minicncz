/* SPDX-License-Identifier: GPL-3.0-only
   Configurations XYZAC réellement atteignables aux huit sommets du brut : orientation dont une face adjacente
   regarde vers le haut, position d'outil par cinématique inverse, dans les courses, sans collision, descente libre.
   node configs.js <dossier du modèle> */
const path=require('node:path'),M=require(path.resolve(process.argv[2],'model.js'));
const out=[],z0=M.P.fixtureTop+100;
for(const x of [-1,1])for(const y of [-1,1])for(const z of [-1,1]){const pt=[100*x,100*y,z0+100*z];
 for(const A of [-90,-45,0,45,90])for(let C=0;C<360;C+=45){
  for(const n of [[x,0,0],[0,y,0],[0,0,z]]){
   if(M.apply(M.compose(M.rx(A),M.rz(C)),n)[2]<.3)continue;
   const r=M.access(A,C,pt,M.P,n);
   if(r.approach){const v=M.apply(M.compose(M.rx(A),M.rz(C)),pt);   // position du point, repère relatif au pivot
    out.push({sommet:[x,y,z],A,C,X:r.q.X,Y:r.q.Y,Z:r.q.Z,pos:[v[0],v[1],M.P.pivotZ+v[2]]});break;}}}}
process.stdout.write(JSON.stringify(out));
