// SPDX-License-Identifier: GPL-3.0-only
// MiniCNCZ "simple" : un module d'axe imprime, utilise trois fois ; inclinaisons reglees a la main. mm.
// Changer une cote ci-dessous, puis F6 et exporter. piece="..." choisit la piece ; "machine" montre l'ensemble.
piece = "machine";
bp = 0;        // inclinaison de la piece, 0 a 90
bo = 0;        // inclinaison de l'outil, -45 a 45
px = -90;      // position du pivot de la piece en X (-105 a 6)
py = 0;        // position de l'outil en Y (-10 a 51)
pz = 215;      // hauteur du pivot de l'outil (178 a 280)
achats = true; // montrer aussi ce qui ne s'imprime pas
mode = "fraisage";   // "fraisage" (mini-perceuse) ou "tournage" (barreau 8 x 8)
cote_barreau = 1;    // tournage : 1 barreau cote bout de la piece, -1 cote mandrin (tourner le porte-barreau d'un demi-tour)
serrage = "ER32";    // "ER32" bruts <= 20 ; "ER40" <= 26 ; "arbreT1", "arbreT2" : piece temoin deja percee, sur vis M6 ou M8 ; "mandrin50" : gabarit d'etude
motorise = false;    // moteurs, accouplements, courroie : plus tard, apres revue qualifiee
TIR_BAS = -41.5;     // bas des tirants de colonne, sous la base de la colonne (colonne_fixe.scad les allonge)
ECR_BAS = -41.6;     // leur ecrou du bas
N_COL = 2;           // troncons de colonne (grande.scad : 3)
TROUS_38 = [];       // hauteurs de vis en plus, a x = +-38, pour le module Z (grande.scad)
LVZ = 300;           // vis du Z, sans moteur
eclate = 0;          // piece = "axe" : 0 monte, 1 eclate
etape = 0;           // piece = "axe" : 0 tout, 1 a 7 etapes du guide de montage

/* ---- A AJUSTER apres la piece de reglage ---- */
jeu    = 0.2;   // ajoute au diametre des logements de tiges et roulements (serre : baisser)
d_tige = 12;    // tiges lisses
d_douille = 21; // LM12UU, longueur 30
d_outil = 43;   // diametre du col de la mini-perceuse ou de la bague de reduction
d_col   = 20;   // col reel de TA mini-perceuse : a mesurer
d_broche = serrage == "ER40" ? 25 : 20;  // queue ; roulements 6004 (20 x 42 x 12) ou 6005 (25 x 47 x 12)
d_roul = serrage == "ER40" ? 47 : 42;

/* ---- communs ---- */
$fn = 48;
LT = 104;  LB = 90;  ZT = 24;  YT = 32;     // largeur chariot, bouts ; hauteur et demi-entraxe des tiges
HB = 46;  HC = 48;  LC = 80;               // hauteur des bouts, dessus et longueur du chariot
BM = 70;  BP_ = 20;                        // longueur bout moteur, bout palier
LX = 200; LY = 150; LZ = 200;              // longueur libre ; tiges du commerce de 250, 200 et 250
ZB = 5;                                    // module Z releve : ses vis avant passent au-dessus de l'axe Y
HCOL = 140;                                // un troncon de colonne
PB = 92;                                   // pivot de la piece au-dessus du chariot X
OF = 52;                                   // pivot de l'outil au-dessus du centre du chariot Z
EP = 22;                                   // epaisseur du support d'outil
BR = 50;                                   // de la semelle du collier a l'axe de l'outil
DO = EP+BR;                                // axe de l'outil devant le chariot Z

module cx(d, l) rotate([0, 90, 0]) cylinder(d=d, h=l);
module cy(d, l) rotate([-90, 0, 0]) cylinder(d=d, h=l);
module bloc(x, y, z, r=3) translate([r, r, 0]) linear_extrude(z) offset(r) square([x-2*r, y-2*r]);
module hexa(af, h) cylinder(d=af/cos(30), h=h, $fn=6);
module arc(r, l, a0, a1, h) for (a = [a0:5:a1-5]) hull() for (b = [a, a+5]) rotate(b) translate([r, 0, 0]) cylinder(d=l, h=h, $fn=20);

