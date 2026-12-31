// SPDX-License-Identifier: GPL-3.0-only
// Avant-projet géométrique : NE PAS IMPRIMER NI USINER.
X=0;Y=0;Z=50;A=0;C=0;piece="T1";
module Fg(){
  // banc
  color("#344853") translate([0,0,-12]) cube([600,460,24],center=true);
  // pied -1
  color("#3e5164") translate([-263,114,17]) cube([66,108,34],center=true);
  // montant -1
  color("#3e5164") translate([-263,114,190]) cube([50,88,340],center=true);
  // équerre -1
  color("#3e5164") translate([-263,86,55]) cube([72,70,78],center=true);
  // pied 1
  color("#3e5164") translate([263,114,17]) cube([66,108,34],center=true);
  // montant 1
  color("#3e5164") translate([263,114,190]) cube([50,88,340],center=true);
  // équerre 1
  color("#3e5164") translate([263,86,55]) cube([72,70,78],center=true);
  // traverse fixe
  color("#3e5164") translate([0,114,325]) cube([576,88,250],center=true);
  // plaque support Z
  color("#97a7b3") translate([0,64,326]) cube([155,12,250],center=true);
  // rail Z -1
  color("#cbd8e1") translate([-48,52,326]) cube([16,12,246],center=true);
  // rail Y -1
  color("#cbd8e1") translate([-83,0,11]) cube([18,330,22],center=true);
  // semelle Y -1
  color("#3e5164") translate([-83,0,3]) cube([34,338,6],center=true);
  // rail Z 1
  color("#cbd8e1") translate([48,52,326]) cube([16,12,246],center=true);
  // rail Y 1
  color("#cbd8e1") translate([83,0,11]) cube([18,330,22],center=true);
  // semelle Y 1
  color("#3e5164") translate([83,0,3]) cube([34,338,6],center=true);
  // vis Y
  color("#97a7b3") translate([0,0,14]) rotate([90,0,0]) cylinder(d=10,h=330,center=true,$fn=48);
  // moteur Y
  color("#26313e") translate([0,-184,24]) cube([42,44,42],center=true);
  // vis Z
  color("#97a7b3") translate([0,52,329]) cylinder(d=10,h=250,center=true,$fn=48);
  // moteur Z
  color("#26313e") translate([0,52,470]) cube([42,42,42],center=true);
  // support moteur Z
  color("#97a7b3") translate([0,58,450]) cube([58,52,10],center=true);
}
module Yg(){
  // chariot Y
  color("#2c749b") translate([0,0,32]) cube([402,168,16],center=true);
  // patin Y -1 -1
  color("#2c749b") translate([-83,-58,19]) cube([38,38,26],center=true);
  // patin Y -1 1
  color("#2c749b") translate([-83,58,19]) cube([38,38,26],center=true);
  // patin Y 1 -1
  color("#2c749b") translate([83,-58,19]) cube([38,38,26],center=true);
  // patin Y 1 1
  color("#2c749b") translate([83,58,19]) cube([38,38,26],center=true);
  // rail X -1
  color("#cbd8e1") translate([0,-55,47]) cube([390,18,14],center=true);
  // semelle X -1
  color("#3e5164") translate([0,-55,40]) cube([390,32,8],center=true);
  // rail X 1
  color("#cbd8e1") translate([0,55,47]) cube([390,18,14],center=true);
  // semelle X 1
  color("#3e5164") translate([0,55,40]) cube([390,32,8],center=true);
  // vis X
  color("#97a7b3") translate([0,0,48]) rotate([0,90,0]) cylinder(d=10,h=390,center=true,$fn=48);
  // moteur X
  color("#26313e") translate([205,0,48]) cube([38,42,42],center=true);
  // noix Y
  color("#97a7b3") translate([0,0,20]) cube([26,36,26],center=true);
}
module Xg(){
  // plateau X
  color("#2c749b") translate([0,0,61]) cube([258,176,14],center=true);
  // patin X -1 -1
  color("#2c749b") translate([-93,-55,48]) cube([38,38,24],center=true);
  // patin X -1 1
  color("#2c749b") translate([-93,55,48]) cube([38,38,24],center=true);
  // patin X 1 -1
  color("#2c749b") translate([93,-55,48]) cube([38,38,24],center=true);
  // patin X 1 1
  color("#2c749b") translate([93,55,48]) cube([38,38,24],center=true);
  // noix X
  color("#97a7b3") translate([0,0,53]) cube([28,26,28],center=true);
  // semelle A -1
  color("#97a7b3") translate([-85,0,75]) cube([66,108,14],center=true);
  // palier A -1
  color("#3e5164") translate([-85,0,115]) cube([36,82,66],center=true);
  // roulement A -1
  color("#97a7b3") translate([-85,0,140]) rotate([0,90,0]) cylinder(d=42,h=28,center=true,$fn=48);
  // semelle A 1
  color("#97a7b3") translate([85,0,75]) cube([66,108,14],center=true);
  // palier A 1
  color("#3e5164") translate([85,0,115]) cube([36,82,66],center=true);
  // roulement A 1
  color("#97a7b3") translate([85,0,140]) rotate([0,90,0]) cylinder(d=42,h=28,center=true,$fn=48);
  // drive A
  color("#26313e") translate([119,0,140]) rotate([0,90,0]) cylinder(d=52,h=38,center=true,$fn=48);
}
module Ag(){
  // arbre A -1
  color("#97a7b3") translate([-72,0,0]) rotate([0,90,0]) cylinder(d=24,h=33,center=true,$fn=48);
  // arbre A 1
  color("#97a7b3") translate([72,0,0]) rotate([0,90,0]) cylinder(d=24,h=33,center=true,$fn=48);
  // berceau A
  color("#d29a3d") translate([0,0,-17]) cube([132,74,40],center=true);
  // corps motorisation C
  color("#278f85") translate([0,0,-21]) cylinder(d=74,h=36,center=true,$fn=48);
  // collet C
  color("#97a7b3") translate([0,0,1]) cylinder(d=64,h=14,center=true,$fn=48);
}
module Cg(){
 if(piece=="T2"){
  // plateau C
  color("#278f85") translate([0,0,12]) cylinder(d=70,h=10,center=true,$fn=48);
  // montage pièce
  color("#97a7b3") translate([0,0,23.5]) cylinder(d=36,h=13,center=true,$fn=48);
  // brut témoin
  color("#ddba68") translate([0,0,42.5]) cylinder(d=30,h=25,center=true,$fn=48);
 } else if(piece=="flange"){
  // plateau C
  color("#278f85") translate([0,0,12]) cylinder(d=70,h=10,center=true,$fn=48);
  // montage pièce
  color("#97a7b3") translate([0,0,23.5]) cylinder(d=36,h=13,center=true,$fn=48);
  // brut pied
  color("#ddba68") translate([0,0,35]) cylinder(d=20,h=10,center=true,$fn=48);
  // brut col
  color("#ddba68") translate([0,0,45]) cylinder(d=14,h=10,center=true,$fn=48);
  // brut collerette
  color("#ddba68") translate([0,0,53]) cylinder(d=30,h=6,center=true,$fn=48);
 } else {
  // plateau C
  color("#278f85") translate([0,0,12]) cylinder(d=70,h=10,center=true,$fn=48);
  // montage pièce
  color("#97a7b3") translate([0,0,23.5]) cylinder(d=36,h=13,center=true,$fn=48);
  // brut témoin
  color("#ddba68") translate([0,0,37.5]) cylinder(d=25,h=15,center=true,$fn=48);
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
  color("#2c749b") translate([0,-15,94]) cube([82,32,24],center=true);
  // broche
  color("#97a7b3") translate([0,-42,86]) cylinder(d=52,h=104,center=true,$fn=48);
  // nez de broche
  color("#3e5164") translate([0,-42,29]) cylinder(d=26,h=18,center=true,$fn=48);
  // fraise
  color("#cfb26b") translate([0,-42,10]) cylinder(d=6,h=20,center=true,$fn=48);
}
Fg();
translate([0,Y,0]){Yg();translate([X,0,0]){Xg();translate([0,0,140])rotate([A,0,0]){Ag();rotate([0,0,C])Cg();}}}
translate([0,42,195+Z])Zg();
