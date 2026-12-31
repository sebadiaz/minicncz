/* SPDX-License-Identifier: GPL-3.0-only
   Réducteurs harmoniques A et C : couples à la vitesse réelle, raideur, mouvement perdu, frein, équilibrage, coût.
   Comparaison des solutions. node calc/transmissions.js -> resultats/transmissions.json */
const fs=require('node:fs'),path=require('node:path'),M=require('../model'),PR=require('../params'),MA=require('./masses');
const {DATA:D,HYP:h}=PR,arr=(v,n=2)=>+v.toFixed(n),PI=Math.PI,am=a=>a/60*PI/180;
/* vérin à gaz à traction : force constante choisie sur les couples du modèle */
function equilibrage(){const rm=.08,d=.25,len=A=>Math.sqrt(rm*rm+d*d+2*rm*d*Math.cos(A*PI/180)),bras=A=>rm*d*Math.sin(A*PI/180)/len(A);
 const angles=Array.from({length:221},(_,i)=>i-110),grav=angles.map(a=>MA.couple(a)),signe=Math.sign(grav[200]*bras(90))>0?-1:1;
 let F=0,res=1e9;for(let f=0;f<=900;f+=5){const e=Math.max(...angles.map((a,i)=>Math.abs(grav[i]+signe*f*bras(a))));if(e<res){res=e;F=f;}}
 return {force_N:F,sens:signe,gravite_max_Nm:arr(Math.max(...grav.map(Math.abs)),1),residuel_max_Nm:arr(res,1),reference:null};}
function axe(nom,rpm,service,rayon,serrage){
 const m=D.moteur[nom],T=h.couple_moteur_1000_tr_min[nom],R=D.reducteur,sortie=Math.min(T*R.rapport*h.rendement,R.nominal);
 const k=h.deratageK*D.csf32.K1,um=x=>arr(x*rayon*1e6,0);
 return {moteur:m.ref,reducteur:R.ref,rapport:R.rapport,tr_min_sortie:rpm,tr_min_moteur:rpm*R.rapport,couple_moteur_a_cette_vitesse_Nm:T,
  couple_disponible_Nm:arr(sortie,1),couple_maximal_moteur_decrochage_Nm:arr(m.T*R.rapport*h.rendement,0),
  service_Nm:arr(service,1),part_du_disponible:arr(service/sortie,2),capacite_momentanee_sur_couple_max:arr(R.momentane/(m.T*R.rapport),2),
  raideur_Nm_rad:k,mouvement_perdu_um:um(am(h.hysteresis_arcmin)),jeu_annonce_um:um(am(R.jeu_arcsec/60)),
  flexion_reducteur_50N_um:um(h.effortSimultane*rayon/k),serrage_Nm_rad:serrage,flexion_serrage_50N_um:um(h.effortSimultane*rayon/serrage)};}
function calcul(){
 const eq=equilibrage(),b=MA.berceau(M.home),coupeA=h.effortSimultane*h.rayonCoin,coupeC=h.effortSimultane*h.rayonC;
 const A=axe('A',h.rpmA,eq.residuel_max_Nm+coupeA+h.accA,h.rayonCoin,h.serrageA_Nm_rad),C=axe('C',h.rpmC,coupeC+h.accC,h.rayonC,h.serrageC_Nm_rad);
 A.sans_verin={service_Nm:arr(eq.gravite_max_Nm+coupeA+h.accA,1),part_du_disponible:arr((eq.gravite_max_Nm+coupeA+h.accA)/A.couple_disponible_Nm,2)};
 A.frein_hors_energie={couple_tenu_Nm:2*D.reducteur.rapport,gravite_max_Nm:eq.gravite_max_Nm,note:'frein du moteur (2 N·m) à travers le réducteur ; réversibilité non mesurée'};
 /* solutions comparées, mêmes rayon et effort ; "n.d." = valeur non publiée dans les sources lues */
 const comparaison=[
  ['courroies r3 (A 21,5 ; C 6,2)','0,25 mm calculé au coin (A)','3 100 à 12 600 (calcul sur raideur de courroie supposée)','34,6 (A)','quatre poulies, trois tendeurs','≈ 200 € (non devisé)','aucune usinée'],
  ['harmonique HHT 32-100','jeu ≤ 20″ annoncé ; hystérésis supposée 1′','n.d. ; 33 000 supposé (0,5 × CSF-32)','137 nominal, 647 momentané','Ø142 × 42','315,60 USD lu, indisponible à la lecture','bride à percer'],
  ['harmonique Harmonic Drive CSF-32','quelques secondes ; hystérésis ≈ 1′ (mémoire)','67 000 (extrait)','137','Ø142, 3,2 kg','prix non trouvé (ordre 1 500 €, mémoire)','bride à percer'],
  ['harmonique HHT 25-100','idem 32','n.d. ; 15 500 supposé','67','Ø110 × 34','268,84 USD lu','bride à percer'],
  ['cycloïdal pour pas à pas','n.d.','n.d.','n.d.','n.d.','non trouvé','—'],
  ['planétaire faible jeu','15 à 45′ (lu) : 0,75 mm et plus','n.d.','—','NEMA 23','≈ 47 USD (lu)','—'],
  ['vis sans fin NMRV 30','jeu non publié (souvent 20 à 60′, mémoire)','n.d.','17 admissible (lu)','compact','faible','—'],
  ['plateau creux 18:1','3′ (lu) : 0,15 mm','n.d.','20 (lu) : insuffisant','Ø130','168,32 USD (lu)','—']]
  .map(([solution,jeu,raideur,couple,encombrement,cout,fabrication])=>({solution,jeu,raideur_Nm_rad:raideur,couple_Nm:couple,encombrement,cout,fabrication}));
 return {A,C,equilibrage:eq,masses:{berceau_et_piece_kg:arr(b.masse,1),berceau_hors_brut_kg:arr(b.masse-b.items.find(i=>i.id==='brut témoin').m,1),
   inertie_A_kg_m2:arr(b.IA,3),inertie_C_kg_m2:arr(b.IC,3),cg_mm:b.cg.map(v=>arr(v,1))},comparaison};
}
module.exports={calcul};
if(require.main===module){const r=calcul();fs.mkdirSync(path.join(__dirname,'../resultats'),{recursive:true});fs.writeFileSync(path.join(__dirname,'../resultats/transmissions.json'),JSON.stringify(r,null,1)+'\n');console.log(JSON.stringify({A:r.A,C:r.C,eq:r.equilibrage,m:r.masses}));}
