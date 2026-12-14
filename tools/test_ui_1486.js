// 1.48.6 UI synagy: «Birikdi» kartasy 3 sn, berkidilen düzgünler ýarym-dury penjirede (✕-e çenli), Premium wagtynda açar ýok.
// Ulanylyşy: node tools/test_ui_1486.js android/app/src/main/assets/ui /tmp/out  (Playwright; http.server özi açylýar)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const UI = process.argv[2], OUT = process.argv[3], PORT = 8772;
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
    const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(window.INFO), servers: () => JSON.stringify(window.SRV), mig: () => '{}', dmList: () => '[]',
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
  const TIP = 'başga ýurda birikýär';
  try {
    // ---------- 1) «Birikdi» kartasy: täze tekst, 3 sn soň özi gizlenýär ----------
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS });
      await p.evaluate(() => window.C.setState({ page: 'main' }));
      await p.evaluate(() => { window.S.st = 'wait'; }); await sleep(1200);
      await p.evaluate(() => { window.S.st = 'on'; window.S.act = 'p1'; window.S.onAt = Date.now(); }); await sleep(900);
      chk('on: täze tekst çykdy', await bodyHas(p, TIP), await p.evaluate(() => document.body.innerText.slice(0, 200)));
      await p.screenshot({ path: OUT + '/ui_tip3.png' });
      await sleep(3000);
      chk('3 sn soň özi gizlendi', !(await bodyHas(p, TIP)), null);
      chk('ýalňyşlyk ýok (1)', errs.length === 0, errs);
      await p.close(); }

    // ---------- 2) berkidilen düzgünler: ýarym-dury penjire, diňe ✕ ýapýar ----------
    const FULL = '📜 Global chatyň düzgünleri — gadagan: 🤬 sögünç · 🔞 ahlaksyz sözler · 📞 telefon belgisi, ID. Biri-biriňize hormat goýuň';
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS, info: { gpin: { id: 'm1', n: 'Chat düzgünleri', t: 'Gadagan: sögünç…', f: FULL } } });
      await p.evaluate(() => window.C.setState({ page: 'global' })); await sleep(800);
      await p.click('.tgpin'); await sleep(500);
      chk('📌 basyldy: penjire açyldy', await p.evaluate(() => !!document.querySelector('.pinov')), null);
      chk('penjirede doly tekst (f) we setirlere bölünen', await p.evaluate(() => { const t = document.querySelector('.pinov').innerText; return t.includes('Biri-biriňize hormat') && t.includes('• 🔞'); }), await p.evaluate(() => (document.querySelector('.pinov') || {}).innerText));
      const bg = await p.evaluate(() => getComputedStyle(document.querySelector('.pinov')).backgroundColor);
      chk('fon ýarym-dury (alpha < 1)', /rgba\(.*,\s*0?\.\d+\)/.test(bg), bg);
      await p.screenshot({ path: OUT + '/ui_pinov.png' });
      await p.mouse.click(20, 20); await sleep(400);
      chk('fona basanda ýapylmaýar', await p.evaluate(() => !!document.querySelector('.pinov')), null);
      await p.click('.pinov-x'); await sleep(400);
      chk('✕ ýapdy', !(await p.evaluate(() => !!document.querySelector('.pinov'))), null);
      chk('ýalňyşlyk ýok (2)', errs.length === 0, errs);
      await p.close(); }
    const IMG = 'data:image/svg+xml;base64,' + Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><rect width="40" height="40" fill="red"/></svg>').toString('base64');
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS, info: { gpin: { id: 'm2', n: 'Chat düzgünleri', t: 'suratda', pi: 'rimg', f: '📜 Düzgünler — suratda' } } });
      await p.evaluate(() => window.C.setState({ page: 'global' })); await sleep(800);
      await p.click('.tgpin'); await sleep(400);
      chk('suratly: surat soraldy', await p.evaluate(() => window.SENT.includes('img:g:rimg')), null);
      chk('suratly: penjire açyk, ⏳', await p.evaluate(() => !!document.querySelector('.pinov') && document.querySelector('.pinov').innerText.includes('⏳')), null);
      await p.evaluate((d) => { window.EV.push({ k: 'img', kind: 'g', id: 'rimg', d }); }, IMG); await sleep(900);
      chk('surat gelende penjirede görünýär', await p.evaluate(() => !!document.querySelector('.pinov img')), null);
      chk('zoom özi açylmady (penjire ýeterlik)', !(await p.evaluate(() => !!document.querySelector('.zoomw'))), null);
      chk('ýalňyşlyk ýok (3)', errs.length === 0, errs);
      await p.close(); }
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS, info: { gpin: { id: 'm3', n: 'Mergen', t: 'köne berkidilen' } } });
      await p.evaluate(() => window.C.setState({ page: 'global' })); await sleep(800);
      await p.click('.tgpin'); await sleep(400);
      chk('f-siz köne berkidilen: penjirede t', await p.evaluate(() => !!document.querySelector('.pinov') && document.querySelector('.pinov').innerText.includes('köne berkidilen')), null);
      chk('ýalňyşlyk ýok (4)', errs.length === 0, errs);
      await p.close(); }

    // ---------- 3) Premium wagtynda açar ----------
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS });
      await p.evaluate(() => window.C.setState({ page: 'key', keyIn: 'ABCD-EFGH-JKLM' })); await sleep(500);
      await p.evaluate(() => { window.EV.push({ k: 'key', r: 'prem' }); }); await sleep(900);
      chk('açar sahypasy: Premium düşündirişi', await bodyHas(p, 'Premium wagtynda açar ýazyp bolmaýar'), await p.evaluate(() => document.body.innerText.slice(0, 400)));
      await p.screenshot({ path: OUT + '/ui_keyprem.png' });
      chk('ýalňyşlyk ýok (5)', errs.length === 0, errs);
      await p.close(); }
  } catch (e) { bad++; console.log('❌ HARNESS: ' + (e && e.stack || e)); }
  await b.close(); srv.kill();
  console.log(ok + ' ✅ / ' + bad + ' ❌');
})();
