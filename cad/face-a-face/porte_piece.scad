// SPDX-License-Identifier: GPL-3.0-only
// Module porte-piece : broche C (ER32) inclinable A, sur plateau tournant B. A, B et C se croisent au point P.
// Repere du module : origine en P, z vertical ; a A = B = 0 la broche C est suivant x, nez vers -x (vers la fraiseuse).
// Avant-projet : rien n'est imprime ni essaye.
$fn = 40;
jeu = 0.2;
SP = 30;          // P est a 30 mm en avant du repere de l'ancien corps de broche (vers le nez)
HA = 122;         // axe A au-dessus du dessus du plateau B (le balayage vaut 121 ; flasque : 122 + 18 = 140)
LIBRE = 24;       // longueur degagee du brut
DB = 20;          // diametre du brut tenu directement dans l'ER32 (Ø25/Ø30 : sur vis, voir cad/simple/mandrin.md)
YJ = 36;          // face interieure des flasques : YJ = 36 laisse 7 mm de chaque cote du corps (58)
EJ = 14;          // epaisseur d'un flasque

module cx(d, l) rotate([0, 90, 0]) cylinder(d=d, h=l);
module cy(d, l) rotate([-90, 0, 0]) cylinder(d=d, h=l);
module bloc(x, y, z, r=3) translate([r, r, 0]) linear_extrude(z) offset(r) square([x-2*r, y-2*r]);
module tube(d1, d2, l) difference() { cx(d1, l); translate([-1, 0, 0]) cx(d2, l+2); }
module nema(l=40) difference() { union() { translate([-21, -21, -l]) cube([42, 42, l]); cylinder(d=5, h=22); cylinder(d=22, h=2); }
  for (x = [-15.5, 15.5], y = [-15.5, 15.5]) translate([x, y, -5]) cylinder(d=2.6, h=6); }

// ---- groupe A : corps de broche (repere s : vers le nez ; monde du module x = SP - s) ----
module en_s() translate([SP, 0, 0]) mirror([1, 0, 0]) children();
module corps_c() difference() {                                       // en coordonnees s
  union() {
    translate([-42, -29, -28]) bloc(62, 58, 56);
    translate([-42, -29, 0]) cube([8, 58, 84]);                       // platine du moteur C
    for (s = [-29, 23]) translate([-35, s, 27]) rotate([-90, 0, 0]) linear_extrude(6) polygon([[0, 0], [30, 0], [0, -50]]);
    for (s = [-1, 1]) hull() {                                        // oreilles : portent les tourillons en avant du corps
      translate([SP, s*29, 0]) rotate([s > 0 ? 90 : -90, 0, 0]) cylinder(d=30, h=8);
      translate([2, s > 0 ? 21 : -29, -16]) cube([18, 8, 32]); }
  }
  translate([-60, 0, 0]) cx(30, 100);
  translate([8, 0, 0]) cx(42+jeu, 40);  translate([-60, 0, 0]) cx(42+jeu, 30);     // deux roulements 6004
  for (s = [-1, 1]) translate([SP, s*17, 0]) rotate([s > 0 ? -90 : 90, 0, 0]) cylinder(d=12+jeu/2, h=14);   // tourillons Ø12
  translate([-34, -16, 62]) cube([0.1, 0.1, 0.1]);
  translate([-43, 0, 60]) rotate([0, 90, 0]) { cylinder(d=23, h=12); for (x = [-15.5, 15.5], y = [-15.5, 15.5]) translate([x, y, 0]) cylinder(d=3.4, h=12); }
}
module broche_tournante() {                                           // groupe C : porte-pince C20-ER32-100, roulements, poulie, brut
  translate([-72, 0, 0]) cx(20, 94); translate([22, 0, 0]) cx(40, 30); translate([52, 0, 0]) cx(50, 24);
  translate([76, 0, 0]) cx(DB, LIBRE);                                // brut
  translate([-55, 0, 0]) cx(34, 12);                                  // bague d'arret
  translate([-71, 0, 0]) cx(41, 8);                                   // poulie 60 dents (imprimee)
}
module moteur_c() translate([-34, 0, 60]) rotate([0, -90, 0]) nema(40);
module groupe_a() { en_s() { color("#83c5b5") corps_c(); color("#3a3d42") moteur_c();
    color("#8a8f96") for (s = [-1, 1]) translate([SP, s*(YJ+EJ+(s < 0 ? 14 : 0)), 0]) rotate([s > 0 ? 90 : -90, 0, 0]) cylinder(d=12, h=YJ+EJ-17+(s < 0 ? 14 : 0));   // tourillons
    color("#8a8f96") translate([-71, 0, 60]) cx(12, 16);                                              // pignon du moteur C
    color("#222222") translate([-70, 0, 0]) difference() { hull() { cx(43, 6); translate([0, 0, 60]) cx(15, 6); } translate([-1, 0, 0]) hull() { cx(39, 8); translate([0, 0, 60]) cx(11, 8); } } } }
