/* SPDX-License-Identifier: GPL-3.0-only
   Budget d'erreur au coin du brut et raideurs angulaires requises. Toutes les contributions hors structure sont
   des HYPOTHÈSES d'ordre de grandeur, à remplacer par des mesures.  node calc/precision.js */
const fs=require('node:fs'),path=require('node:path'),PR=require('../params');
const R=n=>JSON.parse(fs.readFileSync(path.join(__dirname,'../resultats',n),'utf8'));
const TR=R('transmissions.json'),ST=R('structure.json'),h=PR.HYP,arr=(v,n=0)=>+v.toFixed(n);
const pas=(red,r)=>0.09/red*Math.PI/180*r*1e6;                       // ±5 % d'un pas de 1,8° moteur, µm au rayon r (m)
const JA=TR.A.jeu_au_coin_um,JC=TR.C.jeu_au_coin_um;
/* indexé : serré après approche toujours dans le même sens (25 % du jeu reste) ; continu : le jeu revient à chaque inversion d'effort, codeur ou non */
const JEU={'indexé (freiné)':.25,'5 axes continu':1};
const CAS={
 dessine_boucle_ouverte:{texte:'dessin actuel, moteurs pas à pas sans codeur en sortie',termes:{
  'erreur de pas A':arr(pas(TR.A.reduction,h.rayonCoin)),'erreur de pas C':arr(pas(TR.C.reduction,h.rayonC)),
  'vis X, Y, Z : jeu (classe C7 non préchargée)':35,'vis : erreur de pas C7 sur 200 mm':35,'équerrage et alignement après réglage':30,
  'dilatation (2 K)':18,'faux-rond broche et fraise':10,'roulements A et C':5}},
 ameliore:{texte:'codeurs absolus sur A et C, vis préchargées, géométrie mesurée et compensée (NON dessiné, NON chiffré en références)',termes:{
  'codeur A (±0,002°)':arr(.002*Math.PI/180*h.rayonCoin*1e6),'codeur C (±0,002°)':arr(.002*Math.PI/180*h.rayonC*1e6),
  'vis préchargées':5,'pas de vis compensé':8,'équerrage mesuré et compensé':10,'dilatation (1 K)':9,'faux-rond broche et fraise':8,'roulements A et C':5}}};
const rss=t=>Math.sqrt(Object.values(t).reduce((s,v)=>s+v*v,0));
function calcul(){
 const scen=[];
 for(const [cas,c] of Object.entries(CAS))for(const [mode,cle] of [['indexé (freiné)','indexe_freine'],['5 axes continu','continu_courroies']])
  for(const F of [10,20,50]){const d=ST[cle].nominal.deplacement_um[F],k=JEU[mode],g=rss({...c.termes,'jeu A':k*JA,'jeu C':k*JC});scen.push({cas,mode,effort_N:F,flexion_um:d,geometrie_um_rss:arr(g),total_um:arr(d+g)});}
 const cibles=[100,50,20,10].map(c=>({cible_um:c,atteint:scen.filter(s=>s.total_um<=c).map(s=>s.cas+' / '+s.mode+' / '+s.effort_N+' N'),
  /* moitié de la cible réservée à l'axe A sous 50 N au coin */
  raideur_A_requise_Nm_rad:arr(h.effortSimultane*h.rayonCoin/(c/2*1e-6/h.rayonCoin)),erreur_angulaire_admise_deg:+(c*1e-6/.15*180/Math.PI).toFixed(4),
  effort_max_N_indexe_nominal:arr(c/ST.indexe_freine.nominal.um_par_N,1),effort_max_N_continu_nominal:arr(c/ST.continu_courroies.nominal.um_par_N,1)}));
 return {note:'erreur linéaire = rayon × angle (rad) ; 0,01° à 150 mm = 26,2 µm. Flexion ajoutée linéairement à la somme quadratique du reste.',cas:CAS,scenarios:scen,cibles};
}
module.exports={calcul};
if(require.main===module){const r=calcul();fs.writeFileSync(path.join(__dirname,'../resultats/precision.json'),JSON.stringify(r,null,1)+'\n');console.log(JSON.stringify(r.cibles),JSON.stringify(r.scenarios));}
