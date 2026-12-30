// SPDX-License-Identifier: GPL-3.0-only
// MiniCNCZ "simple" : un module d'axe imprime, utilise trois fois ; inclinaisons reglees a la main. mm.
// Changer une cote ci-dessous, puis F6 et exporter. piece="..." choisit la piece ; "machine" montre l'ensemble.
piece = "machine";
bp = 0;        // inclinaison de la piece, 0 a 90
bo = 0;        // inclinaison de l'outil, -45 a 45
px = -90;      // position du pivot de la piece en X (-115 a 15)
py = 0;        // position de l'outil en Y (-7 a 43)
pz = 215;      // hauteur du pivot de l'outil (170 a 290)
achats = true; // montrer aussi ce qui ne s'imprime pas

/* ---- A AJUSTER apres la piece de reglage ---- */
jeu    = 0.2;   // ajoute au diametre des logements de tiges et roulements (serre : baisser)
d_tige = 12;    // tiges lisses
d_douille = 21; // LM12UU, longueur 30
d_outil = 43;   // diametre du col de la mini-perceuse ou de la bague de reduction
d_col   = 20;   // col reel de TA mini-perceuse : a mesurer
d_broche = 20;  // queue du porte-pince ; roulements 6004 (20 x 42 x 12)

/* ---- communs ---- */
$fn = 48;
LT = 104;  LB = 90;  ZT = 24;  YT = 32;     // largeur chariot, bouts ; hauteur et demi-entraxe des tiges
HB = 46;  HC = 48;  LC = 80;               // hauteur des bouts, dessus et longueur du chariot
BM = 50;  BP_ = 20;                        // longueur bout moteur, bout palier
LX = 210; LY = 140; LZ = 210;              // longueur libre des tiges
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
module bout_moteur() difference() {
  translate([0, -LB/2, 0]) bloc(BM, LB, HB);
  translate([-1, 0, ZT]) cx(23, 8);
  for (y = [-15.5, 15.5], z = [-15.5, 15.5]) translate([-1, y, ZT+z]) cx(3.4, 8);
  translate([6, -16, -1]) cube([28, 32, 60]);                         // accouplement, vis du moteur
  translate([-1, 0, ZT]) cx(16, 60);
  for (x = [33.9, 43]) translate([x, 0, ZT]) cx(22+jeu, 7.1);          // deux 608
  for (s = [-1, 1]) {
    translate([30, s*YT, ZT]) cx(d_tige+jeu, 30);
    translate([41, s*YT, ZT]) cylinder(d=3.8, h=40);                   // vis M4 qui bloque la tige
    for (x = [9, 22]) translate([x, s*38, -1]) { cylinder(d=5.4, h=60); translate([0, 0, 13]) cylinder(d=10.5, h=60); }
  }
}
module bout_palier() difference() {
  translate([0, -LB/2, 0]) bloc(BP_, LB, HB);
  translate([-1, 0, ZT]) cx(16, 40);
  translate([BP_-7, 0, ZT]) cx(22+jeu, 8);
  for (s = [-1, 1]) {
    translate([-1, s*YT, ZT]) cx(d_tige+jeu, 40);
    translate([10, s*YT, ZT]) cylinder(d=3.8, h=40);
    translate([10, s*18, -1]) { cylinder(d=5.4, h=60); translate([0, 0, 13]) cylinder(d=9.5, h=60); }
  }
}
module chariot() difference() {                                       // centre en x
  translate([-LC/2, -LT/2, 6]) bloc(LC, LT, HC-6);
  translate([-LC/2-1, 0, ZT]) cx(11, LC+2);
  for (m = [0, 1]) mirror([m, 0, 0]) {
    translate([LC/2-4, 0, ZT]) cx(22.6, 5);                           // bride d'ecrou, une par bout
    for (a = [45:90:315]) translate([LC/2-16, 0, ZT]) rotate([a, 0, 0]) translate([0, 8, 0]) cx(2.6, 20);
    for (s = [-1, 1]) {
      translate([LC/2-31, s*YT, ZT]) cx(d_douille+jeu, 40);
      translate([LC/2-15, s*47, 0]) { cylinder(d=4.4, h=60); translate([0, 0, 5]) hexa(7.3, 5); translate([0, 0, HC-6]) cylinder(d=8, h=9); }
    }
  }
  for (s = [-1, 1]) {
    translate([-LC/2-1, s*YT, ZT]) cx(d_tige+3, LC+2);
    translate([-LC/2-1, s > 0 ? YT : -YT-30, ZT-1]) cube([LC+2, 30, 2]);  // fente de serrage des douilles
    for (x = [-30, 30]) translate([x, s*15, 0]) { cylinder(d=8.6, h=60); translate([0, 0, 5]) hexa(13.4, 8); }
  }
}
module molette() difference() {
  union() { cylinder(d=42, h=10); cylinder(d=20, h=20); for (a = [0:30:330]) rotate(a) translate([20, 0, 0]) cylinder(d=5, h=10); }
  translate([0, 0, -1]) cylinder(d=8+jeu, h=30);
  translate([0, 0, 15]) rotate([0, 90, 0]) cylinder(d=3.8, h=20);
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
    translate([-50, -29, -28]) bloc(70, 58, 56);
    translate([-50, -29, 0]) cube([8, 58, 84]);                        // platine du moteur C
    for (s = [-29, 23]) translate([-43, s, 27]) rotate([-90, 0, 0]) linear_extrude(6) polygon([[0, 0], [30, 0], [0, -50]]);
  }
  translate([-60, 0, 0]) cx(d_broche+3, 90);
  translate([8, 0, 0]) cx(42+jeu, 20);  translate([-60, 0, 0]) cx(42+jeu, 22);   // 6004
  for (s = [-1, 1]) {
    translate([0, s > 0 ? 13 : -40, 0]) cy(8.4, 27);
    translate([0, s*20, -6.7]) translate([-6.7, -3.6, 0]) cube([13.4, 7.2, 60]);  // ecrou M8 glisse par le dessus
    translate([-24, s > 0 ? 13 : -40, 0]) cy(5.4, 27);
    translate([-28.1, s*20-2.3, -4.1]) cube([8.2, 4.6, 60]);                       // ecrou M5
    rotate([0, -135, 0]) translate([33, s > 0 ? 15 : -40, 0]) cy(5.1, 25);         // goupille d'indexage
  }
  hull() for (z = [56, 64]) translate([-60, 0, z]) cx(23, 30);         // moteur : lumiere de tension 8 mm
  for (y = [-15.5, 15.5], d = [-15.5, 15.5]) hull() for (z = [56, 64]) translate([-60, y, z+d]) cx(3.5, 30);
}
module poulie_c() difference() {                                      // 60 dents GT2, creux simplifies : a tailler/ajuster
  union() { cylinder(d=60*2/PI-0.5, h=8); for (z = [0, 8]) translate([0, 0, z]) cylinder(d=43, h=1.2); cylinder(d=36, h=17); }
  for (i = [0:59]) rotate(i*6) translate([60/PI-0.25, 0, 1.2]) cylinder(r=0.62, h=6.8, $fn=12);
  translate([0, 0, -1]) cylinder(d=d_broche+jeu, h=30);
  translate([0, -1, 9.5]) cube([30, 2, 10]);                           // fente du moyeu
  translate([14, -30, 13.3]) cy(3.4, 60);
  translate([14, 9, 13.3]) cy(6.6, 20); translate([14, -29, 13.3]) cy(6.6, 20);
}

