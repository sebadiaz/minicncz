// SPDX-License-Identifier: GPL-3.0-only
// Généré (pose neutre). Modèle d’encombrement : NE PAS IMPRIMER NI USINER.
carters=true;
// banc
color("#344853") multmatrix([[1,0,0,0],[0,1,0,80],[0,0,1,-12]]) cube([880,940,24],center=true);
// semelle A -1
color("#97a7b3") multmatrix([[1,0,0,-230],[0,1,0,0],[0,0,1,12]]) cube([40,168,24],center=true);
// palier A -1
color("#3e5164") multmatrix([[1,0,0,-230],[0,1,0,0],[0,0,1,162]]) cube([30,132,276],center=true);
// roulement A 6008
color("#e8edf1") multmatrix([[0,0,1,-230],[0,1,0,0],[-1,0,0,250]]) difference(){cylinder(d=68,h=15,center=true,$fn=64);cylinder(d=40,h=16,center=true,$fn=64);}
// couvercle A -1
color("#97a7b3") multmatrix([[0,0,1,-247.5],[0,1,0,0],[-1,0,0,250]]) difference(){cylinder(d=92,h=5,center=true,$fn=64);cylinder(d=44,h=6,center=true,$fn=64);}
// entretoise A -1
color("#97a7b3") multmatrix([[0,0,1,-241.25],[0,1,0,0],[-1,0,0,250]]) difference(){cylinder(d=48,h=7.5,center=true,$fn=64);cylinder(d=40,h=8.5,center=true,$fn=64);}
// joue berceau -1 a
color("#d29a3d") multmatrix([[1,0,0,-170.5],[0,1,0,-42.5],[0,0,1,240]]) cube([15,55,170],center=true);
// joue berceau -1 b
color("#d29a3d") multmatrix([[1,0,0,-170.5],[0,1,0,42.5],[0,0,1,240]]) cube([15,55,170],center=true);
// joue berceau -1 c
color("#d29a3d") multmatrix([[1,0,0,-170.5],[0,1,0,0],[0,0,1,190]]) cube([15,30,70],center=true);
// joue berceau -1 d
color("#d29a3d") multmatrix([[1,0,0,-170.5],[0,1,0,0],[0,0,1,290]]) cube([15,30,70],center=true);
// joue berceau 1
color("#d29a3d") multmatrix([[1,0,0,170.5],[0,1,0,0],[0,0,1,240]]) cube([15,140,170],center=true);
// moyeu A -1
color("#97a7b3") multmatrix([[0,0,1,-185.5],[0,1,0,0],[-1,0,0,250]]) difference(){cylinder(d=90,h=15,center=true,$fn=64);cylinder(d=40,h=16,center=true,$fn=64);}
// arbre A -1
color("#97a7b3") multmatrix([[0,0,1,-248],[0,1,0,0],[-1,0,0,250]]) difference(){cylinder(d=40,h=140,center=true,$fn=64);cylinder(d=30,h=141,center=true,$fn=64);}
// disque A -1
color("#b9c6cf") multmatrix([[0,0,1,-198],[0,1,0,0],[-1,0,0,250]]) difference(){cylinder(d=320,h=10,center=true,$fn=64);cylinder(d=40,h=11,center=true,$fn=64);}
// reducteur A sortie
color("#cfd6dc") multmatrix([[0,0,1,186],[0,1,0,0],[-1,0,0,250]]) cylinder(d=100,h=16,center=true,$fn=64);
// reducteur A stator
color("#8295a3") multmatrix([[0,0,1,207],[0,1,0,0],[-1,0,0,250]]) cylinder(d=142,h=26,center=true,$fn=64);
// palier A 1 bas
color("#3e5164") multmatrix([[1,0,0,227.5],[0,1,0,0],[0,0,1,118.5]]) cube([15,170,213],center=true);
// palier A 1 haut
color("#3e5164") multmatrix([[1,0,0,227.5],[0,1,0,0],[0,0,1,302.5]]) cube([15,170,55],center=true);
// palier A 1 cote -1
color("#3e5164") multmatrix([[1,0,0,227.5],[0,1,0,-55],[0,0,1,250]]) cube([15,60,50],center=true);
// palier A 1 cote 1
color("#3e5164") multmatrix([[1,0,0,227.5],[0,1,0,55],[0,0,1,250]]) cube([15,60,50],center=true);
// adaptateur A
color("#e8edf1") multmatrix([[0,0,1,217],[0,1,0,0],[-1,0,0,250]]) cylinder(d=30,h=36,center=true,$fn=64);
// semelle A 1
color("#97a7b3") multmatrix([[1,0,0,265],[0,1,0,0],[0,0,1,6]]) cube([130,190,12],center=true);
// nervure A 1 -1
color("#3e5164") multmatrix([[1,0,0,277.5],[0,1,0,-80],[0,0,1,136]]) cube([85,10,248],center=true);
// nervure A 1 1
color("#3e5164") multmatrix([[1,0,0,277.5],[0,1,0,80],[0,0,1,136]]) cube([85,10,248],center=true);
// moteur A
color("#26313e") multmatrix([[1,0,0,279],[0,1,0,0],[0,0,1,250]]) cube([88,57,57],center=true);
// frein secours A
color("#b54545") multmatrix([[0,0,1,-272.5],[0,1,0,0],[-1,0,0,250]]) difference(){cylinder(d=108,h=45,center=true,$fn=64);cylinder(d=43,h=46,center=true,$fn=64);}
// support etrier -1
color("#3e5164") multmatrix([[1,0,0,-197],[0,1,0,-95],[0,0,1,52]]) cube([26,40,104],center=true);
// pont etrier
color("#97a7b3") multmatrix([[1,0,0,-198],[0,1,0,-100],[0,0,1,108]]) cube([38,30,8],center=true);
// patte etrier -1 -1
color("#97a7b3") multmatrix([[1,0,0,-210.5],[0,1,0,-100],[0,0,1,141]]) cube([5,30,58],center=true);
// plaquette -1 -1
color("#b54545") multmatrix([[1,0,0,-205.5],[0,1,0,-100],[0,0,1,156]]) cube([5,30,25],center=true);
// patte etrier -1 1
color("#97a7b3") multmatrix([[1,0,0,-185.5],[0,1,0,-100],[0,0,1,141]]) cube([5,30,58],center=true);
// plaquette -1 1
color("#b54545") multmatrix([[1,0,0,-190.5],[0,1,0,-100],[0,0,1,156]]) cube([5,30,25],center=true);
// vis serrage frein
color("#97a7b3") multmatrix([[0,0,1,-219.5],[0,1,0,-100],[-1,0,0,156]]) cylinder(d=10,h=21,center=true,$fn=64);
// molette serrage A
color("#b54545") multmatrix([[0,0,1,-236],[0,1,0,-100],[-1,0,0,156]]) cylinder(d=19,h=12,center=true,$fn=64);
// chape goupille
color("#3e5164") multmatrix([[1,0,0,-213.5],[0,1,0,85],[0,0,1,87]]) cube([9,20,126],center=true);
// goupille A
color("#b54545") multmatrix([[0,0,1,-219],[0,1,0,85],[-1,0,0,139]]) cylinder(d=8,h=22,center=true,$fn=64);
// doigt butee A
color("#b54545") multmatrix([[1,0,0,-208],[0,1,0,0],[0,0,1,398]]) cube([10,16,14],center=true);
// butee A -1
color("#b54545") multmatrix([[1,0,0,-214],[0,1,0,-126.5],[0,0,1,173]]) cube([10,16,16],center=true);
// colonne butee A -1
color("#3e5164") multmatrix([[1,0,0,-214],[0,1,0,-126.5],[0,0,1,82.5]]) cube([10,14,165],center=true);
// pied butee A -1
color("#3e5164") multmatrix([[1,0,0,-214],[0,1,0,-126.5],[0,0,1,6]]) cube([12,20,12],center=true);
// butee A 1
color("#b54545") multmatrix([[1,0,0,-214],[0,1,0,126.5],[0,0,1,173]]) cube([10,16,16],center=true);
// colonne butee A 1
color("#3e5164") multmatrix([[1,0,0,-214],[0,1,0,126.5],[0,0,1,82.5]]) cube([10,14,165],center=true);
// pied butee A 1
color("#3e5164") multmatrix([[1,0,0,-214],[0,1,0,126.5],[0,0,1,6]]) cube([12,20,12],center=true);
// manivelle equilibrage
color("#97a7b3") multmatrix([[1,0,0,-313],[0,1,0,0],[0,0,1,202.5]]) cube([10,50,55],center=true);
// manivelle joue -1
color("#97a7b3") multmatrix([[1,0,0,-313],[0,1,0,-22.5],[0,0,1,250]]) cube([10,5,40],center=true);
// manivelle joue 1
color("#97a7b3") multmatrix([[1,0,0,-313],[0,1,0,22.5],[0,0,1,250]]) cube([10,5,40],center=true);
// manivelle chapeau
color("#97a7b3") multmatrix([[1,0,0,-313],[0,1,0,0],[0,0,1,275]]) cube([10,50,10],center=true);
// maneton equilibrage
color("#97a7b3") multmatrix([[0,0,1,-323],[0,1,0,0],[-1,0,0,190]]) cylinder(d=12,h=10,center=true,$fn=64);
// patte verin
color("#3e5164") multmatrix([[1,0,0,-300],[0,1,0,125],[0,0,1,260]]) cube([60,60,520],center=true);
// bras verin
color("#97a7b3") multmatrix([[1,0,0,-300],[0,1,0,40],[0,0,1,500]]) cube([12,110,40],center=true);
// vis de detente
color("#b54545") multmatrix([[1,0,0,-303],[0,1,0,0],[0,0,1,545]]) cylinder(d=12,h=50,center=true,$fn=64);
// axe verin
color("#97a7b3") multmatrix([[0,0,1,-319],[0,1,0,0],[-1,0,0,500]]) cylinder(d=12,h=32,center=true,$fn=64);
// verin corps
color("#7a8a3a") multmatrix([[1,0,0,-329],[0,-1,0,0],[0,0,-1,425]]) cube([22,22,150],center=true);
// verin tige
color("#97a7b3") multmatrix([[1,0,0,-329],[0,-1,0,0],[0,0,-1,270]]) cube([10,10,160],center=true);
// plateau C
color("#278f85") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,262.5]]) cylinder(d=200,h=15,center=true,$fn=64);
// reducteur C sortie
color("#cfd6dc") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,247]]) cylinder(d=100,h=16,center=true,$fn=64);
// reducteur C stator
color("#8295a3") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,226]]) cylinder(d=142,h=26,center=true,$fn=64);
// flasque moteur C a
color("#97a7b3") multmatrix([[1,0,0,-27.5],[0,1,0,0],[0,0,1,200]]) cube([15,70,6],center=true);
// flasque moteur C b
color("#97a7b3") multmatrix([[1,0,0,27.5],[0,1,0,0],[0,0,1,200]]) cube([15,70,6],center=true);
// flasque moteur C c
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,-27.5],[0,0,1,200]]) cube([40,15,6],center=true);
// flasque moteur C d
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,27.5],[0,0,1,200]]) cube([40,15,6],center=true);
// adaptateur C
color("#e8edf1") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,216]]) cylinder(d=30,h=36,center=true,$fn=64);
// moteur C
color("#26313e") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,158.75]]) cube([57,57,76.5],center=true);
// pont berceau A a
color("#d29a3d") multmatrix([[1,0,0,-91.5],[0,1,0,0],[0,0,1,208]]) cube([143,240,10],center=true);
// pont berceau A b
color("#d29a3d") multmatrix([[1,0,0,91.5],[0,1,0,0],[0,0,1,208]]) cube([143,240,10],center=true);
// pont berceau A c
color("#d29a3d") multmatrix([[1,0,0,0],[0,1,0,-70],[0,0,1,208]]) cube([40,100,10],center=true);
// pont berceau A d
color("#d29a3d") multmatrix([[1,0,0,0],[0,1,0,70],[0,0,1,208]]) cube([40,100,10],center=true);
// aile berceau A -1
color("#d29a3d") multmatrix([[1,0,0,0],[0,1,0,-100],[0,0,1,183]]) cube([326,10,40],center=true);
// fond berceau A rive -1
color("#d29a3d") multmatrix([[1,0,0,0],[0,1,0,-80],[0,0,1,159]]) cube([326,80,8],center=true);
// fond berceau A bout -1
color("#d29a3d") multmatrix([[1,0,0,-101.5],[0,1,0,0],[0,0,1,159]]) cube([123,80,8],center=true);
// aile berceau A 1
color("#d29a3d") multmatrix([[1,0,0,0],[0,1,0,100],[0,0,1,183]]) cube([326,10,40],center=true);
// fond berceau A rive 1
color("#d29a3d") multmatrix([[1,0,0,0],[0,1,0,80],[0,0,1,159]]) cube([326,80,8],center=true);
// fond berceau A bout 1
color("#d29a3d") multmatrix([[1,0,0,101.5],[0,1,0,0],[0,0,1,159]]) cube([123,80,8],center=true);
// patin frein C
color("#b54545") multmatrix([[1,0,0,0],[0,1,0,-103],[0,0,1,261.5]]) cube([40,6,13],center=true);
// patte bride C
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,-112],[0,0,1,241]]) cube([50,12,56],center=true);
// vis serrage C
color("#b54545") multmatrix([[1,0,0,0],[0,0,-1,-122],[0,1,0,261]]) cylinder(d=10,h=8,center=true,$fn=64);
// vis palette -1 -1
color("#59656e") multmatrix([[1,0,0,-55],[0,1,0,-55],[0,0,1,252]]) cylinder(d=10,h=6,center=true,$fn=64);
// vis cube -1 -1
color("#59656e") multmatrix([[1,0,0,-40],[0,1,0,-40],[0,0,1,274]]) cylinder(d=13,h=8,center=true,$fn=64);
// vis palette -1 1
color("#59656e") multmatrix([[1,0,0,-55],[0,1,0,55],[0,0,1,252]]) cylinder(d=10,h=6,center=true,$fn=64);
// vis cube -1 1
color("#59656e") multmatrix([[1,0,0,-40],[0,1,0,40],[0,0,1,274]]) cylinder(d=13,h=8,center=true,$fn=64);
// vis palette 1 -1
color("#59656e") multmatrix([[1,0,0,55],[0,1,0,-55],[0,0,1,252]]) cylinder(d=10,h=6,center=true,$fn=64);
// vis cube 1 -1
color("#59656e") multmatrix([[1,0,0,40],[0,1,0,-40],[0,0,1,274]]) cylinder(d=13,h=8,center=true,$fn=64);
// vis palette 1 1
color("#59656e") multmatrix([[1,0,0,55],[0,1,0,55],[0,0,1,252]]) cylinder(d=10,h=6,center=true,$fn=64);
// vis cube 1 1
color("#59656e") multmatrix([[1,0,0,40],[0,1,0,40],[0,0,1,274]]) cylinder(d=13,h=8,center=true,$fn=64);
// palette
color("#b9c6cf") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,277.5]]) cube([130,130,15],center=true);
// brut témoin
color("#ddba68") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,385]]) cube([200,200,200],center=true);
// semelle Y -1
color("#3e5164") multmatrix([[1,0,0,-375],[0,1,0,120],[0,0,1,5]]) cube([42,772,10],center=true);
// rail Y -1
color("#cbd8e1") multmatrix([[1,0,0,-375],[0,1,0,120],[0,0,1,21]]) cube([22,760,22],center=true);
// vis Y -1
color("#97a7b3") multmatrix([[1,0,0,-407],[0,0,-1,120],[0,1,0,18]]) cylinder(d=14,h=760,center=true,$fn=64);
// moteur Y -1
color("#26313e") multmatrix([[1,0,0,-407],[0,1,0,-290],[0,0,1,30]]) cube([48,44,48],center=true);
// patte moteur Y -1
color("#97a7b3") multmatrix([[1,0,0,-407],[0,1,0,-290],[0,0,1,5]]) cube([52,50,10],center=true);
// pied portique -1
color("#2c749b") multmatrix([[1,0,0,-375],[0,1,0,132],[0,0,1,47]]) cube([86,240,30],center=true);
// patin Y -1 -1
color("#2c749b") multmatrix([[1,0,0,-375],[0,1,0,37],[0,0,1,25]]) cube([44,42,30],center=true);
// patin Y -1 1
color("#2c749b") multmatrix([[1,0,0,-375],[0,1,0,227],[0,0,1,25]]) cube([44,42,30],center=true);
// noix Y -1
color("#97a7b3") multmatrix([[1,0,0,-407],[0,1,0,132],[0,0,1,29]]) cube([30,35,34],center=true);
// montant portique -1
color("#3e5164") multmatrix([[1,0,0,-375],[0,1,0,192],[0,0,1,357.5]]) cube([60,120,595],center=true);
// semelle Y 1
color("#3e5164") multmatrix([[1,0,0,375],[0,1,0,120],[0,0,1,5]]) cube([42,772,10],center=true);
// rail Y 1
color("#cbd8e1") multmatrix([[1,0,0,375],[0,1,0,120],[0,0,1,21]]) cube([22,760,22],center=true);
// vis Y 1
color("#97a7b3") multmatrix([[1,0,0,407],[0,0,-1,120],[0,1,0,18]]) cylinder(d=14,h=760,center=true,$fn=64);
// moteur Y 1
color("#26313e") multmatrix([[1,0,0,407],[0,1,0,-290],[0,0,1,30]]) cube([48,44,48],center=true);
// patte moteur Y 1
color("#97a7b3") multmatrix([[1,0,0,407],[0,1,0,-290],[0,0,1,5]]) cube([52,50,10],center=true);
// pied portique 1
color("#2c749b") multmatrix([[1,0,0,375],[0,1,0,132],[0,0,1,47]]) cube([86,240,30],center=true);
// patin Y 1 -1
color("#2c749b") multmatrix([[1,0,0,375],[0,1,0,37],[0,0,1,25]]) cube([44,42,30],center=true);
// patin Y 1 1
color("#2c749b") multmatrix([[1,0,0,375],[0,1,0,227],[0,0,1,25]]) cube([44,42,30],center=true);
// noix Y 1
color("#97a7b3") multmatrix([[1,0,0,407],[0,1,0,132],[0,0,1,29]]) cube([30,35,34],center=true);
// montant portique 1
color("#3e5164") multmatrix([[1,0,0,375],[0,1,0,192],[0,0,1,357.5]]) cube([60,120,595],center=true);
// traverse portique -1
color("#3e5164") multmatrix([[1,0,0,0],[0,1,0,202],[0,0,1,605]]) cube([810,120,60],center=true);
// traverse portique 1
color("#3e5164") multmatrix([[1,0,0,0],[0,1,0,202],[0,0,1,665]]) cube([810,120,60],center=true);
// plaque rails X
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,143],[0,0,1,635]]) cube([660,12,126],center=true);
// rail X -1
color("#cbd8e1") multmatrix([[1,0,0,0],[0,1,0,127],[0,0,1,597]]) cube([640,20,18],center=true);
// rail X 1
color("#cbd8e1") multmatrix([[1,0,0,0],[0,1,0,127],[0,0,1,673]]) cube([640,20,18],center=true);
// vis X
color("#97a7b3") multmatrix([[0,0,1,30],[0,1,0,123],[-1,0,0,635]]) cylinder(d=14,h=760,center=true,$fn=64);
// moteur X
color("#26313e") multmatrix([[1,0,0,431],[0,1,0,123],[0,0,1,635]]) cube([42,52,52],center=true);
// support moteur X
color("#97a7b3") multmatrix([[1,0,0,408],[0,1,0,141],[0,0,1,635]]) cube([30,28,56],center=true);
// chariot X
color("#2c749b") multmatrix([[1,0,0,0],[0,1,0,105],[0,0,1,650]]) cube([190,12,176],center=true);
// patin X -1 -1
color("#2c749b") multmatrix([[1,0,0,-70],[0,1,0,124],[0,0,1,597]]) cube([40,26,34],center=true);
// patin X -1 1
color("#2c749b") multmatrix([[1,0,0,-70],[0,1,0,124],[0,0,1,673]]) cube([40,26,34],center=true);
// patin X 1 -1
color("#2c749b") multmatrix([[1,0,0,70],[0,1,0,124],[0,0,1,597]]) cube([40,26,34],center=true);
// patin X 1 1
color("#2c749b") multmatrix([[1,0,0,70],[0,1,0,124],[0,0,1,673]]) cube([40,26,34],center=true);
// noix X
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,123],[0,0,1,635]]) cube([34,22,30],center=true);
// patin Z -1 -1
color("#2c749b") multmatrix([[1,0,0,-46],[0,1,0,87],[0,0,1,580]]) cube([34,24,34],center=true);
// patin Z -1 1
color("#2c749b") multmatrix([[1,0,0,-46],[0,1,0,87],[0,0,1,720]]) cube([34,24,34],center=true);
// patin Z 1 -1
color("#2c749b") multmatrix([[1,0,0,46],[0,1,0,87],[0,0,1,580]]) cube([34,24,34],center=true);
// patin Z 1 1
color("#2c749b") multmatrix([[1,0,0,46],[0,1,0,87],[0,0,1,720]]) cube([34,24,34],center=true);
// noix Z fixe
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,86],[0,0,1,650]]) cube([32,26,38],center=true);
// coulant Z
color("#2c749b") multmatrix([[1,0,0,0],[0,1,0,55],[0,0,1,825]]) cube([102,36,530],center=true);
// rail Z sur coulant -1
color("#cbd8e1") multmatrix([[1,0,0,-46],[0,1,0,80],[0,0,1,827.5]]) cube([18,14,537],center=true);
// rail Z sur coulant 1
color("#cbd8e1") multmatrix([[1,0,0,46],[0,1,0,80],[0,0,1,827.5]]) cube([18,14,537],center=true);
// vis Z sur coulant
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,84],[0,0,1,834]]) cylinder(d=14,h=548,center=true,$fn=64);
// support haut Z
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,75],[0,0,1,1099]]) cube([92,62,18],center=true);
// moteur Z sur coulant
color("#26313e") multmatrix([[1,0,0,0],[0,1,0,87],[0,0,1,1136]]) cube([57,57,56],center=true);
// frein Z
color("#b54545") multmatrix([[1,0,0,0],[0,1,0,87],[0,0,1,1180]]) cube([57,57,32],center=true);
// collier broche bas
color("#3e5164") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,600]]) cube([86,52,24],center=true);
// collier broche haut
color("#3e5164") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,658]]) cube([86,52,24],center=true);
// broche
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,628]]) cylinder(d=62,h=120,center=true,$fn=64);
// nez de broche
color("#3e5164") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,562]]) cylinder(d=34,h=14,center=true,$fn=64);
// equerre broche 70
color("#3e5164") multmatrix([[1,0,0,0],[0,1,0,31.5],[0,0,1,600]]) cube([86,11,24],center=true);
// equerre broche 128
color("#3e5164") multmatrix([[1,0,0,0],[0,1,0,31.5],[0,0,1,658]]) cube([86,11,24],center=true);
// fraise
color("#cfb26b") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,542.5]]) cylinder(d=6,h=25,center=true,$fn=64);
if(carters){
}
