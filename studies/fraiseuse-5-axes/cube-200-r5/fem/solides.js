/* SPDX-License-Identifier: GPL-3.0-only
   Exporte les solides d'un model.js à une pose : node solides.js <dossier du modèle> '<pose JSON>' */
const path=require('node:path'),M=require(path.resolve(process.argv[2],'model.js'));
const {brut,...pose}=JSON.parse(process.argv[3]||'{}'),q={...M.home,...pose},P=brut?M.brut(brut):M.P;
process.stdout.write(JSON.stringify(M.pose(q,P).m.map(o=>({id:o.id,g:o.g,forme:o.shape==='box'?'box':'cyl',pos:o.pos,demi:o.half,R:o.r,di:o.di||0}))));
