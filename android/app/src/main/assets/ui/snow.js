/* 1.50.12 (eýesi: «düwmeleriň üstünde gar üýşsün»): Ýeni ýyl tertibinde baş ekranyň düwmeleriniň üstüne kem-kemden gar üýşýär; basylan / sypalan ýeriniň gary
   dökülýär we täzeden üýşýär. Üýşüp bolansoň çyzgy durýar (0 kadr), dökülende ~1 sekunt işleýär. Çyzylýan ýeri — main.dc.html-däki üç insiz canvas (.h2-kr: ýokarsy, orta hatar, aşaky guty — bütin ekrany tutýan canvas gar ýaganda artykmaç ýük). */
(function () {
  'use strict';
  // düwme, garyň iň beýik ýeri (px), burçunyň radiusy
  const T = [['.h2-mnu', 5, 15], ['.h2-chip', 4.5, 0], ['.h2-seg', 7.5, 18], ['.h2-pg', 7.5, 18], ['.h2-bar', 15, 20], ['.h2-cb', 9, 0]];
  const Z = [[112, 0], [120, 172], [76, 36]];   // canvas-lar: beýikligi, aşakdan aralygy (birinjisi — ýokardan); main.dc.html .h2-kr bilen deň
  const FULL = 20, ST = 2, de = document.documentElement;   // FULL — doly üýşýän wagty (sek), ST — nokatlaryň arasy (px)
  let cv = [], tg = [], mem = {}, fl = [], tm = 0, raf = 0, last = 0, lf = 0, sig = '', down = null;
  const lite = () => de.classList.contains('lite'), calm = () => !!(window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches);
  const rnd = (s) => { let x = s * 7919 + 17; return () => { x = (x * 16807) % 2147483647; return x / 2147483647; }; };

  /** Bir düwmäniň gar üýşmegi: näçe nokat, her nokadyň doly beýikligi we tizligi, menekleri (şol bir düwmede hemişe şol bir görnüş). */
  function pile(k, i, w, H) {
    const o = mem[k]; if (o && o.w === w && o.H === H) return o;
    const n = Math.max(6, Math.round(w / ST)), r = rnd(i + 3), a = r() * 6, b = r() * 6, c = r() * 6, p = { w, H, n, m: [], v: [], h: [], d: [] };
    for (let j = 0; j <= n; j++) {
      const x = j * w / n, u = 2 * j / n - 1, e = Math.sqrt(Math.max(0, 1 - u * u * u * u));
      const y = (x - w / 2) / 58, z = H > 12 ? 1 - 0.5 * Math.exp(-y * y) : 1;   // aşaky guty: birikdirme düwmesiniň halkasynyň aşagynda oý
      p.m.push(H * e * z * (0.66 + 0.2 * Math.sin(x / 23 + a) + 0.1 * Math.sin(x / 11 + b) + 0.04 * Math.sin(x / 4.3 + c)));
      p.v.push(0.8 + 0.35 * Math.sin(x / 9 + c)); p.h.push(o ? Math.min(p.m[j], (o.h[Math.round(j * o.n / n)] || 0)) : 0);   // ini üýtgese (dil, Premium) — üýşeni galýar
    }
    for (let q = Math.round(w / 3.4); q > 0; q--) p.d.push([r(), r(), 0.35 + r() * 0.45, 0.10 + r() * 0.22]);
    return (mem[k] = p);
  }
  /** Düwmeleriň ýeri (390 inli ekran koordinatynda). Bellik (gyzyl san) bar ýerde gar üýşmeýär. */
  function measure() {
    const root = document.querySelector('.h2'), c = root ? [].slice.call(root.querySelectorAll('.h2-kr')) : [];
    if (c.length < 3) return false;
    const R = root.getBoundingClientRect(), s = R.width / 390 || 1, out = []; let g = '';
    T.forEach((t, ti) => [].forEach.call(root.querySelectorAll(t[0]), (e, i) => {
      const q = e.getBoundingClientRect(); if (!q.width) return;
      const x = (q.left - R.left) / s, y = (q.top - R.top) / s, w = q.width / s, h = q.height / s, cb = t[0] === '.h2-cb', rr = cb ? 53.5 : t[2] || h / 2, k = t[0] + i;
      const bx = [].map.call(e.querySelectorAll('.h2-bdg'), (b) => { const z = b.getBoundingClientRect(); return [(z.left - R.left) / s - 3, (z.right - R.left) / s + 3]; });
      // togalak düwme: suratdaky halkanyň üstki ýarymy; beýlekiler: burçlaryň egrisinden
      const x0 = cb ? x + w / 2 - rr * 0.74 : x + rr * 0.32, x1 = cb ? x + w / 2 + rr * 0.74 : x + w - rr * 0.32, cy = cb ? y + h / 2 - rr : y;
      out.push({ k, i: ti * 5 + i, H: t[1], x0, w: Math.round((x1 - x0) * 2) / 2, y: cy, l: cb ? x + w / 2 - rr : x, r: cb ? x + w / 2 + rr : x + w, b: y + h, rr, bx, c: y < 200 ? 0 : t[0] === '.h2-bar' ? 2 : 1 });
      g += k + [x, y, w, h].map(Math.round) + bx.map((z) => Math.round(z[0]) + '-' + Math.round(z[1])) + ';';
    }));
    const H = R.height / s, D = Math.min(lite() ? 1.5 : 2, (window.devicePixelRatio || 1) * s); let ch = g !== sig || cv.length !== 3 || cv[0].e !== c[0];
    cv = c.map((e, i) => { const h = Z[i][0], W = Math.round(390 * D), hh = Math.round(h * D); if (e.width !== W || e.height !== hh) { e.width = W; e.height = hh; ch = true; } return { e, x: e.getContext('2d'), D, h, y: i ? H - Z[i][1] - h : 0 }; });
    sig = g; tg = out; tg.forEach((t) => { t.p = pile(t.k, t.i, t.w, t.H); });
    return ch ? 2 : 1;
  }
  const base = (t, x) => { const a = x < t.l + t.rr ? t.l + t.rr - x : x > t.r - t.rr ? x - t.r + t.rr : 0; return t.y + t.rr - Math.sqrt(Math.max(0, t.rr * t.rr - a * a)); };
  const free = (t, x) => { let f = 1; t.bx.forEach((b) => { const d = x < b[0] ? b[0] - x : x > b[1] ? x - b[1] : 0; f = Math.min(f, d / 9); }); return f; };

  function grow(dt) {   // dt — sekunt; jogap: entek üýşýärmi
    let more = false; const f = calm() ? 1e3 : dt / FULL;
    for (const k in mem) { const p = mem[k]; for (let j = 0; j <= p.n; j++) if (p.h[j] < p.m[j]) { p.h[j] = Math.min(p.m[j], p.h[j] + p.H * p.v[j] * f); if (p.h[j] < p.m[j]) more = true; } }
    return more;
  }
  function paint(only) {
    cv.forEach((c, ci) => {
      if (only != null && only !== ci) return; const x = c.x; x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, c.e.width, c.e.height); x.setTransform(c.D, 0, 0, c.D, 0, -c.y * c.D);
      tg.forEach((t) => {
        if (t.c !== ci) return; const p = t.p, X = [], A = [], B = []; let mx = 0;
        for (let j = 0; j <= p.n; j++) { const q = t.x0 + j * t.w / p.n, h = p.h[j] * free(t, q), y = base(t, q); X.push(q); A.push(y - h); B.push(y + Math.min(2.6, h * 0.55) * (0.75 + 0.25 * Math.sin(q / 6.5 + t.i))); mx = Math.max(mx, h); }
        if (mx < 0.25) return;
        const body = (dy) => { x.beginPath(); x.moveTo(X[0], A[0] + dy); for (let j = 1; j <= p.n; j++) x.lineTo(X[j], A[j] + dy); for (let j = p.n; j >= 0; j--) x.lineTo(X[j], B[j] + dy); x.closePath(); };
        x.fillStyle = 'rgba(4,12,34,.30)'; body(1.3); x.fill();
        const g = x.createLinearGradient(0, t.y - t.H, 0, t.y + (t.rr > 50 ? 26 : 5)); g.addColorStop(0, '#FFFFFF'); g.addColorStop(0.55, '#F1F6FC'); g.addColorStop(1, '#C3D5EA'); x.fillStyle = g; body(0); x.fill();
        p.d.forEach((d) => { const j = Math.round(d[0] * p.n), h = B[j] - A[j]; if (h < 2.4) return; x.fillStyle = 'rgba(96,128,170,' + d[3] + ')'; x.beginPath(); x.arc(X[j], A[j] + 1.1 + (h - 1.8) * d[1], d[2], 0, 7); x.fill(); });
      });
      x.fillStyle = '#F6FAFF'; fl.forEach((f) => { if (f.c !== ci) return; x.globalAlpha = Math.max(0, Math.min(1, (f.e - f.t) * 4, (c.y + c.h - f.y) / 16)); x.beginPath(); x.arc(f.x, f.y, f.r, 0, 7); x.fill(); }); x.globalAlpha = 1;
    });
  }
  const live = () => cv.length === 3 && cv[0].e.isConnected && !document.hidden;
  function tick() { tm = 0; if (!live()) return; const n = Date.now(), more = grow((n - last) / 1000); last = n; if (!raf) paint(); if (more) tm = setTimeout(tick, lite() ? 500 : 250); }
  const wake = () => { if (!tm) { last = Date.now(); tm = setTimeout(tick, 120); } };
  function frame(n) {
    raf = 0; const dt = Math.min(0.05, lf ? (n - lf) / 1000 : 0.016), cs = {}; lf = n; if (!live()) { fl = []; lf = 0; return; }
    fl.forEach((f) => { cs[f.c] = 1; f.t += dt; f.vy += 430 * dt; f.x += f.vx * dt; f.y += f.vy * dt; }); fl = fl.filter((f) => f.t < f.e);
    for (const c in cs) paint(+c); if (fl.length) raf = requestAnimationFrame(frame); else lf = 0;
  }
  /** Barmak degen ýeriň gary dökülýär. */
  function brush(px, py) {
    const hit = tg.filter((t) => px > t.l - 4 && px < t.r + 4 && py > t.y - 16 && py < t.b + 2)[0]; if (!hit) return;
    const p = hit.p, W = hit.k === '.h2-cb0' ? 26 : 17; let lost = 0;
    for (let j = 0; j <= p.n; j++) { const q = hit.x0 + j * hit.w / p.n, d = (q - px) / W, k = Math.exp(-d * d); if (k > 0.03) { const a = p.h[j] * Math.min(1, k * 1.15); p.h[j] -= a; lost += a * free(hit, q); } }
    if (lost < 3) return;
    if (!calm()) for (let i = Math.min(lite() ? 5 : 12, Math.round(lost / 5) + 3); i > 0 && fl.length < 60; i--) { const a = Math.random() * 2 - 1, q = Math.max(hit.x0, Math.min(hit.x0 + hit.w, px + a * W)); fl.push({ x: q, y: base(hit, q) - 3 - Math.random() * 3, vx: a * 70 + Math.random() * 24 - 12, vy: -50 - Math.random() * 80, r: 0.9 + Math.random() * 1.7, t: 0, e: 0.5 + Math.random() * 0.4, c: hit.c }); }
    if (!raf) raf = requestAnimationFrame(frame); wake();
  }
  const at = (e) => { const r = cv[0].e.parentNode.getBoundingClientRect(), s = r.width / 390 || 1; return [(e.clientX - r.left) / s, (e.clientY - r.top) / s]; };
  const inH2 = (e) => live() && e.isPrimary !== false && e.target && e.target.closest && e.target.closest('.h2') && !e.target.closest('.h2-slot');
  document.addEventListener('pointerdown', (e) => { down = null; if (!inH2(e)) return; down = at(e); brush(down[0], down[1]); }, { passive: true });
  document.addEventListener('pointermove', (e) => { if (!down || !live() || e.isPrimary === false) return; const q = at(e); if (Math.hypot(q[0] - down[0], q[1] - down[1]) < 7) return; down = q; brush(q[0], q[1]); }, { passive: true });
  ['pointerup', 'pointercancel'].forEach((n) => document.addEventListener(n, () => { down = null; }, { passive: true }));

  function sync() {
    if (!de.classList.contains('ny')) { mem = {}; tg = []; cv = []; sig = ''; fl = []; last = 0; return; }   // ❄ öçürildi — indiki gezek başdan üýşýär
    const m = measure(); if (!m) { cv = []; return; }
    if (m === 2) { const n = Date.now(), more = grow(last ? (n - last) / 1000 : 0); last = n; paint(); if (more) wake(); }   // başga sahypadan gelnende: aradaky wagt hem üýşdi
  }
  if (window.DC) { DC.after.push(sync); window.addEventListener('resize', sync); document.addEventListener('visibilitychange', () => { if (live()) { sig = ''; sync(); } }); if (document.fonts && document.fonts.ready) document.fonts.ready.then(sync); }
  window.SNOW = { sync, st: () => ({ t: !!tm, r: !!raf, n: fl.length, p: tg.map((t) => ({ k: t.k, c: t.c, y: t.y, full: t.p.h.every((h, j) => h >= t.p.m[j]), mx: Math.max.apply(null, t.p.h) })) }), run: (d) => { grow(d); paint(); } };
})();
