// 1.48.7: 🔑 düwmesi ähli ýagdaýlarda (Premium bar/ýok/♾, satyjy, eýesi, RU/TR, ID+@nik) hiç zat bilen çakyşmaýar; ýokarky bölegiň suratlary.
// Ulanylyşy: node tools/test_ui_1487.js android/app/src/main/assets/ui /tmp/out  (Playwright; http.server özi açylýar)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const UI = process.argv[2], OUT = process.argv[3], PORT = 8774;
let ok = 0, bad = 0;
const chk = (n, c, x) => { if (c) ok++; else bad++; console.log((c ? '✅ ' : '❌ ') + n + (c ? '' : '   → ' + JSON.stringify(x))); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const LIST = [
  { key: 'p1', flag: '🇩🇪', country: 'Germany', title: 'p1', proto: 'VLESS', game: false, free: false },
  { key: 'p2', flag: '🇳🇱', country: 'Netherlands', title: 'p2', proto: 'VLESS', game: false, free: false },
  { key: 'p3', flag: '🇫🇮', country: 'Finland', title: 'p3', proto: 'VLESS', game: false, free: false },
  { key: 'p4', flag: '🇫🇷', country: 'France', title: 'p4', proto: 'VLESS', game: false, free: false },
  { key: 'f1', flag: '🇹🇷', country: 'Turkey', title: 'f1', proto: 'VLESS', game: false, free: true },
  { key: 'f2', flag: '🇵🇱', country: 'Poland', title: 'f2', proto: 'VLESS', game: false, free: true },
  { key: 'f3', flag: '🇸🇪', country: 'Sweden', title: 'f3', proto: 'VLESS', game: false, free: true },
  { key: 'g1', flag: '🇷🇺', country: 'Russia', title: 'g1', proto: 'VLESS', game: true, free: false },
  { key: 'g2', flag: '🇷🇺', country: 'Russia 2', title: 'g2', proto: 'VLESS', game: true, free: false },
];
const PINGS = { p1: 120, p2: -1, p4: -1, f1: 200, f2: -1, g1: 150, g2: -1 };   // p3, f3 — ölçenmedik

async function page(b, opt) {
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  const errs = []; p.on('pageerror', (e) => errs.push(String(e)));
  await p.addInitScript((o) => {
    if (o.tags) try { localStorage.setItem('tv.tags', JSON.stringify(o.tags)); } catch (e) {}
    window.SENT = []; window.EV = [];
    window.S = { st: 'off', ms: 0, left: 3600, kexp: -1, sel: o.sel || '', selp: false, selb: false, act: '', dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: 0 };
    window.INFO = Object.assign({ dev: '0123456789ab', code: 'TM-ABCDE', ver: '1.48.6', lang: 'tk', news: [], prem: true, pexp: Date.now() + 5 * 86400000, pfree: true, roles: {} }, o.info || {});
    window.SRV = { list: o.list, pings: o.pings };
    const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(window.INFO), servers: () => JSON.stringify(window.SRV), mig: () => '{}', dmList: () => '[]', keyInfo: () => JSON.stringify(o.ki || {}),
      take: () => { const x = JSON.stringify(window.EV); window.EV = []; return x; }, send: (j) => { window.SENT.push(j); }, img: (k, id) => { window.SENT.push('img:' + k + ':' + id); } };
    window.NB = new Proxy(f, { get: (t, k) => t[k] || (() => '{}') });
  }, opt);
  await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await sleep(1500);
  return { p, errs };
}
const rows = (p) => p.evaluate(() => [...document.querySelectorAll('[data-sk]')].map((e) => e.getAttribute('data-sk') + ':' + (e.innerText.match(/(\d+ ms|n\/a|…|—)/) || [''])[0]));
const bodyHas = (p, t) => p.evaluate((x) => document.body.innerText.includes(x), t);

