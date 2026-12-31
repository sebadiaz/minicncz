/* SPDX-License-Identifier: GPL-3.0-only
   Étude analytique de la hauteur de pivot. d = axe A -> dessus du plateau ; f = hauteur du bridage.
   Repère : C vertical à travers le plateau, cube de côté a posé à z = d+f au-dessus de l'axe A.
   node calc/pivot.js -> resultats/pivot.json */
const fs=require('node:fs'),path=require('node:path');
const g=9.81,rho=2.7e-6,k=3.35e7,rad=a=>a*Math.PI/180,arr=(v,n=0)=>+v.toFixed(n);
function cas(d,f,a=200,A=110){
 const m=rho*a**3,h=d+f+a/2,demi=a/Math.SQRT2,haut=d+f+a;
 const rayon=Math.hypot(demi,haut),r_coupe=haut===0?demi:Math.max(Math.hypot(demi,haut),Math.hypot(demi,d+f));
 /* point le plus bas atteint sous l'axe pendant le basculement : coins du cube pour A de 0 à 110° */
 let bas=0;for(let t=0;t<=A;t+=1)for(const y of [-demi,demi])for(const z of [d+f,haut])bas=Math.min(bas,-Math.abs(y)*Math.sin(rad(t))+z*Math.cos(rad(t)));
 return {d_mm:d,f_mm:f,cote_mm:a,hauteur_cg_mm:arr(h),couple_gravite_cube_Nm:arr(m*g*h/1000,1),rayon_balayage_mm:arr(rayon),sous_l_axe_mm:arr(-bas),
  course_Y_un_cote_mm:arr(haut),rayon_de_coupe_max_mm:arr(r_coupe),souplesse_A_um_par_N:arr(r_coupe**2/k*1000,2),mouvement_perdu_1min_um:arr(rad(1/60)*r_coupe*1000),
  inertie_cube_kg_m2:arr(m*((h/1000)**2+(a/1000)**2/6),2)};}
/* référence r4 : cube centré sur l'axe */
const reference={rayon_de_coupe_max_mm:173,souplesse_A_um_par_N:arr(173**2/k*1000,2),mouvement_perdu_1min_um:arr(rad(1/60)*173*1000),couple_gravite_cube_Nm:0};
const etude={d:[20,40,60,100,140].map(d=>cas(d,15)),f:[15,45,80].map(f=>cas(40,f)),tailles:[[50,55],[100,40],[200,15]].map(([a,f])=>cas(40,f,a))};
module.exports={cas};
if(require.main===module){const r={statut:'CALCUL géométrique ; raideur de réducteur et 1′ supposés',reference_r4:reference,...etude};
 fs.writeFileSync(path.join(__dirname,'../resultats/pivot.json'),JSON.stringify(r,null,1)+'\n');for(const [n,l] of Object.entries(etude)){console.log(n);console.table(l);}}
