// SPDX-License-Identifier: GPL-3.0-only
// Avant-projet géométrique : NE PAS IMPRIMER NI USINER.
X=0;Y=0;Z=150;A=0;C=0;
module Fg(){
  // banc
  color("#344853") translate([0,80,-12]) cube([820,860,24],center=true);
  // semelle A -1
  color("#97a7b3") translate([-231,0,12]) cube([62,168,24],center=true);
  // palier A -1
  color("#3e5164") translate([-230,0,177]) cube([60,132,306],center=true);
  // roulement A -1
  color("#97a7b3") translate([-230,0,280]) rotate([0,90,0]) cylinder(d=76,h=44,center=true,$fn=48);
  // semelle A 1
  color("#97a7b3") translate([231,0,12]) cube([62,168,24],center=true);
  // palier A 1
  color("#3e5164") translate([230,0,177]) cube([60,132,306],center=true);
  // roulement A 1
  color("#97a7b3") translate([230,0,280]) rotate([0,90,0]) cylinder(d=76,h=44,center=true,$fn=48);
  // support etrier -1
  color("#3e5164") translate([-276,0,97]) cube([28,40,194],center=true);
  // patte etrier -1 -1
  color("#3e5164") translate([-285,0,200]) cube([10,30,12],center=true);
  // plaquette -1 -1
  color("#b54545") translate([-285,0,218]) cube([10,30,24],center=true);
  // patte etrier -1 1
  color("#3e5164") translate([-267,0,200]) cube([10,30,12],center=true);
  // plaquette -1 1
  color("#b54545") translate([-267,0,218]) cube([10,30,24],center=true);
  // mat poulie equilibrage
  color("#3e5164") translate([-297,28,36]) cube([10,10,72],center=true);
  // axe poulie equilibrage
  color("#97a7b3") translate([-297,16,66]) cube([8,34,8],center=true);
  // poulie equilibrage
  color("#97a7b3") translate([-297,0,66]) rotate([0,90,0]) cylinder(d=28,h=8,center=true,$fn=48);
  // cable vertical
  color("#222222") translate([-297,-14,45]) cube([4,3,44],center=true);
  // ressort equilibrage
  color("#7a8a3a") translate([-295,-181,20]) cube([18,314,20],center=true);
  // cable horizontal
  color("#222222") translate([-297,-18,23]) cube([4,12,4],center=true);
  // ancrage ressort
  color("#3e5164") translate([-297,-343,20]) cube([24,14,40],center=true);
  // cable maneton
  color("#222222") translate([-297,0,223.5]) cube([4,3,258.6],center=true);
  // poulie relais petite
  color("#c98") translate([301,150,110]) rotate([0,90,0]) cylinder(d=26,h=20,center=true,$fn=48);
  // poulie relais grande
  color("#c98") translate([284,150,110]) rotate([0,90,0]) cylinder(d=146,h=12,center=true,$fn=48);
  // pignon moteur A
  color("#c98") translate([284,300,110]) rotate([0,90,0]) cylinder(d=26,h=12,center=true,$fn=48);
  // arbre relais
  color("#97a7b3") translate([275,150,110]) rotate([0,90,0]) cylinder(d=12,h=72,center=true,$fn=48);
  // support arbre relais
  color("#3e5164") translate([252,150,65]) cube([30,50,130],center=true);
  // moteur A
  color("#26313e") translate([238,300,110]) cube([76,57,57],center=true);
  // platine moteur A
  color("#3e5164") translate([277,342,110]) cube([2,40,70],center=true);
  // colonne moteur A
  color("#3e5164") translate([270,355,73]) cube([16,18,146],center=true);
  // flasque moteur A
  color("#3e5164") translate([277,325,141]) cube([2,40,8],center=true);
  // courroie A2 -1
  color("#222222") translate([301,50.0109703,156.8567385]) multmatrix([[1,0,0,0],[0,-0.548005,0.836475,0],[0,-0.836475,-0.548005,0]]) cube([15,3,218.6321111],center=true);
  // courroie A2 1
  color("#222222") translate([301,115.9579013,215.045207]) multmatrix([[1,0,0,0],[0,-0.8981996,0.4395879,0],[0,-0.4395879,-0.8981996,0]]) cube([15,3,218.6321111],center=true);
  // courroie A1 -1
  color("#222222") translate([284,243.24,68.2069097]) multmatrix([[1,0,0,0],[0,0.4,0.9165151,0],[0,-0.9165151,0.4,0]]) cube([9,3,137.4772708],center=true);
  // courroie A1 1
  color("#222222") translate([284,243.24,151.7930903]) multmatrix([[1,0,0,0],[0,-0.4,0.9165151,0],[0,-0.9165151,-0.4,0]]) cube([9,3,137.4772708],center=true);
  // semelle Y -1
  color("#3e5164") translate([-350,120,5]) cube([42,692,10],center=true);
  // rail Y -1
  color("#cbd8e1") translate([-350,120,21]) cube([22,680,22],center=true);
  // vis Y -1
  color("#97a7b3") translate([-382,120,18]) rotate([90,0,0]) cylinder(d=14,h=680,center=true,$fn=48);
  // moteur Y -1
  color("#26313e") translate([-382,-250,30]) cube([48,44,48],center=true);
  // patte moteur Y -1
  color("#97a7b3") translate([-382,-250,5]) cube([52,50,10],center=true);
  // semelle Y 1
  color("#3e5164") translate([350,120,5]) cube([42,692,10],center=true);
  // rail Y 1
  color("#cbd8e1") translate([350,120,21]) cube([22,680,22],center=true);
  // vis Y 1
  color("#97a7b3") translate([382,120,18]) rotate([90,0,0]) cylinder(d=14,h=680,center=true,$fn=48);
  // moteur Y 1
  color("#26313e") translate([382,-250,30]) cube([48,44,48],center=true);
  // patte moteur Y 1
  color("#97a7b3") translate([382,-250,5]) cube([52,50,10],center=true);
}
module Ag(){
  // joue berceau -1
  color("#d29a3d") translate([-181,0,-80]) cube([36,140,241],center=true);
  // joue berceau 1
  color("#d29a3d") translate([181,0,-80]) cube([36,140,241],center=true);
  // arbre A -1
  color("#97a7b3") translate([-223,0,0]) rotate([0,90,0]) cylinder(d=40,h=120,center=true,$fn=48);
  // arbre A 1
  color("#97a7b3") translate([237,0,0]) rotate([0,90,0]) cylinder(d=40,h=148,center=true,$fn=48);
  // disque frein A -1
  color("#97a7b3") translate([-276,0,0]) rotate([0,90,0]) cylinder(d=160,h=8,center=true,$fn=48);
  // manivelle equilibrage
  color("#97a7b3") translate([-288,0,40]) cube([10,30,110],center=true);
  // maneton equilibrage
  color("#97a7b3") translate([-297,0,80]) rotate([0,90,0]) cylinder(d=14,h=8,center=true,$fn=48);
  // poulie A
  color("#c98") translate([301,0,0]) rotate([0,90,0]) cylinder(d=146,h=20,center=true,$fn=48);
  // arbre C
  color("#97a7b3") translate([0,0,-187]) cylinder(d=60,h=26,center=true,$fn=48);
  // poulie C
  color("#c98") translate([0,0,-194]) cylinder(d=120,h=10,center=true,$fn=48);
  // moteur C
  color("#26313e") translate([100,100,-219]) cube([57,57,40],center=true);
  // pignon C
  color("#c98") translate([100,100,-194]) cylinder(d=24,h=10,center=true,$fn=48);
  // courroie C -1
  color("#222222") translate([77.2943218,22.7056782,-194]) rotate([0,0,63.7478]) cube([149.3452376,3,8],center=true);
  // courroie C 1
  color("#222222") translate([22.7056782,77.2943218,-194]) rotate([0,0,26.2522]) cube([149.3452376,3,8],center=true);
  // patte bride C
  color("#97a7b3") translate([0,131.5,-181]) cube([50,43,12],center=true);
  // bride plateau C
  color("#b54545") translate([0,158,-160]) cube([50,30,34],center=true);
  // traverse berceau A
  color("#d29a3d") translate([0,0,-201]) cube([398,240,60],center=true);
  // corps motorisation C
  color("#278f85") translate([0,0,-210]) cylinder(d=180,h=46,center=true,$fn=48);
  // palier C
  color("#97a7b3") translate([0,0,-173]) cylinder(d=180,h=28,center=true,$fn=48);
}
module Cg(){
  // plateau C
  color("#278f85") translate([0,0,-155]) cylinder(d=300,h=20,center=true,$fn=48);
  // interface de fixation
  color("#97a7b3") translate([0,0,-122.5]) cube([180,180,45],center=true);
  // brut témoin
  color("#ddba68") translate([0,0,0]) cube([200,200,200],center=true);
}
module Yg(){
  // pied portique -1
  color("#2c749b") translate([-350,0,47]) cube([86,180,30],center=true);
  // patin Y -1 -1
  color("#2c749b") translate([-350,-65,25]) cube([44,42,30],center=true);
  // patin Y -1 1
  color("#2c749b") translate([-350,65,25]) cube([44,42,30],center=true);
  // noix Y -1
  color("#97a7b3") translate([-382,0,29]) cube([30,35,34],center=true);
  // montant portique -1
  color("#3e5164") translate([-350,60,365]) cube([60,112,610],center=true);
  // pied portique 1
  color("#2c749b") translate([350,0,47]) cube([86,180,30],center=true);
  // patin Y 1 -1
  color("#2c749b") translate([350,-65,25]) cube([44,42,30],center=true);
  // patin Y 1 1
  color("#2c749b") translate([350,65,25]) cube([44,42,30],center=true);
  // noix Y 1
  color("#97a7b3") translate([382,0,29]) cube([30,35,34],center=true);
  // montant portique 1
  color("#3e5164") translate([350,60,365]) cube([60,112,610],center=true);
  // traverse portique
  color("#3e5164") translate([0,60,650]) cube([760,100,150],center=true);
  // plaque rails X
  color("#97a7b3") translate([0,11,650]) cube([640,12,126],center=true);
  // rail X -1
  color("#cbd8e1") translate([0,-5,612]) cube([620,20,18],center=true);
  // rail X 1
  color("#cbd8e1") translate([0,-5,688]) cube([620,20,18],center=true);
  // vis X
  color("#97a7b3") translate([37.5,-9,650]) rotate([0,90,0]) cylinder(d=14,h=695,center=true,$fn=48);
  // moteur X
  color("#26313e") translate([405,-9,650]) cube([42,52,52],center=true);
  // support moteur X
  color("#97a7b3") translate([392,6,650]) cube([30,22,56],center=true);
}
module Xg(){
  // chariot X
  color("#2c749b") translate([0,-22,650]) cube([160,12,134],center=true);
  // patin X -1 -1
  color("#2c749b") translate([-54,-8,612]) cube([40,26,34],center=true);
  // patin X -1 1
  color("#2c749b") translate([-54,-8,688]) cube([40,26,34],center=true);
  // patin X 1 -1
  color("#2c749b") translate([54,-8,612]) cube([40,26,34],center=true);
  // patin X 1 1
  color("#2c749b") translate([54,-8,688]) cube([40,26,34],center=true);
  // noix X
  color("#97a7b3") translate([0,-11,650]) cube([34,30,30],center=true);
  // patin Z -1 -1
  color("#2c749b") translate([-46,-33,600]) cube([34,24,34],center=true);
  // patin Z -1 1
  color("#2c749b") translate([-46,-33,700]) cube([34,24,34],center=true);
  // patin Z 1 -1
  color("#2c749b") translate([46,-33,600]) cube([34,24,34],center=true);
  // patin Z 1 1
  color("#2c749b") translate([46,-33,700]) cube([34,24,34],center=true);
  // noix Z fixe
  color("#97a7b3") translate([0,-33,650]) cube([32,28,38],center=true);
}
module Zg(){
  // coulant Z
  color("#2c749b") translate([0,-60,284]) cube([102,46,458],center=true);
  // rail Z sur coulant -1
  color("#cbd8e1") translate([-46,-35,287.5]) cube([18,14,465],center=true);
  // rail Z sur coulant 1
  color("#cbd8e1") translate([46,-35,287.5]) cube([18,14,465],center=true);
  // vis Z sur coulant
  color("#97a7b3") translate([0,-36,287.5]) cylinder(d=14,h=465,center=true,$fn=48);
  // support haut Z
  color("#97a7b3") translate([0,-45,522]) cube([92,62,18],center=true);
  // moteur Z sur coulant
  color("#26313e") translate([0,-33,552]) cube([46,46,44],center=true);
  // frein Z
  color("#b54545") translate([0,-33,592]) cube([57,57,36],center=true);
  // collier broche bas
  color("#3e5164") translate([0,-120,70]) cube([86,52,24],center=true);
  // collier broche haut
  color("#3e5164") translate([0,-120,128]) cube([86,52,24],center=true);
  // broche
  color("#97a7b3") translate([0,-120,98]) cylinder(d=62,h=120,center=true,$fn=48);
  // nez de broche
  color("#3e5164") translate([0,-120,32]) cylinder(d=26,h=14,center=true,$fn=48);
  // equerre broche 70
  color("#3e5164") translate([0,-88.5,70]) cube([86,11,24],center=true);
  // equerre broche 128
  color("#3e5164") translate([0,-88.5,128]) cube([86,11,24],center=true);
  // fraise
  color("#cfb26b") translate([0,-120,12.5]) cylinder(d=6,h=25,center=true,$fn=48);
}
Fg();
translate([0,0,280])rotate([A,0,0]){Ag();rotate([0,0,C])Cg();}
translate([0,120+Y,0]){Yg();translate([X,0,0]){Xg();translate([0,0,370+Z])Zg();}}
