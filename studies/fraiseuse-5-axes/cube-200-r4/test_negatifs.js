/* SPDX-License-Identifier: GPL-3.0-only
   Tests négatifs : chaque donnée manquante ou truquée doit être refusée. node test_negatifs.js */
const assert=require('node:assert/strict'),V=require('./verif');
const huit=[];for(const x of [-1,1])for(const y of [-1,1])for(const z of [-1,1])huit.push({sommet:[x,y,z],accessible:true});
const cinq=Object.fromEntries(V.FACES.map(f=>[f,{points:81,accessibles:81}]));
const surf=V.FACES.map(face=>({face,total:121,free:121}));
const bal={grille_base_attendue:1620,grille_base_evaluee:1620,poses:2000,collisions:0,distance_min_mm:1};
let n=0;const refuse=(v,m)=>{assert.equal(v,false,m);n++;};
/* témoins positifs : sans eux un contrôle toujours faux passerait */
assert.ok(V.sommets(huit)&&V.faces(cinq,81)&&V.surfaces(surf,121)&&V.balayage(bal,1620)&&V.jeu(bal,1));
for(const v of [undefined,null,[],{}, huit.slice(1),[...huit.slice(1),huit[1]],[...huit,huit[0]],huit.map((s,i)=>i?s:{...s,accessible:false}),huit.map((s,i)=>i?s:{...s,accessible:'true'}),Array(8).fill(huit[0])])refuse(V.sommets(v),'sommets');
const {['X+']:_,...quatre}=cinq;
for(const v of [undefined,null,{},quatre,{...cinq,dessus:{points:0,accessibles:0}},{...cinq,dessus:{points:81,accessibles:80}},{...cinq,dessus:{points:80,accessibles:80}}])refuse(V.faces(v,81),'faces');
refuse(V.faces(cinq,0),'faces 0');
for(const v of [undefined,[],surf.slice(1),[...surf.slice(1),surf[1]],surf.map((s,i)=>i?s:{...s,total:0,free:0}),surf.map((s,i)=>i?s:{...s,free:120})])refuse(V.surfaces(v,121),'surfaces');
for(const v of [undefined,{},{total:0,free:0},{total:3239,free:3239},{total:3240,free:3239}])refuse(V.complet(v,3240),'compteur');
refuse(V.complet({total:0,free:0},0),'compteur vide');
for(const v of [undefined,{},{...bal,grille_base_evaluee:0},{...bal,grille_base_evaluee:undefined},{...bal,poses:0},{...bal,collisions:undefined},{...bal,collisions:1}])refuse(V.balayage(v,1620),'balayage');
for(const d of [undefined,null,NaN,'2',Infinity,.99,0,-1])refuse(V.jeu({distance_min_mm:d},1),'jeu '+d);
refuse(V.jeu(undefined,1),'jeu absent');
const tm=[{fleche_mm:1,fleche_theorie_mm:1},{fleche_mm:1,fleche_theorie_mm:1}],mt={etat:'PASS',poses:38,interpenetrations:[],en_mouvement_relatif:[],patins_hors_rail:[]},mo={outil:{modes_Hz:[60]},piece:{modes_Hz:[55]}};
assert.ok(V.temoin(tm)&&V.montage(mt,38)&&V.premierMode(mo)===55&&V.positif(3));
for(const v of [undefined,null,[],{},tm.slice(1),[tm[0],{}],[tm[0],{fleche_mm:1,fleche_theorie_mm:0}]])refuse(V.temoin(v),'témoin');
for(const v of [undefined,{},{etat:'PASS'},{...mt,poses:0},{...mt,interpenetrations:['x']},{...mt,patins_hors_rail:undefined},{...mt,etat:'FAIL'}])refuse(V.montage(v,38),'montage');
for(const v of [undefined,null,'2',NaN,0,-1])refuse(V.positif(v),'positif '+v);
for(const v of [undefined,{},{outil:{modes_Hz:[60]}},{...mo,piece:{modes_Hz:[]}},{...mo,piece:{modes_Hz:[null]}}])refuse(V.premierMode(v)!==null,'modes');
console.log('tests négatifs : '+n+' refus vérifiés');
