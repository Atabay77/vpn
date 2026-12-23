// 1.48.11 UI synagy: Global chat soňky 60 habar bilen açylýar, ýokary süýşürilende 300-e çenli goşulýar, okalýan ýer ýerinde galýar.
// Ulanylyşy: node tools/test_ui_14811.js [UI papkasy] [surat papkasy]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path');
const UI = process.argv[2] || path.join(__dirname, '../android/app/src/main/assets/ui'), OUT = process.argv[3], PORT = 8781;
let ok = 0, bad = 0; const chk = (n, c, x) => { if (c) ok++; else bad++; console.log((c ? '✅ ' : '❌ ') + n + (c ? '' : '   → ' + JSON.stringify(x))); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' }); await sleep(800);
  const b = await chromium.launch();
  try {
    const p = await b.newPage({ viewport: { width: 390, height: 844 } }); const errs = []; p.on('pageerror', (e) => errs.push(String(e)));
    await p.addInitScript(() => {
      window.EV = []; window.S = { st: 'off', ms: 0, left: 3600, kexp: -1, sel: '', selp: false, selb: false, act: '', dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: 0 };
      window.INFO = { dev: '0123456789ab', code: 'TM-ABCDE', ver: '1.48.11', lang: 'tk', news: [], prem: false, roles: {}, setup: 1 };
      const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(window.INFO), servers: () => '{"list":[],"pings":{}}', mig: () => '{}', dmList: () => '[]', keyInfo: () => '{}', gHist: () => '[]',
        take: () => { const x = JSON.stringify(window.EV); window.EV = []; return x; } };
      window.NB = new Proxy(f, { get: (t, k) => t[k] || (() => '{}') });
    });
    await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await p.waitForFunction(() => window.C); await sleep(800);
    const T = Math.floor(Date.now() / 1000) - 40000, mk = (i) => ({ id: 'm' + i, i: 'd' + (i % 9), n: 'Adam' + (i % 9), t: 'Habar ' + i + (i % 7 ? '' : ' — uzynrak ýazylan habar, iki setire geçer ýaly söz köp'), time: T + i * 60 });
    const push = (l) => p.evaluate((x) => { window.__ALL = window.__ALL.concat(x); window.EV.push({ k: 'g', list: window.__ALL }); }, l);   // programma her gezek bütin sanawy iberýär
    const all = Array.from({ length: 380 }, (_, i) => mk(i)); all[379].rp = { i: 'm150', n: 'Adam6', t: 'Habar 150' }; all[378].rp = { i: 'm20', n: 'Adam2', t: 'Habar 20' };
    await p.evaluate(() => { window.__ALL = []; });
    const EVK = await p.evaluate(() => typeof window.C); chk('programma açyldy', EVK === 'object', EVK);
    await push(all); await p.evaluate(() => window.C.setState({ page: 'global' })); await sleep(1500);
    const st = () => p.evaluate(() => { const el = window.C.chatEl, q = [...el.querySelectorAll('[data-rp]')].map((e) => e.getAttribute('data-rp')); return { n: q.length, a: q[0], z: q[q.length - 1], top: el.scrollTop, end: el.scrollHeight - el.clientHeight - el.scrollTop }; });
    let s = await st(); chk('açylanda 60 habar, iň soňkusy aşakda', s.n === 60 && s.z === 'm379' && s.a === 'm320' && s.end < 3, s);
    if (OUT) await p.screenshot({ path: OUT + '/chat60.png' });
    await push([mk(380)]); await sleep(900); s = await st(); chk('täze habar — aşakda galýar, 60', s.n === 60 && s.z === 'm380' && s.end < 3, s);
    // ýokary süýşürmek: görünýän habar ýerinde galýar
    const step = async () => { const r = await p.evaluate(async () => { const el = window.C.chatEl, bx = el.getBoundingClientRect(); el.scrollTop = 380; const q = [...el.querySelectorAll('[data-rp]')].find((e) => e.getBoundingClientRect().top >= bx.top + 5), id = q.getAttribute('data-rp'), y0 = q.getBoundingClientRect().top;
        await new Promise((r2) => setTimeout(r2, 500)); const e2 = [...el.querySelectorAll('[data-rp]')].find((e) => e.getAttribute('data-rp') === id); return { id, dy: Math.round(e2.getBoundingClientRect().top - y0) }; }); return Object.assign(r, await st()); };
    s = await step(); chk('ýokary — 120 habar, okalýan ýer süýşmedi', s.n === 120 && Math.abs(s.dy) <= 2 && s.a === 'm261', s);
    await push([mk(381), mk(382)]); await sleep(900); const s2 = await st(); chk('okap durka täze habar — ýokarky habar ýitmeýär, ekran süýşmeýär', s2.a === 'm261' && s2.z === 'm382' && Math.abs(s2.top - s.top) <= 2, [s, s2]);
    chk('«aşak» düwmesinde täze sany 2', await p.evaluate(() => (document.querySelector('.gdown-n') || {}).textContent) === '2', await p.evaluate(() => (document.querySelector('.gdown') || {}).innerText));
    for (let i = 0; i < 5; i++) s = await step(); chk('iň köp 300', s.n === 300 && s.a === 'm83' && Math.abs(s.dy) <= 2, s);
    if (OUT) await p.screenshot({ path: OUT + '/chat300.png' });
    await p.click('.gdown'); await sleep(1500); s = await st(); chk('«aşak» düwmesi — iň aşaga', s.end < 5 && !(await p.$('.gdown')), s);
    await p.evaluate(() => window.C.setState({ page: 'main' })); await sleep(500); await p.evaluate(() => window.C.setState({ page: 'global' })); await sleep(900); s = await st(); chk('söhbet täzeden açylanda ýene 60', s.n === 60 && s.end < 3, s);
    // alynta basmak: çyzylmadyk habara geçýär
    const jump = async (id) => { await p.evaluate((x) => window.C.replyJump(x), id).catch(() => {}); };
    const q = await p.evaluate(() => [...document.querySelectorAll('.tgc .rpq')].map((e) => e.innerText)); chk('alyntalar görünýär', q.length >= 2, q);
    await p.evaluate(() => { [...document.querySelectorAll('.tgc .rpq')].find((e) => /Habar 150/.test(e.innerText)).click(); }); await sleep(1800);
    const vis = await p.evaluate(() => { const el = window.C.chatEl.getBoundingClientRect(), x = [...document.querySelectorAll('.tgc [data-rp]')].find((e) => e.getAttribute('data-rp') === 'm150'); if (!x) return null; const r = x.getBoundingClientRect(); return r.top >= el.top - 1 && r.bottom <= el.bottom + 1; });
    chk('çyzylmadyk asyl habara geçdi', vis === true, vis); if (OUT) await p.screenshot({ path: OUT + '/chatjump.png' });
    // hususy habar: iň aşakda açylýar, täze habar aşak eltýär, ýokary okalanda ekran süýşmeýär
    const box = (n) => p.evaluate((x) => { const e = window.C[x]; return { top: e.scrollTop, end: e.scrollHeight - e.clientHeight - e.scrollTop, h: e.scrollHeight }; }, n), PR = '00112233aabb';
    const dm = Array.from({ length: 40 }, (_, i) => ({ id: 'x' + i, f: i % 2 ? PR : '0123456789ab', x: 'Hat ' + i, t: T + i * 60 }));
    const dpush = (l) => p.evaluate((a) => { window.EV.push({ k: 'dm', peer: a[1], list: a[0], msgs: a[0], st: 'acc', n: 'Dost' }); }, [l, PR]);
    await dpush(dm); await sleep(500); await p.evaluate((x) => window.C.openDm(x), PR); await sleep(900); let d = await box('dmEl'); chk('hususy habar: aşakda açylýar', d.h > 900 && d.end < 3, d);
    dm.push({ id: 'x40', f: PR, x: 'Hat 40', t: T + 2400 }); await dpush(dm); await sleep(700); let d2 = await box('dmEl'); chk('hususy habar: täze hat — aşakda', d2.h > d.h && d2.end < 3, [d, d2]);
    await p.evaluate(() => { window.C.dmEl.scrollTop = 200; }); dm.push({ id: 'x41', f: PR, x: 'Hat 41', t: T + 2460 }); await dpush(dm); await sleep(700); d = await box('dmEl'); chk('hususy habar: ýokary okalanda süýşmeýär', d.h > d2.h && Math.abs(d.top - 200) < 3, d);
    chk('JS ýalňyşy ýok', !errs.length, errs); await p.close();
  } finally { await b.close(); srv.kill(); }
  console.log(`${ok} ✅ · ${bad} ❌`); process.exit(bad ? 1 : 0);
})();
