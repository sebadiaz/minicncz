/* SPDX-License-Identifier: GPL-3.0-only
   Exporte les solides d'un model.js à une pose : node solides.js <dossier du modèle> '<pose JSON>' */
const path=require('node:path'),M=require(path.resolve(process.argv[2],'model.js'));
const q={...M.home,...JSON.parse(process.argv[3]||'{}')};
process.stdout.write(JSON.stringify(M.pose(q).m.map(o=>({id:o.id,g:o.g,forme:o.shape==='box'?'box':'cyl',pos:o.pos,demi:o.half,R:o.r,di:o.di||0}))));
