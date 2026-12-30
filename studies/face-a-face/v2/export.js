/* SPDX-License-Identifier: GPL-3.0-only */
const fs=require('node:fs');const path=require('node:path');const M=require('./model');
const file=n=>path.join(__dirname,n);
const template=fs.readFileSync(file('viewer-template.html'),'utf8'),model=fs.readFileSync(file('model.js'),'utf8');
fs.writeFileSync(file('maquette.html'),template.replace('/* MODEL_START */','/* MODEL_START */\n'+model));
const p=M.P, q={X:0,Y:0,Z:0,A:0,B:0,C:0},home=M.pose(q,p);
const origin={F:[0,0,0],X:[p.X0,0,0],Y:[p.X0,0,0],Z:[p.X0,0,p.Z0],B:home.pivot,A:home.pivot,C:home.pivot};
const fmt=v=>JSON.stringify(v.map(x=>+x.toFixed(7)));
function object(o,translation){let adj=(o.group==='A'&&!o.id.startsWith('arbre A'))||o.group==='C'?'translate([25-offset,0,0]) ':'';return '  // '+o.id+'\n  '+adj+'color("'+o.color+'") translate('+fmt(o.pos.map((v,i)=>v-translation[i]))+') cube('+fmt(o.half.map(x=>x*2))+',center=true);\n'}
let scad='// SPDX-License-Identifier: GPL-3.0-only\n// Généré par export.js depuis model.js. ENVELOPPES uniquement. NE PAS IMPRIMER.\noffset=25; X=-55+offset; Y=0; Z=0; A=0; B=0; C=0; mode="milling"; piece="T1";\n';
for(let g of Object.keys(origin)){let ge=home.m.filter(o=>o.group===g);if(g==='F'){let alt=M.pose(q,{...p,mode:'turning'}).m.filter(o=>o.group==='F');scad+='module F(){\n if(mode=="turning"){\n'+alt.map(o=>object(o,origin.F)).join('')+' } else {\n'+ge.map(o=>object(o,origin.F)).join('')+' }\n}\n';continue}
if(g==='C'){let alt=M.pose(q,{...p,blankD:30,blankL:25}).m.filter(o=>o.group==='C');scad+='module Cg(){\n if(piece=="T2"){\n'+alt.map(o=>object(o,origin.C)).join('')+' } else {\n'+ge.map(o=>object(o,origin.C)).join('')+' }\n}\n';continue}scad+='module '+g+'g(){\n'+ge.map(o=>object(o,origin[g])).join('')+'}\n';}
scad+='F();\ntranslate(['+p.X0+'+X,0,0]) { Xg(); translate([0,Y,0]){Yg(); translate([0,0,'+p.Z0+'+Z]){Zg(); translate([0,0,'+p.pivot+']) rotate([0,0,B]){Bg();rotate([0,A,0]){Ag();rotate([C,0,0])Cg();}}}}}\n';
fs.writeFileSync(file('maquette.scad'),scad);
