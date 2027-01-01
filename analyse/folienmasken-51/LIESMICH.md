# Folien-Vorschau: korrigierte Schriftmasken (live seit 1.1.2027)

- Im Shop über das Plugin „Wiesi Factory Folienmaske“ 1.2.2. Ausschalten stellt die ursprünglichen Masken wieder her.
- Bike-Bilder: `plugins/wf-folienmaske/wf-folie-schrift-N-v3.webp` (51 Kombinationen), verfeinert in `-v4` für die Bögen 3, 7 und 11.
- Layout-Bilder (Galeriebild 2): `wf-folie-layout-N-v4.webp` für die Bögen 7 und 9, `-v5` für die Bögen 1, 5 und 10. Zusammen 49 Kombinationen (Blaze auf allen 12 Bikes, Buddy, Voltage, Survivor, Influ, Influ Black, Lava Stripe, Pornstar).
- Alle Bögen verlustfrei; beim Bauen wird geprüft, dass sich nur die gewollten Felder ändern. Ältere Fassungen bleiben wegen zwischengespeicherter Seiten liegen.
- `skripte/`: so wurden die Masken gebaut und geprüft (brauchen die Shop-Bilder als Arbeitskopie, laufen also nicht allein aus dem Repo). `skripte/layout/`: Layout-Bilder.
- Geprüft: Bike-Bilder in Full Holo, Chrome und Neon, die geänderten auch in bis zu drei weiteren Farben. Matt, Frozen und Flakes an Stichproben. Live je ein Design pro Bogen, Bike und Layout.
- Blaze (`skripte/layout/mw.py`, `grat.py`, `bz*.py`): Umrisslinien aus allen Farbkacheln gemittelt, als feine Linie nachgezogen, Lücken von Hand ergänzt. Voltage Aprilia 125 SX: `vt2.py`.
- Bekannte Grenzen auf den Layout-Bildern: Bei Blaze sind die Linien stark vergrößert leicht unruhig, und das zerkratzte Wort auf dem KTM-Tank bleibt wie ursprünglich.