/* ==== MODULE D'AXE : axe suivant +x, pose sur z = 0 ==== */
module bout_moteur() difference() {                                  // x : moteur 0, accouplement 7-32, bague 35, 608 a 44 et 53, bague 61
  translate([0, -LB/2, 0]) bloc(BM, LB, HB);
  translate([-1, 0, ZT]) cx(23, 8);
  for (y = [-15.5, 15.5], z = [-15.5, 15.5]) translate([-1, y, ZT+z]) cx(3.4, 8);
  translate([6, -20, 3]) cube([38, 40, 60]);                          // accouplement, bague, vis du moteur
  translate([-1, 0, ZT]) cx(16, 90);
  translate([43.9, 0, ZT]) cx(22+jeu, 7.1);                            // 608, butee au milieu, 608
  translate([53, 0, ZT]) cx(22+jeu, 30);
  translate([65, 0, ZT]) cylinder(d=7, h=40);                          // cle de la bague cote chariot
  for (s = [-1, 1]) {
    translate([37.8, s*YT, ZT]) cx(d_tige+jeu, 40);
    translate([58, s*YT, ZT]) { cylinder(d=3.4, h=40); translate([0, 0, 16]) cylinder(d=7.3, h=40); }  // vis M4 x 12 qui bloque la tige
    for (p = [[22, 38], [55, 22.4]]) translate([p[0], s*p[1], -1]) { cylinder(d=5.2, h=60); translate([0, 0, 37]) cylinder(d=10.2, h=60); }
  }
}
module bout_palier() difference() {
  translate([0, -LB/2, 0]) bloc(BP_, LB, HB);
  translate([-1, 0, ZT]) cx(16, 40);
  translate([BP_-7, 0, ZT]) cx(22+jeu, 8);
  for (z = [-14.5, 14.5]) translate([BP_-10, 0, ZT+z]) cx(2.6, 20);    // 2 vis M3 x 8 et rondelles : gardent le 608
  for (s = [-1, 1]) {
    translate([-1, s*YT, ZT]) cx(d_tige+jeu, 19);                     // fond de 2 mm : la tige de Z ne peut pas descendre
    translate([13, s*YT, ZT]) { cylinder(d=3.4, h=40); translate([0, 0, 16]) cylinder(d=7.3, h=40); }
    translate([10, s*22.4, -1]) { cylinder(d=5.2, h=60); translate([0, 0, 37]) cylinder(d=10.2, h=60); }
  }
}
module chariot() { chariot_plein();
  // voiles de 0,6 mm : portent la fente a l'impression, A SCIER avant montage
  for (x = [-36, -31, -17, -9, 0, 9, 17, 30.4, 35.4], s = [-1, 1]) translate([x, s > 0 ? 43.5 : -LT/2, ZT-1.05]) cube([0.6, LT/2-43.5, 2.1]);
}
module chariot_plein() difference() {                                       // centre en x ; ecrou fixe en -x, ecrou a ressort en +x
  translate([-LC/2, -LT/2, 6]) bloc(LC, LT, HC-6);
  translate([-LC/2-1, 0, ZT]) cx(11, LC/2+1);
  translate([-1, 0, ZT]) cx(11, LC);
  translate([-LC/2-1, 0, ZT]) cx(22.8, 5);
  translate([LC/2-17, 0, ZT]) cx(22.8, 30);
  for (a = [45:90:315]) translate([-LC/2, 0, ZT]) rotate([a, 0, 0]) translate([0, 8, 0]) cx(2.6, 19);
  for (a = [45, 225]) translate([4, 0, ZT]) rotate([a, 0, 0]) translate([0, 8, 0]) cx(2.6, 40);   // guides M3 x 30
  for (m = [0, 1]) mirror([m, 0, 0]) for (s = [-1, 1]) {
    translate([LC/2-30.2, s*YT, ZT]) cx(d_douille+jeu, 40);
    translate([LC/2-10, s*YT, ZT+13.5]) cx(2.6, 20);                    // vis et rondelle : la douille ne sort pas
    translate([LC/2-15, s*47, 0]) { cylinder(d=4.4, h=60); translate([0, 0, 5]) hexa(7.3, 5); translate([0, 0, HC-6]) cylinder(d=8, h=9); }
  }
  for (s = [-1, 1]) {
    translate([-LC/2-1, s*YT, ZT]) cx(d_tige+3, LC+2);
    translate([-LC/2-1, s > 0 ? YT : -YT-30, ZT-1]) cube([LC+2, 30, 2]);  // fente de serrage des douilles
    for (x = [-30, 30]) translate([x, s*15, 0]) { cylinder(d=8.6, h=60); translate([0, 0, 5]) hexa(13.2, 8); }
  }
}
module molette() difference() {
  union() { cylinder(d=42, h=10); cylinder(d=20, h=20); for (a = [0:30:330]) rotate(a) translate([20, 0, 0]) cylinder(d=5, h=10); }
  translate([0, 0, -1]) cylinder(d=8+jeu, h=30);
  translate([0, 0, 5]) rotate([0, -90, 0]) { cylinder(d=3.4, h=40); translate([0, 0, 14]) cylinder(d=7.6, h=14); }
}

/* ==== PIECE : berceau, corps de broche ==== */
module berceau() difference() {                                       // z = 0 sur le chariot X, pivot a z = PB
  union() {
    translate([-40, -44, 0]) bloc(80, 88, 10);
    for (s = [-1, 1]) translate([0, s > 0 ? 30 : -44, 0]) {
      hull() { translate([-40, 0, 0]) cube([80, 14, 10]); translate([0, 0, PB]) cy(80, 14); }
    }
  }
  for (x = [-30, 30], s = [-1, 1]) translate([x, s*15, -1]) { cylinder(d=8.6, h=30); translate([0, 0, 3]) cylinder(d=17, h=30); }
  translate([0, -60, PB]) {
    cy(8.4, 120);                                                      // demi-axes M8
    rotate([-90, 0, 0]) mirror([0, 1, 0]) {                            // plan XZ, angles comptes de +x vers +z
      arc(24, 5.6, 180, 270, 120);                                     // vis de blocage M5
      for (a = [0, 15, 30, 45, 60, 75, 90]) rotate(135+a) translate([33, 0, 0]) cylinder(d=5.1, h=120);
    }
  }
}
module corps_broche() difference() {                                  // axe de broche = x, pivot a l'origine
  union() {
    translate([-42, -29, -28]) bloc(62, 58, 56);
    translate([-42, -29, 0]) cube([8, 58, 84]);                        // platine du moteur C
    for (s = [-29, 23]) translate([-35, s, 27]) rotate([-90, 0, 0]) linear_extrude(6) polygon([[0, 0], [30, 0], [0, -50]]);
  }
  translate([-60, 0, 0]) cx(d_broche+10, 90);                           // ne touche que la bague exterieure des roulements
  translate([8, 0, 0]) cx(d_roul+jeu, 20);  translate([-60, 0, 0]) cx(d_roul+jeu, 30);  // roulements
  for (s = [-1, 1]) {
    translate([0, s > 0 ? 14.5 : -40, 0]) cy(8.4, 25.5);
    translate([0, s*21.6, -7.7]) translate([-6.7, -3.6, 0]) cube([13.4, 7.2, 60]);  // ecrou M8 glisse par le dessus
    translate([-24, s > 0 ? 14.5 : -40, 0]) cy(5.4, 25.5);
    translate([-28.1, s*21.3-2.3, -4.8]) cube([8.2, 4.6, 60]);                       // ecrou M5
    rotate([0, -135, 0]) translate([33, s > 0 ? 15 : -40, 0]) cy(5.1, 25);         // goupille d'indexage
  }
  translate([-11, 0, -40]) cylinder(d=5.4, h=40); translate([-11, 0, -20]) hexa(8.3, 12);   // vis de blocage de la broche, ecrou pose par l'alesage
  hull() for (z = [56, 64]) translate([-60, 0, z]) cx(23, 30);         // moteur : lumiere de tension 8 mm
  for (y = [-15.5, 15.5], d = [-15.5, 15.5]) hull() for (z = [56, 64]) translate([-60, y, z+d]) cx(3.5, 30);
}
module poulie_c() difference() {                                      // 60 dents GT2, creux simplifies : a tailler/ajuster
  union() { cylinder(d=60*2/PI-0.5, h=8); for (z = [0, 8]) translate([0, 0, z]) cylinder(d=43, h=1.2); cylinder(d=36, h=17); }
  for (i = [0:59]) rotate(i*6) translate([60/PI-0.25, 0, 1.2]) cylinder(r=0.62, h=6.8, $fn=12);
  translate([0, 0, -1]) cylinder(d=d_broche+jeu, h=30);
  translate([0, -1, 9.5]) cube([30, 2, 10]);                           // fente du moyeu
  translate([14, -30, 13.3]) cy(3.4, 60);
  translate([14, 9, 13.3]) rotate([-90, 0, 0]) hexa(5.8, 20); translate([14, -29, 13.3]) cy(6.6, 20);
}

