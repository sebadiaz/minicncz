// SPDX-License-Identifier: GPL-3.0-only
// Avant-projet géométrique : NE PAS IMPRIMER NI USINER.
X=0;Y=0;Z=150;A=0;C=0;
module Fg(){
  // banc
  color("#344853") translate([0,40,-12]) cube([820,780,24],center=true);
  // semelle A -1
  color("#97a7b3") translate([-230,0,12]) cube([84,168,24],center=true);
  // palier A -1
  color("#3e5164") translate([-230,0,148]) cube([60,132,248],center=true);
  // roulement A -1
  color("#97a7b3") translate([-230,0,280]) rotate([0,90,0]) cylinder(d=76,h=44,center=true,$fn=48);
  // semelle A 1
  color("#97a7b3") translate([230,0,12]) cube([84,168,24],center=true);
  // palier A 1
  color("#3e5164") translate([230,0,148]) cube([60,132,248],center=true);
  // roulement A 1
  color("#97a7b3") translate([230,0,280]) rotate([0,90,0]) cylinder(d=76,h=44,center=true,$fn=48);
  // flasque A
  color("#97a7b3") translate([256,0,280]) rotate([0,90,0]) cylinder(d=65,h=14,center=true,$fn=48);
  // drive A
  color("#26313e") translate([281,0,280]) rotate([0,90,0]) cylinder(d=70,h=44,center=true,$fn=48);
  // semelle Y -1
  color("#3e5164") translate([-350,40,5]) cube([42,692,10],center=true);
  // rail Y -1
  color("#cbd8e1") translate([-350,40,16]) cube([22,680,22],center=true);
  // vis Y -1
  color("#97a7b3") translate([-382,40,18]) rotate([90,0,0]) cylinder(d=14,h=680,center=true,$fn=48);
  // moteur Y -1
  color("#26313e") translate([-382,-326,30]) cube([48,44,48],center=true);
  // patte moteur Y -1
  color("#97a7b3") translate([-382,-326,5]) cube([52,50,10],center=true);
  // semelle Y 1
  color("#3e5164") translate([350,40,5]) cube([42,692,10],center=true);
  // rail Y 1
  color("#cbd8e1") translate([350,40,16]) cube([22,680,22],center=true);
  // vis Y 1
  color("#97a7b3") translate([382,40,18]) rotate([90,0,0]) cylinder(d=14,h=680,center=true,$fn=48);
  // moteur Y 1
  color("#26313e") translate([382,-326,30]) cube([48,44,48],center=true);
  // patte moteur Y 1
  color("#97a7b3") translate([382,-326,5]) cube([52,50,10],center=true);
}
module Ag(){
  // arbre A -1
  color("#97a7b3") translate([-215,0,0]) rotate([0,90,0]) cylinder(d=40,h=50,center=true,$fn=48);
  // joue berceau -1
  color("#d29a3d") translate([-185,0,-92.5]) cube([28,86,195],center=true);
  // arbre A 1
  color("#97a7b3") translate([215,0,0]) rotate([0,90,0]) cylinder(d=40,h=50,center=true,$fn=48);
  // joue berceau 1
  color("#d29a3d") translate([185,0,-92.5]) cube([28,86,195],center=true);
  // traverse berceau A
  color("#d29a3d") translate([0,0,-201]) cube([398,130,44],center=true);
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
  color("#2c749b") translate([-350,0,46]) cube([86,180,30],center=true);
  // patin Y -1 -1
  color("#2c749b") translate([-350,-65,25]) cube([44,42,30],center=true);
  // patin Y -1 1
  color("#2c749b") translate([-350,65,25]) cube([44,42,30],center=true);
  // noix Y -1
  color("#97a7b3") translate([-382,0,29]) cube([30,35,34],center=true);
  // montant portique -1
  color("#3e5164") translate([-350,60,365]) cube([60,112,610],center=true);
  // pied portique 1
  color("#2c749b") translate([350,0,46]) cube([86,180,30],center=true);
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
  color("#97a7b3") translate([0,4,650]) cube([640,12,126],center=true);
  // rail X -1
  color("#cbd8e1") translate([0,-8,612]) cube([620,14,18],center=true);
  // rail X 1
  color("#cbd8e1") translate([0,-8,688]) cube([620,14,18],center=true);
  // vis X
  color("#97a7b3") translate([0,-9,650]) rotate([0,90,0]) cylinder(d=14,h=620,center=true,$fn=48);
  // moteur X
  color("#26313e") translate([330,-9,650]) cube([42,52,52],center=true);
  // support moteur X
  color("#97a7b3") translate([328,6,650]) cube([54,22,56],center=true);
}
module Xg(){
  // chariot X
  color("#2c749b") translate([0,-18,650]) cube([160,20,134],center=true);
  // patin X -1 -1
  color("#2c749b") translate([-54,-8,612]) cube([40,26,34],center=true);
  // patin X -1 1
  color("#2c749b") translate([-54,-8,688]) cube([40,26,34],center=true);
  // patin X 1 -1
  color("#2c749b") translate([54,-8,612]) cube([40,26,34],center=true);
  // patin X 1 1
  color("#2c749b") translate([54,-8,688]) cube([40,26,34],center=true);
  // noix X
  color("#97a7b3") translate([0,-9,650]) cube([34,30,30],center=true);
  // patin Z -1 -1
  color("#2c749b") translate([-46,-33,620]) cube([34,24,34],center=true);
  // patin Z -1 1
  color("#2c749b") translate([-46,-33,680]) cube([34,24,34],center=true);
  // patin Z 1 -1
  color("#2c749b") translate([46,-33,620]) cube([34,24,34],center=true);
  // patin Z 1 1
  color("#2c749b") translate([46,-33,680]) cube([34,24,34],center=true);
  // noix Z fixe
  color("#97a7b3") translate([0,-33,650]) cube([32,28,38],center=true);
}
module Zg(){
  // coulant Z
  color("#2c749b") translate([0,-60,290]) cube([102,46,440],center=true);
  // rail Z sur coulant -1
  color("#cbd8e1") translate([-46,-35,295]) cube([18,14,450],center=true);
  // rail Z sur coulant 1
  color("#cbd8e1") translate([46,-35,295]) cube([18,14,450],center=true);
  // vis Z sur coulant
  color("#97a7b3") translate([0,-33,295]) cylinder(d=14,h=450,center=true,$fn=48);
  // support haut Z
  color("#97a7b3") translate([0,-45,522]) cube([92,62,18],center=true);
  // moteur Z sur coulant
  color("#26313e") translate([0,-33,552]) cube([46,46,44],center=true);
  // collier broche bas
  color("#3e5164") translate([0,-40,70]) cube([86,52,24],center=true);
  // collier broche haut
  color("#3e5164") translate([0,-40,128]) cube([86,52,24],center=true);
  // broche
  color("#97a7b3") translate([0,-40,98]) cylinder(d=62,h=120,center=true,$fn=48);
  // nez de broche
  color("#3e5164") translate([0,-40,32]) cylinder(d=26,h=14,center=true,$fn=48);
  // fraise
  color("#cfb26b") translate([0,-40,12.5]) cylinder(d=6,h=25,center=true,$fn=48);
}
Fg();
translate([0,0,280])rotate([A,0,0]){Ag();rotate([0,0,C])Cg();}
translate([0,40+Y,0]){Yg();translate([X,0,0]){Xg();translate([0,0,370+Z])Zg();}}
