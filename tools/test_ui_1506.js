// 1.50.6 UI synagy: «Serwerler» sahypasynda bagly serweriň gutusy — ýaşyl, sanawyň başynda, «Bagly»; öçük bolsa hiç zat bellenmeýär; jogap bermese gyzyl.
// Ulanylyşy: node tools/test_ui_1506.js [port] [surat papkasy]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path');
const UI = path.join(__dirname, '../android/app/src/main/assets/ui'), PORT = +process.argv[2] || 8866, OUT = process.argv[3];
let ok = 0, bad = 0; const chk = (n, c, x) => { if (c) ok++; else bad++; if (!c) console.log('❌ ' + n + '   → ' + JSON.stringify(x)); };
const init = ([lang, prem]) => {
  localStorage.setItem('tv.lang', JSON.stringify(lang));
  const F = [['🇩🇪', 'Germany'], ['🇳🇱', 'Netherlands'], ['🇹🇷', 'Turkey'], ['🇬🇧', 'United Kingdom'], ['🇷🇺', 'Russia'], ['🇷🇺', 'Russia'], ['🇩🇪', 'Germany']];
  const list = F.map((f, i) => ({ key: f[0] + '|1.1.1.' + i + ':443', flag: f[0], country: f[1], title: 'Türkmen VPN ' + (i + 1), proto: 'VLESS', game: i === 4 || i === 5, ru: i === 4 || i === 5, free: i < 3 || i === 6, lock: !prem && i > 2 && i < 6, both: i < 2 }));
  const pings = {}; list.forEach((x, i) => { pings[x.key] = [82, 140, 260, 210, 74, 96, -1][i]; }); window.SRV = { list, pings }; window.EV = [{ k: 'srv', ok: true }];
  const I = { dev: '0123456789ab', code: 'TM-ABCDE', ver: '1.50.6', lang, news: [], prem, pfree: true, pexp: 0, online: 40, inApp: 95, roles: {}, setup: 1, fs: true, premOn: true };
  window.S = { st: 'off', ms: 0, left: prem ? -1 : 2846, kexp: -1, sel: '', selp: prem, selb: false, act: '', dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: 0, dead: false };
  const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(I), servers: () => JSON.stringify(window.SRV), mig: () => '{}', dmList: () => '[]', keyInfo: () => '{}', take: () => { const x = JSON.stringify(window.EV); window.EV = []; return x; } };
  window.NB = new Proxy(f, { get: (t, k) => t[k] || (() => '{}') });
};
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 700));
  const b = await chromium.launch(), errs = [];
  await Promise.all(['tk', 'ru', 'tr'].map(async (l) => { for (const w of [390, 360, 320]) {
    const T = l + ' ' + w + ': ', cx = await b.newContext({ viewport: { width: w, height: 780 }, deviceScaleFactor: 2 }), p = await cx.newPage(); p.on('pageerror', (e) => errs.push(String(e)));
    await p.addInitScript(init, [l, true]); await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await p.waitForFunction(() => window.C && document.querySelector('#app').children.length);
    const go = async (st, tab, sv) => { await p.evaluate(([st, tab, sv]) => { Object.assign(window.S, st); if (sv) window.EV.push({ k: 'srv', ok: true }); window.C.setState({ page: 'servers', svTab: tab, toast: '' }); }, [st, tab, sv]); await p.waitForTimeout(1300);
      return p.evaluate(() => { const rows = [...document.querySelectorAll('.sv-r')], on = rows.filter((x) => x.classList.contains('sv-on')), e = on[0], q = (s) => e && e.querySelector(s), nm = q('.sv-nm b'), rc = e && e.getBoundingClientRect();
        return { n: rows.length, on: on.length, id: e && e.dataset.sk, first: rows[0] === e, bad: !!e && e.classList.contains('sv-bd'), pill: (q('.sv-cp') || {}).textContent || '', pills: document.querySelectorAll('.sv-cp').length, cut: !!nm && nm.scrollWidth > nm.clientWidth + 1, out: !!e && (rc.right > innerWidth || [...e.querySelectorAll('.pill,.sv-ms,.sv-tg')].some((x) => x.getBoundingClientRect().right > rc.right)), top: (document.querySelector('.n-now small') || {}).textContent, card: document.querySelector('.n-now').parentNode.className, rest: rows.filter((x) => x !== e && (!e || x.parentNode === e.parentNode)).map((x) => parseInt(x.querySelector('.sv-ms span').textContent, 10)) }; }); };
    const K = await p.evaluate(() => window.SRV.list.map((x) => x.key)), W = { tk: 'Bagly', ru: 'Вкл', tr: 'Bağlı' }[l], on = (i, x) => Object.assign({ st: 'on', act: K[i], ms: 90, onAt: Date.now(), dead: false }, x);
    let r = await go({}, 'prem'); chk(T + 'öçük — hiç zat bellenmeýär', r.n > 2 && !r.on && !r.pills && !/sv-now/.test(r.card), r);
    r = await go(on(3), 'prem'); chk(T + 'Premium: bagly serwer başda, belli', r.on === 1 && r.id === K[3] && r.first && !r.bad && r.pill === W && /sv-now/.test(r.card), r); chk(T + 'at kesilmeýär, hiç zat daşyna çykmaýar', !r.cut && !r.out, r);
    chk(T + 'galanlary ms boýunça', r.rest.every((v, i, a) => !i || a[i - 1] <= v), r.rest); if (OUT) await p.screenshot({ path: OUT + '/' + l + w + '.png' });
    r = await go(on(1), 'free'); chk(T + 'Free: bagly serwer', r.on === 1 && r.id === K[1] && r.first && !r.cut && !r.out, r);
    r = await go(on(4), 'pubg'); chk(T + 'PUBG: şol bir ýurtdan diňe bagly', r.on === 1 && r.id === K[4] && !r.cut && !r.out, r);
    r = await go(on(6), 'free'); chk(T + 'n/a bolsa-da bagly serwer görünýär', r.on === 1 && r.id === K[6], r);
    r = await go(on(3), 'free'); chk(T + 'başga bölümde — ýalan bellik ýok, ýokarky guty belli', !r.on && /sv-now/.test(r.card), r);
    r = await go(on(3, { dead: true }), 'prem'); chk(T + 'jogap bermese gyzyl', r.on === 1 && r.bad && r.pill !== W && /sv-bd/.test(r.card) && !r.out, r);
    r = await go(on(0, { act: '🇫🇮|9.9.9.9:443' }), 'prem'); chk(T + 'sanawda ýok serwer — başga setir bellenmeýär', !r.on && !/sv-now/.test(r.card), r);
    const prt = async (x) => { await go(x, 'prem', true); await p.evaluate(() => window.C.setState({ page: 'main' })); await p.waitForTimeout(300); return p.evaluate(() => (document.querySelector('.h2-prt') || {}).textContent || ''); };   // 1.50.8: baş ekranda protokol
    for (const [n, q] of [['VLESS', 'VLESS'], ['Hysteria', 'Hysteria'], ['Shadowsocks', 'Shadowsocks']]) { await p.evaluate((q) => { window.SRV.list[3].proto = q; }, q); r = await prt(on(3)); chk(T + 'baş ekran: protokol ' + n, r === (l === 'ru' ? 'Протокол: ' : 'Protokol: ') + n, r); }
    r = await prt(on(0, { act: '🇫🇮|9.9.9.9:443' })); chk(T + 'sanawda ýok serwer — ýalňyş protokol ýazylmaýar', r === '', r); r = await prt({ st: 'off', act: '' }); chk(T + 'öçük — protokol ýok', r === '', r);
    r = await go({ st: 'wait', act: K[0] }, 'prem'); chk(T + 'birigýärkä «Bagly» diýmeýär', !r.on, r);
    r = await go({ st: 'off', act: '', dead: false }, 'prem'); chk(T + 'öçürilende bellik gidýär', !r.on && !/sv-now/.test(r.card), r);
    await cx.close(); } }));
  chk('JS ýalňyşlyk ýok', !errs.length, errs.slice(0, 3)); console.log(ok + ' ✅ / ' + bad + ' ❌'); await b.close(); srv.kill(); process.exit(bad ? 1 : 0);
})();
