/* SPDX-License-Identifier: GPL-3.0-only */
const fs=require('node:fs'),path=require('node:path'),M=require('./model');const file=n=>path.join(__dirname,n);
const template=fs.readFileSync(file('viewer-template.html'),'utf8'),model=fs.readFileSync(file('model.js'),'utf8');fs.writeFileSync(file('maquette.html'),template.replace('/* MODEL */',model));
const p=M.P,q={X:0,Y:0,Z:0,A:0,C:0},home=M.pose(q,p),origin={F:[0,0,0],Y:[0,0,0],X:[0,0,0],A:home.pivot,C:home.pivot,Z:[0,137,p.tipZ]};
const fmt=v=>JSON.stringify(v.map(x=>+x.toFixed(7)));
function object(o,trans){let v=o.pos.map((v,i)=>v-trans[i]),s='  // '+o.id+'\n  color("'+o.color+'") translate('+fmt(v)+') ';
 if(o.shape==='cyl'){if(Math.abs(o.r[2][0])>.9)s+='rotate([0,90,0]) ';else if(Math.abs(o.r[2][1])>.9)s+='rotate([90,0,0]) ';return s+'cylinder(d='+o.half[0]*2+',h='+o.half[2]*2+',center=true,$fn=48);\n'}
 return s+'cube('+fmt(o.half.map(v=>v*2))+',center=true);\n';
}
let scad='// SPDX-License-Identifier: GPL-3.0-only\n// Avant-projet géométrique : NE PAS IMPRIMER NI USINER.\nX=0;Y=0;Z=95;A=0;C=0;piece="large";\n';
for(let g of Object.keys(origin)){let ge=home.m.filter(o=>o.g===g);if(g==='C'){let alt=M.pose(q,{...p,stockKind:'cyl',stockD:200,stockL:30}).m.filter(o=>o.g==='C'),f=M.pose(q,{...p,stockKind:'box',stockD:200,stockW:200,stockL:200}).m.filter(o=>o.g==='C');scad+='module Cg(){\n if(piece=="disc"){\n'+alt.map(v=>object(v,origin.C)).join('')+' } else if(piece=="cube"){\n'+f.map(v=>object(v,origin.C)).join('')+' } else {\n'+ge.map(v=>object(v,origin.C)).join('')+' }\n}\n';continue}scad+='module '+g+'g(){\n'+ge.map(v=>object(v,origin[g])).join('')+'}\n';}
scad+='Fg();\ntranslate([0,Y,0]){Yg();translate([X,0,0]){Xg();translate([0,0,'+p.pivotZ+'])rotate([A,0,0]){Ag();rotate([0,0,C])Cg();}}}\ntranslate([0,137,'+p.tipZ+'+Z])Zg();\n';
fs.writeFileSync(file('maquette.scad'),scad);
