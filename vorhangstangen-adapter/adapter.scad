// Vorhangstangen-Adapter: Stange Ø20 mm -> Halterung Ø30 mm
// Druck: stehend (Achse senkrecht), ohne Stuetzen. PETG oder PLA, 4 Waende, 30 % Infill.

stange_d   = 20;    // Durchmesser Vorhangstange
halter_d   = 30;    // Durchmesser, fuer den die Halterung gemacht ist
auflage_b  = 25;    // Breite der Auflageflaeche der Halterung
spiel_in   = 0.3;   // Spiel zur Stange (Durchmesser)
spiel_aus  = 0.2;   // Untermass aussen, damit er sicher in die Halterung passt
schlitz    = 1.2;   // Laengsschlitz (0 = ohne)
kragen     = true;  // Kragen links/rechts, damit der Adapter nicht seitlich wandert
kragen_d   = 34;
kragen_h   = 2;
kragen_luft= 0.6;   // Luft zwischen Kragen und Halterung (gesamt)
$fn = 128;

innen  = stange_d + spiel_in;
aussen = halter_d - spiel_aus;
mitte  = auflage_b + (kragen ? kragen_luft : 0);
gesamt = mitte + (kragen ? 2*kragen_h : 0);

difference() {
  union() {
    cylinder(d=aussen, h=gesamt);
    if (kragen) {
      cylinder(d=kragen_d, h=kragen_h);
      translate([0,0,gesamt-kragen_h]) cylinder(d=kragen_d, h=kragen_h);
    }
  }
  translate([0,0,-1]) cylinder(d=innen, h=gesamt+2);
  // Fasen innen fuer leichtes Aufschieben
  translate([0,0,-0.01]) cylinder(d1=innen+1.2, d2=innen, h=0.6);
  translate([0,0,gesamt-0.59]) cylinder(d1=innen, d2=innen+1.2, h=0.6);
  if (schlitz > 0) translate([0,-schlitz/2,-1]) cube([kragen_d, schlitz, gesamt+2]);
}
