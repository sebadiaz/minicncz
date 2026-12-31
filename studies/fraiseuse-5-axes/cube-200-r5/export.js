/* SPDX-License-Identifier: GPL-3.0-only
   Génère maquette.html (autonome) et maquette.scad à partir de params.js et model.js. */
const fs=require('node:fs'),path=require('node:path'),M=require('./model'),f=n=>path.join(__dirname,n);
const lire=n=>fs.readFileSync(f(n),'utf8');
const zip=require('node:zlib'),acc=fs.existsSync(f('resultats/accessibilite.csv.gz'))?zip.gunzipSync(fs.readFileSync(f('resultats/accessibilite.csv.gz'))).toString().trim().split('\n').slice(1).map(l=>{const v=l.split(',');return [+v[1],+v[2],+v[3],v[7]==='true'?1:0];}):[];
fs.writeFileSync(f('maquette.html'),lire('viewer-template.html').replace('/* MODEL */',()=>lire('params.js')+lire('model.js')+'\nconst ACCES='+JSON.stringify(acc)+';\n'));
const q={...M.home},p=M.P,{m}=M.pose(q,p),n=v=>JSON.stringify(v.map(x=>+x.toFixed(6)));
function objet(o){const mat='['+[0,1,2].map(i=>n([o.r[0][i],o.r[1][i],o.r[2][i],o.pos[i]])).join(',')+']';
 const [x,y,z]=o.half.map(v=>2*v);
 const forme=o.shape==='cyl'?`cylinder(d=${x},h=${z},center=true,$fn=64);`:o.shape==='tube'?`difference(){cylinder(d=${x},h=${z},center=true,$fn=64);cylinder(d=${o.di},h=${z+1},center=true,$fn=64);}`:`cube(${n([x,y,z])},center=true);`;
 return `// ${o.id}\ncolor("${o.color}") multmatrix(${mat}) ${forme}\n`;}
fs.writeFileSync(f('maquette.scad'),'// SPDX-License-Identifier: GPL-3.0-only\n// Généré (pose neutre). Modèle d’encombrement : NE PAS IMPRIMER NI USINER.\ncarters=true;\n'
 +m.filter(o=>!o.carter).map(objet).join('')+'if(carters){\n'+m.filter(o=>o.carter).map(objet).join('')+'}\n');
