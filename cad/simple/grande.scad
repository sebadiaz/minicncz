// SPDX-License-Identifier: GPL-3.0-only
// Variante agrandie : courses 200 x 200 x 200, cage en tasseaux 44 x 44 avec un troisieme rail Y en haut de la colonne.
// INACHEVE, arrete a la demande du mainteneur : interferences corrigees mais NON reverifiees, calcul de la cage non fait. Ne rien imprimer.
// simple.scad reste la reference. Rien n'est imprime ni essaye.
include <simple.scad>
piece = "rien";
LX = 290;  LY = 290;  LZ = 290;       // parties libres (tiges de 340) : 80 de chariot, 200 de course, 5 de garde a chaque bout
LVZ = 390;  N_COL = 3;  TROUS_38 = [73];   // 3e troncon ; deux trous de plus pour les pattes hautes du Z
TIR_BAS = -41.5;  ECR_BAS = -41.6;
// courses : px -194 a 6 (vers la gauche seulement : au-dela de 6 le berceau touche la barre de retenue), py -10 a 190, pz 170 a 370
px = -90;  py = 90;  pz = 270;
ZRG = 428.1;  ZRG2 = 442.8;           // plats de retenue poses sur la colonne (3 x 140 + plaques de 8), sous le chariot du rail
RB = 450.85;                          // face du chariot du rail, depuis le bas de la colonne
ZRAIL = HC+RB+24;                     // hauteur des tiges du rail haut, depuis la planche
ZT_C = HC+RB+48;                      // sous-face des traverses de la cage (dessus des bouts du rail)
YA = 85;  YB = 415;                   // bouts du rail : faces interieures a 105 et 395
XP = 130;                             // montants

module axe_x() translate([-239-BM, 0, 0]) axe(LX, px+239, "x", LV=390);
module axe_y() translate([0, YC+235+BM, 0]) rotate(-90) axe(LY, 235-py, "y", LV=390);

module colonne_haut() {
  acier("tirants") for (x = [-15, 15], y = [-30, 30]) translate([x, y, 0]) {
    std("colonne", "tige filetee M8 x 535") translate([0, 0, -41.5]) cylinder(d=8, h=535);
    std("colonne", "ecrou M8") translate([0, 0, ECR_BAS]) rotate(90) ecr(8);
    std("colonne", "ecrou M8") translate([0, 0, RB+35.05]) rotate(90) ecr(8);       // dans le logement du chariot du rail
  }
  acier("plaques_colonne") for (y = [-39.9, 0.1]) std("colonne", "plat acier 40 x 8 x 80") translate([-40, y, 3*HCOL+0.05]) difference() {
    cube([80, 39.8, 8]); for (x = [25, 55]) translate([x, y < 0 ? 9.9 : 29.9, -1]) cylinder(d=9, h=12); }
  // un seul plat passe par chaque tirant : une entretoise de 14,6 comble le reste (au-dessus ou au-dessous du plat)
  acier("entretoises") for (p = [[-15, 30, ZRG+8.05], [15, -30, ZRG+8.05], [15, 30, ZRG+0.05], [-15, -30, ZRG+0.05]]) translate(p)
    std("retenue Z", "entretoise : rondelles M8 empilees sur 14,6") rondelle(16, 14.6);
  acier("retenue_fixe") {
    std("retenue Z", "plat acier 40 x 8 x 195") translate([0, 0, ZRG]) difference() {
      translate([XR, YR, 0]) rotate(atan2(30-YR, -15-XR)) translate([-15, -20, 0]) cube([195, 40, 8]);
      for (p = [[-15, 30, 9], [15, -30, 9], [XR, YR, 11]]) translate([p[0], p[1], -1]) cylinder(d=p[2], h=12); }
    std("retenue Z", "plat acier 40 x 8 x 171") translate([0, 0, ZRG2]) difference() {
      translate([XL, YL, 0]) rotate(atan2(30-YL, 15-XL)) translate([-15, -26.2, 0]) cube([171, 40, 8]);
      for (p = [[15, 30], [-15, -30], [XL, YL]]) translate([p[0], p[1], -1]) cylinder(d=9, h=12); }
    for (k = [[XR, YR, ZRG, 448, 10], [XL, YL, ZRG2, 480, 8]]) translate([k[0], k[1], k[2]]) { m = k[4];
      std("retenue Z", str("tige filetee M", m, " x ", k[3])) translate([0, 0, m+11-k[3]]) cylinder(d=m, h=k[3]);
      std("retenue Z", str("ecrou M", m)) translate([0, 0, m == 10 ? -8.45 : -6.55]) ecr(m); std("retenue Z", str("ecrou M", m, " a frein")) translate([0, 0, 8.05]) ecr_frein(m); } }
}

