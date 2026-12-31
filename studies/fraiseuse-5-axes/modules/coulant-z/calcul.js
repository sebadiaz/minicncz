/* SPDX-License-Identifier: GPL-3.0-only
   Coulant Z en extension maximale : modele analytique a 2 niveaux de patins (N, mm). Hypotheses, aucune mesure.
   Portique, chariot X et broche supposes infiniment rigides. Rejoue aussi les tests cube-200 avec les patins deplaces.
   node calcul.js */
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),os=require('node:os');
const BASE=path.join(__dirname,'../../cube-200');
const E=70000;                                            // alu
const SECTION={'plein 102 x 46 (concept)':102*46**3/12,'tube 102 x 46 x 5':(102*46**3-92*36**3)/12,'tube 102 x 60 x 6':(102*60**3-90*48**3)/12};
const PATIN={souple:5e4,nominal:1e5,raide:2e5};           // raideur radiale d'un patin, N/mm (HYPOTHESE, aucune fiche)
const Z0=650,TIP_BAS=220;                                 // centre des patins ; pointe au plus bas
function fleche(F,ecart,k,I){                             // ecart : demi-distance entre niveaux de patins
  const s=2*ecart,a=(Z0-ecart)-TIP_BAS;                   // porte-a-faux sous le patin bas
  const R1=F*(a+s)/s,R2=F*a/s,d1=R1/(2*k),d2=R2/(2*k);    // 2 patins par niveau
  const patins=d1+(d1+d2)*a/s, flexion=F*a*a*(a+s)/(3*E*I);
  return {porte_a_faux:a,patins_um:1e3*patins,flexion_um:1e3*flexion,total_um:1e3*(patins+flexion)};
}
function harnais(ecart){                                  // memes scripts, patins Z a Z0 +/- ecart
  const mod={exports:{}},ctx=vm.createContext({module:mod,console});
  vm.runInContext(fs.readFileSync(path.join(BASE,'model.js'),'utf8')+`;const __p=pose;pose=function(q,p){const r=__p(q,p);
   for(const o of r.m)if(o.id.startsWith('patin Z'))o.pos=[o.pos[0],o.pos[1],o.pos[2]+(o.pos[2]>650?1:-1)*(${ecart}-30)];return r;};module.exports.pose=pose;`,ctx);
  const M=mod.exports,lancer=s=>{let res;const d=fs.mkdtempSync(path.join(os.tmpdir(),'cz-'));
    vm.runInNewContext(fs.readFileSync(path.join(BASE,s),'utf8'),{require:n=>n==='./model'?M:n==='node:fs'?{...fs,writeFileSync:(f,v)=>{if(f.endsWith('.json'))res=JSON.parse(v)}}:require(n),__dirname:d,console:{log(){}},process:{exit(){}}});
    fs.rmSync(d,{recursive:true});return res};
  const a=lancer('analyse.js'),b=lancer('check_path.js');
  const t=[a.rotation.free+'/'+a.rotation.total,a.travel.free+'/'+a.travel.total,a.surface.reduce((n,f)=>n+f.free,0)+'/605',a.coordinated.free+'/'+a.coordinated.total,b.free+'/'+b.total];
  return {tests:t.join(' '),etat:t.every(v=>{const [x,y]=v.split('/');return x===y})?'PASS':'FAIL'};
}
const lignes=['section,demi_ecart_patins_mm,raideur,porte_a_faux_mm,patins_um,flexion_um,total_50N_um,harnais_seul_sans_controle_interne'],H={};
for(const ecart of [30,50,75,100])H[ecart]=harnais(ecart);
for(const [nom,I] of Object.entries(SECTION))for(const ecart of [30,50,75,100])for(const [n,k] of Object.entries(PATIN)){
  const f=fleche(50,ecart,k,I);
  lignes.push([nom,ecart,n,f.porte_a_faux,f.patins_um.toFixed(1),f.flexion_um.toFixed(1),f.total_um.toFixed(1),H[ecart].etat].join(','));
}
fs.writeFileSync(path.join(__dirname,'resultats.csv'),lignes.join('\n')+'\n');
console.log(lignes.join('\n'));console.log(H);