/* ==== COLONNE ET OUTIL ==== */
module colonne() difference() {                                       // x : 96, y : 80, tirants M8 communs avec le chariot Y
  union() {
    difference() { translate([-48, -40, 0]) bloc(96, 80, HCOL); translate([-40, -29, -1]) bloc(80, 61, HCOL+2); }
    for (x = [-15, 15], y = [-30, 30]) translate([x, y, 0]) cylinder(d=17, h=HCOL);
    translate([-48, -40, 0]) difference() { bloc(96, 80, 6); translate([24, 21, -1]) bloc(48, 38, 8); }
    translate([-48, -40, HCOL-22]) difference() { bloc(96, 80, 22); translate([24, 21, -1]) bloc(48, 38, 30);   // sous-face a 45 degres : pas de support
      hull() { translate([8, 11, -0.01]) bloc(80, 61, 0.01); translate([24, 21, 16]) bloc(48, 38, 0.01); } }
  }
  for (x = [-15, 15], y = [-30, 30]) translate([x, y, -1]) cylinder(d=8.6, h=HCOL+2);
  for (x = [-47, 47], y = [-25, 25]) translate([x, y, -1]) cylinder(d=8, h=32);   // cle coudee de 3 : reglage des douilles de Y
  translate([-30, 20, 30]) cube([60, 40, 80]);                         // fenetre arriere : acces aux vis
  // vis du module Z : M5 taraudees dans le plastique (ou inserts a chaud). Tete en haut : percages symetriques, donc un seul modele de troncon
  for (z = [ZB+10, 40, HCOL-40, HCOL-ZB-10], s = [-1, 1]) translate([s*22.4, -50, z]) cy(4.3, 25);
  for (z = concat([7, HCOL-7], TROUS_38), s = [-1, 1]) translate([s*38, -50, z]) cy(4.3, 25);
}
XR = 58;  YR = -116.5;                     // retenue de Z, repere de la colonne : barre droite, devant
XL = -70; YL = -82;                        // barre gauche, derriere le berceau ; le poids est un peu devant les deux : guide haut
HT = 17;                                   // butee caoutchouc de porte Ø30 x 17, repercee a 8,5
module support_outil() difference() {                                 // plan xz ; dos en y = 0, avance vers -y ; z = 0 au centre du chariot Z
  translate([0, 0, 0]) rotate([90, 0, 0]) linear_extrude(EP) hull() { translate([-48, -39]) square([96, 63]); translate([0, OF]) circle(48); }
  for (x = [-15, 15], z = [-30, 30]) translate([x, -EP-1, z]) { cy(8.6, 40); cy(14.5, 1+EP-8); }
  translate([-60, -EP-1, -60]) cube([124, 13, 46]);                     // logement de la corniere acier : fond de 10
  translate([0, -EP-1, OF]) { cy(8.4, 40); translate([0, 13, 0]) rotate([-90, 0, 0]) hexa(13.4, 20); }
  for (s = [-1, 1]) translate([s*40, -EP-1, OF]) { cy(5.4, 40); translate([0, 13, 0]) rotate([-90, 0, 0]) hexa(8.3, 20); }
  for (x = [-47, 47], z = [-25, 25]) translate([x, -EP-1, z]) cy(8, EP+2);   // cle de 3 : reglage des douilles de Z
  translate([0, -EP-1, OF+32]) cy(5.1, 16);
}
module collier_outil() difference() {                                 // dos en y = 0, axe de l'outil en y = -BR, vertical
  union() {
    rotate([90, 0, 0]) cylinder(d=96, h=10);
    translate([-30, -BR, -17]) cube([60, BR-9, 34]);
    translate([0, -BR, -17]) cylinder(d=60, h=34);
    translate([-13, -BR-46, -17]) cube([26, 30, 34]);
  }
  translate([0, -BR, -30]) cylinder(d=d_outil+jeu, h=60);
  translate([-1.5, -BR-50, -30]) cube([3, 40, 60]);                       // fente
  for (z = [-9, 9]) translate([-20, -BR-38, z]) { cx(5.4, 40); cx(11, 11.2); translate([28.5, 0, 0]) rotate([0, 90, 0]) hexa(8.3, 20); }
  translate([0, -60, 0]) { cy(8.4, 80); cy(15, 50); }                  // vis de pivot M8 noyee : la poser avant l'outil
  translate([0, -BR-50, 0]) cy(9, 60);                                 // passage de la cle de 6
  rotate([90, 0, 0]) translate([0, 0, -1]) { arc(40, 5.6, -50, 50, 12); arc(40, 5.6, 130, 230, 12);
    for (a = [-45:15:45]) rotate(90+a) translate([32, 0, 0]) cylinder(d=5.1, h=12); }
}
module bague_reduction() difference() {
  union() { cylinder(d=d_outil, h=34); cylinder(d=d_outil+6, h=3); }
  translate([0, 0, -1]) cylinder(d=d_col+jeu, h=60);
  translate([0, -1, -1]) cube([60, 2, 60]);
}
EB = 12;                                   // excentration du barreau
module porte_barreau() difference() {                                 // barreau carre 8 x 8 ; les vis sortent sous le collier
  union() { cylinder(d=d_outil, h=62); cylinder(d=d_outil+6, h=3); }
  translate([-EB-4.15, -4.15, -1]) cube([8.3, 8.3, 80]);
  for (z = [43, 55]) translate([0, 0, z]) { translate([-EB, 0, 0]) rotate([0, 90, 0]) cylinder(d=5.4, h=50); translate([10, -4.15, -4.8]) cube([4.6, 8.3, 40]); }
}
module piece_de_reglage() difference() {                              // a imprimer EN PREMIER : 4 jeux pour chaque logement
  bloc(120, 66, 10);
  for (i = [0:3]) { j = i*0.15;
    translate([14+i*30, 50, -1]) cylinder(d=d_douille+j, h=20); translate([12+i*30, 9, -1]) cylinder(d=8+j, h=20);
    translate([12+i*30, 26, -1]) cylinder(d=d_tige+j, h=20);
    for (k = [0:i]) translate([24+i*30, 6+k*4, 9.4]) cylinder(d=1.8, h=2); }
}

