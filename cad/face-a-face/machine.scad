// SPDX-License-Identifier: GPL-3.0-only
// Face a face sur GROSSES TIGES D'ACIER : broche et barreau fixes a gauche, tout le mouvement cote piece (X, Y, Z, B, A, C).
// BROUILLON A REFAIRE : axes empiles, outil a 452 mm, boucle d effort trop longue. Ne pas imprimer.
// Barres lisses Ø20 = guides ; tiges filetees M20 = charpente de la broche ; tiges filetees M8 = vis des axes ; blocs imprimes ; plaques bois 18.
// Repere : x le long de la broche fixe (vers la piece), z = 0 sur le banc ; pointe de la fraise en (0, 0, H). Avant-projet, rien n'est essaye.
include <porte_piece.scad>
quoi = "rien";
quel = "tout";                     // tout | F | X | Y | Z | B | A | C
X = 0; Y = 0; Z = 0; A = 0; B = 0;
H = 452;  PX0 = 100;
ZX = 40;  ZY = 104;                // axes des barres X et Y
PX = 66;  PY = 130;                // dessous des plaques X et Y
ZS = H-HA-62;                      // dessus de l'etagere Z a Z = 0
TOP = 484;                         // haut des barres Z

module barre(a, b, d=20) color("#9aa0a6") translate(a) { v = b-a; l = norm(v); rotate([0, acos(v.z/l), atan2(v.y, v.x)]) cylinder(d=d, h=l); }
module filetee(a, b, d=20) { color("#b08d57") barre(a, b, d); color("#777777") for (p = [a, b]) translate(p) sphere(d=d*1.7, $fn=6); }
module bloc_bout(axe, h) color("#e8893a") difference() {           // imprime : tient un bout de barre Ø20 a la hauteur h
  translate([axe == "x" ? -15 : -22, axe == "x" ? -22 : -15, 0]) cube([axe == "x" ? 30 : 44, axe == "x" ? 44 : 30, h+16]);
  translate([0, 0, h]) rotate(axe == "x" ? [0, 90, 0] : [90, 0, 0]) cylinder(d=20.2, h=50, center=true); }
module palier(axe) color("#4f86c6") difference() {                  // imprime : bloc a douille LM20UU (Ø32 x 42), axe de la barre a l'origine
  rotate(axe == "x" ? 0 : axe == "y" ? 90 : 0) rotate(axe == "z" ? [0, -90, 0] : [0, 0, 0]) translate([-25, -23, -20]) cube([50, 46, 46]);
  rotate(axe == "x" ? [0, 90, 0] : axe == "y" ? [90, 0, 0] : [0, 0, 0]) cylinder(d=20, h=70, center=true); }
module moteur_axe(p, r) color("#3a3d42") translate(p) rotate(r) nema(40);
module noix(p) color("#e8893a") translate(p) cube([24, 24, 26], center=true);

