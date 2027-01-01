/* SPDX-License-Identifier: GPL-3.0-only
   Paramètres centralisés, révision 6 (pivot bas). DATA (lu ou transmis, avec statut), GEOM (dessin), HYP (hypothèses).
   Unités : mm, N, N·m, kg, degrés. */
const SRC={
 so:'page StepperOnline lue le 31-12-2026 (rapport de recherche : sources.md)',
 csf:'Harmonic Drive CSF-2UH : extraits de recherche, page non ouverte. RÉFÉRENCE DE COMPARAISON, pas la pièce choisie'};
const DATA={
 reducteur:{ref:'StepperOnline HHT 32-100',d:142,L:42,rapport:100,nominal:137,pointe:333,momentane:647,jeu_arcsec:20,prix_usd:315.60,dispo:'« Backorder » à la lecture',src:SRC.so},
 csf32:{K1:6.7e4,K2:1.1e5,K3:1.2e5,Km:5.39e5,masse:3.2,src:SRC.csf},          // N·m/rad
 r6008:{ref:'SKF 6008',d:40,D:68,B:15,C:17800,C0:11000,src:'catalogue SKF fourni par le mainteneur'},
 moteur:{A:{ref:'StepperOnline 23HS22-2804D-B200 (frein à manque de courant 2 N·m)',T:1.26,L:88,masse:1.3,prix_usd:50.70,src:SRC.so},
  C:{ref:'StepperOnline 23HS30-2804S',T:1.9,L:76.5,masse:1.1,prix_usd:18.26,src:SRC.so+' ; prix lu en r3',
   courbe_48V:{rpm:[1000],Nm:[.60]}}}};
/* Deux architectures, mêmes pièces : d = axe A -> dessus du plateau ; joueX = demi-écartement des joues du berceau.
   A « latéraux » : paliers hors du plateau, axe juste sous lui. B « compact » : berceau et paliers SOUS le plateau,
   d imposé par le réducteur Ø142. Choix par la variable d'environnement R5_VARIANTE ou R5_D (étude des hauteurs). */
const VARIANTES={lateraux:{d:20,joueX:170.5}};
const env=typeof process!=='undefined'?process.env:{};
const VARIANTE=env.R5_VARIANTE||'lateraux';
const GEOM={...VARIANTES[VARIANTE],pivotZ:250,plateau:200,disqueR:160,verin:{bras:60,ancrage:250,des:200},recul:80,montantX:375,variante:VARIANTE,portique:{montant:[60,120],ep:4,jambes:false,traverses:2,ecartX:70,ecartZ:70,chariot:'alu',coulant:'alu',patins:1}};
if(env.R7_PORTIQUE)Object.assign(GEOM.portique,JSON.parse(env.R7_PORTIQUE));
if(env.R5_D)GEOM.d=+env.R5_D;
if(env.R5_PLATEAU)GEOM.plateau=+env.R5_PLATEAU;
const HYP={
 deratageK:.5,            // raideur HHT = 0,5 x K1 du CSF-32 : la fiche HHT n'est pas lisible
 deratageKm:.5,           // idem pour le basculement : 270 kN·m/rad
 hysteresis_arcmin:1,     // mouvement perdu d'un réducteur harmonique (ordre de grandeur de mémoire)
 rendement:.65,           // réducteur harmonique, à la vitesse d'emploi
 couple_moteur_1000_tr_min:{A:.45,C:.60},  // A : courbe du 23HS22 non lue
 serrageA_Nm_rad:5e4,serrageC_Nm_rad:5e4,  // serrages manuels du 3+2
 effortSimultane:50,
 verinProgressivite:.27,verinEtendu_mm:347,verinCourse_mm:150,verinFrottement_N:30,verinForces_N:[0,100,150,200,250,300,350,400],  // ACE GS-15-150 (fiche lue ; F1 40 à 400 N) ; frottement supposé
 rigiditeEtrier_N_mm:3e4,effortVisEtrier_N:2000,frottement:.15,                                          // étrier : raideur tangentielle et serrage supposés
 K1_csf40:1.3e5,effortIndexe:100,alphaA:3.5,alphaC:4,rpmA:10,rpmC:10};
if(typeof module!=='undefined')module.exports={SRC,DATA,GEOM,HYP,VARIANTES};
