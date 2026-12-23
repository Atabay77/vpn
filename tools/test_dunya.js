// 1.49.0 — elde aýlanýan Dünýä (ui/globe.js): dynçda hiç zat çyzylmaýar, şar surat bilen gabat gelýär, aýlanýar, ýerine gaýdýar, VPN öçse / sahypa çalşylsa durýar.
// Ulanylyşy: node tools/test_dunya.js [surat bukjasy] [port]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path'), fs = require('fs');
const UI = path.join(__dirname, '../android/app/src/main/assets/ui'), OUT = process.argv[2] || '', PORT = +process.argv[3] || 8797, DEV = '0123456789ab';
let ok = 0, bad = 0; const chk = (nm, c, x) => { if (c) ok++; else bad++; console.log((c ? '✅ ' : '❌ ') + nm + (x != null && (!c || typeof x === 'string') ? ' — ' + (typeof x === 'string' ? x : JSON.stringify(x)) : '')); };
const init = ([act, st, hr, ny]) => {
  Date.prototype.getHours = function () { return hr; };
  window.RAF = 0; const raf = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = (f) => { window.RAF++; return raf(f); };
  window.INFO = { dev: '0123456789ab', code: 'TM-ABCDE', ver: '1.49.0', lang: 'tk', news: [], prem: true, pexp: -1, pfree: true, online: 1248, ny: !!ny, roles: {} };
  window.S = { st, ms: 82, left: -1, kexp: -1, sel: '', selp: true, selb: false, act, dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: 0 };
  window.SRV = { list: [['de1', '🇩🇪', 'Germany'], ['us1', '🇺🇸', 'United States'], ['fi1', '🇫🇮', 'Finland'], ['sg1', '🇸🇬', 'Singapore']].map((q) => ({ key: q[0], flag: q[1], country: q[2], title: q[2], proto: 'VLESS', free: true })), pings: { de1: 82, us1: 210, fi1: 90, sg1: 190 } };
  const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(window.INFO), servers: () => JSON.stringify(window.SRV), mig: () => '{}', dmList: () => '[]', take: () => '[]', img: () => '', musOn: () => false };
  window.NB = new Proxy(f, { get: (t, k) => t[k] || (() => '{}') });
};
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 700));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); if (OUT) fs.mkdirSync(OUT, { recursive: true });
  const open = async (act, st, hr, H, ny, touch) => { const cx = await b.newContext({ viewport: { width: 390, height: H || 844 }, deviceScaleFactor: 2, hasTouch: !!touch, isMobile: !!touch }), p = await cx.newPage(), errs = []; p.on('pageerror', (e) => errs.push(String(e))); p.on('console', (m) => { if (/globe/.test(m.text())) errs.push(m.text()); });
    await p.addInitScript(init, [act, st, hr == null ? 12 : hr, ny]); await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await p.waitForFunction(() => window.C && document.querySelector('.h2')); await p.waitForTimeout(3600); return { p, cx, errs }; };
  const shot = async (p, n) => { const q = await p.evaluate(() => { const r = document.querySelector('.h2-gw').getBoundingClientRect(); return { x: 0, y: Math.max(0, r.top - 24), width: 390, height: 348 }; }); return p.screenshot({ clip: q, path: OUT ? path.join(OUT, n + '.png') : undefined }); };
  const mode = (p) => p.evaluate(() => window.GLOBE.state()), sp = (p) => p.evaluate(() => !!document.querySelector('.h2-turn')), mid = (p) => p.evaluate(() => { const r = document.querySelector('.h2-hit').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; });
  const diff = (p, a, c) => p.evaluate(async ([a, c]) => { const L = (s) => new Promise((r) => { const i = new Image(); i.onload = () => { const k = document.createElement('canvas'); k.width = i.width; k.height = i.height; const x = k.getContext('2d'); x.drawImage(i, 0, 0); r(x.getImageData(0, 0, i.width, i.height).data); }; i.src = 'data:image/png;base64,' + s; }); const A = await L(a), B = await L(c); let s = 0, n = 0, m = 0; for (let i = 0; i < A.length; i += 4) { const d = (Math.abs(A[i] - B[i]) + Math.abs(A[i + 1] - B[i + 1]) + Math.abs(A[i + 2] - B[i + 2])) / 3; s += d; n++; if (d > 60) m++; } return [s / n, m / n]; }, [a.toString('base64'), c.toString('base64')]);
  const run = [];
  run.push(async () => {   // 1) dynç → aýlamak → ýerine gaýtmak
    const { p, cx, errs } = await open('de1', 'on'); const S0 = await shot(p, '1_surat'), M = await mid(p);
    const q0 = await p.evaluate(async () => { const a = window.RAF; await new Promise((r) => setTimeout(r, 1500)); return [window.RAF - a, document.querySelector('.h2-gc').width, document.getAnimations().filter((x) => x.playState === 'running').length]; });
    chk('dynçda kadr çyzylmaýar, WebGL açylmaýar', q0[0] <= 2 && q0[1] === 2, q0);
    await p.mouse.move(M[0], M[1]); await p.mouse.down(); await p.mouse.move(M[0] + 8, M[1]); await p.waitForFunction(() => window.GLOBE.state() === 'drag', null, { timeout: 8000 }); await p.waitForTimeout(500);
    const S1 = await shot(p, '2_sar_oyde'), d = await diff(p, S0, S1); chk('şar öýünde surat bilen gabat gelýär', d[0] < 5 && d[1] < 0.012, 'ortaça tapawut ' + d[0].toFixed(2) + ' / 255, uly tapawutly nokat ' + (d[1] * 100).toFixed(2) + '%');
    const v0 = await p.evaluate(() => [window.GLOBE.view.a, window.GLOBE.view.o]); await p.mouse.move(M[0] + 90, M[1] + 40, { steps: 12 }); await p.waitForTimeout(200); await shot(p, '3_cepe'); const v1 = await p.evaluate(() => [window.GLOBE.view.a, window.GLOBE.view.o]);
    chk('barmak saga → Dünýä saga (uzaklyk azalýar), aşak → demirgazyk görünýär', v1[1] < v0[1] - 20 && v1[0] > v0[0] + 8, [v0, v1]);
    await p.mouse.move(M[0] - 120, M[1] - 30, { steps: 14 }); await p.waitForTimeout(150); await shot(p, '4_saga'); await p.mouse.up(); await p.waitForTimeout(60); chk('goýberilende öz-özünden biraz aýlanýar', /fling|hold/.test(await mode(p)), await mode(p));
    await p.waitForFunction(() => window.GLOBE.state() === 'hold', null, { timeout: 4000 }); const h = await p.evaluate(async () => { const a = window.RAF; await new Promise((r) => setTimeout(r, 1000)); return window.RAF - a; }); chk('duranda (gaýtmaga garaşýarka) kadr çyzylmaýar', h <= 2, h);
    await p.waitForFunction(() => !window.GLOBE.state(), null, { timeout: 8000 }); await p.waitForTimeout(600); const S2 = await shot(p, '5_gaytdy'), d2 = await diff(p, S0, S2); chk('ýerine gaýdyp, ýene şol surat', !(await sp(p)) && d2[0] < 0.6, d2);
    const e = await p.evaluate(async () => { const a = window.RAF; await new Promise((r) => setTimeout(r, 1200)); return window.RAF - a; }); chk('soňunda hasap durýar', e <= 2, e);
    await p.mouse.move(M[0], M[1]); await p.mouse.down(); await p.mouse.up(); await p.waitForTimeout(200); chk('diňe degmek hiç zat etmeýär', !(await mode(p)));
    chk('ýalňyş ýok', !errs.length, errs); await cx.close();
  });
  run.push(async () => {   // 2) arka tarapdaky ýurt (ABŞ)
    const { p, cx, errs } = await open('us1', 'on', 23); await shot(p, '6_abs_surat'); const M = await mid(p); await p.mouse.move(M[0] - 60, M[1]); await p.mouse.down(); await p.mouse.move(M[0] - 50, M[1], { steps: 3 }); await p.waitForFunction(() => window.GLOBE.state() === 'drag', null, { timeout: 8000 });
    await p.mouse.move(M[0] + 130, M[1] + 10, { steps: 16 }); await p.waitForTimeout(250); await shot(p, '7_abs_aylandy'); const r = await p.evaluate(() => { const a = document.querySelector('.h2-pin').getBoundingClientRect(), t = document.querySelector('.h2-tag').getBoundingClientRect(), g = document.querySelector('.h2-hit').getBoundingClientRect(); return [Math.hypot(a.left + 22 - g.left - 150, a.top + 22 - g.top - 150), t.left, t.right]; });
    chk('ABŞ öňe çykdy, bellik ekranyň içinde', r[0] < 146 && r[1] >= 7 && r[2] <= 383, r);
    await p.evaluate(() => { window.S.st = 'off'; window.C.setState({ st: 'off' }); window.DC.schedule(); }); await p.waitForTimeout(300); chk('VPN öçse derrew durýar', !(await mode(p)) && !(await sp(p)), await mode(p)); await p.mouse.up(); chk('ýalňyş ýok (2)', !errs.length, errs); await cx.close();
  });
  run.push(async () => {   // 3) sahypa çalşmak, gaýdyp gelmek, düwmeler, VPN öçük
    const { p, cx, errs } = await open('fi1', 'on', 18, 700); const M = await mid(p); await p.mouse.move(M[0], M[1]); await p.mouse.down(); await p.mouse.move(M[0] + 40, M[1], { steps: 4 }); await p.waitForFunction(() => window.GLOBE.state() === 'drag', null, { timeout: 8000 }); await p.mouse.up();
    await shot(p, '8_700'); await p.evaluate(() => window.C.setState({ page: 'settings' })); await p.waitForTimeout(500); await p.evaluate(() => window.C.setState({ page: 'main' })); await p.waitForTimeout(3300); chk('sahypa çalşylsa durýar', !(await sp(p)), await mode(p));
    await p.mouse.move(M[0], M[1]); await p.mouse.down(); await p.mouse.move(M[0] + 40, M[1], { steps: 4 }); const again = await p.waitForFunction(() => window.GLOBE.state() === 'drag', null, { timeout: 8000 }).then(() => true, () => false); await p.waitForTimeout(200); await shot(p, '9_tazeden'); await p.mouse.up(); chk('gaýdyp gelende ýene işleýär', again);
    chk('ýalňyş ýok (3)', !errs.length, errs); await cx.close();
    const o = await open('', 'off'); chk('VPN öçükkä şar ýok, basylýan ýer ýok', await o.p.evaluate(() => getComputedStyle(document.querySelector('.h2-hit')).display === 'none')); await o.cx.close();
  });
  run.push(async () => {   // 4) hakyky barmak (touch) + Täze ýyl + gowşak telefon: aşak çekende «täzelemek» açylmaýar, ilkinji çalt hereket hem işleýär
    const { p, cx, errs } = await open('de1', 'on', 23, 844, true, true), cd = await cx.newCDPSession(p), M = await mid(p); await shot(p, 'a_ny_surat');
    await p.evaluate(() => { window.PR = 0; const f = window.C.pullRefresh; window.C.pullRefresh = function () { window.PR++; return f && f.apply(this, arguments); }; setInterval(() => { const s = window.GLOBE.state(); if (s && !window.T1) window.T1 = performance.now(); }, 4); document.addEventListener('pointerdown', () => { window.T0 = window.T0 || performance.now(); }, true); });
    await cd.send('Emulation.setCPUThrottlingRate', { rate: 5 });
    const T = (type, x, y) => cd.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });
    // çalt «silkme»: ~130 ms-de 110 nokat
    await T('touchStart', M[0] - 40, M[1]); for (let i = 1; i <= 8; i++) { await T('touchMove', M[0] - 40 + i * 14, M[1] + i * 2); await p.waitForTimeout(14); } await T('touchEnd'); await p.waitForTimeout(900);
    const q = await p.evaluate(() => [window.T1 ? Math.round(window.T1 - window.T0) : null, window.GLOBE.view.o, window.GLOBE.state()]); chk('ilkinji çalt hereket (5× haýal telefon) — Dünýä aýlanýar', q[0] != null && Math.abs(q[1] - 41) > 15, 'degilenden açylýança ' + q[0] + ' ms, uzaklyk ' + (q[1] || 0).toFixed(0) + ', ' + q[2]);
    await cd.send('Emulation.setCPUThrottlingRate', { rate: 1 }); await p.waitForFunction(() => !window.GLOBE.state(), null, { timeout: 12000 }); await p.waitForTimeout(400);
    await T('touchStart', M[0], M[1] - 60); for (let i = 1; i <= 14; i++) { await T('touchMove', M[0], M[1] - 60 + i * 11); await p.waitForTimeout(16); } await p.waitForTimeout(250); const s = await mode(p); await shot(p, 'b_ny_asak'); const seen = await p.evaluate(() => [...document.body.children].some((e) => e.id !== 'app' && getComputedStyle(e).position === 'fixed' && getComputedStyle(e).display === 'flex' && +getComputedStyle(e).opacity > 0)); await T('touchEnd'); await p.waitForTimeout(500);
    const pr = await p.evaluate(() => window.PR); chk('barmak aşak 154 nokat — Dünýä aýlanýar, «täzelemek» açylmaýar', s === 'drag' && !seen && pr === 0, [s, seen, pr]);
    await T('touchStart', M[0], M[1]); await T('touchMove', M[0] + 10, M[1]); await p.waitForTimeout(80); await p.evaluate(() => { window.GLOBE.view.o = 180; window.GLOBE.view.a = 10; }); await T('touchMove', M[0] + 11, M[1]); await p.waitForTimeout(200); await shot(p, 'c_180'); await T('touchEnd');
    // şaryň daşynda aşak çekmek öňki ýaly täzeleýär
    await p.waitForFunction(() => !window.GLOBE.state(), null, { timeout: 12000 }); await T('touchStart', 12, 200); for (let i = 1; i <= 14; i++) { await T('touchMove', 12, 200 + i * 12); await p.waitForTimeout(12); } await T('touchEnd'); await p.waitForTimeout(200); const p2 = await p.evaluate(() => window.PR); chk('şaryň daşynda «çekip täzelemek» öňki ýaly', p2 === 1, p2);
    chk('ýalňyş ýok (4)', !errs.length, errs); await cx.close();
  });
  run.push(async () => {   // 5) doku entek açylmadyk wagty çalt silkmek — taýýar bolanda şol hereket ýerine ýetirilýär, soň öýüne gaýdýar
    const cx0 = b.newContext; const { p, cx, errs } = await (async () => { b.newContext = async (o) => { const c = await cx0.call(b, o); await c.route('**/gl.webp', async (r) => { await new Promise((q) => setTimeout(q, 5200)); await r.continue(); }); return c; }; try { return await open('de1', 'on', 9); } finally { b.newContext = cx0; } })();
    const M = await mid(p); await p.mouse.move(M[0] - 50, M[1]); await p.mouse.down(); await p.mouse.move(M[0] + 60, M[1], { steps: 6 }); await p.mouse.up(); const m0 = await mode(p); const got = await p.waitForFunction(() => window.GLOBE.state() && window.GLOBE.view.o < 10, null, { timeout: 9000 }).then(() => true, () => false);
    chk('doku giç gelse — hereket ýitmeýär', m0 === '' && got, [m0, got, await p.evaluate(() => window.GLOBE.view.o)]); await p.waitForFunction(() => !window.GLOBE.state(), null, { timeout: 12000 }); chk('ýalňyş ýok (5)', !errs.length && !(await sp(p)), errs); await cx.close();
  });
  await Promise.all(run.map((f) => f().catch((e) => chk('test togtady', false, String(e).slice(0, 300))))); await b.close(); srv.kill(); console.log(ok + ' ✅ / ' + bad + ' ❌'); process.exit(bad ? 1 : 0);
})();
