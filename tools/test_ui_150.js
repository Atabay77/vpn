// 1.50.0 UI synagy: pozmak diňe hemmelerde pozulanda ekrandan aýyrýar; bildiriş ýokarda (ýazgy gutusyny / serwer setirini ýapmaýar); «hiç zat açylmasa» kartasy; ýokary ýazgy profili açýar.
// Ulanylyşy: node tools/test_ui_150.js [UI papkasy]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path');
const UI = process.argv[2] || path.join(__dirname, '../android/app/src/main/assets/ui'), PORT = 8811;
let ok = 0, bad = 0; const chk = (n, c, x) => { if (c) ok++; else bad++; console.log((c ? '✅ ' : '❌ ') + n + (c ? '' : '   → ' + JSON.stringify(x))); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)), ME = '0123456789ab', D = (i) => 'a' + String(i).padStart(11, '0');
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' }); await sleep(800);
  const b = await chromium.launch(), errs = [];
  const open = async (inf, H) => { const cx = await b.newContext({ viewport: { width: 390, height: H || 762 } }), p = await cx.newPage(); p.on('pageerror', (e) => errs.push(String(e)));
    await p.addInitScript(([ME, inf]) => {
      window.EV = []; window.CALLS = []; window.I = Object.assign({ dev: ME, code: 'TM-ABCDE', ver: '1.50.0', lang: 'tk', news: [], prem: false, online: 40, inApp: 95, roles: {}, setup: 1, fs: true }, inf);
      window.S = { st: 'off', ms: 0, left: 3600, kexp: -1, sel: '', selp: false, selb: false, act: '', dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: 0 };
      const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(window.I), servers: () => '{"list":[],"pings":{}}', mig: () => '{}', dmList: () => '[]', keyInfo: () => '{}', take: () => { const x = JSON.stringify(window.EV); window.EV = []; return x; } };
      window.NB = new Proxy(f, { get: (t, k) => t[k] || ((...a) => { window.CALLS.push([k, ...a]); return '{}'; }) });
    }, [ME, inf || {}]);
    await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await p.waitForFunction(() => window.C); await sleep(900);
    p.ev = async (...e) => { await p.evaluate((x) => { window.EV.push(...x); }, e); await sleep(700); }; p.set = async (o) => { await p.evaluate((x) => window.C.setState(x), o); await sleep(350); };
    p.row = (id) => p.evaluate((t) => { const g = [...document.querySelectorAll('.gm,.dmm')].find((e) => (e.textContent || '').includes(t)); return g ? { cls: g.className, tx: g.textContent } : null; }, id); return p; };
  try {
    const T = Math.floor(Date.now() / 1000) - 500, m = (i, d, t, x) => Object.assign({ id: 'm' + i, i: d, n: 'Adam' + i, t, time: T + i }, x || {}), L = [m(1, D(1), 'salamlar'), m(2, ME, 'menin-habarym'), m(3, D(1), 'ikinji-habar'), m(4, D(2), 'basga-adam')];
    // 1) öz habaryň
    let p = await open(); await p.set({ page: 'global' }); await p.ev({ k: 'g', list: L });
    await p.evaluate(() => { window.C.msgMenu('m2', 'g', 'menin-habarym'); window.C.maAct('del'); }); await sleep(300); await p.evaluate(() => window.C.cfYes()); await sleep(400);
    if (process.env.SHOT) await p.screenshot({ path: process.env.SHOT }); let r = await p.row('menin-habarym'), c = await p.evaluate(() => window.CALLS.filter((x) => x[0] === 'gsend2').map((x) => x[1])); chk('öz habary pozmak iberildi', c.some((x) => /"dl":"m2"/.test(x)), c);
    chk('entek pozulmadyk — ekranda solgun durýar («pozulýar…»)', r && /gdl/.test(r.cls) && /pozulýar/.test(r.tx), r);
    await p.ev({ k: 'g', list: L.concat([{ id: 'x1', i: ME, dl: 'm2', t: '', time: T + 9 }]) }); chk('hemmelerde pozuldy — ekrandan aýryldy, ýazgy çykdy', !(await p.row('menin-habarym')) && /Hemmelerde pozuldy/.test(await p.evaluate(() => (document.querySelector('.toast') || {}).textContent || '')), await p.row('menin-habarym'));
    // 2) internet ýok — 2 minutdan yzyna
    await p.evaluate(() => { const n = Date.now; window.__off = 0; Date.now = () => n() + window.__off; window.C.gSendX({ dl: 'm2' }); }); await p.close();
    // 3) gözegçi: bir habar, soň ähli habarlary
    p = await open({ roles: { [ME]: ['o', 'OWNER'] }, adm: true, admMe: { role: 'f' } }); await p.set({ page: 'global', admOn: true }); await p.ev({ k: 'g', list: L });
    const has = await p.evaluate(() => !!document.querySelector('.gtr')); chk('gözegçide pozmak düwmesi bar', has);
    await p.evaluate(() => { [...document.querySelectorAll('.gm')].find((e) => /salamlar/.test(e.textContent)).querySelector('.gtr').click(); }); await sleep(400); const gd = async (re) => { await p.evaluate((q) => { [...document.querySelectorAll('button')].filter((b) => new RegExp(q).test(b.textContent)).pop().click(); }, re); await sleep(350); };
    await gd('Diňe şu habary poz'); r = await p.row('salamlar'); chk('gözegçi pozanda hem ilki solgun', r && /gdl/.test(r.cls), r); await p.ev({ k: 'g', list: L.slice(1), del: ['m1'] }); chk('bot «del» iberdi — aýryldy', !(await p.row('salamlar')) && !!(await p.row('ikinji-habar')));
    await p.evaluate(() => { const n = Date.now; window.__off = 0; Date.now = () => n() + window.__off; }); await p.evaluate(() => { [...document.querySelectorAll('.gm')].find((e) => /ikinji-habar/.test(e.textContent)).querySelector('.gtr').click(); }); await sleep(400); await gd('Diňe şu habary poz');
    await p.evaluate(() => { window.__off = 125000; }); await p.ev({ k: 'g', list: L.slice(1) }); r = await p.row('ikinji-habar'); const ts = await p.evaluate(() => (document.querySelector('.toast') || { textContent: '', className: '' }).className + '|' + (document.querySelector('.toast') || {}).textContent);
    chk('2 minut jogap ýok — habar yzyna gelýär, «pozulmady» diýýär', r && !/gdl/.test(r.cls) && /er/.test(ts) && /Pozulmady/.test(ts), [r, ts]); await p.close();
    // 4) hususy habar
    p = await open(); await p.ev({ k: 'dm', peer: D(5), st: 'ok', full: true, list: [{ id: 'd1', f: ME, x: 'gizlin-habar', t: T }, { id: 'd2', f: D(5), x: 'jogap', t: T + 1 }] }); await p.set({ page: 'dm', dmPeer: D(5) });
    await p.evaluate((d) => { window.C._dmPush(d, { dl: 'd1' }); }, D(5)); await sleep(400); r = await p.row('gizlin-habar'); chk('hususy: iberilýänçä solgun', r && /gdl/.test(r.cls) && /pozulýar/.test(r.tx), r);
    await p.ev({ k: 'dm', peer: D(5), st: 'ok', full: true, list: [{ id: 'd1', f: ME, x: 'gizlin-habar', t: T }, { id: 'd2', f: D(5), x: 'jogap', t: T + 1 }, { id: 'd3', f: ME, dl: 'd1', t: T + 9 }] }); chk('hususy: serwere ýetdi — aýryldy', !(await p.row('gizlin-habar')) && !!(await p.row('jogap')), await p.row('gizlin-habar'));
    // 5) bildirişiň ýeri
    const over = (sel) => p.evaluate((q) => { const t = document.querySelector('.toast'), a = t && t.getBoundingClientRect(); return !t ? 'toast ýok' : q.filter((s) => { const e = document.querySelector(s); if (!e) return false; const r = e.getBoundingClientRect(); return !(r.right <= a.left || r.left >= a.right || r.bottom <= a.top || r.top >= a.bottom); }).join(); }, sel);
    const LONG = '💬 Merdan: salam dost nähili ýagdaýlar gowumy men şu gün Premium almak isleýärdim, bahasy näçe we nädip tölemeli bolar?';
    for (const [n, st, sel] of [['baş ekran', { page: 'main' }, ['.h2-bar', '.h2-cb', '.h2-hdr', '.h2-row', '.h2-chips', '.h2-lvb']], ['Global chat', { page: 'global' }, ['input', 'textarea', '.n-hd']], ['hususy chat', { page: 'dm', dmPeer: D(5) }, ['input', 'textarea', '.n-hd']], ['goldaw', { page: 'chat' }, ['input', 'textarea', '.n-hd']]]) {
      await p.set(Object.assign({ toast: '' }, st)); await p.evaluate((t) => window.C.say(t, () => {}), LONG); await sleep(420); const o = await over(sel); chk('bildiriş hiç zady ýapmaýar: ' + n, o === '', o); }
    // 6) «hiç zat açylmasa»
    await p.set({ page: 'main', toast: '' }); await p.evaluate(() => { Object.assign(window.S, { st: 'on', ms: 90, act: 'k1', onAt: Date.now() }); }); await sleep(1700); const tip = () => p.evaluate(() => (document.querySelector('.h2-tip') || {}).textContent || '');
    chk('her birikende karta çykýar', /Hiç zat açylmaýarmy/.test(await tip()), await tip()); await sleep(7600); chk('7 sekuntdan özi gidýär', !(await tip()));
    await p.evaluate(() => { Object.assign(window.S, { st: 'off', onAt: 0 }); }); await sleep(1500); await p.evaluate(() => { Object.assign(window.S, { st: 'on', onAt: Date.now() }); }); await sleep(1700); chk('ikinji gezek birikende hem çykýar', !!(await tip()));
    // 7) ýokary ýazgy → profil, nyşan → VPN barlagy
    await p.evaluate(() => document.querySelector('.h2-ttl').click()); await sleep(400); chk('ýokary ýazgy profili açýar', (await p.evaluate(() => window.C.state.page)) === 'profile'); await p.set({ page: 'main' }); await p.evaluate(() => document.querySelector('.h2-lvb').click()); await sleep(400); chk('«VPN barlagy» nyşany', (await p.evaluate(() => window.C.state.page)) === 'live');
    // 8) sesi öçürilen
    for (const [mv, re, n] of [[true, /VPN hem ýapyk/, 'mugt: VPN hem ýapyk'], [false, /^(?!.*VPN).*ýazyp bilmersiňiz/, 'Premium: diňe chat']]) { await p.evaluate((q) => { window.I.mv = q; }, mv); await p.ev({ k: 'in', m: { k: 'mute', until: Date.now() / 1000 + 3600 } }); const t = await p.evaluate(() => (document.querySelector('.toast') || {}).textContent || ''); chk('ses öçürildi — ' + n, re.test(t), t); await p.set({ toast: '' }); }
    chk('JS ýalňyşlyk ýok', !errs.length, errs.slice(0, 4));
  } catch (e) { bad++; console.log('❌ synag ýykyldy', String(e).slice(0, 400)); }
  await b.close(); srv.kill(); console.log(ok + ' ✅ · ' + bad + ' ❌'); process.exit(bad ? 1 : 0);
})();
