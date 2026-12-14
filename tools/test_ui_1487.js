// 1.48.7 UI synagy: ana menýuda 🔑 (açarlarym penjiresi), düzgünleriň suraty programmada, Premium açar bilen alynmaýar (pprof).
// Ulanylyşy: node tools/test_ui_1487.js android/app/src/main/assets/ui /tmp/out  (Playwright; http.server özi açylýar)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const UI = process.argv[2], OUT = process.argv[3], PORT = 8773;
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
  try {
    const now = Math.floor(Date.now() / 1000);
    const KI = { k: 'PREM-AAAA-BBBB', st: 'ok', exp: now + 5 * 86400, prem: true, hist: [
      { k: 'PREM-AAAA-BBBB', t: now - 100, st: 'ok', cur: true, prem: true, pz: false, exp: now + 5 * 86400 },
      { k: 'GIFT-CCCC-DDDD', t: now - 5000, st: 'ok', cur: false, prem: false, pz: true, exp: now + 7 * 86400 },
      { k: 'OLDK-EEEE-FFFF', t: now - 90000, st: 'bad', cur: false, prem: false, pz: false, exp: now - 100 } ] };
    // ---------- 1) ana menýu: 🔑 Premium-yň sagynda, basanda penjire ----------
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS, ki: KI });
      await p.evaluate(() => window.C.setState({ page: 'main' })); await sleep(700);
      const g = await p.evaluate(() => { const a = document.querySelector('.ppill'), k = document.querySelector('.kyb'), i = [...document.querySelectorAll('button')].find((x) => x.innerText.includes('🪪'));
        const r = (e) => e && e.getBoundingClientRect(); return { a: r(a), k: r(k), i: r(i) }; });
      chk('🔑 düwme bar', !!g.k, g);
      chk('🔑 Premium-yň sagynda, şol setirde', g.a && g.k && g.k.left >= g.a.right && Math.abs((g.k.top + g.k.height / 2) - (g.a.top + g.a.height / 2)) < 4, g);
      chk('🔑 tegelek', await p.evaluate(() => getComputedStyle(document.querySelector('.kyb')).borderRadius === '18px'), null);
      chk('ID düwmesi bilen çakyşmaýar', !g.i || g.k.right <= g.i.left || g.k.bottom <= g.i.top || g.k.top >= g.i.bottom, g);
      await p.screenshot({ path: OUT + '/ui_keybtn.png' });
      await p.click('.kyb'); await sleep(500);
      const t = await p.evaluate(() => (document.querySelector('.pinov') || {}).innerText || '');
      chk('penjire: Premium açar däl — kody ýok, «satyjy açdy»', !t.includes('PREM-AAAA-BBBB') && t.includes('👑 Premium') && t.includes('satyjy açdy') && t.includes('Häzir işleýär'), t);
      chk('Premium setirinde 📋 ýok, sowgat setirinde bar', await p.evaluate(() => { const r = [...document.querySelectorAll('.kyrow')]; return r.length === 2 && !r[0].querySelector('button') && !!r[1].querySelector('button'); }), null);
      chk('penjire: duran açar «Premium gutaranda»', t.includes('GIFT-CCCC-DDDD') && t.includes('Premium gutaranda özi dowam eder'), t);
      chk('penjire: möhleti geçen görkezilmeýär', !t.includes('OLDK-EEEE-FFFF'), t);
      await p.screenshot({ path: OUT + '/ui_keyov.png' });
      await p.mouse.click(20, 20); await sleep(300);
      chk('fona basanda ýapylmaýar', await p.evaluate(() => !!document.querySelector('.pinov')), null);
      await p.click('.pinov-x'); await sleep(300);
      chk('✕ ýapdy', !(await p.evaluate(() => !!document.querySelector('.pinov'))), null);
      chk('ýalňyşlyk ýok (1)', errs.length === 0, errs);
      await p.close(); }
    // ---------- 2) açarsyz: düşündiriş ----------
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS, info: { prem: false, pexp: 0 } });
      await p.evaluate(() => window.C.setState({ page: 'main' })); await sleep(500);
      await p.click('.kyb'); await sleep(400);
      chk('açarsyz: 7 gün düşündirişi', await p.evaluate(() => (document.querySelector('.pinov') || {}).innerText.includes('7 gün yzly-yzyna')), null);
      chk('ýalňyşlyk ýok (2)', errs.length === 0, errs);
      await p.close(); }
    // ---------- 3) düzgünler: bot pi goýmasa hem surat (programmadaky) ----------
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS, info: { gpin: { id: 'm1', n: 'Chat düzgünleri', t: 'Gadagan: sögünç, ahlaksyz söz, TM-kod, VPN kod/link, telefon/ID, satuw, spam — ses öçürilýär' } } });
      await p.evaluate(() => window.C.setState({ page: 'global' })); await sleep(800);
      await p.click('.tgpin'); await sleep(900);
      const im = await p.evaluate(() => { const i = document.querySelector('.pinov img'); return i ? { src: i.getAttribute('src'), w: i.naturalWidth } : null; });
      chk('pi-siz köne berkidilen: programmadaky surat görünýär', im && im.src === 'img/rules.webp' && im.w > 500, im);
      chk('⏳ ýok', !(await p.evaluate(() => document.querySelector('.pinov').innerText.includes('⏳'))), null);
      await p.screenshot({ path: OUT + '/ui_rulesimg.png' });
      chk('ýalňyşlyk ýok (3)', errs.length === 0, errs);
      await p.close(); }
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS, info: { gpin: { id: 'm3', n: 'Mergen', t: 'başga berkidilen' } } });
      await p.evaluate(() => window.C.setState({ page: 'global' })); await sleep(800);
      await p.click('.tgpin'); await sleep(400);
      chk('başga berkidilen: surat ýok, tekst bar', await p.evaluate(() => !document.querySelector('.pinov img') && document.querySelector('.pinov').innerText.includes('başga berkidilen')), null);
      chk('ýalňyşlyk ýok (4)', errs.length === 0, errs);
      await p.close(); }
    // ---------- 4) Premium açar ýazylanda ----------
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS, info: { prem: false, pexp: 0 } });
      await p.evaluate(() => window.C.setState({ page: 'key', keyIn: 'ABCD-EFGH-JKLM' })); await sleep(500);
      await p.evaluate(() => { window.EV.push({ k: 'key', r: 'pprof' }); }); await sleep(900);
      chk('Premium açar: «diňe satyjy profiliňizden»', await bodyHas(p, 'Premium açar bilen alynmaýar'), await p.evaluate(() => document.body.innerText.slice(0, 400)));
      chk('ýalňyşlyk ýok (5)', errs.length === 0, errs);
      await p.close(); }
  } catch (e) { bad++; console.log('❌ HARNESS: ' + (e && e.stack || e)); }
  await b.close(); srv.kill();
  console.log(ok + ' ✅ / ' + bad + ' ❌');
})();
