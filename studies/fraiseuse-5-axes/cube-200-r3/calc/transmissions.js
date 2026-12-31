/* SPDX-License-Identifier: GPL-3.0-only
   Transmissions A et C : géométrie, couples, capacité Gates, tensions, efforts, élasticité, équilibrage.
   node calc/transmissions.js  ->  resultats/transmissions.json */
const fs=require('node:fs'),path=require('node:path'),M=require('../model'),PR=require('../params'),MA=require('./masses');
const {GEOM:G,HYP:h,DATA:D,E}=PR,PI=Math.PI,dp=z=>z*5/PI,deg=r=>r*180/PI,arr=(v,n=3)=>+v.toFixed(n);
function interp(xs,ys,x){if(x<=xs[0])return ys[0];for(let i=1;i<xs.length;i++)if(x<=xs[i])return ys[i-1]+(ys[i]-ys[i-1])*(x-xs[i-1])/(xs[i]-xs[i-1]);return null;}
/* capacité catalogue ; hors tableau : pas d'extrapolation (null). Sous 14 dents ou 100 tr/min : valeur du bord. */
function catalogue(z,rpm){const t=D.htd5m,zs=Object.keys(t.dents).map(Number);if(z>zs.at(-1)||rpm>t.rpm.at(-1))return null;
 return interp(zs,zs.map(k=>interp(t.rpm,t.dents[k],rpm)),z);}
function etage(nom,z1,z2,rpm1,Tmoteur){
 const d1=dp(z1),d2=dp(z2),Ec=E[nom],c=D.courroie[nom],R=d2/2,r=d1/2,beta=Math.asin((R-r)/Ec),enroul=PI-2*beta;
 const prise=z1*enroul/(2*PI),ent=Math.floor(prise+1e-9),Kp=ent>=6?1:ent===5?.8:ent===4?.6:ent===3?.4:0;   // facteur de dents en prise : usage Gates, non relu
 const T0cat=catalogue(z1,rpm1),Tcorr=T0cat===null?null:T0cat*D.htd5m.largeur[c.larg]*h.KL*Kp;
 const Te=Tmoteur/(r/1000),T0=.6*Te,tendu=T0+Te/2,mou=T0-Te/2;
 const radial=Math.sqrt(tendu**2+mou**2+2*tendu*mou*Math.cos(2*beta));
 return {nom,courroie:c.ref,dents:[z1,z2],rapport:arr(z2/z1),dp_mm:[arr(d1,2),arr(d2,2)],entraxe_mm:arr(Ec,2),longueur_verifiee_mm:arr(PR.longueur(Ec,z1,z2),2),
  enroulement_petite_deg:arr(deg(enroul),1),dents_en_prise:arr(prise,1),K_prise:Kp,tr_min_petite:arr(rpm1,0),vitesse_courroie_m_s:arr(PI*d1/1000*rpm1/60,3),
  couple_catalogue_9mm_Nm:T0cat&&arr(T0cat,2),couple_corrige_Nm:Tcorr&&arr(Tcorr,2),couple_applique_max_Nm:arr(Tmoteur,2),marge_saut_de_dents:Tcorr&&arr(Tcorr/Tmoteur,2),
  pretension_par_brin_N:arr(T0,0),brin_tendu_N:arr(tendu,0),brin_mou_N:arr(mou,0),effort_radial_arbre_N:arr(radial,0),
  portee_libre_mm:arr(Math.sqrt(Ec*Ec-(R-r)**2),1)};}
