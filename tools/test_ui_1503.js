// 1.50.3 — baş ekranda VPN ulanýanlaryň sany we «ID - at»; Serwerler / Premium aljaklar — süýşýän saýlaw (.n-th).
// Ulanylyşy: node tools/test_ui_1503.js [port]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path');
const UI = path.join(__dirname, '../android/app/src/main/assets/ui'), PORT = +process.argv[2] || 8803, DEV = '0123456789ab'; let ok = 0, bad = 0;
const chk = (n, c, x) => { if (c) ok++; else { bad++; console.log('❌ ' + n + (x !== undefined ? ' — ' + JSON.stringify(x).slice(0, 300) : '')); } }; const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const init = ([DEV, lang, over]) => {
  window.INFO = Object.assign({ dev: DEV, code: 'TM-ABCDE', ver: '1.50.3', lang, news: [], prem: true, pexp: -1, pfree: true, online: 1248, inApp: 2316, roles: { [DEV]: ['o', 'Owner'] } }, over);
  window.S = { st: 'off', ms: 0, left: -1, kexp: -1, sel: '', selp: true, selb: false, act: '', dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: 0 }; window.CALLS = [];
  window.SRV = { list: [['de1', '🇩🇪', 'Germany'], ['tr1', '🇹🇷', 'Turkey']].map((q) => ({ key: q[0], flag: q[1], country: q[2], title: q[2], proto: 'VLESS', free: true, game: false })), pings: { de1: 82, tr1: 95 } }; localStorage.clear();
  const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(window.INFO), servers: () => JSON.stringify(window.SRV), mig: () => '{}', dmList: () => '[]', take: () => '[]', img: () => '', musOn: () => false };
  window.NB = new Proxy(f, { get: (t, k) => t[k] || ((...a) => { window.CALLS.push(k); return '{}'; }) });
};
const thumb = (sel) => { const g = document.querySelector(sel), t = g.querySelector('.n-th').getBoundingClientRect(), a = [...g.querySelectorAll('button')].find((b) => /\bon\b|chip-on/.test(b.className)), b = a.getBoundingClientRect(); return { d: Math.max(Math.abs(t.left - b.left), Math.abs(t.width - b.width)), l: t.left, op: getComputedStyle(g.querySelector('.n-th')).opacity, bg: getComputedStyle(a).backgroundImage + getComputedStyle(a).backgroundColor, sh: /n-s[az]/.test(g.querySelector('.n-th').className) }; };
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' }); await sleep(700); const b = await chromium.launch();
  const open = async (lang, over, w) => { const cx = await b.newContext({ viewport: { width: w || 390, height: 760 } }), p = await cx.newPage(); p.errs = []; p.on('pageerror', (e) => p.errs.push(String(e).slice(0, 200))); await p.addInitScript(init, [DEV, lang, over || {}]); await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await p.waitForFunction(() => window.C && document.querySelector('.h2')); await sleep(900); p.st = (x) => p.evaluate((q) => window.C.setState(q), x); return p; };
  await Promise.all(['tk', 'ru', 'tr'].map(async (lang) => {
    for (const w of [390, 320]) { const p = await open(lang, {}, w), T = lang + ' ' + w + ': ';
      const h = await p.evaluate(() => ({ vn: document.querySelector('.h2-vn').textContent, sub: document.querySelector('.h2-sub').textContent.replace(/\s+/g, ' ').trim(), cut: [...document.querySelectorAll('.h2-vn,.h2-vn *,.h2-sb,.h2-pgt b')].filter((e) => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline').map((e) => e.className), wide: document.documentElement.scrollWidth, row: document.querySelector('.h2-seg').offsetHeight }));
      chk(T + 'san diňe VPN-i açyklar (içindäkiler däl)', h.vn.startsWith('1 248') && !/2 ?316/.test(h.vn), h); chk(T + 'ID - at', /^TM-ABCDE ?- ?\S/.test(h.sub), h.sub); chk(T + 'kesilmeýär', !h.cut.length && h.wide <= w, h); chk(T + 'düwmeler kiçi', h.row === 36, h.row);
      await p.st({ page: 'servers' }); await sleep(700); let a = await p.evaluate(thumb, '.n-sg.sl'); chk(T + 'serwerler: süýşýän reňk saýlananyň aşagynda', a.d < 1.5 && a.op === '1', a); chk(T + 'ilkinji açylanda ýalpyldama ýok', !a.sh, a); chk(T + 'düwmäniň öz reňki ýok', /^nonergba\(0, 0, 0, 0\)$/.test(a.bg), a.bg);
      const n = await p.evaluate(() => document.querySelectorAll('.n-sg.sl button').length); let mid = 0;
      for (let i = 0; i < n; i++) { const l0 = (await p.evaluate(thumb, '.n-sg.sl')).l; await p.evaluate((k) => document.querySelectorAll('.n-sg.sl button')[k].click(), i); await sleep(170); const m = await p.evaluate(thumb, '.n-sg.sl'); await sleep(650); a = await p.evaluate(thumb, '.n-sg.sl'); chk(T + 'bölüm ' + i + ' — ýerinde', a.d < 1.5, a); if (Math.abs(a.l - l0) > 5 && Math.abs(m.l - l0) > 1 && Math.abs(m.l - a.l) > 1) { mid++; chk(T + 'ýalpyldama bir gezek', m.sh, m); } }
      chk(T + 'süýşüp geçýär (birden däl)', mid > 0, mid);
      await p.st({ page: 'main', rq: true, rqTab: 'req' }); await sleep(700); for (let i = 0; i < 2; i++) { await p.evaluate((k) => document.querySelectorAll('.n-sga.sl button')[k].click(), i); await sleep(800); a = await p.evaluate(thumb, '.n-sga.sl'); chk(T + 'aljaklar ' + i, a.d < 1.5 && a.op === '1', a); }
      await p.setViewportSize({ width: w + 40, height: 760 }); await sleep(800); a = await p.evaluate(thumb, '.n-sga.sl'); chk(T + 'ekran giňelende hem ýerinde', a.d < 1.5, a); chk(T + 'ýalňyşlyk ýok', !p.errs.length, p.errs); await p.context().close(); }
  }));
  const z = await open('tk', { online: 0, code: '' }); const q = await z.evaluate(() => ({ vn: !!document.querySelector('.h2-vn'), id: !!document.querySelector('.h2-idt') })); chk('san 0 / ID ýok — boş bellik görkezilmeýär', !q.vn && !q.id, q);
  await b.close(); srv.kill(); console.log(ok + ' ✅ / ' + bad + ' ❌'); process.exit(bad ? 1 : 0);
})();
