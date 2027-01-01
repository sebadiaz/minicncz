/* SPDX-License-Identifier: GPL-3.0-only
   Solutions d'équilibrage de A comparées sur le brut de 200 (plus lourd). node calc/alternatives.js */
const fs=require('node:fs'),path=require('node:path'),PR=require('../params'),E=require('./equilibrage'),MA=require('./masses'),M=require('../model');
const arr=(v,n=1)=>+v.toFixed(n),ANGLES=Array.from({length:45},(_,i)=>-110+5*i),g=ANGLES.map(a=>E.gravite(200,a)),max=l=>Math.max(...l.map(Math.abs));
const I0=MA.berceau(M.home,M.brut(200)).IA;
function calcul(){
 const eq=E.calcul();
 /* contrepoids sous l'axe au rayon r : annule la loi en sinus */
 const pente=g[ANGLES.indexOf(45)]/Math.sin(Math.PI/4),r=.10,m=Math.abs(pente)/(9.81*r);
 /* ressort de torsion linéaire : meilleure raideur au sens du pire angle */
 let kt=0,pire=1e9;for(let k=0;k<=40;k+=.1){const v=max(ANGLES.map((a,i)=>g[i]-Math.sign(pente)*k*a*Math.PI/180));if(v<pire){pire=v;kt=k;}}
 const L=[
  {solution:'aucun équilibrage',couple_restant_Nm:arr(max(g)),inertie_ajoutee_kg_m2:0,reglage_par_brut:'sans objet',remarque:'tout le couple tord le réducteur'},
  {solution:'contrepoids à 100 mm sous l’axe',couple_restant_Nm:arr(max(ANGLES.map((a,i)=>g[i]-pente*Math.sin(a*Math.PI/180)))),masse_ajoutee_kg:arr(m),inertie_ajoutee_kg_m2:arr(m*r*r,2),
   reglage_par_brut:'masses à ajouter ou retirer',remarque:'exact et sans énergie, mais masse et volume qui ne tiennent pas sous le berceau'},
  {solution:'ressort de torsion linéaire',couple_restant_Nm:arr(pire),raideur_Nm_rad:arr(kt),inertie_ajoutee_kg_m2:0,reglage_par_brut:'ressort à changer',remarque:'loi linéaire contre loi en sinus ; ressort sur mesure'},
  {solution:'vérin à gaz en compression (retenu)',couple_restant_Nm:eq.bruts[200].residuel_max_Nm,force_N:eq.bruts[200].force_N,inertie_ajoutee_kg_m2:0,
   reglage_par_brut:'posé pour 200, retiré pour 50 et 100',remarque:'référence commerciale non vérifiée ; frottement ; oubli de réglage dangereux'},
  {solution:'moteur plus gros, sans équilibrage',couple_restant_Nm:arr(max(g)),inertie_ajoutee_kg_m2:0,reglage_par_brut:'sans objet',remarque:'ne réduit ni la torsion ni la chute hors énergie : écarté'}];
 return {statut:'CALCUL',inertie_A_brut_200_kg_m2:arr(I0,2),solutions:L};}
if(require.main===module){const r=calcul();fs.writeFileSync(path.join(__dirname,'../resultats/alternatives.json'),JSON.stringify(r,null,1)+'\n');console.log(r.solutions);}
