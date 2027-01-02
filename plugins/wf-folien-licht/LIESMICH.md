# Folien-Licht (Studioleuchte im Produktbild)

Stand 2. Jänner 2027: fertig gebaut und lokal auf der echten Produktseite geprüft, **noch nicht im Shop installiert**.

## Was es macht
- Bei Full Chrome, Full Holo, Holo Flakes oder Gold Flakes erscheint oben im Bike-Bild eine verschiebbare Studioleuchte in Kaltweiß. Sonst bleibt das Bild wie bisher.
- Druckfarbe schimmert leicht, Weiß nur ein Hauch, Schriften sehen bei Leuchte in der Mitte aus wie in der Folien-Vorschau des Shops, Flakes blitzen beim Verschieben.
- Handy: In der kleinen Bike-Leiste oben steht „Im Licht ansehen“. Der Knopf springt zum Bild, „Zurück zur Auswahl“ führt zurück.
- Die Lupe zeigt dasselbe Licht ohne Leuchte.

## Aufbau
- Baut auf dem vorhandenen Skript „Folien-Vorschau auf dem Dekor“ auf (`window.Folie.zeichne`, `.wff-ov`, `.wff-on`, `#wfm`). Neue Bikes, Dekore und Farben sind dadurch automatisch dabei.
- `OBEN` in `licht.js`: Oberkante je Bike. Ist oben zu wenig Platz, wird das Foto etwas kleiner gezeigt. Ein neues Bike ohne Eintrag bekommt einen sicheren Standardwert.
- Ohne WebGL oder ohne die Folien-Vorschau passiert nichts.

## Live gehen
1. Backup machen, Plugin hochladen und aktivieren. `WF_LICHT_NUR_VORSCHAU` steht auf `true`: sichtbar nur mit `?licht=vorschau` an der Produktadresse.
2. Am echten Handy prüfen.
3. Nach Freigabe `WF_LICHT_NUR_VORSCHAU` auf `false` stellen und den Seiten-Cache leeren.

Zurück: Plugin deaktivieren.
