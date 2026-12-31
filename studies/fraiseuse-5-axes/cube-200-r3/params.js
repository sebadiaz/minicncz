/* SPDX-License-Identifier: GPL-3.0-only
   Paramètres centralisés, révision 3. Quatre familles séparées : DATA (constructeur), GEOM (dessin),
   HYP (hypothèses) ; les résultats calculés sont dans resultats/. Unités : mm, N, N·m, kg, degrés. */
const SRC={
 thk:'valeurs transmises par le mainteneur (catalogue THK 513K, p. 24) ; PDF non relu : le site répond 503',
 skfSP:'valeurs transmises par le mainteneur (catalogue SKF Super-precision, p. 220) ; PDF non relu',
 skfRB:'catalogue SKF « Rolling bearings » fourni en PDF par le mainteneur ; lu',
 gatesMan:'valeurs transmises par le mainteneur (manuel Gates Light Power and Precision, p. 42-43) ; PDF non relu',
 gatesCat:'catalogue Gates 20211 (2020), https://docs.rs-online.com/7951/A700000007254824.pdf ; lu',
 so:'fiche StepperOnline lue le 31-12-2026'};
const DATA={
 rb8016:{ref:'THK RB 8016',d:80,D:120,B:16,dp:98,C:30100,C0:42100,masse:.7,r:.6,epaulements:[[88,110],[91,111]],src:SRC.thk},
 p7008:{ref:'SKF 7008 ACD/P4ADBA (paire dos à dos)',d:40,D:68,B:30,angle:25,C:27600,C0:20800,src:SRC.skfSP},
 r6008:{ref:'SKF 6008',d:40,D:68,B:15,C:17800,C0:11000,src:SRC.skfRB},
 r6004:{ref:'SKF 6004',d:20,D:42,B:12,C:9950,C0:5000,src:SRC.skfRB},
 kmt8:{ref:'SKF KMT 8',filetage:'M40×1,5',D:65,B:22,masse:.3,src:SRC.skfRB},
 poulie:{ // Gates PCGT, profil 5MGT ; dp et alésages lus. Flasques et moyeux NON cotés au catalogue.
  P112_25:{ref:'PCGT 5M 112S 25',z:112,dp:178.26,larg:25,alesage:'douille 2012, 12,7 à 53,975',masse:2.74,mat:'fonte GS'},
  P26_25:{ref:'PCGT 5M 26S 25 PB',z:26,dp:41.38,larg:25,alesage:'à aléser, 9,5 à 17,46 : trop petit pour Ø20',masse:.35,mat:'acier'},
  P90_15:{ref:'PCGT 5M 90S 15',z:90,dp:143.24,larg:15,alesage:'douille 1610, 12,7 à 42,86',masse:1.9,mat:'fonte GS'},
  P18_15:{ref:'PCGT 5M 18S 15 PB',z:18,dp:28.66,larg:15,alesage:'à aléser, 6,35 à 9,5',masse:.11,mat:'acier'},
  P112_15:{ref:'PCGT 5M 112S 15',z:112,dp:178.26,larg:15,alesage:'douille 2012, 12,7 à 53,975',masse:2.35,mat:'fonte GS'},
  src:SRC.gatesCat},
 courroie:{A1:{ref:'Gates PowerGrip GT3 600-5MGT, 15 mm',L:600,larg:15},A2:{ref:'Gates PowerGrip GT3 850-5MGT, 25 mm',L:850,larg:25},C:{ref:'Gates PowerGrip GT3 625-5MGT, 15 mm',L:625,larg:15},src:SRC.gatesCat},
 // Couples Gates HTD 5M, largeur 9 mm, N·m sur la petite poulie. Appliqués au GT3, plus capable selon Gates : À CONFIRMER.
 htd5m:{rpm:[100,500,1000,3000],dents:{14:[2.1,1.7,1.5,1.1],16:[2.5,2,1.7,1.3],20:[3.3,2.6,2.2,1.7],24:[4.2,3.3,2.8,2.1],28:[5.1,4,3.4,2.5],32:[6.1,4.8,4,2.9],40:[8.3,6.4,5.3,3.8]},
  largeur:{9:1,15:1.89,25:3.38},src:SRC.gatesMan},
 moteur:{A:{ref:'StepperOnline 23HS30-2804S',T:1.9,L:76.5,arbre:8,prix_usd:18.26},C:{ref:'StepperOnline 23HS30-2804S',T:1.9,L:76.5,arbre:8,prix_usd:18.26},
  Z:{ref:'StepperOnline 23HS22-2804D-B200',T:1.26,L:88,frein:2,prix_usd:50.7},src:SRC.so}};
const GEOM={pivotZ:330,recul:80,
 // dentures : [menante, menée] ; identiques au dessin
 A1:[18,90],A2:[26,112],C:[18,112],
 J:[null,150],            // axe relais (y,z) ; y déduit de l'entraxe A2

 // plans des poulies et des roulements relais le long de x
 X:{sortie:294,entree:222,r1:248.5,r2:271,palierA:230,freinA:-276},
 reglage:6};              // course de tension, ± mm
const HYP={etaEtage:.92,       // rendement par étage de courroie
 effortSimultane:50,effortIndexe:100,rayonCoin:.173,rayonC:.141,accA:3.5,accC:1.8,
 Ks:2,                  // facteur de service pas à pas avec inversions (non lu chez Gates)
 KL:1,                  // facteur de longueur des courroies GT3 (non lu)
 EAsurLargeur:[2000,5000,8000],   // N par mm de largeur : raideur de courroie, FOURCHETTE (non lue)
 jeuCourroie:.1,        // mm au primitif, à l'inversion (non lu)
 rpmA:10,rpmC:20};
/* entraxe exact d'une courroie ouverte de longueur L */
function longueur(E,z1,z2,pas=5){const R=Math.max(z1,z2)*pas/Math.PI/2,r=Math.min(z1,z2)*pas/Math.PI/2;return 2*Math.sqrt(E*E-(R-r)**2)+Math.PI*(R+r)+2*(R-r)*Math.asin((R-r)/E);}
function entraxe(L,z1,z2,pas=5){let lo=Math.abs(z2-z1)*pas/Math.PI/2+1,hi=2000;for(let i=0;i<80;i++){const m=(lo+hi)/2;if(longueur(m,z1,z2,pas)<L)lo=m;else hi=m;}return (lo+hi)/2;}
const E={A1:entraxe(600,...GEOM.A1),A2:entraxe(850,...GEOM.A2),C:entraxe(625,...GEOM.C)};
GEOM.J[0]=Math.sqrt(E.A2**2-(GEOM.pivotZ-GEOM.J[1])**2);
const MOT=[GEOM.J[0]+E.A1,GEOM.J[1]];
if(typeof module!=='undefined')module.exports={SRC,DATA,GEOM,HYP,E,MOT,longueur,entraxe};
