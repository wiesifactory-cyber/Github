
/* Folien-Vorschau auf dem Dekor.
   Karte je Bike: R = Dekorfläche, G = Spiegelungslage, B = Helligkeit einer weißen Folie an dieser Stelle.
   Das Shop-Bild bleibt, wie es ist. Dunkle Dekore: Weiß zeigt die Folie, Schwarz deckt sie ab, Farben schimmern leicht mit.
   Dekore mit weißem Grund (schrift = Maske): Weiß bleibt weiß, nur die Schrift wird zur Folie. */
// Maske in Farbe: Blau = 0 heißt Schrift auf hellem Grund
// grau: true = graue Schrift auf Weiß; 'voll'/'dunkel' = fertige Schriftmaske, Fläche ganz als Folie (auf hellem/dunklem Grund)
window.Folie = (function () {
  const NEON = { 'Full Neon Orange': [255, 98, 0], 'Full Neon Gelb': [228, 255, 0], 'Full Neon Grün': [50, 255, 30], 'Full Neon Pink': [255, 40, 165] };
  const cl = v => v < 0 ? 0 : v > 1 ? 1 : v;
  const st = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); };
  const hash = (x, y) => { let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) | 0; n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) >>> 0) / 4294967296; };
  // Studio-Spiegelung: helle Decke, dunkle Kante, Boden
  const ENV = new Float32Array(1024);
  const P = [[0, .62], [.10, 1.0], [.20, 1.14], [.30, .84], [.37, .46], [.43, .42], [.52, .78], [.64, 1.12], [.72, 1.02], [.78, .56], [.83, .48], [.91, .86], [1, 1.08]];
  for (let i = 0; i < 1024; i++) { const x = i / 1023; let j = 0; while (j < P.length - 2 && x > P[j + 1][0]) j++; const t = st(P[j][0], P[j + 1][0], x); ENV[i] = P[j][1] + (P[j + 1][1] - P[j][1]) * t; }
  const env = p => ENV[Math.round(cl(p) * 1023)];
  const hue = (h, k) => { const t = ((h + k) % 1 + 1) % 1; return .5 + .5 * Math.cos(6.2832 * t); };

  function zeichne(ctx, bild, karte, druck, finish, schrift, grau, silber, ganz, zeit) {
    const bike = ctx.canvas.width < 1.7 * ctx.canvas.height;   // Foto: Spiegelungen auf Schwarz nicht mitfärben
    const W = bild.width, H = bild.height, o = new ImageData(new Uint8ClampedArray(bild.data), W, H), d = o.data, m = karte.data, t0 = schrift && schrift.data;
    const neon = NEON[druck], chrome = druck === 'Full Chrome', holo = druck === 'Full Holo';
    const matt = finish === 'Matt' || finish === 'Frozen', frozen = finish === 'Frozen';
    const flake = finish === 'Holo Flakes' ? 1 : finish === 'Gold Flakes' ? 2 : 0;
    // Farbe der blanken Folie; w = 1: auf weißem Grund, etwas dunkler, damit die Schrift lesbar bleibt
    const foil = (e, ph, x, y, w) => {
      if (chrome) { const q = w ? .58 * e + .10 : .50 + .42 * e, t = Math.max(0, 1 - q) * 22; return [250 * q, 254 * q + t * .4, 260 * q + t]; }   // auf dunklem Grund nie dunkler als helles Silber
      const h = ph * 1.25 + x / 760 - y / 1300, l = (w ? .84 : 1.0) + .22 * (e - .85), c = w ? (matt ? .16 : .20) : (matt ? .10 : .15);
      return [255 * l * (1 - c * 1.5 * hue(h, .5)), 255 * l * (1 - c * 1.25 * hue(h, .12)), 255 * l * (1 - c * .75 * hue(h, .80)) + 8];
    };
    for (let y = 0, p = 0; y < H; y++) for (let x = 0; x < W; x++, p += 4) {
      const a = m[p] / 255; if (a < .02) continue;
      const ph = m[p + 1] / 255, sh = Math.max(m[p + 2], 90), r0 = d[p], g0 = d[p + 1], b0 = d[p + 2];
      let r = r0, g = g0, b = b0;
      // Druckfarbe ohne Licht
      const wh = Math.min(255, sh * 1.14); let ir = cl(r / wh), ig = cl(g / wh), ib = cl(b / wh);
      const mx = Math.max(ir, ig, ib), mn = Math.min(ir, ig, ib), sat = mx > .02 ? (mx - mn) / mx : 0;
      if (ganz && (chrome || holo)) {                     // ganze Dekorfläche ist Folie: Druckfarben liegen lasierend darüber, Schwarz deckt
        const wz = zeit || 0, we = Math.sin(x / 118 + y / 71) * .5 + Math.sin(x / 47 - y / 83 + 1.7) * .22 + Math.sin(y / 39 + x / 260) * .18;
        const li = sh / 240, deck = st(.05, .42, mx), bunt = st(.12, .5, sat);
        let fr, fg, fb, gl;
        if (chrome) {
          let u = ph * 1.35 + x / 900 + y / 520 + we * .13 + wz; u -= Math.floor(u);
          let e = env(u); if (matt) e = .82 + (e - .82) * .4;
          const q = .30 + .66 * e, t = Math.max(0, .95 - q) * 26;
          fr = 252 * q; fg = 254 * q + t * .45; fb = 257 * q + t; gl = matt ? 0 : Math.max(0, e - .96) * 300;
        } else {
          const h = ph * 1.5 + x / 430 + y / 360 + we * .26 + wz; let u = ph * 1.2 + x / 700 - y / 420 + we * .1 + wz * .7; u -= Math.floor(u);
          let e = env(u); if (matt) e = .88 + (e - .88) * .4;
          const l = .80 + .24 * e, c = (matt ? .28 : .42) * (1 - .42 * bunt) * (1 - .25 * Math.max(0, e - .9) * 4);
          fr = 255 * l * (1 - c * hue(h, .5)); fg = 255 * l * (1 - c * hue(h, .17)); fb = 255 * l * (1 - c * .62 * hue(h, .83)); gl = matt ? 0 : Math.max(0, e - .98) * 190;
        }
        const ge = chrome ? .9 : .72, mi = holo ? .07 * bunt : .04 * bunt;     // Holo färbt auch satte Farben sichtbar um
        const lr = Math.pow(ir, ge) * (1 - mi) + mi * mx, lg = Math.pow(ig, ge) * (1 - mi) + mi * mx, lb = Math.pow(ib, ge) * (1 - mi) + mi * mx, up = 1 + (chrome ? .30 : .22) * bunt;
        const g2 = gl * (.25 + .75 * mx);
        r = r * (1 - deck) + (fr * lr * up * li + g2) * deck; g = g * (1 - deck) + (fg * lg * up * li + g2) * deck; b = b * (1 - deck) + (fb * lb * up * li + g2) * deck;
      }
      if (t0) {
        let inS = t0[p] * t0[p + 3] / 65025; if (silber) inS = st(.34, .58, bike ? mx * 1.15 - .16 : mx) * st(.4, .22, sat);   // Silberflächen werden mit zur Folie
        const k = grau === 'voll' || grau === 'dunkel' || grau === 'gold' ? inS : inS * (grau ? st(.93, .74, mx) * st(.35, .15, sat) : Math.max(st(.04, .2, sat) * st(.90, .45, mn), st(.62, .25, mx)));   // bedruckte Pixel der Schrift; grau: graue Schrift auf Weiß
        if (neon) {                                              // Neonfolie: alles Weiße/Silberne ist neon, Schrift auf hellem Grund behält ihre Druckfarbe
          const q = st(.42, .8, bike ? mx * 1.15 - .16 : mx) * (1 - st(.25, .6, sat)), v = t0[p + 2] * 2 >= t0[p] ? k : 0, z = Math.max(q, v), e = v > q ? 1 : mx * (.35 + .7 * sh / 235);
          r = r * (1 - z) + neon[0] * e * z; g = g * (1 - z) + neon[1] * e * z; b = b * (1 - z) + neon[2] * e * z;
        } else if (inS > 0 && (chrome || holo)) {
          const n = Math.max(r, g, b), c = grau ? 0 : inS * st(.03, .12, sat);              // Farbsaum am Schriftrand neutral
          r += (n - r) * c; g += (n - g) * c; b += (n - b) * c;
          let e = env(ph); if (matt) e = .80 + (e - .80) * .45;
          const F = foil(e, ph, x, y, grau === 'dunkel' && t0[p + 2] * 2 >= t0[p] ? 0 : 1);
          if (grau === 'gold') {                        // Goldschrift bleibt gold: Druckfarbe mit Folienglanz
            const q = chrome ? .62 + .5 * e : .95 + .12 * (e - .85), z = chrome ? Math.max(0, e - .95) * 260 : 0, h = holo ? .15 : 0;
            F[0] = r * q * (1 - h) + F[0] * h + z; F[1] = g * q * (1 - h) + F[1] * h + z * .9; F[2] = b * q * (1 - h) + F[2] * h + z * .6;
          }
          if (ganz) { const q = grau === 'dunkel' && t0[p + 2] * 2 >= t0[p] ? 1.06 : chrome ? .62 : .70; F[0] *= q; F[1] *= q; F[2] *= q; }   // Schrift hebt sich von der Folienfläche ab
          if (silber) { const q = .72 + .3 * Math.min(1, mx * 1.05); F[0] *= q; F[1] *= q; F[2] *= q; }   // Verlauf im Silber bleibt sichtbar
          r = r * (1 - k) + F[0] * k; g = g * (1 - k) + F[1] * k; b = b * (1 - k) + F[2] * k;
        }
      } else if (chrome || holo) {
        let e = env(ph); if (matt) e = .72 + (e - .72) * .45;
        const k = st(.12, .75, mx) * (1 - .55 * st(.2, .6, sat));   // Schwarz deckt, Farben schimmern nur leicht
        const [fr, fg, fb] = foil(e, ph, x, y, 0);
        const he = chrome ? .85 - .5 * st(.34, .6, mx) * (1 - st(.12, .35, sat)) : .85;   // Chrome: graue Druckflächen werden Silber statt Anthrazit
        const tr = Math.pow(ir, he), tg = Math.pow(ig, he), tb = Math.pow(ib, he), gl = matt ? 0 : Math.max(0, e - .98) * 230 * sat;
        // satte Farben etwas kräftiger, damit sie metallisch statt schmutzig wirken
        const up = 1 + .22 * sat;
        r = r * (1 - k) + (fr * tr * up + gl) * k; g = g * (1 - k) + (fg * tg * up + gl) * k; b = b * (1 - k) + (fb * tb * up + gl) * k;
      } else if (neon) {
        const k = st(.25, .8, mx) * (1 - st(.25, .6, sat)), s = .35 + .7 * sh / 235;
        r = r * (1 - k) + neon[0] * mx * s * k; g = g * (1 - k) + neon[1] * mx * s * k; b = b * (1 - k) + neon[2] * mx * s * k;
      }
      if (matt) {                                         // Glanzlichter weg, Schwarz wird weicher
        const f = frozen ? .15 : .10, l = (r + g + b) / 3;
        r = r * (1 - f) + 205 * f; g = g * (1 - f) + 207 * f; b = b * (1 - f) + 212 * f;
        const q = l > 215 ? .3 : 0; r += (215 - r) * q; g += (215 - g) * q; b += (217 - b) * q;
        if (frozen) { const n = (hash(x >> 1, y >> 1) - .5) * 20, z = hash(x + 7, y) > .985 ? 55 : 0; r += n + z; g += n + z; b += n + z + 5; }
      }
      if (flake) {
        const cx = x >> 1, cy = y >> 1, n = hash(cx, cy);
        if (n > .964) {
          const t = hash(cx + 91, cy + 17), w = (.35 + .65 * hash(cx + 5, cy + 3)) * (.65 + .35 * env(cl(ph + (t - .5) * .5)));
          let fr, fg, fb; if (flake === 1) { fr = 90 + 175 * hue(t, 0); fg = 90 + 175 * hue(t, .67); fb = 90 + 175 * hue(t, .33); } else { fr = 255; fg = 178 + 50 * t; fb = 50 + 80 * t; }
          r = r * (1 - w) + fr * w; g = g * (1 - w) + fg * w; b = b * (1 - w) + fb * w;
        }
      }
      d[p] = r0 + (r - r0) * a; d[p + 1] = g0 + (g - g0) * a; d[p + 2] = b0 + (b - b0) * a;
    }
    ctx.putImageData(o, 0, 0);
  }
  return { zeichne };
})();
/* Anbindung an die Produktseite. Liest nur mit, was Snippet 33 zeigt, und legt ein eigenes Bild darüber.
   Ohne Folie/Finish (beides "Glänzend") ist nichts davon sichtbar. */
