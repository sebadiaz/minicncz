/* SPDX-License-Identifier: GPL-3.0-only
   Solutions PASSIVES de compensation du poids autour de A, réglables par brut, cas de panne et retenue.
   Masses et centres de gravité : géométrie r6 (densités supposées).  node equilibrage.js -> resultats/equilibrage.json */
const fs=require('node:fs'),path=require('node:path');
const R6=path.join(__dirname,'../cube-200-r6'),M=require(R6+'/model'),MA=require(R6+'/calc/masses'),E=require(R6+'/calc/equilibrage');
const P=JSON.parse(fs.readFileSync(path.join(__dirname,'params.json'))),rad=a=>a*Math.PI/180,AN=Array.from({length:45},(_,i)=>-110+5*i);
const T=[50,100,200],max=f=>Math.max(...AN.map(f)),g=(c,A,part=1)=>{ /* part : fraction de la masse du brut réellement montée */
 const p=M.brut(c),plein=MA.couple(A,p);if(part===1)return plein;
 const b=MA.berceau({...M.home,A},p).items.find(i=>i.id==='brut témoin'),cb=-b.m*9.81*b.r[1]/1000;return plein-(1-part)*cb;};
/* ressort de longueur libre nulle : couple = K sin(A) vers A = 0, K = k a b, réglé en déplaçant l'ancrage b */
const Z=P.ressort_longueur_nulle,res=(c,K,part=1)=>max(A=>Math.abs(g(c,A,part)-K*Math.sin(rad(A)))+Z.frottement_part*Math.abs(K*Math.sin(rad(A))));
const meilleur=(c,part=1)=>{let K=0,e=1e9;for(let k=0;k<=60;k+=.1){const v=res(c,k,part);if(v<e){e=v;K=k;}}return {K,e};};
const raideur=meilleur(200).K*1000/(Z.maneton_mm*Z.ancrage_max_mm*.9);      // N/mm : un seul ressort, ancrage réglable
const reglage=c=>{const {K,e}=meilleur(c),b=K*1000/(raideur*Z.maneton_mm),a=Z.maneton_mm,L=t=>Math.sqrt(a*a+b*b-2*a*b*Math.cos(rad(t)));
 return {K_Nm:K,ancrage_mm:b,decroche:K<.05,atteignable:K<.05||(b>=Z.ancrage_min_mm&&b<=Z.ancrage_max_mm),residuel_Nm:e,force_max_N:K<.05?0:raideur*L(110),allongement_max_mm:K<.05?0:L(110),course_mm:K<.05?0:L(110)-L(0)};};
const verin=E.calcul();
const solutions={};
for(const c of T){const K200=meilleur(200).K,Kc=meilleur(c).K,b=MA.berceau(M.home,M.brut(c));
 const mr=max(A=>Math.abs(g(c,A)))/9.81/(P.contrepoids_rayon_mm/1000);
 solutions[c]={aucun_Nm:max(A=>Math.abs(g(c,A))),
  verin_r6:{force_N:verin.bruts[c].force_N,residuel_Nm:verin.bruts[c].residuel_max_Nm},
  ressort_longueur_nulle:reglage(c),
  contrepoids:{masse_kg:mr,inertie_ajoutee_kg_m2:mr*(P.contrepoids_rayon_mm/1000)**2},
  inertie_A_kg_m2:b.IA,
  sensibilite_masse_brut:Object.fromEntries([.5,.75,1].map(part=>[part,res(c,Kc,part)]))};}
const K=c=>meilleur(c).K,K200=K(200);
const pannes={ /* couple à retenir (N.m), hors énergie */
 'équilibrage réglé, brut 200':res(200,K200),
 'équilibrage absent, brut 200':solutions[200].aucun_Nm,
 'un des deux demi-ressorts rompu, brut 200':res(200,K200/2),
 'réglage 200 resté avec le brut de 50':res(50,K200),
 'réglage 50 resté avec le brut de 200':res(200,K(50)),
 'vérin r6 absent, brut 200':solutions[200].aucun_Nm,
 'vérin r6 réglé 200 avec le brut de 50':verin.bruts[50].avec_le_reglage_200_Nm};
/* chute libre sans aucune retenue, de 0 vers la butée à 115°, brut 200 sans équilibrage */
let W=0;for(let a=0;a<115;a++)W+=Math.abs(g(200,a+.5))*rad(1);
const I=solutions[200].inertie_A_kg_m2;
const F_Z=P.masse_Z_kg*9.81;
const out={statut:'CALCUL sur masses supposées ; frottement de poulie supposé '+Z.frottement_part*100+' %',raideur_ressort_N_par_mm:raideur,solutions,pannes,
 retenue_A:{ /* TOUS les cas de panne, mauvais réglage compris : le frein est dimensionné sur le pire */
  couple_max_Nm:Math.max(...Object.values(pannes)),frein_exige_facteur_2_Nm:2*Math.max(...Object.values(pannes)),
  si_le_mauvais_reglage_etait_rendu_impossible_Nm:2*Math.max(pannes['équilibrage réglé, brut 200'],pannes['un des deux demi-ressorts rompu, brut 200'],solutions[200].aucun_Nm),
  chute_libre_115deg:{energie_J:W,vitesse_rad_s:Math.sqrt(2*W/I)},
  pion_a_trous_tous_les_15_deg:{saut_max_deg:15,energie_J:solutions[200].aucun_Nm*rad(15),couple_de_choc_pour_30_kNm_rad_Nm:Math.sqrt(2*solutions[200].aucun_Nm*rad(15)*30000)}},
 retenue_Z:{masse_kg:P.masse_Z_kg,poids_N:F_Z,deux_ressorts_force_constante_N:2*50,si_un_seul_reste_N:50-F_Z,
  conclusion:'un ressort seul ne retient pas : écrou de sécurité sous l’écrou de la vis Z ET frein sur la vis (pas seulement sur le moteur)'},
 empreinte:require('node:child_process').execFileSync('python3',['-c','import verif;print(verif.empreinte("equilibrage"))'],{cwd:__dirname}).toString().trim()};
fs.writeFileSync(path.join(__dirname,'resultats/equilibrage.json'),JSON.stringify(out,null,1)+'\n');
console.log(JSON.stringify(out,(k,v)=>typeof v==='number'?+v.toFixed(2):v));
