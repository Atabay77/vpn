/* 1.49.0: birikenden soňky Dünýäni barmak bilen aýlamak.
   Dynç wagty ekranda öňki taýýar surat durýar (kanwas, animasiýa ýok — kasma ýok). Barmak süýşende şol ýerde hakyky şar (WebGL) açylýar: reňki, ýagtylygy we
   başdaky ýeri surat bilen birmeňzeş (tools/ana_ekran/py/disc.py-iň hasaby), şonuň üçin çalşygy görünmeýär. Goýberilende biraz aýlanýar, soň ýerine gaýdyp,
   ýene surat galýar we hemme hasap durýar. WebGL ýok telefonda hiç zat üýtgemeýär. */
(function () {
  'use strict';
  const G = window.GEO || {}, D = Math.PI / 180, HA = 30, HO = 41, R = 499.2;   // öý kamerasy: 30° d.g., 41° g.u. (geo.js we img/h2/bd.webp bilen şol bir)
  const HOLD = 2600, V = { a: HA, o: HO };
  let S = { on: false, fc: '', ll: null }, el = null, gl = null, U = null, nIdx = 0, tex = null, wait = null, pre = 0, pend = null, busy = false, bad = false, size = 0;
  let mode = '', drag = null, raf = 0, hold = 0, last = 0, va = 0, vo = 0, from = null, t0 = 0, slow = 0, frames = 0, route = null, tm = null;

  // ———— geometriýa: P = [x, y, z] — Ýeriň öz oklary (y — demirgazyk)
  const ll = (la, lo) => { const c = Math.cos(la * D); return [c * Math.sin(lo * D), Math.sin(la * D), c * Math.cos(lo * D)]; };
  /** Öý görnüşindäki nokat (ekrandaky x, y we çuňluk z) → Ýeriň oklary. */
  function back(x, y, z) {
    const cA = Math.cos(HA * D), sA = Math.sin(HA * D), cO = Math.cos(HO * D), sO = Math.sin(HO * D), q = cA * z - sA * y;
    return [x * cO + q * sO, sA * z + cA * y, q * cO - x * sO];
  }
  const onBall = (X, Y) => { const x = (X - 500) / R, y = (500 - Y) / R; return back(x, y, Math.sqrt(Math.max(0, 1 - x * x - y * y))); };
  const rings = (d) => String(d || '').split('M').filter(Boolean).map((p) => p.replace('Z', '').split('L').map((q) => { const c = q.trim().split(' '); return onBall(+c[0], +c[1]); }));
  /** Häzirki kamera: [x, y, z] — x, y ekranda (-1…1, y ýokary), z > 0 — öň tarap. */
  function cam() {
    const cA = Math.cos(V.a * D), sA = Math.sin(V.a * D), cO = Math.cos(V.o * D), sO = Math.sin(V.o * D);
    return (p) => { const q = p[2] * cO + p[0] * sO; return [p[0] * cO - p[2] * sO, cA * p[1] - sA * q, sA * p[1] + cA * q]; };
  }
  /** Ýol: öý görnüşinde suratdaky egri çyzyk bilen birmeňzeş; ýurt arka tarapda bolsa — Ýeriň üstündäki iň gysga ýol. */
  function mkRoute(fc, co) {
    const g = G[String(fc || '').toUpperCase()]; if (!g || !G.TM || String(fc).toUpperCase() === 'TM') return null;
    const T = G.TM, r = { o: rings(g[2]), arc: [], shd: [] }, x0 = T[0], y0 = T[1], x1 = g[0], y1 = g[1], d = Math.hypot(x1 - x0, y1 - y0), N = 40;
    const w = co ? ll(co[0], co[1]) : null, far = w && !g[2] && (() => { const q = back(0, 0, 1); return w[0] * q[0] + w[1] * q[1] + w[2] * q[2] < 0; })();
    if (far) {
      const a = onBall(x0, y0), an = Math.acos(Math.max(-1, Math.min(1, a[0] * w[0] + a[1] * w[1] + a[2] * w[2]))), s = Math.sin(an) || 1;
      for (let i = 0; i <= N; i++) { const t = i / N, u = Math.sin((1 - t) * an) / s, v = Math.sin(t * an) / s, p = [a[0] * u + w[0] * v, a[1] * u + w[1] * v, a[2] * u + w[2] * v], h = 1 + 0.16 * an * Math.sin(Math.PI * t); r.shd.push(p); r.arc.push(p.map((c) => c * h)); }
      r.end = w; return r;
    }
    const bz = (k, up, out) => { const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2 - d * k;
      for (let i = 0; i <= N; i++) { const t = i / N, u = 1 - t, x = (u * u * x0 + 2 * u * t * cx + t * t * x1 - 500) / R, y = (500 - (u * u * y0 + 2 * u * t * cy + t * t * y1)) / R, h = 1 + up * Math.sin(Math.PI * t); out.push(back(x, y, Math.sqrt(Math.max(0, h * h - x * x - y * y)))); } };
    bz(0.58, 0.29 * d / R, r.arc); bz(0.139, 0, r.shd); r.end = onBall(x1, y1); return r;
  }

  // ———— şar (WebGL)
  const VS = 'attribute vec3 p;attribute vec2 t;uniform vec4 c;varying vec3 n;varying vec2 u;void main(){float q=p.z*c.z+p.x*c.w;n=vec3(p.x*c.z-p.z*c.w,c.x*p.y-c.y*q,c.y*p.y+c.x*q);u=t;gl_Position=vec4(n.xy*.9984,-n.z*.5,1.);}';
  const FS = '#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\nuniform sampler2D s;varying vec3 n;varying vec2 u;void main(){vec3 N=normalize(n);' +
    'vec3 c=texture2D(s,u,-.6).rgb;c=c*(c*(c*.3053+.6822)+.0125);float nl=dot(N,vec3(-.4205,.5507,.7210)),k=pow(clamp(nl*.92+.08,0.,1.),.92),f=clamp(1.-N.z,0.,1.);c*=k*2.15+.035;' +
    'float f2=f*f;vec3 a=vec3(.20,.46,1.)*clamp(nl*1.25+.22,0.,1.);c=mix(c,a,pow(f,2.2)*.62);c+=f2*f2*f2*f*vec3(.35,.66,1.)*clamp(nl*1.3+.35,.05,1.)*.75;' +
    'c=c/(1.+c*.18)*1.12;gl_FragColor=vec4(1.055*pow(max(c,0.),vec3(.41667))-.055,1.);}';
  function build(cv, img) {
    const g = cv.getContext('webgl', { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'low-power' }) || cv.getContext('experimental-webgl', { alpha: false, depth: false });
    if (!g) return false;
    const sh = (t, s) => { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(o) || 'shader'); return o; };
    const pr = g.createProgram(); g.attachShader(pr, sh(g.VERTEX_SHADER, VS)); g.attachShader(pr, sh(g.FRAGMENT_SHADER, FS)); g.linkProgram(pr);
    if (!g.getProgramParameter(pr, g.LINK_STATUS)) throw new Error('link'); g.useProgram(pr);
    const W = 96, H = 48, vx = [], ix = [];
    for (let j = 0; j <= H; j++) for (let i = 0; i <= W; i++) { const p = ll(90 - 180 * j / H, 360 * i / W - 180); vx.push(p[0], p[1], p[2], i / W, j / H); }
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const a = j * (W + 1) + i, b = a + W + 1; ix.push(a, b, a + 1, a + 1, b, b + 1); }
    g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array(vx), g.STATIC_DRAW);
    g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ELEMENT_ARRAY_BUFFER, new Uint16Array(ix), g.STATIC_DRAW); nIdx = ix.length;
    const p = g.getAttribLocation(pr, 'p'), t = g.getAttribLocation(pr, 't'); g.enableVertexAttribArray(p); g.vertexAttribPointer(p, 3, g.FLOAT, false, 20, 0); g.enableVertexAttribArray(t); g.vertexAttribPointer(t, 2, g.FLOAT, false, 20, 12);
    g.bindTexture(g.TEXTURE_2D, g.createTexture()); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, img); g.generateMipmap(g.TEXTURE_2D);
    g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, g.REPEAT); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE);
    g.enable(g.CULL_FACE); g.clearColor(0.04, 0.1, 0.2, 1);
    if (g.getError()) throw new Error('gl'); U = g.getUniformLocation(pr, 'c'); gl = g; return true;
  }
  /** Doku öňünden açylýar (WebGL-siz, esasy akymdan daşarda) — ilkinji degiş garaşmasyn. */
  function load(cb) {
    if (tex) return cb && cb(); if (cb) wait = cb; if (busy) return; busy = true;
    const im = new Image(), end = (x) => { busy = false; tex = x; const f = wait; wait = null; if (f) f(); };
    im.onerror = () => { busy = false; wait = null; };
    im.onload = () => { try { if (window.createImageBitmap) window.createImageBitmap(im).then(end, () => end(im)); else end(im); } catch (e) { end(im); } };
    im.src = 'img/h2/gl.webp';
  }
  /** Ilkinji degişde bir gezek şar taýýarlanýar. Sahypa çalşylsa kanwas täze bolýar — täzeden gurulýar. */
  function ready(cb) {
    const cv = document.querySelector('.h2-gc'); if (!cv || bad) return;
    if (el === cv && gl && !gl.isContextLost()) return cb();
    load(() => {
      try { if (!cv.isConnected) return; if (!build(cv, tex)) { bad = true; return; } el = cv; cv.addEventListener('webglcontextlost', () => { if (el === cv) { gl = null; el = null; stop(); } }); } catch (e) { bad = true; console.warn('globe', e); return; }
      cb();
    });
  }

  // ———— çyzmak
  function draw() {
    const box = el.closest('.h2-gw'), px = Math.round(Math.min(780, 300 * (window.devicePixelRatio || 1) * (box.getBoundingClientRect().width / 300 || 1))), n = size || px;
    if (el.width !== n) { el.width = el.height = n; }
    gl.viewport(0, 0, n, n); gl.uniform4f(U, Math.cos(V.a * D), Math.sin(V.a * D), Math.cos(V.o * D), Math.sin(V.o * D)); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawElements(gl.TRIANGLES, nIdx, gl.UNSIGNED_SHORT, 0);
    // ýol, ýurtlar — inçe kanwas (360×360, şaryň merkezi 180,180, R = 149.76)
    const v = box.querySelector('.h2-gv'), k = Math.min(2, Math.max(1, n / 300)), w = Math.round(360 * k); if (v.width !== w) v.width = v.height = w;
    const c = v.getContext('2d'), P = cam(), K = R * 0.3, X = (q) => 180 + q[0] * K, Y = (q) => 180 - q[1] * K; c.setTransform(k, 0, 0, k, 0, 0); c.clearRect(0, 0, 360, 360); c.lineJoin = c.lineCap = 'round';
    const poly = (rs, fill, st, lw) => { for (const r of rs) { let any = false; c.beginPath(); r.forEach((p, i) => { const q = P(p); if (q[2] > 0) any = true; else { const h = Math.hypot(q[0], q[1]) || 1; q[0] /= h; q[1] /= h; } if (i) c.lineTo(X(q), Y(q)); else c.moveTo(X(q), Y(q)); }); if (!any) continue; c.closePath(); c.fillStyle = fill; c.fill(); c.strokeStyle = st; c.lineWidth = lw; c.stroke(); } };
    const line = (pts) => { let on = false; c.beginPath(); for (const p of pts) { const q = P(p), vis = q[2] >= 0 || q[0] * q[0] + q[1] * q[1] >= 1; if (vis) { if (on) c.lineTo(X(q), Y(q)); else c.moveTo(X(q), Y(q)); } on = vis; } c.stroke(); };
    if (!tm) tm = { r: rings((G.TM || [])[2]), p: onBall(G.TM[0], G.TM[1]) };
    poly(tm.r, 'rgba(74,232,150,.34)', '#B9FFDD', 1.5); const T = P(tm.p), mv = box.querySelector('.h2-mv');
    if (route) {
      const E = P(route.end); poly(route.o, 'rgba(74,232,150,.42)', '#D6FFEB', 1.1);
      c.strokeStyle = 'rgba(0,8,30,.42)'; c.lineWidth = 4.6; line(route.shd); c.strokeStyle = 'rgba(110,255,186,.26)'; c.lineWidth = 8; line(route.arc);
      const gr = c.createLinearGradient(X(T), Y(T), X(E) + 0.01, Y(E)); gr.addColorStop(0, '#FFF0B8'); gr.addColorStop(0.55, '#9DFBC9'); gr.addColorStop(1, '#5DF0A6'); c.strokeStyle = gr; c.lineWidth = 2.7; line(route.arc);
      // baýdak we ady: ýurt bilen bile süýşýär; arka tarapa geçse — şaryň gyrasynda galýar (haýsy tarapdadygy görünýär)
      let ex = E[0], ey = E[1]; if (E[2] < 0) { const h = Math.hypot(ex, ey) || 1; ex = ex / h * 0.985; ey = ey / h * 0.985; }
      const g = G[S.fc], dx = 150 + ex * K - g[0] * 0.3, dy = 150 - ey * K - g[1] * 0.3;
      if (mv) { mv.style.transform = 'translate(' + dx.toFixed(1) + 'px,' + dy.toFixed(1) + 'px)'; if (mv.__tw) mv.style.setProperty('--tx', (Math.max(-37 - mv.__tl, Math.min(337 - mv.__tl - mv.__tw, dx)) - dx).toFixed(1) + 'px'); }
    }
    if (T[2] > 0) { c.beginPath(); c.arc(X(T), Y(T), 3.6, 0, 7); c.fillStyle = '#FFF6D8'; c.fill(); c.strokeStyle = '#6A3204'; c.lineWidth = 1.3; c.stroke(); }
  }

  // ———— hereket
  const box = () => document.querySelector('.h2-gw');
  function kick() { if (!raf) { last = 0; raf = requestAnimationFrame(tick); } }
  function start() {
    const b = box(); if (!b || mode) return; mode = 'drag'; V.a = HA; V.o = HO; route = mkRoute(S.fc, S.ll);
    const mv = b.querySelector('.h2-mv'), tg = mv && mv.querySelector('.h2-tag'), z = b.getBoundingClientRect();
    if (tg) { const r = tg.getBoundingClientRect(), s = z.width / 300 || 1; mv.__tl = (r.left - z.left) / s; mv.__tw = r.width / s; }
    b.classList.add('h2-turn');
  }
  /** Surata dolanmak (ýa-da VPN öçse, sahypa çalşylsa — derrew). */
  function stop() {
    clearTimeout(hold); hold = 0; if (raf) cancelAnimationFrame(raf); raf = 0; mode = ''; drag = null; va = vo = 0;
    const b = box(); if (!b) return; b.classList.remove('h2-turn'); const mv = b.querySelector('.h2-mv'); if (mv) { mv.style.transform = ''; mv.style.removeProperty('--tx'); }
  }
  function tick(now) {
    raf = 0; if (!mode || !el || !el.isConnected || !gl) return stop();
    const dt = last ? Math.min(60, now - last) : 16; let more = false;
    if (last && mode === 'drag' && ++frames > 3) { slow = slow * 0.8 + (now - last) * 0.2; if (slow > 48 && now - last < 400 && el.width > 330) { size = Math.round(el.width * 0.66); slow = 0; frames = 0; } }   // gowşak telefon: şaryň dykyzlygy azalýar
    last = now;
    if (mode === 'drag') { if (drag && drag.nx != null) { turn(drag.nx - drag.x, drag.ny - drag.y); drag.x = drag.nx; drag.y = drag.ny; drag.nx = null; more = true; } }
    else if (mode === 'fling') { V.o += vo * dt; V.a = lim(V.a + va * dt); const f = Math.exp(-dt / 340); vo *= f; va *= f; more = Math.abs(vo) + Math.abs(va) > 0.006; if (!more) rest(); }
    else if (mode === 'home') { const t = Math.min(1, (now - t0) / from.ms), e = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; V.a = from.a + (HA - from.a) * e; V.o = from.o + (HO - from.o) * e; more = t < 1; if (!more) { draw(); return stop(); } }
    draw(); if (more) raf = requestAnimationFrame(tick); else last = 0;
  }
  const lim = (a) => Math.max(-62, Math.min(80, a));
  const turn = (dx, dy) => { const s = 1 / (R * 0.3) / D; V.o -= dx * s; V.a = lim(V.a + dy * s); };
  function rest() { mode = 'hold'; clearTimeout(hold); hold = setTimeout(() => { if (mode !== 'hold') return; let o = ((V.o - HO) % 360 + 540) % 360 - 180; from = { a: V.a, o: HO + o, ms: 650 + Math.min(900, (Math.abs(o) + Math.abs(V.a - HA)) * 7) }; mode = 'home'; t0 = performance.now(); kick(); }, HOLD); }

  document.addEventListener('pointerdown', (e) => {
    const h = e.target && e.target.closest && e.target.closest('.h2-hit'); if (!h || !S.on || bad || e.isPrimary === false) return;
    const r = h.getBoundingClientRect(), s = r.width / 300 || 1; clearTimeout(hold); if (mode) { mode = 'drag'; va = vo = 0; }
    pend = null; drag = { id: e.pointerId, s, x0: e.clientX / s, y0: e.clientY / s, x: e.clientX / s, y: e.clientY / s, nx: null, ny: null, h: [] }; frames = 0; try { h.setPointerCapture(e.pointerId); } catch (x) { /* köne WebView */ }
    ready(() => { if (!S.on) return; if (drag && drag.mv && !mode) { start(); kick(); } else if (pend && !mode) { const q = pend; start(); turn(q.dx, q.dy); vo = q.vo; va = q.va; mode = 'fling'; kick(); } pend = null; });
  });
  document.addEventListener('pointermove', (e) => {
    if (!drag || e.pointerId !== drag.id) return; const x = e.clientX / drag.s, y = e.clientY / drag.s, n = performance.now();
    if (!drag.mv) { if (Math.hypot(x - drag.x, y - drag.y) < 5) return; drag.mv = true; drag.x = x; drag.y = y; if (el && gl && el.isConnected && !mode) start(); }
    drag.nx = x; drag.ny = y; drag.h.push([n, x, y]); if (drag.h.length > 8) drag.h.shift(); if (mode) kick(); else { drag.x = x; drag.y = y; }
  });
  const up = (e) => {
    if (!drag || e.pointerId !== drag.id) return; const d = drag, n = performance.now(), h = d.h.filter((q) => n - q[0] < 120), s = 1 / (R * 0.3) / D, c = (q) => Math.max(-0.45, Math.min(0.45, q)); drag = null; let o = 0, a = 0;
    if (h.length > 1) { const f = h[0], b = h[h.length - 1], t = Math.max(16, b[0] - f[0]); o = c(-(b[1] - f[1]) / t * s); a = c((b[2] - f[2]) / t * s); }
    if (!mode) { if (d.mv && busy) { const b = d.h[d.h.length - 1]; pend = { dx: b[1] - d.x0, dy: b[2] - d.y0, vo: o, va: a }; } return; }   // şar entek taýýar däl — taýýar bolanda şol hereket ýerine ýetirilýär
    if (d.nx != null) turn(d.nx - d.x, d.ny - d.y); vo = o; va = a; mode = 'fling'; kick();
  };
  document.addEventListener('pointerup', up); document.addEventListener('pointercancel', up);

  window.GLOBE = {
    /** Her çyzgyda (home.js): birikdimi, haýsy ýurt (fc), paýtagty (co: [giňlik, uzaklyk]). */
    sync(on, fc, co) { fc = String(fc || '').toUpperCase(); const ch = fc !== S.fc; S = { on, fc, ll: co || null }; if (mode && (!on || ch)) stop(); if (!on) pend = null;
      if (on && !pre && !tex) pre = setTimeout(() => { if (S.on && !document.documentElement.classList.contains('lite')) load(); else pre = 0; }, 2500); },
    state: () => mode, view: V,
  };
})();