(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' });
  await sleep(800);
  const b = await chromium.launch();
  const D = '0123456789ab';
  const CASES = [
    ['premium_5gun', { prem: true, pexp: Date.now() + 5 * 86400000 }],
    ['premium_120gun', { prem: true, pexp: Date.now() + 120 * 86400000 }],
    ['premium_120gun_nik', { prem: true, pexp: Date.now() + 120 * 86400000, mytag: 'uzynnikady_12345678' }],
    ['free_pfree', { prem: false, pexp: 0, pfree: true }],
    ['free_pill_yok', { prem: false, pexp: 0, pfree: false }],
    ['satyjy', { prem: true, pexp: Date.now() + 30 * 86400000, roles: { [D]: ['s', 'Satyjy'] } }],
    ['eyesi', { prem: true, pexp: 0, roles: { [D]: ['o', 'Owner'] } }],
    ['ru', { prem: true, pexp: Date.now() + 9 * 86400000, lang: 'ru' }],
    ['tr_free', { prem: false, pexp: 0, pfree: true, lang: 'tr' }],
    ['id_nik', { prem: true, pexp: Date.now() + 3 * 86400000, mytag: 'uzynnikady_12345678' }],
  ];
  try {
    for (const [nm, info] of CASES) {
      const { p, errs } = await page(b, { list: LIST, pings: PINGS, info, tags: info.mytag ? { [D]: info.mytag } : null });
      await p.evaluate((l) => window.C.setState({ page: 'main', lang: l || 'tk' }), info.lang); await sleep(700);
      const R = await p.evaluate(() => {
        const k = document.querySelector('.kyb'); if (!k) return { none: true };
        const kr = k.getBoundingClientRect(), pill = document.querySelector('.ppill'), pr = pill && pill.getBoundingClientRect();
        const hits = [];
        for (const e of document.querySelectorAll('button, a, .vrow, .rkpill, .nyctl')) {
          if (e === k || e.contains(k) || k.contains(e) || (pill && (e === pill || pill.contains(e)))) continue;
          const r = e.getBoundingClientRect(); if (!r.width || !r.height || getComputedStyle(e).visibility === 'hidden') continue;
          const ov = (a, c) => a.left < c.right - 1 && c.left < a.right - 1 && a.top < c.bottom - 1 && c.top < a.bottom - 1;
          if (ov(kr, r) || (pr && ov(pr, r))) hits.push((e.className || e.tagName) + ' ' + Math.round(r.left) + ',' + Math.round(r.top) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
        }
        return { k: [Math.round(kr.left), Math.round(kr.top), Math.round(kr.width)], p: pr ? [Math.round(pr.left), Math.round(pr.right)] : null, hits, gap: pr ? Math.round(kr.left - pr.right) : null,
          mid: pr ? Math.abs((kr.top + kr.height / 2) - (pr.top + pr.height / 2)) : 0 };
      });
      chk(nm + ': 🔑 bar', !R.none, R);
      chk(nm + ': çakyşma ýok', R.hits && R.hits.length === 0, R);
      const P = await p.evaluate(() => {   // ýokarky bölegiň ähli düwmeleri biri-biri bilen
        const els = [...document.querySelectorAll('.ppill, .kyb, .pqbtn, .nyctl button, .vrow, .rkpill, button[aria-label^="ID "]')].filter((e) => { const r = e.getBoundingClientRect(); return r.width && r.height; });
        const out = [];
        for (let i = 0; i < els.length; i++) for (let j = i + 1; j < els.length; j++) {
          if (els[i].contains(els[j]) || els[j].contains(els[i])) continue;
          const a = els[i].getBoundingClientRect(), c = els[j].getBoundingClientRect();
          if (a.left < c.right - 1 && c.left < a.right - 1 && a.top < c.bottom - 1 && c.top < a.bottom - 1) out.push(els[i].className + ' × ' + els[j].className);
        }
        return out; });
      chk(nm + ': ýokarky düwmeler biri-biri bilen çakyşmaýar', P.length === 0, P);
      chk(nm + ': Premium bilen bir setirde, aralyk 10px', !R.p || (R.gap === 10 && R.mid < 1.5), R);
      chk(nm + ': ekranyň içinde', R.k && R.k[0] + R.k[2] <= 390, R);
      console.log('   ' + nm + ' ' + JSON.stringify({ k: R.k, p: R.p }));
      await p.screenshot({ path: OUT + '/top_' + nm + '.png', clip: { x: 0, y: 60, width: 390, height: 180 } });
      chk(nm + ': ýalňyşlyk ýok', errs.length === 0, errs);
      await p.close();
    }
  } catch (e) { bad++; console.log('❌ HARNESS: ' + (e && e.stack || e)); }
  await b.close(); srv.kill();
  console.log(ok + ' ✅ / ' + bad + ' ❌');
})();
