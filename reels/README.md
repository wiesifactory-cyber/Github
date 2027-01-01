# Full-Custom-Reel

- `WF_Full-Custom_Reel_Entwurf-1.mp4`: 1080 × 1920, 30 fps, 17,4 s, ohne Ton.
- `skripte/prep.py`: baut die Ebenen (nacktes Bike, Dekor, Farbvariante, Vektorkonturen).
- `skripte/render.py`: Kamera, Texte und Export (`python3 render.py v ausgabe.mp4`).

Die Skripte erwarten in `../mock/` die Mockups `sc-*-ktm-exc-2022*.webp` und die Maske `wf-folie-ktm-exc-2022.webp` aus der Shop-Mediathek. Im Arbeitsordner müssen `logo.jpg` und Barlow Condensed als `bc700.ttf`, `bc800.ttf`, `bc900.ttf` liegen.

## Entwurf 2 (eigenes Full-Custom-Dekor)

- `WF_Full-Custom_Reel_Entwurf-2.mp4`: 20,2 s, Einzelstück-Dekor „Sunset 27“, danach vier Full-Custom-Kundenbikes aus der Shop-Mediathek.
- Reihenfolge: `prep.py`, `art.py` (Vektordekor), `shot.js` (Rendern in 2x), `comp.py` (aufs Bike legen), `render2.py v ausgabe.mp4`.
- Zusätzlich nötig: `fonts/Yellowtail.ttf` (Google Fonts) und die Kundenfotos `full-custom-*.webp` in `../fc/`.
