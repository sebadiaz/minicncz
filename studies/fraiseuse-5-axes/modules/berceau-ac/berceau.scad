// SPDX-License-Identifier: GPL-3.0-only
// Berceau A/C corrige. ENCOMBREMENTS parametriques d'avant-projet : NE PAS IMPRIMER NI USINER.
// Repere : origine au croisement des axes A et C, mm. ecart = 0 assemble ; ecart = 1 eclate.
ecart = 0;  A = 0;  C = 0;  cube = true;  $fn = 64;
traverse = [398, 180, 60]; e_trav = 10;  z_trav = -201;
joue = [36, 140, 241];     e_joue = 8;   x_joue = 181;
module caisson_x(t, e) difference() { cube(t, center=true); cube([t.x+1, t.y-2*e, t.z-2*e], center=true); }
module caisson_z(t, e) difference() { cube(t, center=true); cube([t.x-2*e, t.y-2*e, t.z+1], center=true); }
module cx(d, h) rotate([0, 90, 0]) cylinder(d=d, h=h, center=true);
module anneau(de, di, h) difference() { cylinder(d=de, h=h, center=true); cylinder(d=di, h=h+1, center=true); }
module d(v) translate(v*ecart) children();
// fixe : deux paliers, roulements, etriers, moteur A
for (s = [-1, 1]) {
  d([s*230, 0, 0]) translate([s*230, 0, 0]) {
    color("#3e5164") translate([0, 0, -132]) difference() { cube([60, 132, 248], center=true); translate([0, 0, 132]) cx(68, 61); }
    color("#c0c8d0") translate([0, 0, 0]) rotate([0, 90, 0]) if (s > 0) for (k = [-8, 8]) translate([0, 0, k]) anneau(68, 40, 15);   // paire 7008 dos a dos
                                                              else anneau(68, 40, 15);                                               // 6008 libre
  }
  d([s*360, 0, -90]) color("#b54545") for (t = [-1, 1]) translate([s*272+t*9, 0, -62]) cube([10, 30, 24], center=true);           // etriers
}
d([360, 180, -260]) color("#26313e") translate([278, 122, -200]) cube([56, 76, 57], center=true);                                  // moteur A
rotate([A, 0, 0]) {
  for (s = [-1, 1]) {
    d([s*110, 0, 40]) color("#d29a3d") translate([s*x_joue, 0, -80]) caisson_z(joue, e_joue);
    d([s*165, 0, 120]) color("#97a7b3") translate([s*(s > 0 ? 250 : 238), 0, 0]) cx(40, s > 0 ? 114 : 90);                                                       // tourillons
    d([s*330, 0, 80]) color("#97a7b3") translate([s*272, 0, 0]) cx(160, 8);                                                        // disques de frein
  }
  d([420, 0, 160]) color("#c98") translate([296, 0, 0]) cx(150, 20);                                                                // grande poulie A
  d([0, 0, -170]) color("#d29a3d") translate([0, 0, z_trav]) caisson_x(traverse, e_trav);
  d([0, 280, -90]) color("#26313e") translate([100, 122, -198]) cube([57, 57, 60], center=true);                                    // moteur C
  d([0, 230, 30]) color("#b54545") translate([0, 168, -160]) cube([50, 30, 34], center=true);                                       // bride du plateau
  d([0, 0, -70]) color("#cbd8e1") translate([0, 0, -173]) anneau(180, 70, 28);                                                      // palier C
  rotate([0, 0, C]) {
    d([0, 0, 20]) color("#278f85") translate([0, 0, -155]) cylinder(d=300, h=20, center=true);
    d([0, 0, 110]) color("#97a7b3") translate([0, 0, -122.5]) cube([180, 180, 45], center=true);
    if (cube) d([0, 0, 240]) color("#ddba68", 0.55) cube(200, center=true);
  }
}