/* ==== ENSEMBLE ==== */
quel = "";     // reserve au controle : un seul objet, a sa place
brut = "";     // reserve au controle : dossier des STL deja calcules
module o(n) if (quel == "" || quel == n) children();
module p(f) if (brut == "") children(); else import(str(brut, "/", f, ".stl"));
module imp(c, n, f) o(n) color(c) p(f) children();
module acier(n) if (achats) o(n) color("#b8bcc2") children();
module noir(n)  if (achats) o(n) color("#3a3d42") children();
// quincaillerie standard : dessinee a sa place ET comptee (echo "STD;axe;article")
module std(t, a) { echo(str("STD;", t, ";", a)); children(); }
module tube(d1, d2, l) difference() { cx(d1, l); translate([-1, 0, 0]) cx(d2, l+2); }
module ecrou_bride(l) difference() { union() { tube(22, 8.1, 3.5); translate([l < 0 ? l : 0, 0, 0]) tube(10.2, 8.1, abs(l)); } for (a = [45:90:315]) rotate([a, 0, 0]) translate([-1, 8, 0]) cx(3.5, 6); }
module rondelle(d, h, i=8.4) difference() { cylinder(d=d, h=h); translate([0, 0, -1]) cylinder(d=i, h=h+2); }
module ecr_frein(d=8) difference() { hexa(d == 10 ? 17 : 13, d); translate([0, 0, -1]) cylinder(d=d+0.05, h=13); }
module ecr(d) difference() { hexa(d == 10 ? 17 : d == 8 ? 13 : d == 5 ? 8 : 7, d == 10 ? 8.4 : d == 8 ? 6.5 : d == 5 ? 4 : 3.2); translate([0, 0, -1]) cylinder(d=d+0.05, h=11); }
module vis_v(d, l, tete) { cylinder(d=d-0.25, h=l); translate([0, 0, l]) cylinder(d=tete, h=max(3.6, d*0.9)); }                    // debout, tete en haut
module et(n) if (piece != "axe" || etape == 0 || n <= etape) { if (piece == "axe" && etape > 0 && n < etape) color("#c9ced4") children(); else children(); }
module ec(x, y=0, z=0) translate(piece == "axe" ? eclate*[x, y, z] : [0, 0, 0]) children();
module axe(L, c, t, manche=true, LV=300, X0=20, bagues=false) {  // c : centre du chariot compte depuis le debut de la partie libre
  C = BM+c;  E = BM+L;
  et(5) ec(-150) imp("#e8893a", str(t, "_bout_moteur"), "bout_moteur") bout_moteur();
  translate([E, 0, 0]) et(6) ec(150) imp("#e8893a", str(t, "_bout_palier"), "bout_palier") bout_palier();
  translate([C, 0, 0]) et(1) imp("#f3b45f", str(t, "_chariot"), "chariot") chariot();
  acier(str(t, "_tiges")) for (s = [-1, 1]) et(4) ec(0, s*110, 0) std(t, str("tige lisse Ø12 x ", L+50)) translate([37.9, s*YT, ZT]) cx(d_tige, L+50);
  acier(str(t, "_vis")) et(3) ec(0, 0, 110) std(t, str("vis Tr8x2 x ", LV)) translate([X0, 0, ZT]) cx(8, LV);
  acier(str(t, "_roulements")) {
    for (x = [44, 53]) et(5) ec(x < 50 ? -230 : -75) std(t, "roulement 608 (8 x 22 x 7)") translate([x, 0, ZT]) tube(22, 8.1, 6.95);
    et(6) ec(195) std(t, "roulement 608 (8 x 22 x 7)") translate([E+BP_-7, 0, ZT]) tube(22, 8.1, 6.95);
  }
  acier(str(t, "_bagues")) for (x = [34.9, 61.1]) et(5) { ec(x < 50 ? -275 : -50) std(t, "bague d'arret Ø8 a vis (16 x 8)") translate([x, 0, ZT]) tube(16, 8.1, 8);
    ec(x < 50 ? -250 : -62) std(t, "rondelle de calage 8 x 12 x 1") translate([x < 50 ? 43 : 60.05, 0, ZT]) tube(12, 8.1, 0.95); }
  acier(str(t, "_douilles")) for (s = [-1, 1], m = [-1, 1]) et(1) ec(m*50) std(t, "douille a billes LM12UU (12 x 21 x 30)")
    translate([C+(m > 0 ? LC/2-30.1 : 0.1-LC/2), s*YT, ZT]) tube(21, 12.1, 30);
  color("#d6a93a") o(str(t, "_ecrous")) if (achats) {
    et(2) ec(-70) std(t, "ecrou laiton Tr8x2 a bride Ø22") translate([C-LC/2, 0, ZT]) ecrou_bride(13.5);
    et(3) ec(100) std(t, "ecrou laiton Tr8x2 a bride Ø22") translate([C+LC/2-5, 0, ZT]) ecrou_bride(-10);
  }
  color("#5f7f9f") o(str(t, "_ressort")) if (achats) for (a = [45, 225]) et(3) ec(75) std(t, "petit ressort int. 3,2 mini, ext. 5,5 maxi, 8-16 N a 12 mm")   // un par vis guide
    translate([C+LC/2-16.9, 0, ZT]) rotate([a, 0, 0]) translate([0, 8, 0]) for (i = [0:3]) translate([i*3.5, 0, 0]) tube(5.4, 3.3, 1);
  acier(str(t, "_visserie_c")) {
    for (a = [45:90:315]) et(2) ec(-98) std(t, "vis M3 x 16") translate([C-LC/2-0.05, 0, ZT]) rotate([a, 0, 0]) translate([0, 8, 0]) { cx(2.5, 16); translate([-3, 0, 0]) cx(5.5, 3); }
    for (a = [45, 225]) et(3) ec(125) std(t, "vis M3 x 30") translate([C+LC/2-1.4, 0, ZT]) rotate([a, 0, 0]) translate([-30, 8, 0]) { cx(2.5, 30); translate([30, 0, 0]) cx(5.5, 3); }
    for (s = [-1, 1], m = [0, 1]) et(1) ec(m ? 85 : -85) translate([C, 0, 0]) mirror([1-m, 0, 0]) translate([LC/2, s*YT, ZT+13.5]) { std(t, "vis M3 x 8") translate([-7.4, 0, 0]) { cx(2.5, 8); translate([8, 0, 0]) cx(5.5, 3); }
      std(t, "rondelle M3 large (9 x 0,8)") translate([0.05, 0, 0]) tube(9, 3.2, 0.5); }
    for (s = [-1, 1], m = [-1, 1]) et(1) translate([C+m*(LC/2-15), s*47, 0]) {
      ec(0, 0, 55) std(t, "vis M4 x 35") translate([0, 0, 7]) vis_v(4, 35, 7);
      ec(0, 0, -35) std(t, "ecrou M4") translate([0, 0, 6.7]) ecr(4); }
  }
  acier(str(t, "_visserie")) {
    for (s = [-1, 1], m = [0, 1]) et(m ? 6 : 5) translate([m ? E+13 : 58, s*YT, 0]) ec(m ? 150 : -150, 0, 50) std(t, "vis M4 x 12") translate([0, 0, ZT+6.1]) vis_v(3.6, 12, 7);
    for (z = [-14.5, 14.5]) et(6) ec(235) translate([E+BP_, 0, ZT+z]) { std(t, "vis M3 x 8") translate([-7.4, 0, 0]) { cx(2.5, 8); translate([8, 0, 0]) cx(5.5, 3); } std(t, "rondelle M3 large (9 x 0,8)") translate([0.05, 0, 0]) tube(9, 3.2, 0.5); }
    for (p = [[22, 38], [55, 22.4], [E+10, 22.4]], s = [-1, 1]) et(7) ec(p[0] > 100 ? 150 : -150, 0, 75) std(t, manche ? "vis a bois 5 x 50" : "vis M5 x 50") translate([p[0], s*p[1], 36.1-50]) vis_v(manche ? 5 : 4.4, 50, 9);
  }
  if (bagues) acier(str(t, "_butees")) for (s = [-1, 1]) std(t, "bague fendue acier Ø12 (28 x 11)") translate([C+LC/2+4.5, s*YT, ZT]) tube(28, 12.1, 11);
  if (motorise) {
    acier(str(t, "_accouplement")) std(t, "accouplement 5 x 8 (Ø19 x 25)") translate([7, 0, ZT]) difference() { cx(19, 25); translate([12, 0, 0]) cx(8.1, 30); translate([-1, 0, 0]) cx(5.1, 14); }
    noir(str(t, "_moteur")) std(t, "moteur NEMA 17 (40 mm)") { translate([-40.05, -21, ZT-21]) cube([40, 42, 42]); translate([-1, 0, ZT]) cx(5, 19); }
  }
  if (manche) { translate([E+BP_+4, 0, ZT]) et(6) ec(265) rotate([0, 90, 0]) imp("#7a8794", str(t, "_molette"), "molette") molette();
    acier(str(t, "_vis_molette")) et(6) ec(265, 0, 25) std(t, "vis M4 x 12") translate([E+BP_+4+5, 0, ZT+4.1]) vis_v(3.6, 12, 7); }
}
module axe_x() translate([-149-BM, 0, 0]) axe(LX, px+149, "x");
module nez() {                                                        // maintien du brut : acier du commerce, jamais imprime
  // C20-ER32-100 : queue 20 x 100, tete 54 x Ø50 ; C25-ER40-100 : queue 25 x 100, tete 60 x Ø63 (cotes Accu, lues en extrait)
  translate([-78, 0, 0]) cx(d_broche, 100);
  if (serrage == "ER40") { translate([22, 0, 0]) cx(50, 34); translate([56, 0, 0]) cx(63, 26); }
  else { translate([22, 0, 0]) cx(40, 30); translate([52, 0, 0]) cx(50, 24); }
  if (serrage == "mandrin50") { translate([76, 0, 0]) cx(16, 6); translate([82, 0, 0]) cx(50, 37.9); translate([120, 0, 0]) tube(46, DB+0.1, 12); }  // mandrin M14x1 sur queue Ø16 serree dans la pince
}
// arbre a vis : tige lisse serree dans la pince, entretoise contre la face de la pince, brut deja perce, rondelle, ecrou a frein
AV = serrage == "arbreT1" ? [6, 25, 15, 62, 18] : serrage == "arbreT2" ? [8, 30, 25, 78, 22] : undef;   // vis M, Ø et longueur du brut, tige lisse, filet
ENT = 8;                                   // entretoise
module arbre_vis(a, e=0) {                 // origine : face de la pince ; e : eclate
  m = a[0]; f = ENT+a[2]-2;                // le filet commence 2 mm avant la face du brut
  translate([-e, 0, 0]) translate([f-a[3], 0, 0]) cx(m-0.05, a[3]+a[4]);
  translate([e, 0, 0]) tube(14, m+0.1, ENT);
  translate([ENT+a[2]+0.05+3*e, 0, 0]) tube(2*m, m+0.4, 1.6);
  translate([ENT+a[2]+1.7+4*e, 0, 0]) difference() { rotate([0, 90, 0]) hexa(m == 8 ? 13 : 10, m); translate([-1, 0, 0]) cx(m+0.05, 20); }
}
FN = serrage == "ER40" ? 82 : serrage == "mandrin50" ? 120 : AV ? 76+ENT : 76;     // ou commence le brut
DB = serrage == "ER32" ? 18 : serrage == "ER40" ? 25 : AV ? AV[1] : 30;
LBR = AV ? AV[2] : 24;                     // longueur degagee du brut
module cote_piece() translate([px, 0, HC]) {
  imp("#4f9d8f", "berceau", "berceau") berceau();
  acier("vis_berceau") for (x = [-30, 30], s = [-1, 1]) translate([x, s*15, 0]) { std("berceau", "vis M8 x 45") translate([0, 0, 2.1-45]) vis_v(8, 45, 13); std("berceau", "ecrou M8") translate([0, 0, 6.4-HC]) ecr(8); }
  translate([0, 0, PB]) rotate([0, -bp, 0]) {
    imp("#83c5b5", "corps_broche", "corps_broche") corps_broche();
    translate([-58, 0, 0]) rotate([0, -90, 0]) imp("#7a8794", "poulie_c", "poulie_c") poulie_c();
    acier("roulements_c") for (x = [8, -42]) std("broche", serrage == "ER40" ? "roulement 6005 (25 x 47 x 12)" : "roulement 6004 (20 x 42 x 12)") translate([x, 0, 0]) tube(d_roul, d_broche+0.1, 11.95);
    acier("bague_c") { std("broche", str("bague d'arret fendue acier Ø", d_broche, " (14 de large)")) translate([-57.5, 0, 0]) tube(d_broche+20, d_broche+0.1, 14);
      for (x = [-43.3, 20.1]) std("broche", str("rondelle de calage ", d_broche, " x ", d_broche+8, " x 1")) translate([x, 0, 0]) tube(d_broche+8, d_broche+0.1, 1); }
    acier("vis_blocage_c") { std("broche", "vis M5 x 30") translate([-11, 0, -d_broche/2-0.1]) mirror([0, 0, 1]) vis_v(5, 30, 8.5); std("broche", "ecrou M5") translate([-11, 0, -19.9]) ecr(5); }
    acier("vis_poulie") translate([-58-13.3, 0, 0]) rotate([0, -90, 0]) { std("broche", "vis M3 x 25") translate([14, -9.1, 0]) { cy(2.75, 25); translate([0, -3, 0]) cy(5.5, 3); } std("broche", "ecrou M3") translate([14, 9.1, 0]) rotate([-90, 0, 0]) difference() { hexa(5.5, 2.4); translate([0, 0, -1]) cylinder(d=3.05, h=9); } }
    acier("porte_pince") std("broche", str(serrage == "ER40" ? "ER40" : "ER32", " a queue Ø", d_broche)) nez();
    acier("brut") translate([FN+0.02, 0, 0]) if (AV) tube(DB, AV[0]+0.05, LBR); else cx(DB, LBR);
    if (AV) acier("arbre") intersection() { translate([76.01, 0, 0]) arbre_vis(AV); translate([76.01, -50, -50]) cube(100); }
    acier("vis_pivot_bp") for (s = [0, 1]) mirror([0, s, 0]) {
      std("berceau", "vis M8 x 30") translate([0, 15.7, 0]) cy(7.7, 30);  translate([0, 45.7, 0]) cy(13, 8);
      std("berceau", "ecrou M8") translate([0, 18.3, 0]) rotate([-90, 0, 0]) rotate(90) ecr(8);
      std("berceau", "vis M5 x 30") translate([-24, 15.1, 0]) cy(4.8, 30); translate([-24, 45.1, 0]) cy(8.5, 5);
      std("berceau", "ecrou M5") translate([-24, 19.3, 0]) rotate([-90, 0, 0]) rotate(90) ecr(5);
      std("berceau", "rondelle M8") translate([0, 44.1, 0]) difference() { cy(16, 1.5); translate([0, -1, 0]) cy(8.4, 5); }
      std("berceau", "rondelle M5") translate([-24, 44.1, 0]) difference() { cy(10, 0.9); translate([0, -1, 0]) cy(5.3, 5); } }
    if (motorise) {
      noir("c_moteur") std("broche", "moteur NEMA 17 (40 mm)") { translate([-33.95, -21, 60-21]) cube([40, 42, 42]); translate([-58, 0, 60]) cx(5, 30); }
      acier("c_pignon") std("broche", "poulie GT2 16 dents alesage 5") { translate([-66, 0, 60]) tube(13, 5.1, 7.5); translate([-58.5, 0, 60]) tube(13, 5.1, 8); }
      noir("c_courroie") std("broche", "courroie GT2 fermee 200 x 6") translate([-65.3, 0, 0]) difference() { hull() { cx(41, 6); translate([0, 0, 60.4]) cx(13, 6); }
        translate([-1, 0, 0]) hull() { cx(38.6, 8); translate([0, 0, 60.4]) cx(10.6, 8); } } }
  }
  if (bp % 15 == 0) acier("goupille_bp") for (s = [0, 1]) mirror([0, s, 0]) std("berceau", "goupille Ø5 x 40") translate([0, 0, PB]) rotate([0, -bp-135, 0]) translate([33, 15.5, 0]) cy(4.9, 40);
}
YC = DO+HC+40;                                                        // centre du chariot Y quand l'outil est en y = 0
module axe_y() translate([0, YC-75, 0]) translate([0, BM+LY+BP_, 0]) rotate(-90) axe(LY, LY-55-py, "y", LV=240);
// tirants, plats et barres de retenue : redefini par grande.scad
module colonne_haut() {
  ZR = motorise ? 345 : 309;  ZR2 = ZR+14.7;                           // plats au-dessus de la molette ou du moteur Z, l'un sur l'autre
  acier("tirants") for (x = [-15, 15], y = [-30, 30]) translate([x, y, 0]) {
    z = x*y < 0 ? ZR : ZR2; long = (motorise ? 420 : 384)-41.5-TIR_BAS; std("colonne", str("tige filetee M8 x ", long)) translate([0, 0, TIR_BAS]) cylinder(d=8, h=long);
    std("colonne", "ecrou M8") translate([0, 0, ECR_BAS]) rotate(90) ecr(8); std("colonne", "ecrou M8") translate([0, 0, 2*HCOL+9.8]) ecr(8); std("colonne", "rondelle M8") translate([0, 0, 2*HCOL+8.1]) rondelle(16, 1.6);
    std("retenue Z", "ecrou M8") translate([0, 0, z-6.55]) ecr(8); std("retenue Z", "ecrou M8 a frein") translate([0, 0, z+8.05]) ecr_frein(); }
  acier("plaques_colonne") for (y = [-39.9, 0.1]) std("colonne", "plat acier 40 x 8 x 80") translate([-40, y, 2*HCOL+0.05]) difference() {  // les ecrous n'appuient plus sur le plastique
    cube([80, 39.8, 8]); for (x = [25, 55]) translate([x, y < 0 ? 9.9 : 29.9, -1]) cylinder(d=9, h=12); }
  acier("retenue_fixe") {
    std("retenue Z", "plat acier 40 x 8 x 195") translate([0, 0, ZR]) difference() {
      translate([XR, YR, 0]) rotate(atan2(30-YR, -15-XR)) translate([-15, -20, 0]) cube([195, 40, 8]);
      for (p = [[-15, 30, 9], [15, -30, 9], [XR, YR, 11]]) translate([p[0], p[1], -1]) cylinder(d=p[2], h=12); }
    std("retenue Z", "plat acier 40 x 8 x 171") translate([0, 0, ZR2]) difference() {
      translate([XL, YL, 0]) rotate(atan2(30-YL, 15-XL)) translate([-15, -26.2, 0]) cube([171, 40, 8]);
      for (p = [[15, 30], [-15, -30], [XL, YL]]) translate([p[0], p[1], -1]) cylinder(d=9, h=12); }
    for (k = [[XR, YR, ZR, motorise ? 365 : 325, 10], [XL, YL, ZR2, motorise ? 400 : 360, 8]]) translate([k[0], k[1], k[2]]) { m = k[4];
      std("retenue Z", str("tige filetee M", m, " x ", k[3])) translate([0, 0, m+11-k[3]]) cylinder(d=m, h=k[3]);
      std("retenue Z", str("ecrou M", m)) translate([0, 0, m == 10 ? -8.45 : -6.55]) ecr(m); std("retenue Z", str("ecrou M", m, " a frein")) translate([0, 0, 8.05]) ecr_frein(m); } }
}
module cote_outil() translate([0, YC+py, HC]) {
  for (i = [0:N_COL-1]) translate([0, 0, i*HCOL]) imp(i % 2 ? "#8c7bb5" : "#a797cf", str("colonne", i), "colonne") colonne();
  colonne_haut();
  // sous chaque aile de corniere : 1 mm, rondelle, butee caoutchouc, rondelle, 2 ecrous bloques l'un contre l'autre
  acier("retenue_ecrous") for (k = [[XR, YR, -19, 10], [XL, YL, -46, 8]]) translate([k[0], k[1], pz-OF-HC+k[2]-1]) { m = k[3];
    std("retenue Z", "butee caoutchouc de porte Ø30 x 17") translate([0, 0, -1.7-HT]) difference() { cylinder(d=30, h=HT); translate([0, 0, -1]) cylinder(d=m+0.5, h=30); }
    for (z = [-1.65, -1.75-HT-1.6]) std("retenue Z", m == 10 ? "rondelle M10 large (30)" : "rondelle M8 large (24)") translate([0, 0, z]) rondelle(m == 10 ? 30 : 24, 1.6, m+0.4);
    for (n = m == 10 ? [1, 2, 3] : [1, 2]) std("retenue Z", str("ecrou M", m)) translate([0, 0, -1.8-HT-1.65-n*(m == 10 ? 8.45 : 6.55)]) ecr(m); }
  c = pz-OF-HC-BP_-ZB;                                                    // centre du chariot Z dans la partie libre
  translate([0, -40.02, 0]) rotate([90, 0, 0]) rotate(90) translate([ZB+BP_+LZ+BM, 0, 0]) mirror([1, 0, 0]) axe(LZ, LZ-c, "z", false, motorise ? 270 : LVZ, motorise ? 20 : -10);
  if (!motorise) translate([0, -40-ZT, ZB+BP_+LZ+BM]) { translate([0, 0, 12]) mirror([0, 0, 1]) imp("#7a8794", "z_molette", "molette") molette();
    acier("z_vis_molette") std("z", "vis M4 x 12") translate([-4.1, 0, 7]) rotate([0, -90, 0]) vis_v(3.6, 12, 7); }
  translate([0, -40-HC-0.05, pz-OF-HC]) {
    imp("#4a78a8", "support_outil", "support_outil") support_outil();
    acier("vis_support") {
      for (x = [-15, 15], z = [-30, 30]) translate([x, 0, z]) { std("outil", z > 0 ? "vis M8 x 50" : "vis M8 x 60") translate([0, z > 0 ? -8.1 : -13.2, 0]) { cy(7.7, z > 0 ? 50 : 60); translate([0, -8, 0]) cy(13, 8); } std("outil", "ecrou M8") translate([0, HC-12.9, 0]) rotate([-90, 0, 0]) rotate(90) ecr(8); }
      for (s = [-1, 1]) translate([s*40, -EP-10.1, OF]) { std("outil", "vis M5 x 30") translate([0, -1, 0]) cy(4.8, 30); translate([0, -6, 0]) cy(8.5, 5); std("outil", "rondelle M5") translate([0, -1, 0]) cy(10, 0.95);
        std("outil", "ecrou M5") translate([0, 22.3, 0]) rotate([-90, 0, 0]) ecr(5); } }
    acier("retenue_corniere") {
      std("retenue Z", "corniere acier 30 x 30 x 3, 171 de long") difference() {
        translate([-85, 0, -46]) { translate([0, -13.1, 0]) cube([171, 3, 30]); translate([131, -40.1, 27]) cube([25, 30, 3]); }
        for (x = [-15, 15]) translate([x, -20, -30]) cy(9, 20);
        for (x = [-47, 47]) translate([x, -20, -25]) cy(9, 20);         // passage de la cle de 3
        for (x = [-78, -62]) translate([x, -20, -27]) cy(6.5, 20);
        for (z = [-24, -38]) translate([76, -20, z]) cy(6.5, 20);
        translate([XR, YR+40+HC, -30]) cylinder(d=12, h=30); }
      // guide haut sur la barre droite : la tete ne peut plus piquer vers l'avant
      std("retenue Z", "corniere acier 30 x 30 x 3, 140 de long") difference() {
        translate([56, -10.05, -46]) { cube([30, 3, 140]); translate([27, 0, 0]) cube([3, 30, 140]); }
        for (p = [[76, -24], [76, -38], [62, 74], [76, 74]]) translate([p[0], -20, p[1]]) cy(6.5, 20); }
      std("retenue Z", "corniere acier 30 x 30 x 3, 51 de long") difference() {     // aile verticale coupee a gauche : passage du disque
        union() { translate([47, -13.1, 64]) cube([39, 3, 30]); translate([35, -40.1, 91]) cube([51, 30, 3]); }
        translate([41, -34, 80]) cylinder(d=6, h=30);                 // cable, AU-DESSUS de ce qu'il retient
        for (x = [62, 76]) translate([x, -20, 74]) cy(6.5, 20);
        translate([XR, YR+40+HC, 80]) cylinder(d=12, h=30); }
      std("retenue Z", "corniere acier 30 x 30 x 3, 30 de long") difference() {
        translate([-85, -7, -46]) { cube([30, 3, 30]); cube([30, 30, 3]); }
        for (x = [-78, -62]) translate([x, -20, -27]) cy(6.5, 20);
        translate([XL, YL+40+HC, -50]) cylinder(d=10, h=30); }
      // montant gauche, entre A et B, tenu par les deux memes vis : ancrage haut du porte-barreau quand ses vis sont a gauche
      std("retenue Z", "corniere acier 30 x 30 x 3, 140 de long") difference() {
        translate([-85, -10.05, -46]) { cube([30, 3, 140]); translate([27, -27, 110]) cube([3, 30, 30]); }     // aile gardee en haut seulement : passage du berceau
        for (x = [-78, -62]) translate([x, -20, -27]) cy(6.5, 20);
        translate([-60, -31, 86]) cx(6, 20); }
      for (p = [[-78, -27], [-62, -27], [76, -24], [76, -38], [62, 74], [76, 74]]) translate([p[0], 0, p[1]]) { std("retenue Z", "vis M6 x 16") { translate([0, -13.15, 0]) { cy(5.8, 16); translate([0, -4, 0]) cy(11, 4); } }
        std("retenue Z", "ecrou M6") translate([0, p[0] < 0 ? -3.95 : -7, 0]) rotate([-90, 0, 0]) difference() { hexa(10, 5); translate([0, 0, -1]) cylinder(d=6.05, h=9); } } }
    if (mode == "fraisage" && bo == 0) acier("cable_perceuse") {      // boucle : deux brins de 2 mm ; mou de 10 mm au plus. Longueur a regler a la main
      c = [[21.5, -68, 81], [41, -34, 90], [41, -34, 96]];
      for (i = [0:len(c)-2]) hull() { translate(c[i]) sphere(d=4, $fn=12); translate(c[i+1]) sphere(d=4, $fn=12); } }
    if (mode == "tournage" && bo == 0) acier("cable_barreau") {       // boucle prise sous la tete de la vis M5 x 35, rondelle
      s = -cote_barreau; c = concat([[s*24.1, -67.1, 29.1], [s*25, -58, 29.1], [s*34, -52, 33], [s*34, -50, 70]], s > 0 ? [[41, -35, 89], [41, -34, 96]] : [[-50, -31, 86], [-60, -31, 86]]);   // contourne le fut du collier
      for (i = [0:4]) hull() { translate(c[i]) sphere(d=4, $fn=12); translate(c[i+1]) sphere(d=4, $fn=12); } }
    if (bo % 15 == 0) acier("goupille_bo") std("outil", "goupille Ø5 x 40") translate([0, -EP-26, OF+32]) cy(4.9, 40);
    translate([0, -EP-0.05, OF]) rotate([0, bo, 0]) {
      imp("#86aed4", "collier_outil", "collier_outil") collier_outil();
      acier("vis_collier") { std("outil", "vis M8 x 30") translate([0, -11.7, 0]) { cy(7.7, 30); translate([0, -8, 0]) cy(13, 8); } std("outil", "rondelle M8 etroite (15)") translate([0, -11.6, 0]) cy(14.8, 1.5);
        std("outil", "ecrou M8") translate([0, 12.1, 0]) rotate([-90, 0, 0]) rotate(-0*bo) cylinder(d=12.9, h=6.5);
        for (z = [-9, 9]) translate([0, -BR-38, z]) { std("outil", "vis M5 x 30") translate([-8.9, 0, 0]) cx(4.8, 30); translate([-13.9, 0, 0]) cx(8.5, 5); std("outil", "ecrou M5") translate([8.6, 0, 0]) rotate([0, 90, 0]) ecr(5); } }
      if (mode == "fraisage") {
        translate([0, -BR, 20.1]) mirror([0, 0, 1]) imp("#7a8794", "bague", "bague_reduction") bague_reduction();
        noir("perceuse") std("outil", "mini-perceuse a col cylindrique") { translate([0, -BR, -15]) cylinder(d=d_col, h=36); translate([0, -BR, 20.2]) cylinder(d=36, h=90); }
        acier("collier_inox") std("retenue Z", "collier de serrage inox 30-45") translate([0, -BR, 24]) difference() { cylinder(d=38, h=9); translate([0, 0, -1]) cylinder(d=36.1, h=12); }
        acier("outil") { translate([0, -BR, -25]) cylinder(d=9, h=9.9); translate([0, -BR, -45]) cylinder(d=3, h=20); }
      } else {
        translate([0, -BR, 20.1]) rotate(cote_barreau > 0 ? 0 : 180) mirror([0, 0, 1]) rotate(180) {
          imp("#7a8794", "porte_barreau", "porte_barreau") porte_barreau();
          acier("outil") std("outil", "barreau HSS 8 x 8 x 100") translate([-EB-4, -4, 7]) cube([8, 8, 98]);
          acier("vis_barreau") for (z = [43, 55]) translate([0, 0, z]) { L = z == 43 ? 35 : 30; std("outil", str("vis M5 x ", L)) translate([-EB+4.3, 0, 0]) cx(4.8, L); translate([-EB+4.3+L, 0, 0]) cx(8.5, 5);
            if (z == 43) std("outil", "rondelle M5") translate([-EB+4.25+L-1, 0, 0]) tube(10, 5.3, 0.95);
            std("outil", "ecrou M5") translate([10.2, 0, 0]) rotate([0, 90, 0]) ecr(5); } }
      } }
  }
}
module planche() o("planche") color("#d9c4a0") translate([-305, -65, -18]) cube([400, 420, 18]);

