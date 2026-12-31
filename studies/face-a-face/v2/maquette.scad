// SPDX-License-Identifier: GPL-3.0-only
// Généré par export.js depuis model.js. ENVELOPPES uniquement. NE PAS IMPRIMER.
offset=25; X=-55+offset; Y=0; Z=0; A=0; B=0; C=0; mode="milling"; piece="T1";
module F(){
 if(mode=="turning"){
  // banc
  color("#64748b") translate([70,0,-12]) cube([680,540,24],center=true);
  // poupée fixe basse
  color("#3c6476") translate([-165,0,137.5]) cube([130,124,275],center=true);
  // support broche
  color("#477e91") translate([-145,0,287]) cube([126,110,56],center=true);
  // broche fraisage
  color("#aabec8") translate([-104,0,315]) cube([152,64,64],center=true);
  // porte outil
  color("#798891") translate([-34,0,315]) cube([18,26,26],center=true);
  // support tournage
  color("#3c6476") translate([-100,105,142.5]) cube([112,66,285],center=true);
  // porte barreau
  color("#477e91") translate([-64,100,297]) cube([74,34,36],center=true);
  // outil actif (enveloppe)
  color("#ffce67") translate([-15,100,315]) cube([30,8,8],center=true);
  // rail X -1
  color("#ccd3d8") translate([160,-155,12]) cube([420,24,24],center=true);
  // support rail X -1
  color("#435461") translate([160,-155,3]) cube([420,32,6],center=true);
  // rail X 1
  color("#ccd3d8") translate([160,155,12]) cube([420,24,24],center=true);
  // support rail X 1
  color("#435461") translate([160,155,3]) cube([420,32,6],center=true);
  // vis X
  color("#8b7b62") translate([160,0,15]) cube([420,10,10],center=true);
  // moteur X
  color("#384750") translate([390,0,22]) cube([40,42,42],center=true);
 } else {
  // banc
  color("#64748b") translate([70,0,-12]) cube([680,540,24],center=true);
  // poupée fixe basse
  color("#3c6476") translate([-165,0,137.5]) cube([130,124,275],center=true);
  // support broche
  color("#477e91") translate([-145,0,287]) cube([126,110,56],center=true);
  // broche fraisage
  color("#aabec8") translate([-104,0,315]) cube([152,64,64],center=true);
  // porte outil
  color("#798891") translate([-34,0,315]) cube([18,26,26],center=true);
  // outil actif (enveloppe)
  color("#ffce67") translate([-12.5,0,315]) cube([25,6,6],center=true);
  // rail X -1
  color("#ccd3d8") translate([160,-155,12]) cube([420,24,24],center=true);
  // support rail X -1
  color("#435461") translate([160,-155,3]) cube([420,32,6],center=true);
  // rail X 1
  color("#ccd3d8") translate([160,155,12]) cube([420,24,24],center=true);
  // support rail X 1
  color("#435461") translate([160,155,3]) cube([420,32,6],center=true);
  // vis X
  color("#8b7b62") translate([160,0,15]) cube([420,10,10],center=true);
  // moteur X
  color("#384750") translate([390,0,22]) cube([40,42,42],center=true);
 }
}
module Xg(){
  // chariot X
  color("#216e9d") translate([58,0,32]) cube([198,502,16],center=true);
  // patin X -15 -1
  color("#3693c5") translate([-15,-155,20]) cube([42,40,24],center=true);
  // patin X -15 1
  color("#3693c5") translate([-15,155,20]) cube([42,40,24],center=true);
  // patin X 130 -1
  color("#3693c5") translate([130,-155,20]) cube([42,40,24],center=true);
  // patin X 130 1
  color("#3693c5") translate([130,155,20]) cube([42,40,24],center=true);
  // noix X
  color("#8b7b62") translate([58,0,19]) cube([24,24,24],center=true);
  // rail Y -20
  color("#ccd3d8") translate([-20,0,47]) cube([22,498,20],center=true);
  // support Y -20
  color("#435461") translate([-20,0,41]) cube([30,498,8],center=true);
  // rail Y 135
  color("#ccd3d8") translate([135,0,47]) cube([22,498,20],center=true);
  // support Y 135
  color("#435461") translate([135,0,41]) cube([30,498,8],center=true);
  // vis Y
  color("#8b7b62") translate([58,0,48]) cube([10,498,10],center=true);
  // moteur Y
  color("#384750") translate([58,266,48]) cube([42,40,42],center=true);
}
module Yg(){
  // chariot Y
  color("#3693c5") translate([60,0,63]) cube([194,328,14],center=true);
  // patin Y -20 -1
  color("#217cad") translate([-20,-100,49]) cube([40,42,24],center=true);
  // patin Y -20 1
  color("#217cad") translate([-20,100,49]) cube([40,42,24],center=true);
  // patin Y 135 -1
  color("#217cad") translate([135,-100,49]) cube([40,42,24],center=true);
  // patin Y 135 1
  color("#217cad") translate([135,100,49]) cube([40,42,24],center=true);
  // noix Y
  color("#8b7b62") translate([58,0,50]) cube([24,24,24],center=true);
  // colonne Z -1
  color("#3f596b") translate([132,-151,200]) cube([66,32,260],center=true);
  // guidage Z -1
  color("#d2dee6") translate([107,-151,200]) cube([20,20,260],center=true);
  // guidage Z bis -1
  color("#d2dee6") translate([157,-151,200]) cube([20,20,260],center=true);
  // colonne Z 1
  color("#3f596b") translate([132,151,200]) cube([66,32,260],center=true);
  // guidage Z 1
  color("#d2dee6") translate([107,151,200]) cube([20,20,260],center=true);
  // guidage Z bis 1
  color("#d2dee6") translate([157,151,200]) cube([20,20,260],center=true);
  // traverse Z basse
  color("#3f596b") translate([148,0,64]) cube([48,330,12],center=true);
  // traverse Z haute
  color("#3f596b") translate([148,0,330]) cube([48,330,20],center=true);
  // vis Z
  color("#8b7b62") translate([164,0,205]) cube([10,10,250],center=true);
  // moteur Z
  color("#384750") translate([164,0,360]) cube([42,42,40],center=true);
}
module Zg(){
  // patin Z -1
  color("#217cad") translate([132,-151,20]) cube([72,38,48],center=true);
  // patin Z 1
  color("#217cad") translate([132,151,20]) cube([72,38,48],center=true);
  // tablier Z
  color("#216e9d") translate([0,0,0]) cube([126,140,16],center=true);
  // traverse mobile Z
  color("#216e9d") translate([126,0,0]) cube([84,264,16],center=true);
  // bras tablier -1
  color("#216e9d") translate([68,-63,0]) cube([136,40,16],center=true);
  // bras tablier 1
  color("#216e9d") translate([68,63,0]) cube([136,40,16],center=true);
  // noix Z
  color("#8b7b62") translate([164,0,14]) cube([26,26,28],center=true);
  // moteur B (hyp.)
  color("#384750") translate([82,84,24]) cube([40,40,40],center=true);
}
module Bg(){
  // plateau B
  color("#b48b44") translate([0,0,-120]) cube([126,126,14],center=true);
  // joue A -1
  color("#cc9f51") translate([0,-58,-59]) cube([44,18,120],center=true);
  // tourillon A -1
  color("#e8c67d") translate([0,-47,0]) cube([26,12,26],center=true);
  // joue A 1
  color("#cc9f51") translate([0,58,-59]) cube([44,18,120],center=true);
  // tourillon A 1
  color("#e8c67d") translate([0,47,0]) cube([26,12,26],center=true);
  // moteur A (hyp.)
  color("#384750") translate([0,82,0]) cube([42,38,42],center=true);
}
module Ag(){
  // corps C
  translate([25-offset,0,0]) color("#439685") translate([6,0,0]) cube([62,56,56],center=true);
  // arbre A -1
  color("#8798a0") translate([3,-36,0]) cube([18,24,18],center=true);
  // arbre A 1
  color("#8798a0") translate([3,36,0]) cube([18,24,18],center=true);
  // moteur C compact (hyp.)
  translate([25-offset,0,0]) color("#254944") translate([56,0,0]) cube([38,50,50],center=true);
}
module Cg(){
 if(piece=="T2"){
  // mandrin
  translate([25-offset,0,0]) color("#b9cad0") translate([-37,0,0]) cube([24,56,56],center=true);
  // pièce témoin
  translate([25-offset,0,0]) color("#df8b42") translate([-61.5,0,0]) cube([25,30,30],center=true);
 } else {
  // mandrin
  translate([25-offset,0,0]) color("#b9cad0") translate([-37,0,0]) cube([24,56,56],center=true);
  // pièce témoin
  translate([25-offset,0,0]) color("#df8b42") translate([-56.5,0,0]) cube([15,25,25],center=true);
 }
}
F();
translate([100+X,0,0]) { Xg(); translate([0,Y,0]){Yg(); translate([0,0,180+Z]){Zg(); translate([0,0,135]) rotate([0,0,B]){Bg();rotate([0,A,0]){Ag();rotate([C,0,0])Cg();}}}}}
