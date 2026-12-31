// SPDX-License-Identifier: GPL-3.0-only
// Généré (pose neutre). Modèle d’encombrement : NE PAS IMPRIMER NI USINER.
carters=true;
// banc
color("#344853") multmatrix([[1,0,0,0],[0,1,0,80],[0,0,1,-12]]) cube([820,860,24],center=true);
// semelle A -1
color("#97a7b3") multmatrix([[1,0,0,-231],[0,1,0,0],[0,0,1,12]]) cube([62,168,24],center=true);
// palier A -1
color("#3e5164") multmatrix([[1,0,0,-230],[0,1,0,0],[0,0,1,202]]) cube([60,132,356],center=true);
// joue berceau -1
color("#d29a3d") multmatrix([[1,0,0,-181],[0,1,0,0],[0,0,1,223.5]]) cube([36,140,293],center=true);
// semelle A 1
color("#97a7b3") multmatrix([[1,0,0,231],[0,1,0,0],[0,0,1,12]]) cube([62,168,24],center=true);
// palier A 1
color("#3e5164") multmatrix([[1,0,0,230],[0,1,0,0],[0,0,1,202]]) cube([60,132,356],center=true);
// joue berceau 1
color("#d29a3d") multmatrix([[1,0,0,181],[0,1,0,0],[0,0,1,223.5]]) cube([36,140,293],center=true);
// roulement A 6008
color("#e8edf1") multmatrix([[0,0,1,-230],[0,1,0,0],[-1,0,0,330]]) difference(){cylinder(d=68,h=15,center=true,$fn=64);cylinder(d=40,h=16,center=true,$fn=64);}
// roulement A 7008 paire
color("#e8edf1") multmatrix([[0,0,1,230],[0,1,0,0],[-1,0,0,330]]) difference(){cylinder(d=68,h=30,center=true,$fn=64);cylinder(d=40,h=31,center=true,$fn=64);}
// couvercle A -1
color("#97a7b3") multmatrix([[0,0,1,-262.5],[0,1,0,0],[-1,0,0,330]]) difference(){cylinder(d=92,h=5,center=true,$fn=64);cylinder(d=44,h=6,center=true,$fn=64);}
// entretoise A -1
color("#97a7b3") multmatrix([[0,0,1,-248.75],[0,1,0,0],[-1,0,0,330]]) difference(){cylinder(d=48,h=22.5,center=true,$fn=64);cylinder(d=40,h=23.5,center=true,$fn=64);}
// ecrou KMT8
color("#5d6b77") multmatrix([[0,0,1,256],[0,1,0,0],[-1,0,0,330]]) difference(){cylinder(d=65,h=22,center=true,$fn=64);cylinder(d=40,h=23,center=true,$fn=64);}
// couvercle A 1
color("#97a7b3") multmatrix([[0,0,1,269.5],[0,1,0,0],[-1,0,0,330]]) difference(){cylinder(d=92,h=5,center=true,$fn=64);cylinder(d=69,h=6,center=true,$fn=64);}
// arbre A -1
color("#97a7b3") multmatrix([[0,0,1,-223],[0,1,0,0],[-1,0,0,330]]) cylinder(d=40,h=120,center=true,$fn=64);
// arbre A 1
color("#97a7b3") multmatrix([[0,0,1,237.5],[0,1,0,0],[-1,0,0,330]]) cylinder(d=40,h=149,center=true,$fn=64);
// disque frein A -1
color("#97a7b3") multmatrix([[0,0,1,-276],[0,1,0,0],[-1,0,0,330]]) cylinder(d=160,h=8,center=true,$fn=64);
// support etrier -1
color("#3e5164") multmatrix([[1,0,0,-276],[0,1,0,0],[0,0,1,122]]) cube([28,120,244],center=true);
// patte etrier -1 -1
color("#3e5164") multmatrix([[1,0,0,-285],[0,1,0,0],[0,0,1,250]]) cube([10,30,12],center=true);
// plaquette -1 -1
color("#b54545") multmatrix([[1,0,0,-285],[0,1,0,0],[0,0,1,268]]) cube([10,30,24],center=true);
// patte etrier -1 1
color("#3e5164") multmatrix([[1,0,0,-267],[0,1,0,0],[0,0,1,250]]) cube([10,30,12],center=true);
// plaquette -1 1
color("#b54545") multmatrix([[1,0,0,-267],[0,1,0,0],[0,0,1,268]]) cube([10,30,24],center=true);
// doigt butee A
color("#b54545") multmatrix([[1,0,0,-268],[0,1,0,0],[0,0,1,418]]) cube([8,16,16],center=true);
// butee A -1
color("#b54545") multmatrix([[1,0,0,-267],[0,1,0,-71.2],[0,0,1,278.3]]) cube([8,16,16],center=true);
// colonne butee A -1
color("#3e5164") multmatrix([[1,0,0,-267],[0,1,0,-71.2],[0,0,1,135.15]]) cube([8,14,270.3],center=true);
// pied butee A -1
color("#3e5164") multmatrix([[1,0,0,-267],[0,1,0,-71.2],[0,0,1,8]]) cube([8,20,16],center=true);
// butee A 1
color("#b54545") multmatrix([[1,0,0,-267],[0,1,0,71.2],[0,0,1,278.3]]) cube([8,16,16],center=true);
// colonne butee A 1
color("#3e5164") multmatrix([[1,0,0,-267],[0,1,0,71.2],[0,0,1,135.15]]) cube([8,14,270.3],center=true);
// pied butee A 1
color("#3e5164") multmatrix([[1,0,0,-267],[0,1,0,71.2],[0,0,1,8]]) cube([8,20,16],center=true);
// manivelle equilibrage
color("#97a7b3") multmatrix([[1,0,0,-288],[0,1,0,0],[0,0,1,370]]) cube([10,30,110],center=true);
// maneton equilibrage
color("#97a7b3") multmatrix([[0,0,1,-299],[0,1,0,0],[-1,0,0,410]]) cylinder(d=14,h=12,center=true,$fn=64);
// patte verin
color("#3e5164") multmatrix([[1,0,0,-300],[0,1,0,0],[0,0,1,40]]) cube([12,30,80],center=true);
// verin corps
color("#7a8a3a") multmatrix([[1,0,0,-300],[0,1,0,0],[0,0,1,165]]) cube([14,14,170],center=true);
// verin tige
color("#97a7b3") multmatrix([[1,0,0,-300],[0,1,0,0],[0,0,1,325]]) cube([7,7,170],center=true);
// poulie A
color("#c9a277") multmatrix([[0,0,1,294],[0,1,0,0],[-1,0,0,330]]) cylinder(d=184.26,h=31,center=true,$fn=64);
// poulie relais petite
color("#c9a277") multmatrix([[0,0,1,294],[0,1,0,162.931278],[-1,0,0,150]]) cylinder(d=47.38,h=31,center=true,$fn=64);
// poulie relais grande
color("#c9a277") multmatrix([[0,0,1,222],[0,1,0,162.931278],[-1,0,0,150]]) cylinder(d=149.24,h=21,center=true,$fn=64);
// pignon moteur A
color("#c9a277") multmatrix([[0,0,1,222],[0,1,0,317.160879],[-1,0,0,150]]) cylinder(d=34.66,h=21,center=true,$fn=64);
// arbre relais
color("#97a7b3") multmatrix([[0,0,1,243.5],[0,1,0,162.931278],[-1,0,0,150]]) cylinder(d=20,h=65,center=true,$fn=64);
// arbre relais bout
color("#97a7b3") multmatrix([[0,0,1,293.5],[0,1,0,162.931278],[-1,0,0,150]]) cylinder(d=16,h=35,center=true,$fn=64);
// roulement relais 6004 int
color("#e8edf1") multmatrix([[0,0,1,248.5],[0,1,0,162.931278],[-1,0,0,150]]) difference(){cylinder(d=42,h=12,center=true,$fn=64);cylinder(d=20,h=13,center=true,$fn=64);}
// roulement relais 6004 ext
color("#e8edf1") multmatrix([[0,0,1,271],[0,1,0,162.931278],[-1,0,0,150]]) difference(){cylinder(d=42,h=12,center=true,$fn=64);cylinder(d=20,h=13,center=true,$fn=64);}
// logement relais
color("#3e5164") multmatrix([[1,0,0,259.5],[0,1,0,162.931278],[0,0,1,150]]) cube([35,56,56],center=true);
// platine relais
color("#97a7b3") multmatrix([[1,0,0,239],[0,1,0,162.931278],[0,0,1,112.5]]) cube([6,110,225],center=true);
// pied platine relais
color("#3e5164") multmatrix([[1,0,0,254],[0,1,0,162.931278],[0,0,1,6]]) cube([36,130,12],center=true);
// bride logement relais
color("#3e5164") multmatrix([[1,0,0,243.5],[0,0.671081,0.741384,162.931278],[0,-0.741384,0.671081,150]]) cube([3,84,84],center=true);
// vis tension A2
color("#d0d6da") multmatrix([[1,0,0,247],[0,0.671081,0.741384,123.337487],[0,-0.741384,0.671081,193.741647]]) cube([6,34,6],center=true);
// contre-ecrou A2
color("#59656e") multmatrix([[1,0,0,247],[0,0.671081,0.741384,114.613431],[0,-0.741384,0.671081,203.379637]]) cube([10,5,10],center=true);
// butee vis A2
color("#3e5164") multmatrix([[1,0,0,247],[0,0.671081,0.741384,108.5737],[0,-0.741384,0.671081,210.052092]]) cube([10,10,16],center=true);
// vis blocage relais -1 -1
color("#59656e") multmatrix([[0,0,1,247.5],[0,1,0,114.907466],[-1,0,0,152.39029]]) cylinder(d=10,h=5,center=true,$fn=64);
// vis blocage relais -1 1
color("#59656e") multmatrix([[0,0,1,247.5],[0,1,0,165.321568],[-1,0,0,198.023812]]) cylinder(d=10,h=5,center=true,$fn=64);
// vis blocage relais 1 -1
color("#59656e") multmatrix([[0,0,1,247.5],[0,1,0,160.540988],[-1,0,0,101.976188]]) cylinder(d=10,h=5,center=true,$fn=64);
// vis blocage relais 1 1
color("#59656e") multmatrix([[0,0,1,247.5],[0,1,0,210.95509],[-1,0,0,147.60971]]) cylinder(d=10,h=5,center=true,$fn=64);
// moteur A
color("#26313e") multmatrix([[1,0,0,161.75],[0,1,0,317.160879],[0,0,1,150]]) cube([76.5,57,57],center=true);
// platine moteur A
color("#3e5164") multmatrix([[1,0,0,203],[0,1,0,317.160879],[0,0,1,93]]) cube([6,84,186],center=true);
// pied platine moteur A
color("#3e5164") multmatrix([[1,0,0,221],[0,1,0,317.160879],[0,0,1,5]]) cube([36,84,10],center=true);
// vis blocage moteur A -1 -1
color("#59656e") multmatrix([[1,0,0,212],[0,1,0,287.160879],[0,0,1,12.5]]) cylinder(d=10,h=5,center=true,$fn=64);
// vis blocage moteur A -1 1
color("#59656e") multmatrix([[1,0,0,212],[0,1,0,347.160879],[0,0,1,12.5]]) cylinder(d=10,h=5,center=true,$fn=64);
// vis blocage moteur A 1 -1
color("#59656e") multmatrix([[1,0,0,230],[0,1,0,287.160879],[0,0,1,12.5]]) cylinder(d=10,h=5,center=true,$fn=64);
// vis blocage moteur A 1 1
color("#59656e") multmatrix([[1,0,0,230],[0,1,0,347.160879],[0,0,1,12.5]]) cylinder(d=10,h=5,center=true,$fn=64);
// butee vis A1
color("#3e5164") multmatrix([[1,0,0,221],[0,1,0,251.160879],[0,0,1,8]]) cube([16,8,16],center=true);
// vis tension A1
color("#d0d6da") multmatrix([[1,0,0,221],[0,1,0,265.160879],[0,0,1,6]]) cube([6,24,6],center=true);
// contre-ecrou A1
color("#59656e") multmatrix([[1,0,0,221],[0,1,0,258.160879],[0,0,1,6]]) cube([10,5,10],center=true);
// courroie A2 -1
color("#222222") multmatrix([[1,0,0,294],[0,-0.522147,0.852856,51.854701],[0,-0.852856,-0.522147,191.634553]]) cube([25,3.6,232.943272],center=true);
// courroie A2 1
color("#222222") multmatrix([[1,0,0,294],[0,-0.90049,0.434877,132.532408],[0,-0.434877,-0.90049,264.661898]]) cube([25,3.6,232.943272],center=true);
// courroie A1 -1
color("#222222") multmatrix([[1,0,0,222],[0,0.371459,0.928449,256.678163],[0,-0.928449,0.371459,108.428683]]) cube([15,3.6,143.194363],center=true);
// courroie A1 1
color("#222222") multmatrix([[1,0,0,222],[0,-0.371459,0.928449,256.678163],[0,-0.928449,-0.371459,191.571317]]) cube([15,3.6,143.194363],center=true);
// patte carter A
color("#3e5164") multmatrix([[1,0,0,304],[0,1,0,45],[0,0,1,38]]) cube([2,20,76],center=true);
// patte carter A haut
color("#3e5164") multmatrix([[1,0,0,309],[0,1,0,45],[0,0,1,75]]) cube([12,20,4],center=true);
// plateau C
color("#278f85") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,175]]) cylinder(d=300,h=20,center=true,$fn=64);
// bossage de centrage
color("#3aa89c") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,161]]) cylinder(d=91,h=8,center=true,$fn=64);
// moyeu C
color("#3aa89c") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,149]]) cylinder(d=80,h=16,center=true,$fn=64);
// RB8016 bague int
color("#e8edf1") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,149]]) difference(){cylinder(d=97,h=16,center=true,$fn=64);cylinder(d=80,h=17,center=true,$fn=64);}
// RB8016 bague ext
color("#e8edf1") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,149]]) difference(){cylinder(d=120,h=16,center=true,$fn=64);cylinder(d=99,h=17,center=true,$fn=64);}
// couvercle C
color("#8295a3") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,159.5]]) difference(){cylinder(d=180,h=5,center=true,$fn=64);cylinder(d=111,h=6,center=true,$fn=64);}
// logement C
color("#8295a3") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,149]]) difference(){cylinder(d=180,h=16,center=true,$fn=64);cylinder(d=120,h=17,center=true,$fn=64);}
// fond de logement C
color("#8295a3") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,139]]) difference(){cylinder(d=180,h=4,center=true,$fn=64);cylinder(d=111,h=5,center=true,$fn=64);}
// bride interne C
color("#3aa89c") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,138]]) difference(){cylinder(d=91,h=6,center=true,$fn=64);cylinder(d=40,h=7,center=true,$fn=64);}
// bout d arbre C
color("#3aa89c") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,117]]) cylinder(d=40,h=36,center=true,$fn=64);
// graisseur C
color("#e0c040") multmatrix([[1,0,0,0],[0,0,-1,-95],[0,1,0,140.5]]) cylinder(d=6,h=10,center=true,$fn=64);
// poulie C
color("#c9a277") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,112]]) cylinder(d=184.3,h=22,center=true,$fn=64);
// pignon C
color("#c9a277") multmatrix([[1,0,0,127.314996],[0,1,0,0],[0,0,1,112]]) cylinder(d=34.7,h=22,center=true,$fn=64);
// moteur C
color("#26313e") multmatrix([[1,0,0,127.314996],[0,1,0,0],[0,0,1,52.75]]) cube([57,57,76.5],center=true);
// platine moteur C
color("#97a7b3") multmatrix([[1,0,0,127.314996],[0,1,0,0],[0,0,1,95]]) cube([58,104,8],center=true);
// colonnette C -1 -1
color("#97a7b3") multmatrix([[1,0,0,109.314996],[0,1,0,-46],[0,0,1,113]]) cube([10,10,28],center=true);
// vis blocage moteur C -1 -1
color("#59656e") multmatrix([[1,0,0,109.314996],[0,1,0,-46],[0,0,1,88.5]]) cylinder(d=10,h=5,center=true,$fn=64);
// colonnette C -1 1
color("#97a7b3") multmatrix([[1,0,0,109.314996],[0,1,0,46],[0,0,1,113]]) cube([10,10,28],center=true);
// vis blocage moteur C -1 1
color("#59656e") multmatrix([[1,0,0,109.314996],[0,1,0,46],[0,0,1,88.5]]) cylinder(d=10,h=5,center=true,$fn=64);
// colonnette C 1 -1
color("#97a7b3") multmatrix([[1,0,0,145.314996],[0,1,0,-46],[0,0,1,113]]) cube([10,10,28],center=true);
// vis blocage moteur C 1 -1
color("#59656e") multmatrix([[1,0,0,145.314996],[0,1,0,-46],[0,0,1,88.5]]) cylinder(d=10,h=5,center=true,$fn=64);
// colonnette C 1 1
color("#97a7b3") multmatrix([[1,0,0,145.314996],[0,1,0,46],[0,0,1,113]]) cube([10,10,28],center=true);
// vis blocage moteur C 1 1
color("#59656e") multmatrix([[1,0,0,145.314996],[0,1,0,46],[0,0,1,88.5]]) cylinder(d=10,h=5,center=true,$fn=64);
// vis tension C
color("#d0d6da") multmatrix([[1,0,0,163.157498],[0,1,0,0],[0,0,1,95]]) cube([13.685004,6,6],center=true);
// tete vis tension C
color("#59656e") multmatrix([[0,0,1,172.5],[0,1,0,0],[-1,0,0,95]]) cylinder(d=10,h=5,center=true,$fn=64);
// courroie C -1
color("#222222") multmatrix([[0.80921,-0.587519,0,95.107399],[0.587519,0.80921,0,-43.317025],[0,0,1,112]]) cube([103.0246,3.6,15],center=true);
// courroie C 1
color("#222222") multmatrix([[0.80921,0.587519,0,95.107399],[-0.587519,0.80921,0,43.317025],[0,0,1,112]]) cube([103.0246,3.6,15],center=true);
// pont berceau A cote -1
color("#d29a3d") multmatrix([[1,0,0,0],[0,1,0,-92.5],[0,0,1,132]]) cube([398,55,10],center=true);
// pont berceau A bout -1
color("#d29a3d") multmatrix([[1,0,0,-132],[0,1,0,0],[0,0,1,132]]) cube([134,130,10],center=true);
// aile berceau A -1
color("#d29a3d") multmatrix([[1,0,0,0],[0,1,0,-115],[0,0,1,102]]) cube([398,10,50],center=true);
// traverse logement C -1
color("#d29a3d") multmatrix([[1,0,0,0],[0,1,0,-63],[0,0,1,132]]) cube([130,10,10],center=true);
// pont berceau A cote 1
color("#d29a3d") multmatrix([[1,0,0,0],[0,1,0,92.5],[0,0,1,132]]) cube([398,55,10],center=true);
// pont berceau A bout 1
color("#d29a3d") multmatrix([[1,0,0,132],[0,1,0,0],[0,0,1,132]]) cube([134,130,10],center=true);
// aile berceau A 1
color("#d29a3d") multmatrix([[1,0,0,0],[0,1,0,115],[0,0,1,102]]) cube([398,10,50],center=true);
// traverse logement C 1
color("#d29a3d") multmatrix([[1,0,0,0],[0,1,0,63],[0,0,1,132]]) cube([130,10,10],center=true);
// fond berceau A plein
color("#d29a3d") multmatrix([[1,0,0,-54.5],[0,1,0,0],[0,0,1,81]]) cube([289,240,8],center=true);
// fond berceau A rive -1
color("#d29a3d") multmatrix([[1,0,0,126.5],[0,1,0,-86],[0,0,1,81]]) cube([73,68,8],center=true);
// fond berceau A rive 1
color("#d29a3d") multmatrix([[1,0,0,126.5],[0,1,0,86],[0,0,1,81]]) cube([73,68,8],center=true);
// fond berceau A bout
color("#d29a3d") multmatrix([[1,0,0,181],[0,1,0,0],[0,0,1,81]]) cube([36,240,8],center=true);
// patte bride C
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,131.5],[0,0,1,145]]) cube([50,50,16],center=true);
// bride plateau C dos
color("#b54545") multmatrix([[1,0,0,0],[0,1,0,163],[0,0,1,172]]) cube([50,20,38],center=true);
// bride plateau C mors haut
color("#b54545") multmatrix([[1,0,0,0],[0,1,0,148],[0,0,1,188]]) cube([50,10,5],center=true);
// bride plateau C mors bas
color("#b54545") multmatrix([[1,0,0,0],[0,1,0,148],[0,0,1,161]]) cube([50,10,6],center=true);
// interface de fixation
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,200]]) cube([180,180,30],center=true);
// palette
color("#b9c6cf") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,222.5]]) cube([180,180,15],center=true);
// vis palette x-1
color("#59656e") multmatrix([[0,0,1,-92],[0,1,0,0],[-1,0,0,222.5]]) cylinder(d=10,h=4,center=true,$fn=64);
// vis palette y-1
color("#59656e") multmatrix([[1,0,0,0],[0,0,-1,-92],[0,1,0,222.5]]) cylinder(d=10,h=4,center=true,$fn=64);
// vis palette x1
color("#59656e") multmatrix([[0,0,1,92],[0,1,0,0],[-1,0,0,222.5]]) cylinder(d=10,h=4,center=true,$fn=64);
// vis palette y1
color("#59656e") multmatrix([[1,0,0,0],[0,0,-1,92],[0,1,0,222.5]]) cylinder(d=10,h=4,center=true,$fn=64);
// brut témoin
color("#ddba68") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,330]]) cube([200,200,200],center=true);
// semelle Y -1
color("#3e5164") multmatrix([[1,0,0,-350],[0,1,0,120],[0,0,1,5]]) cube([42,692,10],center=true);
// rail Y -1
color("#cbd8e1") multmatrix([[1,0,0,-350],[0,1,0,120],[0,0,1,21]]) cube([22,680,22],center=true);
// vis Y -1
color("#97a7b3") multmatrix([[1,0,0,-382],[0,0,-1,120],[0,1,0,18]]) cylinder(d=14,h=680,center=true,$fn=64);
// moteur Y -1
color("#26313e") multmatrix([[1,0,0,-382],[0,1,0,-250],[0,0,1,30]]) cube([48,44,48],center=true);
// patte moteur Y -1
color("#97a7b3") multmatrix([[1,0,0,-382],[0,1,0,-250],[0,0,1,5]]) cube([52,50,10],center=true);
// pied portique -1
color("#2c749b") multmatrix([[1,0,0,-350],[0,1,0,132],[0,0,1,47]]) cube([86,180,30],center=true);
// patin Y -1 -1
color("#2c749b") multmatrix([[1,0,0,-350],[0,1,0,67],[0,0,1,25]]) cube([44,42,30],center=true);
// patin Y -1 1
color("#2c749b") multmatrix([[1,0,0,-350],[0,1,0,197],[0,0,1,25]]) cube([44,42,30],center=true);
// noix Y -1
color("#97a7b3") multmatrix([[1,0,0,-382],[0,1,0,132],[0,0,1,29]]) cube([30,35,34],center=true);
// montant portique -1
color("#3e5164") multmatrix([[1,0,0,-350],[0,1,0,192],[0,0,1,390]]) cube([60,112,660],center=true);
// semelle Y 1
color("#3e5164") multmatrix([[1,0,0,350],[0,1,0,120],[0,0,1,5]]) cube([42,692,10],center=true);
// rail Y 1
color("#cbd8e1") multmatrix([[1,0,0,350],[0,1,0,120],[0,0,1,21]]) cube([22,680,22],center=true);
// vis Y 1
color("#97a7b3") multmatrix([[1,0,0,382],[0,0,-1,120],[0,1,0,18]]) cylinder(d=14,h=680,center=true,$fn=64);
// moteur Y 1
color("#26313e") multmatrix([[1,0,0,382],[0,1,0,-250],[0,0,1,30]]) cube([48,44,48],center=true);
// patte moteur Y 1
color("#97a7b3") multmatrix([[1,0,0,382],[0,1,0,-250],[0,0,1,5]]) cube([52,50,10],center=true);
// pied portique 1
color("#2c749b") multmatrix([[1,0,0,350],[0,1,0,132],[0,0,1,47]]) cube([86,180,30],center=true);
// patin Y 1 -1
color("#2c749b") multmatrix([[1,0,0,350],[0,1,0,67],[0,0,1,25]]) cube([44,42,30],center=true);
// patin Y 1 1
color("#2c749b") multmatrix([[1,0,0,350],[0,1,0,197],[0,0,1,25]]) cube([44,42,30],center=true);
// noix Y 1
color("#97a7b3") multmatrix([[1,0,0,382],[0,1,0,132],[0,0,1,29]]) cube([30,35,34],center=true);
// montant portique 1
color("#3e5164") multmatrix([[1,0,0,350],[0,1,0,192],[0,0,1,390]]) cube([60,112,660],center=true);
// traverse portique
color("#3e5164") multmatrix([[1,0,0,0],[0,1,0,192],[0,0,1,700]]) cube([760,100,150],center=true);
// plaque rails X
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,143],[0,0,1,700]]) cube([640,12,126],center=true);
// rail X -1
color("#cbd8e1") multmatrix([[1,0,0,0],[0,1,0,127],[0,0,1,662]]) cube([620,20,18],center=true);
// rail X 1
color("#cbd8e1") multmatrix([[1,0,0,0],[0,1,0,127],[0,0,1,738]]) cube([620,20,18],center=true);
// vis X
color("#97a7b3") multmatrix([[0,0,1,37.5],[0,1,0,123],[-1,0,0,700]]) cylinder(d=14,h=695,center=true,$fn=64);
// moteur X
color("#26313e") multmatrix([[1,0,0,405],[0,1,0,123],[0,0,1,700]]) cube([42,52,52],center=true);
// support moteur X
color("#97a7b3") multmatrix([[1,0,0,392],[0,1,0,138],[0,0,1,700]]) cube([30,22,56],center=true);
// chariot X
color("#2c749b") multmatrix([[1,0,0,0],[0,1,0,105],[0,0,1,700]]) cube([160,12,134],center=true);
// patin X -1 -1
color("#2c749b") multmatrix([[1,0,0,-54],[0,1,0,124],[0,0,1,662]]) cube([40,26,34],center=true);
// patin X -1 1
color("#2c749b") multmatrix([[1,0,0,-54],[0,1,0,124],[0,0,1,738]]) cube([40,26,34],center=true);
// patin X 1 -1
color("#2c749b") multmatrix([[1,0,0,54],[0,1,0,124],[0,0,1,662]]) cube([40,26,34],center=true);
// patin X 1 1
color("#2c749b") multmatrix([[1,0,0,54],[0,1,0,124],[0,0,1,738]]) cube([40,26,34],center=true);
// noix X
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,123],[0,0,1,700]]) cube([34,22,30],center=true);
// patin Z -1 -1
color("#2c749b") multmatrix([[1,0,0,-46],[0,1,0,87],[0,0,1,650]]) cube([34,24,34],center=true);
// patin Z -1 1
color("#2c749b") multmatrix([[1,0,0,-46],[0,1,0,87],[0,0,1,750]]) cube([34,24,34],center=true);
// patin Z 1 -1
color("#2c749b") multmatrix([[1,0,0,46],[0,1,0,87],[0,0,1,650]]) cube([34,24,34],center=true);
// patin Z 1 1
color("#2c749b") multmatrix([[1,0,0,46],[0,1,0,87],[0,0,1,750]]) cube([34,24,34],center=true);
// noix Z fixe
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,86],[0,0,1,700]]) cube([32,26,38],center=true);
// coulant Z
color("#2c749b") multmatrix([[1,0,0,0],[0,1,0,55],[0,0,1,854]]) cube([102,36,458],center=true);
// rail Z sur coulant -1
color("#cbd8e1") multmatrix([[1,0,0,-46],[0,1,0,80],[0,0,1,857.5]]) cube([18,14,465],center=true);
// rail Z sur coulant 1
color("#cbd8e1") multmatrix([[1,0,0,46],[0,1,0,80],[0,0,1,857.5]]) cube([18,14,465],center=true);
// vis Z sur coulant
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,84],[0,0,1,863]]) cylinder(d=14,h=476,center=true,$fn=64);
// support haut Z
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,75],[0,0,1,1092]]) cube([92,62,18],center=true);
// moteur Z sur coulant
color("#26313e") multmatrix([[1,0,0,0],[0,1,0,87],[0,0,1,1129]]) cube([57,57,56],center=true);
// frein Z
color("#b54545") multmatrix([[1,0,0,0],[0,1,0,87],[0,0,1,1173]]) cube([57,57,32],center=true);
// collier broche bas
color("#3e5164") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,640]]) cube([86,52,24],center=true);
// collier broche haut
color("#3e5164") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,698]]) cube([86,52,24],center=true);
// broche
color("#97a7b3") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,668]]) cylinder(d=62,h=120,center=true,$fn=64);
// nez de broche
color("#3e5164") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,602]]) cylinder(d=26,h=14,center=true,$fn=64);
// equerre broche 70
color("#3e5164") multmatrix([[1,0,0,0],[0,1,0,31.5],[0,0,1,640]]) cube([86,11,24],center=true);
// equerre broche 128
color("#3e5164") multmatrix([[1,0,0,0],[0,1,0,31.5],[0,0,1,698]]) cube([86,11,24],center=true);
// fraise
color("#cfb26b") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,582.5]]) cylinder(d=6,h=25,center=true,$fn=64);
if(carters){
// carter A face
color("#7fa7c4") multmatrix([[1,0,0,316],[0,1,0,45],[0,0,1,255]]) cube([2,300,362],center=true);
// carter A dessus
color("#7fa7c4") multmatrix([[1,0,0,296],[0,1,0,0],[0,0,1,437]]) cube([38,212,2],center=true);
// jupe anti-copeaux
color("#3aa89c") multmatrix([[1,0,0,0],[0,1,0,0],[0,0,1,155]]) difference(){cylinder(d=190,h=20,center=true,$fn=64);cylinder(d=184,h=21,center=true,$fn=64);}
}
