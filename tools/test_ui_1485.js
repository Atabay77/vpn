// 1.48.5 UI synagy: «Birikdi» kartasy, n/a gizlemek (Free / Premium / PUBG), berkidilen düzgünleriň suraty.
// Ulanylyşy: node tools/test_ui_1485.js android/app/src/main/assets/ui /tmp/out  (Playwright; http.server özi açylýar)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const UI = process.argv[2], OUT = process.argv[3], PORT = 8771;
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
    window.INFO = Object.assign({ dev: '0123456789ab', code: 'TM-ABCDE', ver: '1.48.5', lang: 'tk', news: [], prem: true, pexp: Date.now() + 5 * 86400000, pfree: true, roles: {} }, o.info || {});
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
  try {
    // ---------- 1) Premium ulanyjy: sanawda diňe ms ----------
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS, sel: 'p4' });
      await p.evaluate(() => window.C.setState({ page: 'servers', svTab: 'prem' })); await sleep(500);
      let r = await rows(p); console.log('   prem:', r.join(' '));
      chk('Premium: p1 (120 ms) görünýär', r.some((x) => x.startsWith('p1:')), r);
      chk('Premium: p2 (n/a) gizlin', !r.some((x) => x.startsWith('p2:')), r);
      chk('Premium: p3 (ölçenmedik) gizlin', !r.some((x) => x.startsWith('p3:')), r);
      chk('Premium: p4 saýlanan (n/a) görünýär', r.some((x) => x.startsWith('p4:')), r);
      await p.screenshot({ path: OUT + '/ui_prem.png' });
      await p.evaluate(() => window.C.setState({ svTab: 'free' })); await sleep(400);
      r = await rows(p); console.log('   free:', r.join(' '));
      chk('Free: f1 (200 ms) görünýär', r.some((x) => x.startsWith('f1:')), r);
      chk('Free: f2 (n/a), f3 (ölçenmedik) gizlin', !r.some((x) => /^f[23]:/.test(x)), r);
      await p.evaluate(() => window.C.setState({ svTab: 'pubg' })); await sleep(400);
      r = await rows(p); console.log('   pubg:', r.join(' '));
      chk('PUBG: g1 görünýär, g2 (n/a) gizlin', r.some((x) => x.startsWith('g1:')) && !r.some((x) => x.startsWith('g2:')), r);
      // ms gelende özi görünýär (srv wakasy)
      await p.evaluate(() => { window.SRV.pings = Object.assign({}, window.SRV.pings, { g2: 90, f3: 300 }); window.EV.push({ k: 'srv', manual: true }); }); await sleep(900);
      r = await rows(p);
      chk('PUBG: g2 ms berende özi peýda boldy', r.some((x) => x.startsWith('g2:')), r);
      await p.evaluate(() => window.C.setState({ svTab: 'free' })); await sleep(400);
      r = await rows(p);
      chk('Free: f3 ms berende özi peýda boldy', r.some((x) => x.startsWith('f3:')), r);
      chk('ýalňyşlyk ýok (1)', errs.length === 0, errs);
      await p.close(); }

    // ---------- 2) hemmesi n/a → «Kodlar barlanýar» ; kod asla ýok → öňki ýazgy ----------
    { const allNa = {}; LIST.forEach((s) => { allNa[s.key] = -1; });
      const { p, errs } = await page(b, { list: LIST, pings: allNa });
      await p.evaluate(() => window.C.setState({ page: 'servers', svTab: 'free' })); await sleep(500);
      chk('hemmesi n/a: sanaw boş', (await rows(p)).length === 0, await rows(p));
      chk('hemmesi n/a: «Kodlar barlanýar…» ýazgysy', await bodyHas(p, 'Kodlar barlanýar'), null);
      await p.evaluate(() => window.C.setState({ svTab: 'pubg' })); await sleep(400);
      chk('PUBG hemmesi n/a: «barlanýar» ýok (öz belligi bar)', !(await bodyHas(p, 'Kodlar barlanýar')), null);
      await p.screenshot({ path: OUT + '/ui_allna.png' });
      chk('ýalňyşlyk ýok (2)', errs.length === 0, errs);
      await p.close(); }
    { const { p, errs } = await page(b, { list: LIST.filter((s) => !s.game), pings: PINGS });
      await p.evaluate(() => window.C.setState({ page: 'servers', svTab: 'pubg' })); await sleep(500);
      chk('PUBG kody asla ýok: «barlanýar» ýazgysy ýok', !(await bodyHas(p, 'Kodlar barlanýar')), null);
      chk('ýalňyşlyk ýok (3)', errs.length === 0, errs);
      await p.close(); }

    // ---------- 3) Premium-syz: gulply setirler görünýär ----------
    { const lk = LIST.map((s) => Object.assign({}, s, { lock: !s.free }));
      const { p, errs } = await page(b, { list: lk, pings: PINGS, info: { prem: false } });
      await p.evaluate(() => window.C.setState({ page: 'servers', svTab: 'prem' })); await sleep(500);
      const r = await rows(p); console.log('   gulply prem:', r.join(' '));
      chk('Premium-syz: 🔒 setirler gizlenmeýär (p2, p3 hem)', ['p1', 'p2', 'p3', 'p4'].every((k) => r.some((x) => x.startsWith(k + ':'))), r);
      chk('ýalňyşlyk ýok (4)', errs.length === 0, errs);
      await p.close(); }

    // ---------- 4) «Birikdi» kartasy ----------
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS });
      await p.evaluate(() => window.C.setState({ page: 'main' }));
      await p.evaluate(() => { window.S.st = 'wait'; }); await sleep(1500);
      chk('wait: karta ýok', !(await bodyHas(p, 'Eger hiç zat açylmasa')), null);
      await p.evaluate(() => { window.S.st = 'on'; window.S.act = 'p1'; window.S.onAt = Date.now(); }); await sleep(1500);
      chk('on: karta çykdy', await bodyHas(p, 'Eger hiç zat açylmasa'), null);
      chk('on: «Birikdi» sözbaşy', await bodyHas(p, 'Birikdi'), null);
      await p.screenshot({ path: OUT + '/ui_tip.png' });
      await p.evaluate(() => { const b = [...document.querySelectorAll('button')].find((x) => x.closest('[role=status]') && x.textContent.trim() === '✕' && x.closest('[role=status]').innerText.includes('Birikdi')); b.click(); }); await sleep(500);
      chk('✕: karta ýapyldy', !(await bodyHas(p, 'Eger hiç zat açylmasa')), null);
      // täzeden: off → wait → on, 15 sn soň özi gizlenýär
      await p.evaluate(() => { window.S.st = 'off'; }); await sleep(1200);
      await p.evaluate(() => { window.S.st = 'wait'; }); await sleep(1200);
      await p.evaluate(() => { window.S.st = 'on'; window.S.onAt = Date.now(); }); await sleep(1500);
      chk('ikinji birikme: karta ýene çykdy', await bodyHas(p, 'Eger hiç zat açylmasa'), null);
      await sleep(15500);
      chk('15 sn soň karta özi gizlendi', !(await bodyHas(p, 'Eger hiç zat açylmasa')), null);
      // off → on (wait-siz, mysal: programma açylanda eýýäm bagly) — karta çykmaly däl
      chk('ýalňyşlyk ýok (5)', errs.length === 0, errs);
      await p.close(); }
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS });
      await p.evaluate(() => { window.S.st = 'on'; window.S.act = 'p1'; window.S.onAt = Date.now() - 600000; }); await sleep(1500);
      chk('programma açylanda eýýäm bagly: karta ýok', !(await bodyHas(p, 'Eger hiç zat açylmasa')), null);
      chk('ýalňyşlyk ýok (6)', errs.length === 0, errs);
      await p.close(); }

    // ---------- 5) berkidilen düzgünler ----------
    const PIN = { id: 'm-old-1', n: 'Mergen', t: '📜 Global chatyň düzgünleri — suratda', pi: 'rulesimg1' };
    const IMG = 'data:image/svg+xml;base64,' + Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><rect width="40" height="40" fill="red"/></svg>').toString('base64');
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS, info: { gpin: PIN } });
      await p.evaluate(() => window.C.setState({ page: 'global' })); await sleep(800);
      chk('📌 bant görünýär', await p.evaluate(() => !!document.querySelector('.tgpin')), null);
      await p.click('.tgpin'); await sleep(400);
      chk('📌 basyldy: surat soraldy (NB.img g rulesimg1)', await p.evaluate(() => window.SENT.includes('img:g:rulesimg1')), await p.evaluate(() => window.SENT.filter((x) => typeof x === 'string' && x.startsWith('img:'))));
      chk('📌 basyldy: «köne — ekranda ýok» ýazgysy ÝOK', !(await bodyHas(p, 'köne')), null);
      await p.evaluate((d) => { window.EV.push({ k: 'img', kind: 'g', id: 'rulesimg1', d }); }, IMG); await sleep(900);
      chk('surat gelende özi açyldy (zoom)', await p.evaluate(() => !!document.querySelector('.zoomw .zoomi')), null);
      await p.screenshot({ path: OUT + '/ui_pin_zoom.png' });
      await p.click('.zoomw'); await sleep(400);
      await p.click('.tgpin'); await sleep(400);
      chk('ikinji basyş: suraty derrew açýar (önbellek)', await p.evaluate(() => !!document.querySelector('.zoomw .zoomi')), null);
      chk('ýalňyşlyk ýok (7)', errs.length === 0, errs);
      await p.close(); }
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS, info: { gpin: Object.assign({}, PIN, { pi: 'rulesimg2' }) } });
      await p.evaluate(() => window.C.setState({ page: 'global' })); await sleep(800);
      await p.click('.tgpin'); await sleep(15800);
      chk('surat gelmedi: 15 sn soň düşündiriş', await bodyHas(p, 'Surat ýüklenmedi'), await p.evaluate(() => document.body.innerText.slice(0, 300)));
      await p.evaluate((d) => { window.EV.push({ k: 'img', kind: 'g', id: 'rulesimg2', d }); }, IMG); await sleep(900);
      chk('gijä galan surat özi açylmaýar (garaşmak gutardy)', !(await p.evaluate(() => !!document.querySelector('.zoomw .zoomi'))), null);
      chk('ýalňyşlyk ýok (8)', errs.length === 0, errs);
      await p.close(); }
    { const { p, errs } = await page(b, { list: LIST, pings: PINGS, info: { gpin: { id: 'm-old-2', n: 'Mergen', t: 'köne berkidilen' } } });
      await p.evaluate(() => window.C.setState({ page: 'global' })); await sleep(800);
      await p.click('.tgpin'); await sleep(500);
      chk('pi-siz berkidilen: öňki ýaly (habara geçiş / «köne»)', await bodyHas(p, 'köne'), null);
      chk('ýalňyşlyk ýok (9)', errs.length === 0, errs);
      await p.close(); }
  } catch (e) { bad++; console.log('❌ HARNESS: ' + (e && e.stack || e)); }
  await b.close(); srv.kill();
  console.log(ok + ' ✅ / ' + bad + ' ❌');
})();
