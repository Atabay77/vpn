// Chrome izlemesi: ana iş parçacığında hangi işler (stil, düzen, boyama, JS) — sayfa + faz. node tools/perf_trace.js servers wait
const { chromium } = require('playwright');
(async () => {
  const page0 = process.argv[2] || 'main', mode = process.argv[3] || 'wait';
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  await p.addInitScript(() => {
    window.EV = []; const F = ['🇩🇪', '🇫🇮', '🇳🇱', '🇷🇺', '🇺🇸', '🇫🇷', '🇬🇧', '🇨🇿', '🇹🇷', '🇵🇱'];
    const L = []; for (let i = 0; i < 150; i++) L.push({ key: 'k' + i, flag: F[i % 10], country: 'X ' + i, title: 'srv' + i, proto: 'VLESS', game: i % 17 === 0, free: i % 3 !== 0, lock: false });
    const P = {}; window.S = { st: 'off', ms: 0, left: 3600, kexp: -1, sel: '', selp: false, act: '', dn: 0, up: 0, rxT: 0, txT: 0, dl: -1, sess: 60 };
    window.bump = () => { for (let i = 0; i < 150; i++) P['k' + i] = Math.random() < .2 ? -1 : 50 + (Math.random() * 400 | 0); };
    const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify({ dev: '0123456789ab', code: 'TM-ABCDE', ver: '1.47.97', lang: 'tk', news: [], prem: true, pexp: -1, pfree: true, roles: {} }),
      servers: () => JSON.stringify({ list: L, pings: P }), mig: () => '{}', dmList: () => '[]', take: () => { const x = JSON.stringify(window.EV); window.EV = []; return x; } };
    window.NB = new Proxy(f, { get: (t, k) => t[k] || (() => '{}') });
  });
  await p.goto('http://127.0.0.1:8765/index.html'); await p.waitForTimeout(2500);
  if (page0 !== 'main') { await p.evaluate((pg) => window.C.setState({ page: pg }), page0); await p.waitForTimeout(800); }
  if (process.argv[4]) await p.addStyleTag({ content: process.argv[4] });
  await p.evaluate((m) => { if (m === 'on') { window.S.st = 'on'; window.S.ms = 120; window.S.act = 'k3'; window.S.onAt = Date.now(); } else if (m === 'wait') window.S.st = 'wait'; }, mode);
  await b.startTracing(p, { categories: ['devtools.timeline', 'disabled-by-default-devtools.timeline'] });
  const t0 = Date.now(); while (Date.now() - t0 < 5000) { await p.evaluate((m) => { if (m === 'wait') { window.bump(); window.EV.push({ k: 'srv' }); } else if (m === 'on') { window.S.dn = 1024 * (50 + Math.random() * 200); window.S.rxT += 50000; } }, mode); await p.waitForTimeout(250); }
  const tr = JSON.parse((await b.stopTracing()).toString());
  const ev = tr.traceEvents.filter((e) => e.ph === 'X' && e.dur);
  const main = {}; ev.forEach((e) => { if (e.name === 'RunTask') main[e.tid] = (main[e.tid] || 0) + e.dur; });
  const tn = tr.traceEvents.find((e) => e.ph === 'M' && e.name === 'thread_name' && e.args && e.args.name === 'CrRendererMain'); const mt = tn ? tn.tid : +Object.entries(main).sort((a, b) => b[1] - a[1])[0][0];
  const agg = {}; ev.filter((e) => e.tid === mt).forEach((e) => { agg[e.name] = (agg[e.name] || 0) + e.dur; });
  Object.entries(agg).sort((a, b) => b[1] - a[1]).slice(0, 14).forEach(([k, v]) => console.log(String(Math.round(v / 1000)).padStart(6), 'ms', k));
  const rs = {}; ev.filter((e) => e.tid !== mt).forEach((e) => { rs[e.name] = (rs[e.name] || 0) + e.dur; });
  console.log('-- diğer iş parçacıkları:'); Object.entries(rs).sort((a, b) => b[1] - a[1]).slice(0, 6).forEach(([k, v]) => console.log(String(Math.round(v / 1000)).padStart(6), 'ms', k));
  await b.close();
})();