(function () {
  const UP = window.WFF_UP || '/wp-content/uploads/2026/12/';
  const BIKES = ['aprilia-125sx', 'aprilia-2007', 'aprilia-2018', 'beta-rr-2021', 'derbi-2012', 'derbi-2018', 'gilera-2012', 'gilera-2018', 'ktm-exc-2022', 'rieju-mrt-2018', 'rieju-mrt-2022', 'sherco-sm-50'];
  // Schriftmasken: je Datei 3 Dekore (R, G, B in der Reihenfolge von MASKE), 4 x 3 Kacheln in der Reihenfolge von BIKES, KISTE = Ausschnitt im 1600er Bild
  const MASKE = ["blaze", "buddy-v2", "buddy", "camo-2-0", "castles", "cenfox", "cosmic", "cracked-zwo", "dark-blum", "festus", "havoc", "icetaper", "influ-black", "influ", "lava-stripe", "lightning", "loud-pipes", "lucy-black", "lucy", "pornstar", "rose-blum", "scraper", "skandi", "sklair", "starchaser", "stroke", "survivor", "tropical", "vanilla-100", "voltage", "wasted", "white-starchaser"], KISTE = [274, 102, 1334, 708];
  const wert = n => { const r = document.querySelector('input[name="input_' + n + '"]:checked'); return r ? r.value.split('|')[0] : 'Glänzend'; };
  const lade = u => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = u; });
  const pixel = (i, w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(i, 0, 0, w, h); return x.getImageData(0, 0, w, h); };
  const karten = {};
  const merke = (u) => karten[u] || (karten[u] = lade(({"wf-folie-schrift-1.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-schrift-1-v3.webp","wf-folie-schrift-2.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-schrift-2-v3.webp","wf-folie-schrift-3.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-schrift-3-v4.webp","wf-folie-schrift-4.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-schrift-4-v3.webp","wf-folie-schrift-5.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-schrift-5-v3.webp","wf-folie-schrift-6.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-schrift-6-v3.webp","wf-folie-schrift-7-v2.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-schrift-7-v4.webp","wf-folie-schrift-8.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-schrift-8-v3.webp","wf-folie-schrift-11.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-schrift-11-v4.webp","wf-folie-layout-1-v3.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-layout-1-v5.webp","wf-folie-layout-5-v3.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-layout-5-v5.webp","wf-folie-layout-7-v3.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-layout-7-v4.webp","wf-folie-layout-9-v3.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-layout-9-v4.webp","wf-folie-layout-10-v3.webp":"\/wp-content\/plugins\/wf-folienmaske\/wf-folie-layout-10-v5.webp"})[u] || UP + u).catch(e => { delete karten[u]; throw e; }));
  function maske(i, d, b, w, h, K, H) {                    // Kachel des Bikes an ihre Stelle im Bild (Breite K, Höhe H) legen, Farbkanal = Dekor
    const n = BIKES.indexOf(b), [x0, y0, x1, y1] = K === 1600 ? KISTE : [0, 0, K, H], kw = x1 - x0, kh = y1 - y0, p = w / K, q = h / H, k = MASKE.indexOf(d) % 3;
    const t = document.createElement('canvas'); t.width = kw; t.height = kh; const y = t.getContext('2d', { willReadFrequently: true });
    y.drawImage(i, n % 4 * kw, Math.floor(n / 4) * kh, kw, kh, 0, 0, kw, kh);
    const D = y.getImageData(0, 0, kw, kh), e = D.data;    // 0..120 = Schrift auf dunklem, 255..135 = Schrift auf hellem Grund
    for (let j = 0; j < e.length; j += 4) { const v = e[j + k], hell = v > 127, g = Math.min(255, (hell ? 255 - v : v) * 2.125); e[j] = e[j + 1] = g; e[j + 2] = hell ? 0 : g; }
    y.putImageData(D, 0, 0);
    const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true });
    x.drawImage(t, x0 * p, y0 * q, kw * p, kh * q);
    return x.getImageData(0, 0, w, h);
  }
  function umriss(i, b, w, h) {                               // Umriss der Aufkleber je Bike, gleiche Kacheln wie die Masken
    const n = BIKES.indexOf(b), c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true });
    x.drawImage(i, n % 4 * 1200, Math.floor(n / 4) * 600, 1200, 600, 0, 0, w, h); return x.getImageData(0, 0, w, h).data;
  }
  function flach(m, s, v) {                                      // Dekorbild liegt flach: Dekorfläche = alles außer dem Hintergrund, Spiegelung als schräge Bahnen
    const W = m.width, H = m.height, d = m.data, o = new ImageData(W, H), e = o.data, u = s && s.data, k = (4 * W + 4) * 4, r = d[k], g = d[k + 1], b = d[k + 2];
    const N = W * H, z = N / 720000, aus = new Uint8Array(N), art = new Uint8Array(N); let passt = !!v, neben = 0;
    for (let i = 0, j = 0; i < N; i++, j += 4) {               // art: 1 Hintergrundfarbe, 3 fast, 2 Schatten, 0 Dekor
      const R = d[j], G = d[j + 1], B = d[j + 2], hi = Math.max(R, G, B), lo = Math.min(R, G, B), f = Math.max(Math.abs(R - r), Math.abs(G - g), Math.abs(B - b));
      art[i] = f < 5 ? 1 : f < 12 ? 3 : hi < r && lo > 150 && hi - lo < 14 ? 2 : 0;
      if (v && v[j] < 60 && !art[i] && lo < 140) neben++;
    }
    if (neben > 2200 * z) passt = false;                       // Dekor liegt anders als der Umriss des Bikes
    const breit = (Q, tief, a) => {                            // vom Hintergrund aus tief Schritte weit über die Arten a gehen
      while (tief-- > 0 && Q.length) { const R = []; for (const i of Q) { const x = i % W; for (const q of [x ? i - 1 : -1, x < W - 1 ? i + 1 : -1, i - W, i + W]) if (q >= 0 && q < N && !aus[q] && a.includes(art[q])) { aus[q] = 1; R.push(q); } } Q = R; }
    };
    const start = 4 * W + 4, sah = new Uint8Array(N); aus[start] = 1; breit([start], N, [1]);
    for (let i = 0; i < N; i++) if (art[i] === 1 && !aus[i] && !sah[i]) {      // eingeschlossene Löcher in Hintergrundfarbe
      const T = [i]; sah[i] = 1;
      for (let n = 0; n < T.length; n++) { const p = T[n], x = p % W; for (const q of [x ? p - 1 : -1, x < W - 1 ? p + 1 : -1, p - W, p + W]) if (q >= 0 && q < N && art[q] === 1 && !aus[q] && !sah[q]) { sah[q] = 1; T.push(q); } }
      if (T.length > (passt ? 1500 : 60) * z) T.forEach(q => { aus[q] = 1; });
    }
    if (passt) { for (let i = 0; i < N; i++) if (v[i * 4] < 128 && art[i]) aus[i] = 1; }
    else { const alle = a => { const Q = []; for (let i = 0; i < N; i++) if (aus[i]) Q.push(i); breit(Q, W / a, a > 50 ? [1, 2, 3] : [1, 3]); }; alle(40); alle(60); }
    for (let y = 0, j = 0, i = 0; y < H; y++) for (let x = 0; x < W; x++, j += 4, i++) {
      if (aus[i] && !(u && u[j] > 40)) continue;           // Schrift gilt immer als Fläche
      const t = (x / W * 3 + y / H * 1.3) % 2; e[j] = 255; e[j + 1] = 255 * (t < 1 ? t : 2 - t); e[j + 2] = 235; e[j + 3] = 255;
    }
    return o;
  }
  function lage() {                                        // welches Dekor auf welchem Bike zeigt Snippet 33 gerade?
    const f = window.wfbBild ? window.wfbBild().split('|')[0].split('/').pop() : '';
    const b = BIKES.find(k => f.indexOf('-' + k) > 0); if (!b) return null;
    const d = /^hd-buddy/.test(f) ? 'buddy' : f.slice(3, f.indexOf('-' + b));
    return { b: b, d: d, sw: /-sw\.webp$/.test(f) };
  }
  // Bild 1 = Bike, Bild 2 = Dekorbild
  const bilder = () => [].slice.call(document.querySelectorAll('.woocommerce-product-gallery__image'), 0, 2), Z = [0, 1].map(() => ({ lauf: 0, key: '', url: '', klein: '' }));
  function weg(sl, z) { const o = sl && sl.querySelector('.wff-ov'); if (o) o.style.display = 'none'; if (sl) sl.classList.remove('wff-on'); z.key = ''; z.lauf++; mini(); }
  function zeige() { bilder().forEach(eines); mini(); }
  // Handy: kleine Leiste oben (#wfm) zeigt das Bild, das in der Galerie gewählt ist (Bike oder Dekorbild), mit Folie
  function mini() {
    const m = document.querySelector('#wfm .m'); if (!m) return;
    const nr = [].findIndex.call(document.querySelectorAll('.flex-control-thumbs img'), e => e.classList.contains('flex-active')) === 1 ? 1 : 0, sl = bilder()[nr]; if (!sl) return;
    const ov = sl.querySelector('img.wfb-ov'), im = ov && ov.style.display !== 'none' ? ov : sl.querySelector('img');
    const u = sl.classList.contains('wff-on') ? Z[nr].klein : nr && im ? im.getAttribute('src') : '';
    let k = m.querySelector('.wff-mini'); if (!k) { k = document.createElement('div'); k.className = 'wff-mini'; m.appendChild(k); }
    if (k.getAttribute('data-u') === nr + u) return;
    k.setAttribute('data-u', nr + u); k.style.display = u ? '' : 'none'; k.classList.toggle('wff-flach', nr === 1); k.style.backgroundImage = u ? 'url("' + u + '")' : 'none';
  }
  function male(i, m, s, nr, L, dr, fi, w, h) {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    const p = pixel(i, w, h), g = !s ? null : nr ? maske(s, L.d, L.b, w, h, 1200, 600) : maske(s, L.d, L.b, w, h, 1600, m.naturalHeight), k = nr ? flach(p, g, m && umriss(m, L.b, w, h)) : pixel(m, w, h);
    Folie.zeichne(c.getContext('2d'), p, k, dr, fi, g, L.d === 'sklair' && !L.sw ? 'gold' : 'dunkel', L.d === 'buddy-v2' || L.d === 'cenfox');
    return c;
  }
  async function eines(sl, nr) {
    const z = Z[nr], ov = sl.querySelector('img.wfb-ov'), L = lage(), dr = wert(32), fi = wert(31);
    if (!ov || ov.style.display === 'none' || !L || (dr === 'Glänzend' && fi === 'Glänzend')) return weg(sl, z);
    const src = ov.getAttribute('src'), key = [src, L.b, L.d, dr, fi].join('|'); if (key === z.key) return;
    z.key = key; const n = ++z.lauf;
    try {
      const M = /^Full/.test(dr), nd = MASKE.indexOf(L.d); if (M && nd < 0) return weg(sl, z);
      const [i, m, s] = await Promise.all([lade(src), nr ? merke('wf-folie-umriss.webp') : merke('wf-folie-' + L.b.replace('gilera', 'derbi') + '.webp'), M ? merke('wf-folie-' + (nr ? 'layout-' : 'schrift-') + (1 + Math.floor(nd / 3)) + (nr ? '-v3' : (nd > 26 && nd < 30) || (nd > 17 && nd < 21) ? '-v2' : '') + '.webp') : null]);
      if (n !== z.lauf) return;
      const c = male(i, m, s, nr, L, dr, fi, i.naturalWidth, i.naturalHeight);
      if (window.innerWidth <= 768) {                       // eigenes kleines Bild, damit Folie und Flakes auch klein sichtbar sind; Bike näher am Dekor
        const kw = nr ? 408 : 640, e = male(i, m, s, nr, L, dr, fi, kw, Math.round(kw * i.naturalHeight / i.naturalWidth)), a = document.createElement('canvas'), q = kw / 1600;
        a.width = nr ? e.width : Math.round(1000 * q); a.height = nr ? e.height : Math.round(618 * q);
        a.getContext('2d').drawImage(e, nr ? 0 : -300 * q, nr ? 0 : -110 * q); z.klein = a.toDataURL('image/jpeg', .92);
      }
      const bl = await new Promise(ok => c.toBlob(ok, 'image/jpeg', .94)); if (n !== z.lauf) return;
      let o = sl.querySelector('.wff-ov'); if (!o) { o = document.createElement('img'); o.className = 'wff-ov'; o.alt = ''; }
      ov.after(o); const alt = z.url; z.url = URL.createObjectURL(bl); o.onload = () => { if (alt) URL.revokeObjectURL(alt); }; o.src = z.url; o.style.display = ''; sl.classList.add('wff-on'); mini();
    } catch (e) { if (n === z.lauf) weg(sl, z); }
  }
  let t; const bald = () => { clearTimeout(t); t = setTimeout(zeige, 60); };
  const st = document.createElement('style'); st.textContent = '.wff-ov{position:absolute!important;left:0;top:0;width:100%!important;height:100%!important;object-fit:contain;pointer-events:none;margin:0}.wff-on .zoomImg{display:none!important}#wfm .m{position:relative;overflow:hidden}.wff-mini{position:absolute;left:0;top:0;width:100%;height:100%;background:#fff center/cover no-repeat}.wff-mini.wff-flach{background-size:contain}'; document.head.appendChild(st);
  document.addEventListener('change', bald, true); document.addEventListener('click', () => setTimeout(bald, 150), true);
  // Vergroesserte Ansicht: waehrend des Klicks bekommt die Galerie das Folienbild, danach wieder das alte
  ['click', 'keydown'].forEach(a => document.addEventListener(a, ev => {
    if (!ev.target.closest || !ev.target.closest('.woocommerce-product-gallery__trigger, .woocommerce-product-gallery__image')) return;
    bilder().forEach(sl => {
      const o = sl.querySelector('.wff-ov'), im = sl.querySelector('img[data-large_image]'); if (!im || !o || !sl.classList.contains('wff-on')) return;
      const alt = im.getAttribute('data-large_image'); im.setAttribute('data-large_image', o.src);
      setTimeout(() => { if (im.getAttribute('data-large_image') === o.src) im.setAttribute('data-large_image', alt); }, 0);
    });
  }, true));
  function start() {
    const g = document.querySelector('.woocommerce-product-gallery'); if (!g) return;
    new MutationObserver(M => { if (M.some(m => m.type === 'childList' ? [].some.call(m.addedNodes, e => e.classList && e.classList.contains('wfb-ov')) : m.target.classList.contains('wfb-ov'))) bald(); }).observe(g, { subtree: true, childList: true, attributes: true, attributeFilter: ['src', 'style'] });
    new MutationObserver(mini).observe(g, { subtree: true, childList: true, attributes: true, attributeFilter: ['class'] });
    bald();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
