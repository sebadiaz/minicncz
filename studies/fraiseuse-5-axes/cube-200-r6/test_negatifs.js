/* SPDX-License-Identifier: GPL-3.0-only
   Chaque contrôle r6 doit REFUSER un résultat incomplet ou faux.  node test_negatifs.js */
const assert=require('node:assert/strict'),V=require('./verif'),M=require('./model'),copie=o=>JSON.parse(JSON.stringify(o));
require('../cube-200-r4/test_negatifs');
let n=0;const refuse=(v,nom)=>{assert.ok(!v,'accepté à tort : '+nom);n++;};
const b={sommets_couverts:8,configurations:10,pesanteur:{structure_seule_um:1,torsion_A_seule_um:1,total_um:2},...Object.fromEntries(V.MODES.map(m=>[m,{um_par_N_pire:1}]))};
const S={empreinte:'x',comparaison_brut_200:Object.fromEntries(V.REVS.map(r=>[r,copie(b)])),r6_par_brut:Object.fromEntries(V.TAILLES.map(c=>[c,copie(b)]))};
assert.ok(V.structureComplete(S,'x'));
refuse(V.structureComplete(null,'x'),'fichier absent');refuse(V.structureComplete(S,'y'),'résultat d’un autre modèle');
for(const [nom,f] of [['révision absente',s=>delete s.comparaison_brut_200.r3],['brut absent',s=>delete s.r6_par_brut[50]],['sept sommets',s=>s.r6_par_brut[200].sommets_couverts=7],
 ['mode absent',s=>delete s.r6_par_brut[100].continu],['souplesse nulle',s=>s.comparaison_brut_200.r6.indexe.um_par_N_pire=0],['souplesse null',s=>s.comparaison_brut_200.r4.indexe.um_par_N_pire=null],
 ['torsion de A omise',s=>delete s.r6_par_brut[200].pesanteur.torsion_A_seule_um],['zéro configuration',s=>s.r6_par_brut[200].configurations=0]]){const s=copie(S);f(s);refuse(V.structureComplete(s,'x'),nom);}
/* serrage : un obstacle dans le couloir, ou un essai manquant */
refuse(V.cleOK(V.cle(60,k=>({...k,id:'obstacle'}))),'obstacle devant la vis');refuse(V.cleOK({essais:14,bloques:[]}),'angle non essayé');refuse(V.cleOK(undefined),'absent');
/* pile coaxiale : une pièce fixe placée dans le plateau tournant */
const {m}=M.pose(M.home),pl=m.find(o=>o.id==='plateau C');refuse(V.coaxiale([{...pl,id:'intrus',g:'A'}]).fautes.length===0,'pièce A dans le plateau C');
refuse(V.disqueLibre([{pos:[-198,0,M.P.pivotZ-100],half:[5,5,5]}]).jeu_mm>=2,'support dans le disque');
refuse(V.resonance(null,1),'raideur absente');refuse(V.resonance(3e7,0),'inertie nulle');
console.log('tests négatifs r6 : '+n+' refus vérifiés (plus ceux de r4)');

/* couverture adaptative et distances brutes : faux positifs relevés le 01-01-2027 */
{const VV=require('./verif'),V4=require('../cube-200-r4/verif');
 const toutes=VV.posesAttendues((A,C)=>A===0&&C===0?4:100),liste=[...toutes];
 const b={grille_base_attendue:1620,grille_base_evaluee:1620,poses:liste.length,poses_evaluees:liste,collisions:0,distance_min_mm:5.2,empreinte:'e'};
 const ok=require('node:assert/strict');
 ok.ok(toutes.size>1620,'le cas d’essai doit comporter un raffinement');ok.equal(VV.balayageComplet(b,'e',toutes),true,'balayage complet refusé');
 const base=liste.slice(0,1620);let n=0;const non=(x,quoi)=>{ok.equal(x,false,'faux positif : '+quoi);n++;};
 non(VV.balayageComplet({...b,poses:1620,poses_evaluees:base},'e',toutes),'raffinement absent');
 non(VV.balayageComplet({...b,poses:liste.length-1,poses_evaluees:liste.slice(0,-1)},'e',toutes),'une pose de raffinement manquante');
 non(VV.balayageComplet({...b,poses_evaluees:[...liste.slice(0,-1),liste[0]]},'e',toutes),'pose en double');
 non(VV.balayageComplet({...b,poses_evaluees:undefined},'e',toutes),'liste des poses absente');
 non(VV.balayageComplet(b,'autre',toutes),'empreinte d’un autre modèle');
 non(V4.jeu({distance_min_mm:4.996},5),'4,996 mm compté comme 5 mm');
 /* chaîne réelle : la fonction de dégagement ne doit plus arrondir */
 const M6=require('./model'),vrai=M6.distanceMin;M6.distanceMin=()=>({d:4.996,a:'x',b:'y'});
 try{non(VV.auMoins(VV.degagement().min_mm,5),'4,996 mm arrondi à 5,00 mm par degagement()');}finally{M6.distanceMin=vrai;}
 {const k=I=>I*(2*Math.PI*49.96)**2*1000;non(VV.resonance(k(.69),.69)>=50,'49,96 Hz compté comme 50 Hz');}
 console.log('tests négatifs couverture et distances : '+n+' refus vérifiés');}