if (piece == "axe") axe(LX, 100, "x");
if (piece == "machine") { planche(); axe_x(); cote_piece(); axe_y(); cote_outil(); }
if (piece == "arbre") {                    // vue eclatee du montage sur vis
  color("#8a9096") difference() { nez(); translate([-90, -60, 0]) cube([300, 60, 60]); translate([28, 0, 0]) cx(AV[0]+0.1, 60); }
  translate([76, 0, 0]) { color("#c8ccd0") arbre_vis(AV, eclate*18); color("#d8b45a") translate([ENT+2*18*eclate, 0, 0]) tube(DB, AV[0]+0.1, LBR); }
}
if (piece == "fixe") { planche(); }
if (piece == "groupe_piece") { cote_piece(); axe_x(); }
if (piece == "groupe_outil") { cote_outil(); axe_y(); }
module natif(f) { if (f == "bout_moteur") bout_moteur(); if (f == "bout_palier") bout_palier(); if (f == "chariot") chariot();
  if (f == "molette") molette(); if (f == "berceau") berceau(); if (f == "corps_broche") corps_broche(); if (f == "poulie_c") poulie_c();
  if (f == "colonne") colonne(); if (f == "support_outil") support_outil(); if (f == "collier_outil") collier_outil();
  if (f == "bague_reduction") bague_reduction(); if (f == "porte_barreau") porte_barreau(); if (f == "piece_de_reglage") piece_de_reglage(); }
// orientation d'impression : la face sans surplomb sur le plateau
module a_plat(f) translate([0, 0, f == "chariot" ? HC : f == "corps_broche" ? 42 : 0])
  rotate(f == "chariot" ? [180, 0, 0] : f == "corps_broche" ? [0, -90, 0] : f == "support_outil" ? [-90, 0, 0] : f == "collier_outil" ? [-90, 0, 0] : f == "piece_de_reglage" ? [90, 0, 0] : [0, 0, 0]) p(f) natif(f);
sens = "plateau";  // "natif" : reserve au controle
if (sens == "natif") natif(piece); else a_plat(piece);
