/* SPDX-License-Identifier: GPL-3.0-only
   RB 8016 (axe C), paire 7008 + 6008 (axe A), 6004 (relais), arbres, dilatation.
   Formules THK/SKF citées de mémoire : À CONFIRMER sur les catalogues.  node calc/roulements.js */
const fs=require('node:fs'),path=require('node:path'),M=require('../model'),PR=require('../params'),MA=require('./masses'),TR=require('./transmissions');
const {DATA:D,HYP:h,GEOM:G}=PR,g=9.81,arr=(v,n=2)=>+v.toFixed(n),norm=v=>Math.hypot(...v);
const vie10=(C,P,e)=>(C/P)**e*1e6;                        // tours
const heures=(tours,rpm)=>tours/(rpm*60);
const Fc=h.effortIndexe,fw=1.5,DIRS=[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]];
const COINS=[];for(const x of [-100,100])for(const y of [-100,100])for(const z of [-100,100])COINS.push([x,y,z]);
/* ---- axe C : efforts de tout ce qui tourne avec C, réduits au centre du roulement ---- */
function axeC(){
 const Tc=TR.calcul().etages[2].effort_radial_arbre_N,zr=-181;let pire={fs:1e9},vie={L:1e18},Mmax=0;
 for(let A=-110;A<=110;A+=5){const b=MA.berceau({...M.home,A}),n=M.apply(M.rx(A),[0,0,1]),centre=M.apply(M.rx(A),[0,0,zr]);
  const rot=b.items.filter(o=>o.g==='C');
  for(let C=0;C<360;C+=45)for(const coin of COINS)for(const dir of DIRS){
   const forces=rot.map(o=>[[0,0,-o.m*g],o.r]);forces.push([M.apply(M.rx(A),[Tc,0,0]),M.apply(M.rx(A),[0,0,-218])]);forces.push([M.mul(dir,Fc),M.apply(M.compose(M.rx(A),M.rz(C)),coin)]);
   let F=[0,0,0],Mt=[0,0,0];for(const [f,r] of forces){F=M.add(F,f);const d=M.sub(r,centre);Mt=M.add(Mt,[d[1]*f[2]-d[2]*f[1],d[2]*f[0]-d[0]*f[2],d[0]*f[1]-d[1]*f[0]].map(v=>v/1000));}
   const Fa=Math.abs(M.dot(F,n)),Fr=norm(M.sub(F,M.mul(n,M.dot(F,n)))),Mr=norm(M.sub(Mt,M.mul(n,M.dot(Mt,n))));
   const dpm=D.rb8016.dp/1000,Frm=Fr+2*Mr/dpm,P0=Frm+.44*Fa,fsv=D.rb8016.C0/P0;
   const [X,Y]=Fa/Frm<=1.5?[1,.45]:[.67,.67],Pc=X*Frm+Y*Fa,L=vie10(D.rb8016.C,fw*Pc,10/3);
   Mmax=Math.max(Mmax,Mr);
   if(fsv<pire.fs)pire={fs:fsv,A,C,coin,dir,Fr_N:arr(Fr,0),Fa_N:arr(Fa,0),M_Nm:arr(Mr,1),P0_N:arr(P0,0)};
   if(L<vie.L)vie={L,Pc_N:arr(Pc,0),A,C};}}
 return {roulement:D.rb8016.ref,effort_de_coupe_N:Fc,moment_de_renversement_max_Nm:arr(Mmax,1),pire_statique:{...pire,fs:arr(pire.fs,1)},
  duree_de_vie_h_a_20_tr_min:arr(heures(vie.L,h.rpmC),0),Pc_dimensionnant_N:vie.Pc_N,fw,
  note:'P0 = Fr + 2M/dp + 0,44 Fa ; Pc = X(Fr + 2M/dp) + Y Fa ; L = (C/(fw·Pc))^(10/3) Mtr. La charge statique n’est jamais comparée directement à un moment.'};
}
/* ---- axe A : réactions des deux paliers (statique 3D le long de x) ---- */
function axeA(){
 const T=TR.calcul(),M_=require('../model'),xR=230,xL=-230,Lp=460;
 let pireR={P0:0},pireL={P:0},Pm=[0,0],fleche=0;
 const trans=M_.transmissions(M.P),u=[0,trans.u[0],trans.u[1]],Fbelt=T.etages[1].effort_radial_arbre_N;
 const rm=80,pied=[-300,0,-250];
 for(let A=-110;A<=110;A+=5){const b=MA.berceau({...M.home,A}),pin=M.apply(M.rx(A),[-300,0,rm]),d=M.sub(pied,pin),ressort=M.mul(d,T.equilibrage.force_N/norm(d));
  for(const coin of COINS)for(const dir of DIRS)for(const s of [-1,1]){
   const forces=b.items.map(o=>[[0,0,-o.m*g],o.r]);forces.push([M.mul(dir,Fc),M.apply(M.rx(A),coin)]);
   forces.push([ressort,pin]);forces.push([M.mul(u,s>0?Fbelt:2*T.etages[1].pretension_par_brin_N),[294,0,0]]);
   let Fx=0,RR=[0,0,0],RL=[0,0,0];
   for(const [f,r] of forces){Fx+=f[0];const kR=(r[0]-xL)/Lp;                 // levier ; la force axiale décalée de l'axe crée aussi un couple
     for(const i of [1,2]){const couple=f[0]*r[i]/Lp;RR[i]-=f[i]*kR-couple;RL[i]-=f[i]*(1-kR)+couple;}}
   const FrR=norm(RR),FrL=norm(RL),Fa=Math.abs(Fx);
   const e=Fa/FrR<=.68,P=e?FrR+.92*Fa:.67*FrR+1.41*Fa,P0=FrR+.76*Fa;
   if(P0>pireR.P0)pireR={P0,P,Fr:FrR,Fa,A};if(FrL>pireL.P)pireL={P:FrL,A};}}
 const L7=vie10(D.p7008.C,pireR.P,3),L6=vie10(D.r6008.C,pireL.P,3);
 /* arbre Ø40 en porte-à-faux sous la poulie */
 const E=210000,I=Math.PI*40**4/64,a=294-230,f=Fbelt*a*a*(Lp+a)/(3*E*I),sigma=32*Fbelt*a/(Math.PI*40**3);
 return {palier_fixe:{ref:D.p7008.ref,Fr_max_N:arr(pireR.Fr,0),Fa_N:arr(pireR.Fa,0),P_N:arr(pireR.P,0),fs_statique:arr(D.p7008.C0/pireR.P0,1),duree_h_a_10_tr_min:arr(heures(L7,h.rpmA),0)},
  palier_libre:{ref:D.r6008.ref,Fr_max_N:arr(pireL.P,0),fs_statique:arr(D.r6008.C0/pireL.P,1),duree_h_a_10_tr_min:arr(heures(L6,h.rpmA),0)},
  arbre_sortie:{d_mm:40,porte_a_faux_mm:a,fleche_poulie_um:arr(f*1000,1),contrainte_flexion_MPa:arr(sigma,1)},
  dilatation:{delta_T_K:10,delta_mm:arr(23e-6*10*Lp,3),conclusion:'palier libre obligatoire côté 6008 (bague extérieure coulissante)'}};
}
/* ---- arbre relais Ø20 sur deux 6004 ---- */
function relais(){
 const T=TR.calcul(),e1=T.etages[0],e2=T.etages[1],{r1,r2,entree,sortie}=G.X,tr=M.transmissions(M.P);
 const dir1=[tr.MOT[0]-tr.J[0],tr.MOT[1]-tr.J[1]],n1=norm(dir1),F1=dir1.map(v=>v/n1*e1.effort_radial_arbre_N);
 const F2=[-tr.u[0],-tr.u[1]].map(v=>v*e2.effort_radial_arbre_N);
 const R2=[0,1].map(i=>-(F1[i]*(entree-r1)+F2[i]*(sortie-r1))/(r2-r1)),R1=[0,1].map(i=>-F1[i]-F2[i]-R2[i]);
 const P=Math.max(norm(R1),norm(R2)),E=210000,I=Math.PI*20**4/64,a=sortie-r2,L=r2-r1,F=norm(F2);
 return {roulements:D.r6004.ref,entraxe_mm:L,reactions_N:[arr(norm(R1),0),arr(norm(R2),0)],fs_statique:arr(D.r6004.C0/P,1),duree_h_a_43_tr_min:arr(heures(vie10(D.r6004.C,P,3),43),0),
  arbre:{d_mm:20,d_bout_mm:16,porte_a_faux_mm:a,fleche_poulie_um:arr(F*a*a*(L/(3*E*I)+a/(3*E*Math.PI*16**4/64))*1000,1),contrainte_flexion_MPa:arr(32*F*(sortie-276)/(Math.PI*16**3),1),contrainte_sur_portee_MPa:arr(32*F*a/(Math.PI*20**3),1)}};
}
function calcul(){return {C:axeC(),A:axeA(),relais:relais()};}
module.exports={calcul};
if(require.main===module){const r=calcul();fs.writeFileSync(path.join(__dirname,'../resultats/roulements.json'),JSON.stringify(r,null,1)+'\n');console.log(JSON.stringify(r));}
