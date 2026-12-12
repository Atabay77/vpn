// perf_ui.js ile aynı sahte köprü; belirli fazda CPU profili → en pahalı fonksiyonlar (self time).
const { chromium } = require('playwright');
(async () => {
  const page0 = process.argv[2] || 'main', mode = process.argv[3] || 'on';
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
  await p.evaluate((m) => { if (m === 'on') { window.S.st = 'on'; window.S.ms = 120; window.S.act = 'k3'; window.S.onAt = Date.now(); } else window.S.st = 'wait'; }, mode);
  const cdp = await p.context().newCDPSession(p); await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 200 }); await cdp.send('Profiler.start');
  const t0 = Date.now(); while (Date.now() - t0 < 6000) { await p.evaluate((m) => { if (m === 'on') { window.S.dn = 1024 * (50 + Math.random() * 200); window.S.rxT += 50000; } else { window.bump(); window.EV.push({ k: 'srv' }); } }, mode); await p.waitForTimeout(250); }
  const { profile } = await cdp.send('Profiler.stop');
  const self = {}; const dt = profile.timeDeltas; const byId = {}; profile.nodes.forEach((n) => byId[n.id] = n);
  const cnt = {}; profile.samples.forEach((s, i) => { cnt[s] = (cnt[s] || 0) + (dt[i] || 0); });
  let tot = 0; for (const id in cnt) { const n = byId[id]; const cf = n.callFrame; const k = (cf.functionName || '(anon)') + ' ' + cf.url.split('/').pop() + ':' + (cf.lineNumber + 1); self[k] = (self[k] || 0) + cnt[id]; if (cf.functionName !== '(idle)' && cf.functionName !== '(program)') tot += cnt[id]; }
  console.log('toplam (idle hariç) ms:', Math.round(tot / 1000));
  Object.entries(self).sort((a, b) => b[1] - a[1]).slice(0, 22).forEach(([k, v]) => console.log(String(Math.round(v / 1000)).padStart(6), k));
  await b.close();
})();
