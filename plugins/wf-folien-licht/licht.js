/* Studioleuchte über dem Bike. Nutzt die vorhandene Folien-Vorschau (window.Folie): liest mit, was sie zeichnet,
   und legt eine bewegliche Lichtschicht darüber. Steht die Leuchte in der Mitte, sehen die Schriften aus wie bisher.
   Ohne WebGL oder ohne Chrome/Holo/Flakes bleibt alles, wie es ist. */
(function () {
  if (window.WFL_VORSCHAU && !/[?&]licht=vorschau/.test(location.search)) return;
  // Oberkante des Bikes im Bild (Anteil der Höhe). Ist zu wenig Platz für die Leuchte, wird das Foto etwas kleiner gezeigt.
  const OBEN = { 'aprilia-125sx': .035, 'aprilia-2007': .035, 'aprilia-2018': .14, 'beta-rr-2021': .115, 'derbi-2012': .12, 'derbi-2018': .135, 'gilera-2012': .12, 'gilera-2018': .135, 'ktm-exc-2022': .05, 'rieju-mrt-2018': .065, 'rieju-mrt-2022': .065, 'sherco-sm-50': .09 };
  const PLATZ = .12, LAMPE = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 132 47.5" aria-hidden="true"><defs><linearGradient id="wflg" x2="0" y2="1"><stop stop-color="#4a4f57"/><stop offset=".25" stop-color="#24272c"/><stop offset="1" stop-color="#15171a"/></linearGradient><linearGradient id="wfll"><stop stop-color="#cfe2ff"/><stop offset=".15" stop-color="#fff"/><stop offset=".85" stop-color="#fff"/><stop offset="1" stop-color="#cfe2ff"/></linearGradient></defs><path d="M34 5v24M98 5v24" stroke="#7b818a"/><rect x="28" y="1" width="12" height="6" rx="1.5" fill="#24272c"/><rect x="92" y="1" width="12" height="6" rx="1.5" fill="#24272c"/><rect x="2" y="28" width="128" height="10" rx="2.5" fill="url(#wflg)"/><rect x="5" y="36.5" width="122" height="4.5" rx="2" fill="url(#wfll)"/></svg>';
  const q = s => document.querySelector(s), ruhig = matchMedia('(prefers-reduced-motion:reduce)'), handy = () => innerWidth <= 768;
  const VS = 'attribute vec2 a;varying vec2 v;void main(){v=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}';
  const FS = `precision highp float;varying vec2 v;
uniform sampler2D O,B,K,M;            // Shop-Bild, Shop-Bild mit Folie, Karte des Bikes, Schriftmaske
uniform vec2 dim;uniform float L,lampe,folie,finish,silber,matt,gross,korn,studio;
float st(float a,float b,float x){x=clamp((x-a)/(b-a),0.,1.);return x*x*(3.-2.*x);}
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 bogen(float h){return .5+.5*cos(6.2832*(h+vec3(0.,.67,.33)));}
float env(float x){float e=.62;
 e=mix(e,1.,st(0.,.10,x));e=mix(e,1.14,st(.10,.20,x));e=mix(e,.84,st(.20,.30,x));e=mix(e,.46,st(.30,.37,x));e=mix(e,.42,st(.37,.43,x));e=mix(e,.78,st(.43,.52,x));
 e=mix(e,1.12,st(.52,.64,x));e=mix(e,1.02,st(.64,.72,x));e=mix(e,.56,st(.72,.78,x));e=mix(e,.48,st(.78,.83,x));e=mix(e,.86,st(.83,.91,x));return mix(e,1.08,st(.91,1.,x));}
// blanke Folie wie in der Folien-Vorschau, dreh = Abstand der Leuchte von der Mitte
vec3 blank(float ph,vec2 X,float dreh,float hell){
 float e=env(abs(mod(ph+dreh*.5+1.,2.)-1.));e=mix(e,.80+(e-.80)*.45,matt);
 if(folie>1.5){float h=ph*1.25+X.x/760.-X.y/1300.+dreh*.9,l=mix(1.,.84,hell)+.22*(e-.85),s=mix(.15,.20,hell);
  return l*(1.-s*vec3(1.5,1.25,.75)*(.5+.5*cos(6.2832*(h+vec3(.5,.12,.80)))))+vec3(0.,0.,.031);}
 float w=hell>.5?.58*e+.10:.50+.42*e,t=max(0.,1.-w)*22.;return vec3(250.*w,254.*w+t*.4,260.*w+t)/255.;}
void main(){
 vec2 u=(v-vec2(.5,1.))/gross+vec2(.5,1.);vec2 X=u*dim,px=X-vec2(220.,0.);u.x=1.-abs(1.-abs(u.x));u=clamp(u,vec2(.002,.006),vec2(.998,.994));
 vec3 roh=texture2D(O,u).rgb,o=texture2D(B,u).rgb,k=texture2D(K,u).rgb,m=texture2D(M,u).rgb,c=o;
 float a=st(.1,.9,k.r),ph=k.g,dreh=L-.5,glanz=1.-.7*matt;
 float mx=max(roh.r,max(roh.g,roh.b)),mn=min(roh.r,min(roh.g,roh.b)),sat=mx>.02?(mx-mn)/mx:0.;
 float d0=px.x/1180.+(ph-.5)*.28+(X.y/790.-.41)*.35-mix(-.05,1.05,L);
 float fleck=exp(-d0*d0/.012)*glanz,weit=exp(-d0*d0/.075);
 if(folie>.5){
  float schrift=m.r,hell=m.b*2.<m.r?1.:0.;
  if(silber>.5)schrift=st(.34,.58,mx*1.15-.16)*st(.4,.22,sat);
  schrift=clamp(schrift,0.,1.);
  float h=ph*1.5+px.x/520.+px.y/420.+(sin(px.x/118.+px.y/71.)*.5+sin(px.x/47.-px.y/83.+1.7)*.22)*.18+L*1.5;
  // Druckfarbe auf Folie schimmert nur leicht durch, Schwarz deckt
  float farbe=st(.22,.6,sat)*st(.12,.5,mx)*(1.-schrift);
  vec3 t=folie>1.5?mix(vec3(1.),.62+.62*bogen(h),.34+.5*weit):vec3(.90+.16*sin(6.2832*(h*.8)));
  t=mix(t,vec3(1.),matt*.4);
  c=mix(c,c*t*(1.+.28*weit*glanz)+fleck*(folie>1.5?bogen(h+.1)*.20+.05:vec3(.21,.235,.26)),farbe*.8);
  // Weiß bleibt weiß, nur ein Hauch Folie
  float weiss=st(.55,.85,mn)*st(.16,.06,sat)*(1.-schrift);
  vec3 hauch=folie>1.5?.50+.50*bogen(h):vec3(.62,.66,.72)+.38*(.5+.5*sin(6.2832*(h*.8)));
  c*=mix(vec3(1.),hauch,weiss*(folie>1.5?.055+.075*weit:.10+.10*weit));
  // Schrift: Farbe der Folien-Vorschau, nur das Licht wandert
  vec3 f=o*blank(ph,X,dreh,hell)/max(blank(ph,X,0.,hell),vec3(.05))+(fleck*.16+weit*.05*glanz)*min(1.,abs(dreh)*6.)*st(.2,.5,max(o.r,max(o.g,o.b)));
  c=mix(c,f,schrift);
 }
 c+=fleck*vec3(.065,.075,.085)*(1.-mn);
 if(finish>.5){                        // jede Flocke liegt anders und blitzt nur, wenn das Licht passt
  for(int i=0;i<2;i++){
   float g=(i==0?2.2:3.4)*korn;vec2 z=floor(px/g)+float(i)*71.,f=fract(px/g)-.5;
   float n=hash(z),t=hash(z+91.7),w=hash(z+17.3);
   if(n>(i==0?.955:.982)){
    float d=fract(t+L*3.+ph*.6)-.5,blitz=exp(-d*d/.006)*(.25+1.15*weit),form=1.-st(.35,.72,length(f));
    vec3 fl=finish<1.5?.30+.75*bogen(w+L*.8):mix(vec3(.92,.66,.16),vec3(1.,.88,.45),w);
    c=mix(c,fl,(.30+.25*w)*form);c+=(fl*.55+.55)*blitz*form;c=mix(c,fl*.9,form*blitz*.55*st(.7,.95,mn));
   }
  }
 }
 // kühles Studio, unter der Leuchte ein weicher Kegel. Das Dekor bleibt davon unberührt.
 float tief=v.y-.075,br=.05+max(tief,0.)*.34,dx=(v.x-lampe)/br;
 float kegel=exp(-dx*dx*.9)*st(0.,.03,tief)*(1.-.55*st(.15,1.,tief));
 vec3 raum=mix(vec3(1.),mix(vec3(.90,.915,.94),vec3(1.),clamp(kegel*1.25,0.,1.)),studio);
 gl_FragColor=vec4(mix(o*raum,clamp(c,0.,1.),a),1.);
}`;

  let fang = null, sl, gal, cv, gl, loc = {}, tex = [], schiene, lampe, knopf, zurueck;
  let an = false, L = .5, gross = 1, ziel = 1, H = 1193, stand = {}, raf = 0, fahrt = 0, gezeigt = false, ruecksprung = 0, geprueft = false, merk = '';

  /* 1) mitlesen, was die Folien-Vorschau zeichnet (nur das große Bike-Bild) */
  function haken() {
    const F = window.Folie; if (!F || F.wfl) return !!F;
    const alt = F.zeichne; F.wfl = 1;
    F.zeichne = function (ctx, bild, karte, druck, finish, schrift, grau, silber) {
      alt.apply(this, arguments);
      if (bild.width < 1000 || bild.width >= 1.7 * bild.height) return;
      const folie = druck === 'Full Chrome' ? 1 : druck === 'Full Holo' ? 2 : 0, flocken = finish === 'Holo Flakes' ? 1 : finish === 'Gold Flakes' ? 2 : 0;
      if (!folie && !flocken) { fang = null; return; }
      let basis = ctx.canvas;
      if (flocken) {                                         // Flocken kommen beweglich dazu, also Grundbild ohne sie
        basis = document.createElement('canvas'); basis.width = bild.width; basis.height = bild.height;
        alt.call(this, basis.getContext('2d'), bild, karte, druck, 'Glänzend', schrift, grau, silber);
      }
      fang = { bild: bild, karte: karte, basis: basis, schrift: folie ? schrift : null, folie: folie, finish: flocken, silber: silber ? 1 : 0, matt: finish === 'Matt' || finish === 'Frozen' ? 1 : 0 };
    };
    return true;
  }

  /* 2) Lichtschicht */
  function bauen() {
    if (geprueft) return !!gl; geprueft = true;
    cv = document.createElement('canvas'); cv.className = 'wfl-bild'; cv.setAttribute('aria-hidden', 'true');
    gl = cv.getContext('webgl', { alpha: false, antialias: false }); if (!gl) return false;
    const teil = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); return x; }, p = gl.createProgram();
    gl.attachShader(p, teil(gl.VERTEX_SHADER, VS)); gl.attachShader(p, teil(gl.FRAGMENT_SHADER, FS)); gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) { gl = null; return false; }
    gl.useProgram(p); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    ['dim', 'L', 'lampe', 'folie', 'finish', 'silber', 'matt', 'gross', 'korn', 'studio'].forEach(n => { loc[n] = gl.getUniformLocation(p, n); });
    ['O', 'B', 'K', 'M'].forEach((n, i) => {
      gl.uniform1i(gl.getUniformLocation(p, n), i); tex[i] = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tex[i]);
      [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(k => gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE)); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    });
    cv.addEventListener('webglcontextlost', () => { gl = null; aus(); });
    schiene = document.createElement('div'); schiene.className = 'wfl-schiene';
    lampe = document.createElement('div'); lampe.className = 'wfl-lampe'; lampe.tabIndex = 0; lampe.innerHTML = LAMPE;
    [['role', 'slider'], ['aria-label', 'Studioleuchte verschieben'], ['aria-valuemin', 0], ['aria-valuemax', 100]].forEach(x => lampe.setAttribute(x[0], x[1]));
    schiene.appendChild(lampe); sl.appendChild(cv); sl.appendChild(schiene);
    // Ziehen: Galerie-Wischen und Vergrößern bekommen davon nichts mit
    ['touchstart', 'touchmove', 'touchend', 'mousedown', 'click', 'keyup'].forEach(e => lampe.addEventListener(e, ev => ev.stopPropagation(), { passive: true }));
    let griff = 0;
    lampe.addEventListener('pointerdown', e => { e.stopPropagation(); fahrt++; lampe.setPointerCapture(e.pointerId); griff = e.clientX - lampe.getBoundingClientRect().left; });
    lampe.addEventListener('pointermove', e => { if (!lampe.hasPointerCapture(e.pointerId)) return; const s = schiene.getBoundingClientRect(); setze((e.clientX - griff - s.left) / (s.width - lampe.offsetWidth)); });
    lampe.addEventListener('keydown', e => { const s = { ArrowLeft: -.04, ArrowDown: -.04, ArrowRight: .04, ArrowUp: .04 }[e.key], z = e.key === 'Home' ? 0 : e.key === 'End' ? 1 : s ? L + s : null; if (z === null) return; e.preventDefault(); e.stopPropagation(); fahrt++; setze(z); });
    return true;
  }
  function laden(f) {
    const leg = (i, d) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tex[i]); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, d); };
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    leg(0, f.bild); leg(1, f.basis); leg(2, f.karte);
    if (f.schrift) {                                          // Deckkraft in die Maske einrechnen
      const s = f.schrift, d = new Uint8Array(s.width * s.height * 3); for (let i = 0, j = 0; i < s.data.length; i += 4, j += 3) { d[j] = s.data[i] * s.data[i + 3] / 255; d[j + 2] = s.data[i + 2]; }
      gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, tex[3]); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, s.width, s.height, 0, gl.RGB, gl.UNSIGNED_BYTE, d);
    } else { gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, tex[3]); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array(3)); }
    H = f.bild.height; stand = { folie: f.folie, finish: f.finish, silber: f.silber, matt: f.matt };
  }
  function bild(breite, g, studio) {
    const h = Math.round(breite * H / 1600); if (cv.width !== breite || cv.height !== h) { cv.width = breite; cv.height = h; }
    gl.viewport(0, 0, breite, h); gl.uniform2f(loc.dim, 1600, H);
    const W = sl.clientWidth || 1, x = L * (schiene.clientWidth - lampe.offsetWidth) + lampe.offsetWidth / 2, U = { L: L, lampe: x / W, gross: g, korn: Math.max(1, 1440 / breite), studio: studio };
    for (const n in stand) U[n] = stand[n]; for (const n in U) gl.uniform1f(loc[n], U[n]);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  const breite = () => Math.min(1600, Math.max(640, Math.round(sl.clientWidth * Math.min(devicePixelRatio || 1, 3))));
  function male() {
    raf = 0; if (!an || !gl) return;
    if (Math.abs(ziel - gross) > .0005 && !ruhig.matches) { gross += (ziel - gross) * .22; bald(); } else gross = ziel;
    lampe.style.transform = 'translateX(' + L * (schiene.clientWidth - lampe.offsetWidth) + 'px)';
    bild(breite(), gross, 1);
  }
  const bald = () => { raf || (raf = requestAnimationFrame(male)); };
  function setze(x) { L = Math.min(1, Math.max(0, x)); lampe.setAttribute('aria-valuenow', Math.round(L * 100)); bald(); }
  function schwenk() {                                       // einmal hin und her, damit man das Schimmern sofort sieht
    if (ruhig.matches || !an) return; const n = ++fahrt, t0 = performance.now(), von = L;
    const f = t => { if (n !== fahrt || !an) return; const s = Math.min(1, Math.max(0, t - t0) / 3600); setze(s < 1 ? von * (1 - s) + .5 * s + .4 * Math.sin(s * Math.PI * 2) : .5); if (s < 1) requestAnimationFrame(f); }; requestAnimationFrame(f);
  }

  /* 3) an und aus */
  const sichtbar = () => { const r = sl.getBoundingClientRect(); return r.bottom > 160 && r.top < innerHeight - 120; };
  function pruef() {
    const ov = sl.querySelector('.wff-ov'), da = sl.classList.contains('wff-on') && ov && ov.style.display !== 'none';
    if (!da) { merk = ''; return aus(); }
    if (ov.src === merk) return;                             // nichts Neues gezeichnet
    merk = ov.src; if (!fang) return aus();
    if (!bauen()) { fang = null; return; }
    const f = fang, neu = !an; fang = null; laden(f);
    const n = (window.wfbBild ? window.wfbBild().split('|')[0] : ''), b = Object.keys(OBEN).find(k => n.indexOf('-' + k) > 0);
    ziel = Math.min(1, (1 - PLATZ) / (1 - (b ? OBEN[b] : .05))); if (neu) gross = ruhig.matches ? ziel : 1;
    an = true; sl.classList.add('wfl-an'); setze(L); male(); leiste();
    if (!gezeigt && sichtbar()) { gezeigt = true; schwenk(); }
  }
  function aus() { if (!an) return; an = false; fahrt++; sl.classList.remove('wfl-an'); gal.classList.remove('wfl-zurueck-an'); leiste(); }

  /* 4) Handy: Knopf in der kleinen Bike-Leiste und Weg zurück zur Auswahl */
  function leiste() {
    const bar = q('#wfm'); if (!bar) return;
    if (!knopf) {
      knopf = document.createElement('button'); knopf.id = 'wfl-knopf'; knopf.type = 'button'; knopf.tabIndex = -1; knopf.textContent = 'Im Licht ansehen';
      knopf.addEventListener('click', e => {
        e.stopPropagation(); ruecksprung = scrollY; gezeigt = true;
        const d = q('.flex-control-thumbs li img'); if (d && !d.classList.contains('flex-active')) d.click();
        gal.classList.add('wfl-zurueck-an'); scrollTo({ top: 0, behavior: ruhig.matches ? 'auto' : 'smooth' });
        const n = ++fahrt, t0 = Date.now(), w = setInterval(() => { if (sichtbar() && scrollY < 40 || Date.now() - t0 > 2500) { clearInterval(w); if (n === fahrt) schwenk(); } }, 80);
      });
      (bar.querySelector('.t') || bar).appendChild(knopf);
      zurueck = document.createElement('button'); zurueck.id = 'wfl-zurueck'; zurueck.type = 'button'; zurueck.textContent = 'Zurück zur Auswahl';
      zurueck.addEventListener('click', () => { gal.classList.remove('wfl-zurueck-an'); scrollTo({ top: ruecksprung, behavior: ruhig.matches ? 'auto' : 'smooth' }); });
      gal.appendChild(zurueck);
    }
    bar.classList.toggle('wfl-bar', an);
  }

  /* 5) Vergrößerte Ansicht zeigt dasselbe Licht, ohne Leuchte und ohne Verkleinerung */
  function lupe() {
    let alt = ''; const trifft = e => an && gl && e.target.closest && e.target.closest('.woocommerce-product-gallery__trigger, .woocommerce-product-gallery__image') && !e.target.closest('.wfl-lampe') && (e.type === 'click' || e.key === 'Enter'), im = () => sl.querySelector('img[data-large_image]');
    ['click', 'keydown'].forEach(a => {
      window.addEventListener(a, e => { if (trifft(e) && im()) alt = im().getAttribute('data-large_image'); }, true);
      gal.addEventListener(a, e => {
        const i = im(); if (!trifft(e) || !i || !alt) return; const o = alt; bild(1600, 1, 0); i.setAttribute('data-large_image', cv.toDataURL('image/jpeg', .92)); male();
        setTimeout(() => i.setAttribute('data-large_image', o), 0);
      }, true);
    });
  }

  function start() {
    gal = q('.woocommerce-product-gallery'); sl = gal && gal.querySelector('.woocommerce-product-gallery__image'); if (!sl || !haken()) return;
    new MutationObserver(M => { if (M.some(m => m.type === 'childList' || m.target === sl || m.target.classList.contains('wff-ov'))) pruef(); }).observe(sl, { subtree: true, childList: true, attributes: true, attributeFilter: ['class', 'src', 'style'] });
    addEventListener('resize', bald); lupe(); pruef();
  }
  haken();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