// ---- F : planche, barres X, trepied de tiges M20, broche et barreau ----
module groupe_f() {
  color("#d9c4a0") translate([-330, -200, -18]) cube([720, 400, 18]);
  for (s = [-1, 1]) { barre([PX0-230, s*120, ZX], [PX0+270, s*120, ZX]); for (x = [PX0-215, PX0+255]) translate([x, s*120, 0]) bloc_bout("x", ZX); }
  color("#b8bcc2") translate([PX0-222, 0, 22]) cx(8, 470);
  for (x = [PX0-222, PX0+240]) color("#e8893a") translate([x, -14, 0]) cube([10, 28, 34]);
  moteur_axe([PX0+248, 0, 22], [0, -90, 0]);
  for (s = [-1, 1]) {                                               // trepied : deux montants et deux jambes de force par cote
    filetee([-150, s*55, 8], [-150, s*42, H-34]);
    filetee([-310, s*90, 8], [-160, s*42, H-34]);
    filetee([-150, s*55, 8], [-310, s*90, 8]);
  }
  filetee([-150, -48, 250], [-150, 48, 250]);
  color("#e8893a") difference() { translate([-184, -55, H-44]) cube([66, 110, 66]); translate([-190, 0, H]) cx(43, 90); }   // tete imprimee
  color("#222222") translate([-160, 0, H]) cx(43, 105);              // mini-perceuse (col Ø43, hypothese)
  color("#3a3d42") translate([-55, 0, H]) cx(20, 25);
  color("#d0d4d8") translate([-30, 0, H]) cx(3, 30);                 // fraise, pointe en x = 0
  color("#e8893a") translate([-160, 55, H-20]) cube([40, 33, 30]);
  color("#d8b45a") translate([-150, 74, H-4]) cube([150, 8, 8]);     // barreau HSS 8 x 8
}
// ---- X : quatre paliers, plaque, barres Y ----
module groupe_x() translate([PX0, 0, 0]) {
  for (x = [-60, 60], s = [-1, 1]) translate([x, s*120, ZX]) palier("x");
  noix([0, 0, 22+14]);
  color("#c9a878") translate([-90, -255, PX]) cube([180, 510, 18]);
  for (x = [-65, 65]) { barre([x, -250, ZY], [x, 250, ZY]); for (s = [-1, 1]) translate([x, s*240, PX+18]) bloc_bout("y", ZY-PX-18); }
  color("#b8bcc2") translate([0, -250, ZY-6]) rotate([0, 0, 90]) cx(8, 495);
  for (y = [-250, 236]) color("#e8893a") translate([-14, y, PX+18]) cube([28, 10, 26]);
  moteur_axe([0, 250, ZY-6], [90, 0, 0]);
}
// ---- Y : quatre paliers, plaque, barres Z verticales etayees ----
module groupe_y() translate([PX0, 0, 0]) {
  for (x = [-65, 65], y = [-70, 70]) translate([x, y, ZY]) palier("y");
  noix([0, 0, ZY-6]);
  color("#c9a878") translate([-90, -192, PY]) cube([180, 384, 18]);
  for (s = [-1, 1]) {
    barre([0, s*170, PY], [0, s*170, TOP]);
    for (x = [-78, 78]) filetee([x, s*182, PY+22], [x*0.14, s*182, TOP-12], 12);
    color("#e8893a") translate([-14, s*170-16, TOP-24]) cube([28, 32, 24]);
    color("#b8bcc2") translate([34, s*165, PY+18]) cylinder(d=8, h=315);
    color("#e8893a") translate([10, s*165-13, TOP-24]) cube([34, 26, 6]);
    color("#c0c4c8") translate([34, s*165, PY+333]) cylinder(d=19, h=22);
    moteur_axe([34, s*165, PY+362], [180, 0, 0]);
    color("#e8893a") translate([13, s*165-21, PY+356]) cube([42, 42, 6]);
    color("#e8893a") translate([10, s*170-6, TOP]) cube([10, 12, PY+362-TOP]);
  }
}
// ---- Z : etagere entre les deux barres ; support de B ----
module groupe_z() translate([PX0, 0, 0]) {
  color("#c9a878") difference() { translate([-70, -148, ZS-18]) cube([195, 296, 18]); translate([0, 0, ZS-19]) cylinder(d=26, h=20); }
  for (s = [-1, 1]) {
    for (z = [ZS+7, ZS+57]) translate([0, s*170, z]) palier("z");
    color("#4f86c6") translate([-22, s > 0 ? 144 : -154, ZS-18]) cube([44, 10, 100]);
    noix([34, s*160, ZS+20]);
  }
  translate([0, 0, H]) groupe_support_b();
  color("#e0a84b") translate([100, 0, ZS+40]) difference() { cylinder(d=16, h=10); translate([0, 0, -1]) cylinder(d=5, h=12); }
}
module en_b() translate([PX0, 0, H]) rotate([0, 0, B]) children();
module en_a() en_b() rotate([0, A, 0]) children();
module courroie_b() color("#222222") translate([0, 0, -HA-21]) difference() { hull() { cylinder(d=68, h=6); translate([100, 0, 0]) cylinder(d=19, h=6); } translate([0, 0, -1]) hull() { cylinder(d=64, h=8); translate([100, 0, 0]) cylinder(d=16, h=8); } }
module tout() {
  if (quel == "tout" || quel == "F") groupe_f();
  translate([X, 0, 0]) { if (quel == "tout" || quel == "X") groupe_x();
    translate([0, Y, 0]) { if (quel == "tout" || quel == "Y") groupe_y();
      translate([0, 0, Z]) { if (quel == "tout" || quel == "Z") groupe_z();
        if (quel == "tout" || quel == "B") en_b() groupe_b();
        if (quel == "tout") translate([PX0, 0, H]) courroie_b();
        if (quel == "tout" || quel == "A") en_a() groupe_a();
        if (quel == "tout" || quel == "C") en_a() groupe_c(); } } }
}
tout();
