/* SPDX-License-Identifier: GPL-3.0-only
   Efforts transmis, tenue en 3+2 et hors énergie, assemblages boulonnés. Tout est calcul sur hypothèses.
   node calc/efforts.js -> resultats/efforts.json */
const fs=require('node:fs'),path=require('node:path'),M=require('../model'),PR=require('../params'),E=require('./equilibrage');
const h=PR.HYP,arr=(v,n=1)=>+v.toFixed(n),TAILLES=[50,100,200],F_ETUDE=[10,20,50,100];
const EXIGE={frein_secours_Nm:12,marge_min:2},PISTE_FREIN_Nm=16,FRICTION_C={effort_N:2000,rayon_m:.1};
/* serrage supposé de chaque assemblage : k_n = raideur de contact par unité d'aire (N/mm3), HYPOTHÈSE non vérifiée */
const KN=1e4,PRECHARGE={M6:7000,M8:13000,M5:5000};
const disque=(D,d)=>Math.PI*(D**4-d**4)/64,rect=(b,t)=>b*t**3/12;
function assemblages(){const p=M.brut(200),bras=(p.pivotZ+p.fixtureTop+100)/1000;   // coin haut du brut au-dessus du banc, m
 const L=[['brut / palette',rect(130,130),[4,'M8'],.08,130],['palette / plateau',rect(130,130),[4,'M6'],.095,110],
  ['plateau / réducteur C',disque(100,50),[8,'M5'],.12,80],['réducteur C / pont',disque(142,60),[8,'M6'],.15,115],
  ['pont + ailes + fond / joue',2.1e6,[6,'M6'],.26,50],['joue gauche / moyeu / disque',disque(90,40),[4,'M6'],.27,65],
  ['joue droite / sortie réducteur A',disque(100,50),[8,'M5'],.27,80],['stator A / palier droit',disque(142,80),[8,'M6'],.27,120],
  ['palier / semelle / banc (gauche)',rect(132,40),[4,'M8'],bras,100],['palier / semelle / banc (droite)',rect(190,130),[4,'M8'],bras,100]];
 return L.map(([nom,I,[n,vis],levier_m,entraxe])=>{const k=KN*I,parEffort=F_ETUDE.map(F=>{const Mo=F*levier_m*1000;return [F,{rotation_um_au_coin:arr(Mo/k*bras*1e6,2),
   traction_vis_N:Math.round(Mo/entraxe/(n/2)),marge_decollement:arr(PRECHARGE[vis]/(Mo/entraxe/(n/2)),0)}];});
  return {nom,vis:n+' x '+vis,raideur_Nm_rad:Math.round(k/1000),efforts:Object.fromEntries(parEffort)};});}
function calcul(){
 const eq=E.calcul(),bruts={};
 for(const c of TAILLES){const p=M.brut(c),zc=p.fixtureTop+c,rA=Math.hypot(zc,c/2*Math.SQRT2)/1000,rC=c/2*Math.SQRT2/1000,res=eq.bruts[c].residuel_max_Nm;
  const bride=2*h.frottement*h.effortVisEtrier_N*.1372;        // étrier flottant, vis axiale : deux patins
  bruts[c]={bras_A_max_mm:arr(rA*1000,0),couple_A_Nm:Object.fromEntries(F_ETUDE.map(F=>[F,arr(F*rA+res)])),couple_C_Nm:Object.fromEntries(F_ETUDE.map(F=>[F,arr(F*rC)])),
   serrage_A_friction_Nm:arr(bride),marge_serrage_A_a_100N:arr(bride/(100*rA+res)),
   hors_energie:{couple_a_retenir_Nm:res,frein_moteur_a_travers_reducteur_Nm:2*PR.DATA.reducteur.rapport,frein_secours_exige_Nm:EXIGE.frein_secours_Nm,
    marge_frein_secours:arr(EXIGE.frein_secours_Nm/Math.max(res,.1)),sans_aucun_frein:'le plateau bouge : réversibilité du réducteur non mesurée'},
   verin:{force_N:eq.bruts[c].force_N,oublie_au_reglage_200_Nm:eq.bruts[c].avec_le_reglage_200_Nm}};}
 /* banc : effort horizontal au coin le plus haut, repris par les deux paliers distants de 457,5 mm */
 const H=(PR.GEOM.pivotZ+M.P.fixtureTop+200)/1000,banc=Object.fromEntries(F_ETUDE.map(F=>[F,{moment_au_banc_Nm:arr(F*H),
   reaction_verticale_par_palier_N:Math.round(F*H/.4575),effort_horizontal_par_palier_N:Math.round(F/2)}]));
 const sv=Math.max(...[-110,-90,-45,0,45,90,110].map(a=>Math.abs(E.gravite(200,a)))),cC=h.frottement*FRICTION_C.effort_N*FRICTION_C.rayon_m;
 return {statut:'CALCUL sur HYPOTHÈSES (frottement, serrage, raideur de contact) ; aucune mesure',exigences:EXIGE,
  brut_200_sans_verin:{couple_Nm:arr(sv),frein_piste_Nm:PISTE_FREIN_Nm,tenu_par_le_frein_secours_seul:PISTE_FREIN_Nm>sv,tenu_par_le_frein_moteur_si_la_chaine_est_intacte:2*PR.DATA.reducteur.rapport>sv},
  bride_C:{couple_friction_Nm:arr(cC),couple_a_100N_Nm:bruts[200].couple_C_Nm[100],marge:arr(cC/bruts[200].couple_C_Nm[100]),effort_radial_sur_reducteur_N:FRICTION_C.effort_N,note:'capacité radiale du réducteur non vérifiée'},hypothese_raideur_contact_N_mm3:KN,
  bruts,banc,verin_charge_sur_arbre:{effort_max_N:eq.bruts[200].force_N*(1+h.verinProgressivite),
   note:'porte-à-faux d’environ 93 mm au-delà du roulement gauche : flèche locale de quelques µm, non incluse dans la pesanteur'},
  assemblages:assemblages()};}
module.exports={calcul,EXIGE};
if(require.main===module){const r=calcul();r.empreinte=require('../verif').empreinte();fs.writeFileSync(path.join(__dirname,'../resultats/efforts.json'),JSON.stringify(r,null,1)+'\n');console.log(JSON.stringify(r.bruts),r.assemblages.map(a=>[a.nom,a.efforts[100].rotation_um_au_coin,a.efforts[100].marge_decollement]));}