module groupe_c() en_s() color("#b8bcc2") difference() { broche_tournante(); }

// ---- groupe B : plateau tournant et deux flasques ----
module plateau_b() difference() {
  union() { translate([0, 0, -HA-12]) cylinder(d=140, h=12);
            translate([0, 0, -HA-22]) cylinder(d=64, h=10); }         // poulie de B (dents non dessinees)
  translate([0, 0, -HA-23]) cylinder(d=20, h=20);
}
module flasque(s=1) difference() {                                    // imprime : 100 x 14 x 140
  translate([0, s > 0 ? YJ : -YJ-EJ, 0]) hull() {
    translate([-50, 0, -HA]) cube([100, EJ, 8]);
    translate([0, 0, 0]) cy(36, EJ); }
  translate([0, s > 0 ? YJ-1 : -YJ-EJ+7, 0]) cy(28+jeu/2, 8);         // roulement 6001, loge cote interieur
  translate([0, s > 0 ? YJ-1 : -YJ-EJ-1, 0]) cy(22, EJ+2);
  translate([0, s > 0 ? YJ-1 : -YJ-EJ-1, -HA+22]) hull() { for (x = [-22, 22]) translate([x, 0, 0]) cy(14, EJ+2); translate([0, 0, 45]) cy(14, EJ+2); }
  for (x = [-40, 40]) translate([x, s*(YJ+EJ/2), -HA-13]) cylinder(d=5.4, h=30);
}
module moteur_a() translate([0, -YJ-EJ-30, -62]) rotate([-90, 0, 0]) translate([0, 0, 2]) nema(34);    // hors du flasque gauche
module potence_a() translate([0, -YJ-EJ, 0]) difference() {        // imprimee, vissee sur le flasque gauche
  union() { translate([-31, -28, -90]) cube([62, 6, 56]); for (x = [-31, 24]) translate([x, -28, -90]) cube([7, 28, 56]); }
  translate([0, -29, -62]) cy(23, 8);
}
module groupe_b() {
  color("#e8893a") potence_a();
  color("#8a8f96") translate([0, -YJ-EJ-14, -62]) cy(14, 9);                                              // pignon du moteur A
  color("#4f9d8f") plateau_b(); color("#5fb3a4") { flasque(1); flasque(-1); }
  color("#3a3d42") moteur_a();
  color("#8a8f96") for (s = [-1, 1]) translate([0, s*(YJ+3.5), 0]) rotate([s > 0 ? -90 : 90, 0, 0]) difference() { cylinder(d=28, h=8, center=true); cylinder(d=12, h=10, center=true); }
  color("#222222") translate([0, -YJ-EJ-7, 0]) rotate([90, 0, 0]) difference() { hull() { cylinder(d=44, h=6); translate([0, -62, 0]) cylinder(d=15, h=6); } translate([0, 0, -1]) hull() { cylinder(d=40, h=8); translate([0, -62, 0]) cylinder(d=11, h=8); } }
  color("#e0a84b") translate([0, -YJ-EJ-6.5, 0]) rotate([90, 0, 0]) difference() { cylinder(d=42, h=7); translate([0, 0, -1]) cylinder(d=12, h=9); }  // poulie de A
}

// ---- support de B (fixe sur l'etagere Z) ----
module palier_b() difference() {                                      // imprime : deux 6004 espaces de 18
  translate([0, 0, -HA-62]) cylinder(d=68, h=40);
  translate([0, 0, -HA-63]) cylinder(d=36, h=50);
  translate([0, 0, -HA-34]) cylinder(d=42+jeu, h=13); translate([0, 0, -HA-63]) cylinder(d=42+jeu, h=13);
}
module groupe_support_b() {
  color("#e8893a") palier_b();
  color("#c0c4c8") for (z = [-HA-34, -HA-63]) translate([0, 0, z]) difference() { cylinder(d=42+jeu, h=12); translate([0, 0, -1]) cylinder(d=20, h=14); }  // 6004
  color("#8a8f96") translate([0, 0, -HA-63]) cylinder(d=20, h=62);
  color("#3a3d42") translate([100, 0, -HA-22]) nema(40);
}

quoi = "module";  // module | A | B | C | S | corps_c | flasque | plateau_b | palier_b
A = 0; B = 0;
if (quoi == "module") { groupe_support_b(); rotate([0, 0, B]) { groupe_b(); rotate([0, A, 0]) { groupe_a(); groupe_c(); } } }
if (quoi == "A") groupe_a();
if (quoi == "B") groupe_b();
if (quoi == "C") groupe_c();
if (quoi == "S") groupe_support_b();
if (quoi == "corps_c") corps_c();
if (quoi == "flasque") flasque(1);
if (quoi == "plateau_b") plateau_b();
if (quoi == "palier_b") palier_b();
if (quoi == "potence_a") potence_a();