/* ==== COLONNE ET OUTIL ==== */
module colonne() difference() {                                       // x : 96, y : 80, tirants M8 communs avec le chariot Y
  union() {
    difference() { translate([-48, -40, 0]) bloc(96, 80, HCOL); translate([-40, -29, -1]) bloc(80, 61, HCOL+2); }
    for (x = [-15, 15], y = [-30, 30]) translate([x, y, 0]) cylinder(d=17, h=HCOL);
    for (z = [0, HCOL-6]) translate([-48, -40, z]) difference() { bloc(96, 80, 6); translate([24, 21, -1]) bloc(48, 38, 8); }
  }
  for (x = [-15, 15], y = [-30, 30]) translate([x, y, -1]) cylinder(d=8.6, h=HCOL+2);
  translate([-30, 20, 30]) cube([60, 40, 80]);                         // fenetre arriere : acces aux vis
  // vis du module Z : M5 taraudees dans l'ABS (ou inserts a chaud). Tete en haut : percages symetriques, donc un seul modele de troncon
  for (z = [10, HCOL-10]) for (s = [-1, 1]) translate([s*18, -50, z]) cy(4.3, 24);
  for (z = [9, 22, HCOL-9, HCOL-22]) for (s = [-1, 1]) translate([s*38, -50, z]) cy(4.3, 24);
}
module support_outil() difference() {                                 // plan xz ; dos en y = 0, avance vers -y ; z = 0 au centre du chariot Z
  translate([0, 0, 0]) rotate([90, 0, 0]) linear_extrude(EP) hull() { translate([-48, -39]) square([96, 63]); translate([0, OF]) circle(48); }
  for (x = [-15, 15], z = [-30, 30]) translate([x, -EP-1, z]) { cy(8.6, 40); cy(14.5, 1+EP-9); }
  translate([0, -EP-1, OF]) { cy(8.4, 40); translate([0, 13, 0]) rotate([-90, 0, 0]) hexa(13.4, 20); }
  for (s = [-1, 1]) translate([s*40, -EP-1, OF]) { cy(5.4, 40); translate([0, 13, 0]) rotate([-90, 0, 0]) hexa(8.3, 20); }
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
  for (z = [-9, 9]) translate([-20, -BR-38, z]) { cx(5.4, 40); cx(11, 11); translate([28.5, 0, 0]) rotate([0, 90, 0]) hexa(8.3, 20); }
  translate([0, -60, 0]) { cy(8.4, 80); cy(15, 50); }                  // vis de pivot M8 noyee : la poser avant l'outil
  rotate([90, 0, 0]) translate([0, 0, -1]) { arc(40, 5.6, -50, 50, 12); arc(40, 5.6, 130, 230, 12);
    for (a = [-45:15:45]) rotate(90+a) translate([32, 0, 0]) cylinder(d=5.1, h=12); }
}
module bague_reduction() difference() {
  union() { cylinder(d=d_outil, h=34); cylinder(d=d_outil+6, h=3); }
  translate([0, 0, -1]) cylinder(d=d_col+jeu, h=60);
  translate([0, -1, -1]) cube([60, 2, 60]);
}
module porte_barreau() difference() {                                 // barreau carre 8 x 8, a la place de la perceuse
  union() { cylinder(d=d_outil, h=50); cylinder(d=d_outil+6, h=3); }
  translate([-4.15, -4.15, -1]) cube([8.3, 8.3, 60]);
  for (z = [12, 40]) translate([0, 0, z]) { rotate([0, 90, 0]) cylinder(d=5.4, h=40); translate([9, -4.15, -4.15]) cube([4.3, 8.3, z > 20 ? 20 : 8.3]); }
  translate([9, -4.15, -1]) cube([4.3, 8.3, 14]);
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
module axe(L, c, t, manche=true) {                                    // c : centre du chariot compte depuis le debut de la partie libre
  imp("#e8893a", str(t, "_bout_moteur"), "bout_moteur") bout_moteur();
  translate([BM+L, 0, 0]) imp("#e8893a", str(t, "_bout_palier"), "bout_palier") bout_palier();
  translate([BM+c, 0, 0]) imp("#f3b45f", str(t, "_chariot"), "chariot") chariot();
  acier(str(t, "_tiges")) for (s = [-1, 1]) translate([BM-20, s*YT, ZT]) cx(d_tige, L+40);
  acier(str(t, "_vis")) translate([20, 0, ZT]) cx(8, L+BM+BP_-20+(manche ? 25 : 0));
  acier(str(t, "_608")) for (x = [33.9, 43, BM+L+BP_-7]) translate([x, 0, ZT]) difference() { cx(22, 7); translate([-1, 0, 0]) cx(8.2, 9); }
  acier(str(t, "_accouplement")) translate([7, 0, ZT]) difference() { cx(19, 25); translate([12, 0, 0]) cx(8.2, 30); translate([-1, 0, 0]) cx(5.2, 14); }
  acier(str(t, "_ecrou")) translate([BM+c+LC/2-3.5, 0, ZT]) difference() { union() { cx(22, 3.5); translate([-10, 0, 0]) cx(10.2, 13); } translate([-20, 0, 0]) cx(8.2, 40); }
  noir(str(t, "_moteur")) { translate([-40, -21, ZT-21]) cube([40, 42, 42]); translate([0, 0, ZT]) cx(5, 18); }
  if (manche) translate([BM+L+BP_+4, 0, ZT]) rotate([0, 90, 0]) imp("#7a8794", str(t, "_molette"), "molette") molette();
}
module axe_x() translate([-155-BM, 0, 0]) axe(LX, px+155, "x");
module cote_piece() translate([px, 0, HC]) {
  imp("#4f9d8f", "berceau", "berceau") berceau();
  translate([0, 0, PB]) rotate([0, -bp, 0]) {
    imp("#83c5b5", "corps_broche", "corps_broche") corps_broche();
    translate([-54, 0, 0]) rotate([0, -90, 0]) imp("#7a8794", "poulie_c", "poulie_c") poulie_c();
    acier("6004") for (x = [8, -50]) translate([x, 0, 0]) difference() { cx(42, 12); translate([-1, 0, 0]) cx(d_broche+0.2, 14); }
    acier("porte_pince") { translate([-78, 0, 0]) cx(d_broche, 101); translate([22, 0, 0]) cx(40, 20); translate([42, 0, 0]) cx(50, 24); }
    acier("brut") translate([66.1, 0, 0]) cx(18, 24);
    noir("c_moteur") { translate([-42, -21, 60-21]) cube([40, 42, 42]); translate([-70, 0, 60]) cx(5, 28); translate([-66, 0, 60]) cx(12, 14); }
  }
}
YC = DO+HC+40;                                                        // centre du chariot Y quand l'outil est en y = 0
module axe_y() translate([0, YC-75, 0]) translate([0, BM+LY+BP_, 0]) rotate(-90) axe(LY, LY-55-py, "y");
module cote_outil() translate([0, YC+py, HC]) {
  for (i = [0, 1]) translate([0, 0, i*HCOL]) imp(i ? "#8c7bb5" : "#a797cf", str("colonne", i), "colonne") colonne();
  acier("tirants") for (x = [-15, 15], y = [-30, 30]) translate([x, y, -36]) cylinder(d=8, h=2*HCOL+48);
  c = pz-OF-HC-BP_;                                                    // centre du chariot Z dans la partie libre
  translate([0, -40, 0]) rotate([90, 0, 0]) rotate(90) translate([BP_+LZ+BM, 0, 0]) mirror([1, 0, 0]) axe(LZ, LZ-c, "z", false);
  translate([0, -40-HC, pz-OF-HC]) {
    imp("#4a78a8", "support_outil", "support_outil") support_outil();
    translate([0, -EP, OF]) rotate([0, bo, 0]) {
      imp("#86aed4", "collier_outil", "collier_outil") collier_outil();
      translate([0, -BR, 20.1]) mirror([0, 0, 1]) imp("#7a8794", "bague", "bague_reduction") bague_reduction();
      noir("perceuse") { translate([0, -BR, -30]) cylinder(d=d_col, h=51); translate([0, -BR, 20.2]) cylinder(d=36, h=90); }
      acier("outil") { translate([0, -BR, -40]) cylinder(d=9, h=9.9); translate([0, -BR, -60]) cylinder(d=3, h=20); }
    }
  }
}
module planche() o("planche") color("#d9c4a0") translate([-255, -65, -18]) cube([350, 420, 18]);

if (piece == "machine") { planche(); axe_x(); cote_piece(); axe_y(); cote_outil(); }
if (piece == "fixe") { planche(); }
if (piece == "groupe_piece") { cote_piece(); axe_x(); }
if (piece == "groupe_outil") { cote_outil(); axe_y(); }
module natif(f) { if (f == "bout_moteur") bout_moteur(); if (f == "bout_palier") bout_palier(); if (f == "chariot") chariot();
  if (f == "molette") molette(); if (f == "berceau") berceau(); if (f == "corps_broche") corps_broche(); if (f == "poulie_c") poulie_c();
  if (f == "colonne") colonne(); if (f == "support_outil") support_outil(); if (f == "collier_outil") collier_outil();
  if (f == "bague_reduction") bague_reduction(); if (f == "porte_barreau") porte_barreau(); if (f == "piece_de_reglage") piece_de_reglage(); }
// orientation d'impression : la face sans surplomb sur le plateau
module a_plat(f) translate([0, 0, f == "chariot" ? HC : f == "corps_broche" ? 50 : 0])
  rotate(f == "chariot" ? [180, 0, 0] : f == "corps_broche" ? [0, -90, 0] : f == "support_outil" ? [-90, 0, 0] : f == "collier_outil" ? [-90, 0, 0] : [0, 0, 0]) p(f) natif(f);
sens = "plateau";  // "natif" : reserve au controle
if (sens == "natif") natif(piece); else a_plat(piece);
