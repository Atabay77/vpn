// Arayüz akıcılık ölçümü (zayıf telefon: CPU yavaşlatma). Bağlanma: off → wait (srv olayları) → on.
// Ulanylyşy: cd android/app/src/main/assets/ui && python3 -m http.server 8765 &  node tools/perf_ui.js [cpu=6] [page=main]
const { chromium } = require('playwright');
(async () => {
  const cpu = +(process.argv[2] || 6), page0 = process.argv[3] || 'main', ab = process.argv[4] || '';   // ab: noanim / noglobe / both
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  const errs = []; p.on('pageerror', (e) => errs.push(String(e)));
  await p.addInitScript(() => {
    window.EV = []; const F = ['🇩🇪', '🇫🇮', '🇳🇱', '🇷🇺', '🇺🇸', '🇫🇷', '🇬🇧', '🇨🇿', '🇹🇷', '🇵🇱'];
    const L = []; for (let i = 0; i < 150; i++) L.push({ key: 'k' + i, flag: F[i % 10], country: 'X ' + i, title: 'srv' + i, proto: 'VLESS', game: i % 17 === 0, free: i % 3 !== 0, lock: false });
    const P = {}; window.S = { st: 'off', ms: 0, left: 3600, kexp: -1, sel: '', selp: false, act: '', dn: 0, up: 0, rxT: 0, txT: 0, dl: -1, sess: 60 };
    window.bump = () => { for (let i = 0; i < 150; i++) P['k' + i] = Math.random() < .2 ? -1 : 50 + (Math.random() * 400 | 0); };
    const bw = () => { const d = +(window.NBD || 0); const t = performance.now(); while (performance.now() - t < d); };
    const f = { state: () => { bw(); return JSON.stringify(window.S); }, info: () => JSON.stringify({ dev: '0123456789ab', code: 'TM-ABCDE', ver: '1.47.97', lang: 'tk', news: [], prem: true, pexp: -1, pfree: true, roles: {} }),
      servers: () => { bw(); return JSON.stringify({ list: L, pings: P }); }, mig: () => '{}', dmList: () => '[]',
      take: () => { const x = JSON.stringify(window.EV); window.EV = []; return x; } };
    window.NB = new Proxy(f, { get: (t, k) => t[k] || (() => '{}') });
  });
  await p.addInitScript((d) => { window.NBD = d; }, +(process.env.NBD || 0));
  await p.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + '/index.html'); await p.waitForTimeout(2500);
  if (/noanim|both/.test(ab)) await p.addStyleTag({ content: '*,*::before,*::after{animation:none!important}' });
  if (/lite/.test(ab)) await p.evaluate(() => { document.documentElement.classList.add('lite'); document.body.classList.add('lite'); });
  if (/noglobe|both/.test(ab)) await p.evaluate(() => { window.C.drawGlobe = () => {}; });
  if (page0 !== 'main') { await p.evaluate((pg) => window.C.setState({ page: pg }), page0); await p.waitForTimeout(800); }
  const cdp = await p.context().newCDPSession(p); await cdp.send('Emulation.setCPUThrottlingRate', { rate: cpu });
  await p.evaluate(() => {
    window.LT = []; new PerformanceObserver((l) => l.getEntries().forEach((e) => window.LT.push(Math.round(e.duration)))).observe({ entryTypes: ['longtask'] });
    window.FR = []; let last = performance.now(); const tick = (t) => { window.FR.push(t - last); last = t; if (window.FRon) requestAnimationFrame(tick); }; window.FRon = true; requestAnimationFrame(tick);
  });
  const phase = async (name, ms, fn) => {
    await p.evaluate(() => { window.LT = []; window.FR = []; });
    const t0 = Date.now(); while (Date.now() - t0 < ms) { if (fn) await p.evaluate(fn); await p.waitForTimeout(250); }
    const r = await p.evaluate(() => { const f = window.FR.filter((x) => x < 5000); const jank = f.filter((x) => x > 50).length; f.sort((a, b) => a - b);
      return { frames: f.length, fps: Math.round(f.length / (f.reduce((a, b) => a + b, 0) / 1000)), p95: Math.round(f[Math.floor(f.length * .95)] || 0), max: Math.round(f[f.length - 1] || 0), jank50: jank, longtasks: window.LT.length, ltSum: window.LT.reduce((a, b) => a + b, 0) }; });
    console.log(name.padEnd(22), JSON.stringify(r));
  };
  await phase('boş (off)', 3000);
  await p.evaluate(() => { window.S.st = 'wait'; });
  await phase('bağlanıyor (srv)', 5000, () => { window.bump(); window.EV.push({ k: 'srv' }); });
  await p.evaluate(() => { window.S.st = 'on'; window.S.ms = 120; window.S.act = 'k3'; window.S.onAt = Date.now(); });
  await phase('bağlı (sayaç)', 5000, () => { window.S.dn = 1024 * (50 + Math.random() * 200); window.S.rxT += 50000; window.S.txT += 5000; });
  if (/settle/.test(ab)) { await p.waitForFunction(() => window.C && window.C.aim === null && window.C.cv, null, { timeout: 20000 }).catch(() => console.log('aim bitmedi')); await phase('bağlı, küre durdu', 5000, () => { window.S.dn = 1024 * (50 + Math.random() * 200); window.S.rxT += 50000; window.S.txT += 5000; }); }
  console.log('hatalar:', errs.slice(0, 3));
  await b.close();
})();
