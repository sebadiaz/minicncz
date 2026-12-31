// SPDX-License-Identifier: GPL-3.0-only
// Avant-projet géométrique : NE PAS IMPRIMER NI USINER.
X=0;Y=0;Z=95;A=0;C=0;piece="large";
module Fg(){
  // banc
  color("#344853") translate([0,0,-12]) cube([820,620,24],center=true);
  // pied -1
  color("#3e5164") translate([-360,209,17]) cube([66,108,34],center=true);
  // montant -1
  color("#3e5164") translate([-360,209,215]) cube([50,88,390],center=true);
  // équerre -1
  color("#3e5164") translate([-360,181,55]) cube([72,70,78],center=true);
  // pied 1
  color("#3e5164") translate([360,209,17]) cube([66,108,34],center=true);
  // montant 1
  color("#3e5164") translate([360,209,215]) cube([50,88,390],center=true);
  // équerre 1
  color("#3e5164") translate([360,181,55]) cube([72,70,78],center=true);
  // traverse fixe
  color("#3e5164") translate([0,209,394]) cube([770,88,300],center=true);
  // plaque support Z
  color("#97a7b3") translate([0,159,394]) cube([155,12,300],center=true);
  // rail Z -1
  color("#cbd8e1") translate([-48,147,394]) cube([16,12,300],center=true);
  // rail Y -1
  color("#cbd8e1") translate([-145,0,11]) cube([18,440,22],center=true);
  // semelle Y -1
  color("#3e5164") translate([-145,0,3]) cube([34,448,6],center=true);
  // rail Z 1
  color("#cbd8e1") translate([48,147,394]) cube([16,12,300],center=true);
  // rail Y 1
  color("#cbd8e1") translate([145,0,11]) cube([18,440,22],center=true);
  // semelle Y 1
  color("#3e5164") translate([145,0,3]) cube([34,448,6],center=true);
  // vis Y
  color("#97a7b3") translate([0,0,14]) rotate([90,0,0]) cylinder(d=10,h=440,center=true,$fn=48);
  // moteur Y
  color("#26313e") translate([0,-239,24]) cube([42,44,42],center=true);
  // vis Z
  color("#97a7b3") translate([0,147,394]) cylinder(d=10,h=300,center=true,$fn=48);
  // moteur Z
  color("#26313e") translate([0,147,565]) cube([42,42,42],center=true);
  // support moteur Z
  color("#97a7b3") translate([0,153,544]) cube([58,52,10],center=true);
}
module Yg(){
  // chariot Y
  color("#2c749b") translate([0,0,32]) cube([572,220,16],center=true);
  // patin Y -1 -1
  color("#2c749b") translate([-145,-74,19]) cube([38,38,26],center=true);
  // patin Y -1 1
  color("#2c749b") translate([-145,74,19]) cube([38,38,26],center=true);
  // patin Y 1 -1
  color("#2c749b") translate([145,-74,19]) cube([38,38,26],center=true);
  // patin Y 1 1
  color("#2c749b") translate([145,74,19]) cube([38,38,26],center=true);
  // rail X -1
  color("#cbd8e1") translate([0,-74,47]) cube([560,18,14],center=true);
  // semelle X -1
  color("#3e5164") translate([0,-74,40]) cube([560,32,8],center=true);
  // rail X 1
  color("#cbd8e1") translate([0,74,47]) cube([560,18,14],center=true);
  // semelle X 1
  color("#3e5164") translate([0,74,40]) cube([560,32,8],center=true);
  // vis X
  color("#97a7b3") translate([0,0,48]) rotate([0,90,0]) cylinder(d=10,h=560,center=true,$fn=48);
  // moteur X
  color("#26313e") translate([290,0,48]) cube([38,42,42],center=true);
  // noix Y
  color("#97a7b3") translate([0,0,20]) cube([26,36,26],center=true);
}
module Xg(){
  // plateau X
  color("#2c749b") translate([0,0,61]) cube([380,220,14],center=true);
  // patin X -1 -1
  color("#2c749b") translate([-145,-74,48]) cube([38,38,24],center=true);
  // patin X -1 1
  color("#2c749b") translate([-145,74,48]) cube([38,38,24],center=true);
  // patin X 1 -1
  color("#2c749b") translate([145,-74,48]) cube([38,38,24],center=true);
  // patin X 1 1
  color("#2c749b") translate([145,74,48]) cube([38,38,24],center=true);
  // noix X
  color("#97a7b3") translate([0,0,53]) cube([28,26,28],center=true);
  // semelle A -1
  color("#97a7b3") translate([-140,0,75]) cube([66,108,14],center=true);
  // palier A -1
  color("#3e5164") translate([-140,0,152]) cube([48,112,140],center=true);
  // roulement A -1
  color("#97a7b3") translate([-140,0,220]) rotate([0,90,0]) cylinder(d=58,h=36,center=true,$fn=48);
  // semelle A 1
  color("#97a7b3") translate([140,0,75]) cube([66,108,14],center=true);
  // palier A 1
  color("#3e5164") translate([140,0,152]) cube([48,112,140],center=true);
  // roulement A 1
  color("#97a7b3") translate([140,0,220]) rotate([0,90,0]) cylinder(d=58,h=36,center=true,$fn=48);
  // drive A
  color("#26313e") translate([181,0,220]) rotate([0,90,0]) cylinder(d=70,h=48,center=true,$fn=48);
}
module Ag(){
  // arbre A -1
  color("#97a7b3") translate([-126,0,0]) rotate([0,90,0]) cylinder(d=32,h=40,center=true,$fn=48);
  // arbre A 1
  color("#97a7b3") translate([126,0,0]) rotate([0,90,0]) cylinder(d=32,h=40,center=true,$fn=48);
  // berceau A
  color("#d29a3d") translate([0,0,-20]) cube([224,110,50],center=true);
  // corps motorisation C
  color("#278f85") translate([0,0,-26]) cylinder(d=130,h=48,center=true,$fn=48);
  // collet C
  color("#97a7b3") translate([0,0,1]) cylinder(d=112,h=14,center=true,$fn=48);
}
module Cg(){
 if(piece=="disc"){
  // plateau C
  color("#278f85") translate([0,0,12]) cylinder(d=200,h=10,center=true,$fn=48);
  // montage pièce
  color("#97a7b3") translate([0,0,28.5]) cylinder(d=144,h=23,center=true,$fn=48);
  // brut témoin
  color("#ddba68") translate([0,0,55]) cylinder(d=200,h=30,center=true,$fn=48);
 } else if(piece=="cube"){
  // plateau C
  color("#278f85") translate([0,0,12]) cylinder(d=200,h=10,center=true,$fn=48);
  // montage pièce
  color("#97a7b3") translate([0,0,28.5]) cylinder(d=144,h=23,center=true,$fn=48);
  // brut témoin
  color("#ddba68") translate([0,0,140]) cube([200,200,200],center=true);
 } else {
  // plateau C
  color("#278f85") translate([0,0,12]) cylinder(d=200,h=10,center=true,$fn=48);
  // montage pièce
  color("#97a7b3") translate([0,0,28.5]) cylinder(d=144,h=23,center=true,$fn=48);
  // brut témoin
  color("#ddba68") translate([0,0,80]) cube([160,160,80],center=true);
 }
}
module Zg(){
  // chariot Z
  color("#2c749b") translate([0,2,114]) cube([132,20,76],center=true);
  // patin Z -1 -1
  color("#2c749b") translate([-48,9,92]) cube([32,24,32],center=true);
  // patin Z -1 1
  color("#2c749b") translate([-48,9,136]) cube([32,24,32],center=true);
  // patin Z 1 -1
  color("#2c749b") translate([48,9,92]) cube([32,24,32],center=true);
  // patin Z 1 1
  color("#2c749b") translate([48,9,136]) cube([32,24,32],center=true);
  // noix Z
  color("#97a7b3") translate([0,10,114]) cube([26,24,32],center=true);
  // support broche
  color("#2c749b") translate([0,-70,94]) cube([100,135,30],center=true);
  // broche
  color("#97a7b3") translate([0,-137,86]) cylinder(d=52,h=104,center=true,$fn=48);
  // nez de broche
  color("#3e5164") translate([0,-137,29]) cylinder(d=26,h=18,center=true,$fn=48);
  // fraise
  color("#cfb26b") translate([0,-137,10]) cylinder(d=6,h=20,center=true,$fn=48);
}
Fg();
translate([0,Y,0]){Yg();translate([X,0,0]){Xg();translate([0,0,220])rotate([A,0,0]){Ag();rotate([0,0,C])Cg();}}}
translate([0,137,280+Z])Zg();
