/* SPDX-License-Identifier: GPL-3.0-only */
const fs=require('node:fs'),path=require('node:path'),M=require('./model');const file=n=>path.join(__dirname,n);
const template=fs.readFileSync(file('viewer-template.html'),'utf8'),model=fs.readFileSync(file('model.js'),'utf8');fs.writeFileSync(file('maquette.html'),template.replace('/* MODEL */',model));
const p=M.P,q={X:0,Y:0,Z:0,A:0,C:0},home=M.pose(q,p),origin={F:[0,0,0],A:home.pivot,C:home.pivot,Y:[0,120,0],X:[0,120,0],Z:[0,120,p.tipZ]};
const fmt=v=>JSON.stringify(v.map(x=>+x.toFixed(7)));
function object(o,trans){let v=o.pos.map((v,i)=>v-trans[i]),s='  // '+o.id+'\n  color("'+o.color+'") translate('+fmt(v)+') ';
 if(o.shape==='cyl'){if(Math.abs(o.r[2][0])>.9)s+='rotate([0,90,0]) ';else if(Math.abs(o.r[2][1])>.9)s+='rotate([90,0,0]) ';return s+'cylinder(d='+o.half[0]*2+',h='+o.half[2]*2+',center=true,$fn=48);\n'}if(o.g==='F'&&o.r.some((c,i)=>Math.abs(c[i]-1)>1e-9))s+='multmatrix(['+[0,1,2].map(i=>fmt([o.r[0][i],o.r[1][i],o.r[2][i],0])).join(',')+']) ';   // boites inclinees (courroies, cable)
 else if(o.id.startsWith('courroie C'))s+='rotate([0,0,'+(Math.atan2(o.r[0][1],o.r[0][0])*180/Math.PI).toFixed(4)+']) ';
 return s+'cube('+fmt(o.half.map(v=>v*2))+',center=true);\n';}
let scad='// SPDX-License-Identifier: GPL-3.0-only\n// Avant-projet géométrique : NE PAS IMPRIMER NI USINER.\nX=0;Y=0;Z=150;A=0;C=0;\n';
for(let g of Object.keys(origin))scad+='module '+g+'g(){\n'+home.m.filter(o=>o.g===g).map(v=>object(v,origin[g])).join('')+'}\n';
scad+='Fg();\ntranslate([0,0,'+p.pivotZ+'])rotate([A,0,0]){Ag();rotate([0,0,C])Cg();}\ntranslate([0,120+Y,0]){Yg();translate([X,0,0]){Xg();translate([0,0,'+p.tipZ+'+Z])Zg();}}\n';
fs.writeFileSync(file('maquette.scad'),scad);