/* raideur angulaire à la poulie menée (N·m/rad) : deux brins en parallèle */
const raideur=(nom,z2,EA)=>{const e=etage_geo(nom);return 2*EA*D.courroie[nom].larg/(e.portee/1000)*(dp(z2)/2000)**2;};
const etage_geo=nom=>{const [a,b]=G[nom];return {portee:Math.sqrt(E[nom]**2-((dp(b)-dp(a))/2)**2)};};
function calcul(){
 const [a1,a2]=G.A1,[b1,b2]=G.A2,[c1,c2]=G.C,r1=a2/a1,r2=b2/b1,RA=r1*r2,RC=c2/c1,eta=h.etaEtage;
 const Ma=D.moteur.A.T,Mc=D.moteur.C.T,maxA=Ma*RA*eta**2,maxC=Mc*RC*eta;
 /* équilibrage : vérin à gaz à traction (force constante), maneton rm, ancrage d sous l'axe ; F choisie sur les couples du modèle */
 const rm=.08,d=.25,len=A=>Math.sqrt(rm*rm+d*d+2*rm*d*Math.cos(A*PI/180)),bras=A=>rm*d*Math.sin(A*PI/180)/len(A);
 const angles=Array.from({length:221},(_,i)=>i-110),grav=angles.map(a=>MA.couple(a));
 const signe=Math.sign(grav[200]*bras(90))>0?-1:1;
 let F=0,res=1e9;for(let f=200;f<=900;f+=5){const e=Math.max(...angles.map((a,i)=>Math.abs(grav[i]+signe*f*bras(a))));if(e<res){res=e;F=f;}}
 const coupeA=h.effortSimultane*h.rayonCoin,serviceA=res+coupeA+h.accA,serviceC=h.effortSimultane*h.rayonC+h.accC;
 const rpmRel=h.rpmA*r2,rpmMA=rpmRel*r1,rpmMC=h.rpmC*RC;
 const etages=[etage('A1',a1,a2,rpmMA,Ma),etage('A2',b1,b2,rpmRel,maxA/r2/eta),etage('C',c1,c2,rpmMC,Mc)];
 /* élasticité, jeu, inertie */
 const b=MA.berceau(M.home),rotor=4.8e-5;           // inertie rotor NEMA23 76 mm, kg·m² : hypothèse
 const jA=h.jeuCourroie/(dp(b2)/2)+h.jeuCourroie/(dp(a2)/2)/r2,jC=h.jeuCourroie/(dp(c2)/2);
 const elasticite=h.EAsurLargeur.map(EA=>{const kA=1/(1/raideur('A2',b2,EA)+1/(raideur('A1',a2,EA)*r2*r2)),kC=raideur('C',c2,EA);
  return {EA_N_par_mm_largeur:EA,A_Nm_rad:arr(kA,0),C_Nm_rad:arr(kC,0),
   erreur_A_coin_um:arr(coupeA/kA*h.rayonCoin*1e6,0),erreur_C_coin_um:arr(h.effortSimultane*h.rayonC/kC*h.rayonC*1e6,0)};});
 const J=(o)=>{const p=D.poulie[o];return p.masse*(p.dp/2000)**2/2;};
 const inertieA=rotor+J('P18_15')+(J('P90_15')+J('P26_25'))/r1**2+(b.IA+J('P112_25'))/RA**2,inertieC=rotor+J('P18_15')+b.IC/RC**2;
 return {
  A:{reduction:arr(RA,3),etages:[r1,arr(r2,3)],rendement:arr(eta**2,3),couple_moteur_Nm:Ma,couple_max_sortie_Nm:arr(maxA,1),
   gravite_max_Nm:arr(Math.max(...grav.map(Math.abs)),1),service_Nm:arr(serviceA,1),part_du_couple_max:arr(serviceA/maxA,2),
   acceleration_disponible_Nm:h.accA,inertie_berceau_kg_m2:arr(b.IA,3),inertie_ramenee_moteur_kg_m2:+inertieA.toExponential(2),part_charge_sur_rotor:arr((inertieA-rotor)/rotor,2),
   jeu_inversion_rad:arr(jA,5),jeu_au_coin_um:arr(jA*h.rayonCoin*1e6,0)},
  C:{reduction:arr(RC,3),rendement:eta,couple_moteur_Nm:Mc,couple_max_sortie_Nm:arr(maxC,1),service_Nm:arr(serviceC,1),part_du_couple_max:arr(serviceC/maxC,2),
   coupe_indexee_Nm:arr(h.effortIndexe*h.rayonC,1),inertie_plateau_et_piece_kg_m2:arr(b.IC,3),inertie_ramenee_moteur_kg_m2:+inertieC.toExponential(2),
   jeu_inversion_rad:arr(jC,5),jeu_au_coin_um:arr(jC*h.rayonC*1e6,0)},
  equilibrage:{force_N:F,couple_residuel_max_Nm:arr(res,1),gravite_compensee_pct:arr(100*(1-res/Math.max(...grav.map(Math.abs))),0),
   course_mm:arr(1000*(len(0)-len(110)),0),longueur_A0_mm:arr(1000*len(0),0),sens:signe,reference:null},
  masses:{berceau_et_piece_kg:arr(b.masse,1),cg_mm:b.cg.map(v=>arr(v,1))},
  etages,elasticite,
  comparaison_16_pour_1:{note:'15/90 puis 30/80 : entraxes compatibles avec 600-5M/740-5M, mais ce n’était PAS le dessin du commit 87d6754 (36:1)',
   reduction:16,couple_max_sortie_Nm:arr(Ma*16*eta**2,1),part_du_couple_max:arr(serviceA/(Ma*16*eta**2),2)}};
}
module.exports={calcul,catalogue,etage};
if(require.main===module){const r=calcul();fs.writeFileSync(path.join(__dirname,'../resultats/transmissions.json'),JSON.stringify(r,null,1)+'\n');console.log(JSON.stringify(r));}
