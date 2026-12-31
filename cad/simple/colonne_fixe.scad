// SPDX-License-Identifier: GPL-3.0-only
// Variante a l'essai : colonne fixe, la piece se deplace en X et en Y. simple.scad reste la reference.
// Aucune nouvelle piece imprimee : 3e troncon de colonne en socle, table en bois de 36 mm sur le chariot Y.
include <simple.scad>
piece = "rien";                       // simple.scad ne dessine rien lui-meme
SOCLE = HCOL;  TABLE = 36;            // troncon en plus ; deux planches de 18
MONTEE = TABLE+HC;                    // la piece monte de 84 mm
RATTRAPE = SOCLE-HC-MONTEE;           // le socle donne 8 mm de trop : le Z descend d'autant
// valeur en dur : OpenSCAD evalue une variable redefinie a sa premiere place, avant les autres definitions de ce fichier
pz = 207;                             // hauteur de l'outil, meme repere que simple.scad (178 a 280) moins RATTRAPE = 8
TIR_BAS = -157.5; ECR_BAS = -157.5;    // tirants de 500 : du dessous de la planche au plat du haut
XT = -60;  DY = 10;                   // axe Y : position en x ; decalage de la table vers l'avant sur son chariot
YM = 124.5-DY;                        // bout palier de l'axe Y : devant la colonne
module axe_y_fixe() translate([XT, YM, 0]) rotate(-90) axe(LY, py+54.5, "y", LV=240);
module table_xy() translate([0, -py, HC]) {
  o("table") color("#c9a878") difference() {
    translate([-219, -55, 0]) cube([290, 110, TABLE]);
    for (x = [-15, 15], y = [-30, 30]) translate([XT+x, y-DY, 0]) { translate([0, 0, -1]) cylinder(d=9, h=TABLE+2); translate([0, 0, TABLE-9]) cylinder(d=18, h=10); }
  }
  acier("vis_table") for (x = [-15, 15], y = [-30, 30]) translate([XT+x, y-DY, TABLE-9]) {
    std("table", "vis M8 x 80") { translate([0, 0, -74]) cylinder(d=7.75, h=74); cylinder(d=13, h=8); }
    std("table", "ecrou M8") translate([0, 0, -(TABLE-9)-HC+6.4]) rotate(90) ecr(8); }
}
module piece_mobile() translate([0, -py, MONTEE]) { axe_x(); cote_piece(); }
module colonne_fixee() {
  translate([0, YC, 0]) imp("#a797cf", "socle", "colonne") colonne();
  translate([0, -py, RATTRAPE+MONTEE]) cote_outil();
  acier("rondelles_socle") for (x = [-15, 15], y = [-30, 30]) translate([x, YC+y, -11]) rondelle(16, 1.6);
}
module planche_fixe() o("planche") color("#d9c4a0") difference() {
  translate([-305, -160, -18]) cube([400, 400, 18]);
  for (x = [-15, 15], y = [-30, 30]) translate([x, YC+y, 0]) { translate([0, 0, -19]) cylinder(d=9, h=20); translate([0, 0, -19]) cylinder(d=20, h=9.6); }
}
planche_fixe(); axe_y_fixe(); table_xy(); piece_mobile(); colonne_fixee();