// rail haut : un chariot d'axe retourne sur la colonne, deux bouts de palier retournes sous les traverses, deux tiges
module rail_haut() {
  translate([0, YC+py, HC+RB+48]) rotate([180, 0, 0]) rotate(-90) {
    imp("#f3b45f", "rail_chariot", "chariot") chariot();
    acier("rail_douilles") for (s = [-1, 1], m = [-1, 1]) std("cage", "douille a billes LM12UU (12 x 21 x 30)") translate([m > 0 ? LC/2-30.1 : 0.1-LC/2, s*YT, ZT]) tube(21, 12.1, 30);
  }
  translate([0, YA+20, ZT_C]) rotate([180, 0, 0]) rotate(90) imp("#e8893a", "rail_bout_av", "bout_palier") bout_palier();
  translate([0, YB-20, ZT_C]) rotate([180, 0, 0]) rotate(-90) imp("#e8893a", "rail_bout_ar", "bout_palier") bout_palier();
  acier("rail_tiges") for (s = [-1, 1]) std("cage", "tige lisse Ø12 x 325") translate([s*YT, 87.5, ZRAIL]) cy(d_tige, 325);
  acier("rail_vis") for (y = [YA+10, YB-10], s = [-1, 1]) std("cage", "vis a bois 5 x 50") translate([s*22.4, y, ZT_C-36.1]) vis_v(5, 50, 9);
}

module barre(a, b) hull() { translate(a) translate([-22, -22, 0]) cube([44, 44, 0.1]); translate(b) translate([-22, -22, -0.1]) cube([44, 44, 0.1]); }
module cage() {
  difference() {
    color("#b98a55") o("cage") {
      for (x = [-XP, XP], y = [YA, YB]) std("cage", str("montant 44 x 44 x ", ZT_C)) translate([x-22, y-22, 0]) cube([44, 44, ZT_C]);
      for (y = [YA, YB]) std("cage", "traverse 44 x 44 x 304") translate([-XP-22, y-22, ZT_C]) cube([2*XP+44, 44, 44]);
      for (x = [-XP, XP]) std("cage", "longeron 44 x 44 x 276") translate([x-22, YA+22, ZT_C-44]) cube([44, YB-YA-44, 44]);
      for (x = [-XP, XP]) std("cage", "diagonale de cote 44 x 44, environ 560") barre([x, YA+44, 0], [x, YB-44, ZT_C-44]);
      for (s = [-1, 1], y = [YA, YB]) std("cage", "jambe de force 44 x 44, environ 560") barre([s*245, y, 0], [s*(XP+44), y, ZT_C-60]);
    }
    rail_vis_trous();
  }
}
module rail_vis_trous() for (y = [YA+10, YB-10], s = [-1, 1]) translate([s*22.4, y, ZT_C-1]) cylinder(d=4.75, h=20);

module planche_grande() o("planche") color("#d9c4a0") translate([-320, -65, -18]) cube([590, 550, 18]);

planche_grande(); axe_x(); cote_piece(); axe_y(); cote_outil(); rail_haut(); cage();
