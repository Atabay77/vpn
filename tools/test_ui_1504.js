// 1.50.4 — «VPN barlagy»: saýt açylmaýan oýun serweri (Russiýa) «bozuk» diýilmeýär, PUBG setiri we ms-i galýar.
// Ulanylyşy: node tools/test_ui_1504.js [port]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path');
const UI = path.join(__dirname, '../android/app/src/main/assets/ui'), PORT = +process.argv[2] || 8804, DEV = '0123456789ab'; let ok = 0, bad = 0;
const chk = (n, c, x) => { if (c) ok++; else { bad++; console.log('❌ ' + n + (x !== undefined ? ' — ' + JSON.stringify(x).slice(0, 400) : '')); } }; const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const init = ([DEV, lang]) => {
  window.INFO = { dev: DEV, code: 'TM-ABCDE', ver: '1.50.4', lang, news: [], prem: true, pexp: -1, pfree: true, online: 95, inApp: 120, roles: {} };
  window.S = { st: 'on', ms: 0, left: -1, kexp: -1, sel: '', selp: true, selb: false, act: 'ru1', dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: Date.now() - 60000 }; window.EV = []; window.RUNS = [];
  window.SRV = { list: [['ru1', '🇷🇺', 'Russia', true], ['de1', '🇩🇪', 'Germany', false]].map((q) => ({ key: q[0], flag: q[1], country: q[2], title: q[2], proto: 'VLESS', free: true, game: q[3], ru: q[3] })), pings: {} }; localStorage.clear();
  const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(window.INFO), servers: () => JSON.stringify(window.SRV), mig: () => '{}', dmList: () => '[]', take: () => { const x = JSON.stringify(window.EV); window.EV = []; return x; }, img: () => '', musOn: () => false, proof: (g) => { window.RUNS.push(g); } };
  window.NB = new Proxy(f, { get: (t, k) => t[k] || (() => '{}') });
};
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' }); await sleep(700); const b = await chromium.launch();
  await Promise.all(['tk', 'ru', 'tr'].map(async (lang) => { for (const w of [390, 320]) {
    const cx = await b.newContext({ viewport: { width: w, height: 800 } }), p = await cx.newPage(), errs = [], T = lang + ' ' + w + ': '; p.on('pageerror', (e) => errs.push(String(e).slice(0, 200))); await p.addInitScript(init, [DEV, lang]); await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await p.waitForFunction(() => window.C && document.querySelector('.h2')); await sleep(900);
    const see = () => p.evaluate(() => { const q = (s) => (document.querySelector(s) || {}).textContent || '', h = document.querySelector('.lv-h'); return { cls: h.className, t: q('.lv-h .n-h2'), s: q('.lv-h .n-p'), btn: !!document.querySelector('.lv-h .n-b'), pg: q('.lv-pg'), ms: q('.lv-ms'), pb: !!document.querySelector('.lv-pb'), wide: document.documentElement.scrollWidth, cut: [...document.querySelectorAll('.lv-h *,.lv-pg *')].filter((e) => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline' && !e.closest('svg')).map((e) => e.className + ':' + e.textContent.slice(0, 40)) }; });
    let first = 1; // bir barlag: act — serwer, ev — netijeler; done — gutardy
    const go = async (act, ms, ev, done) => { await p.evaluate(([act, ms]) => { Object.assign(window.S, { act, ms, dead: false }); window.C.setState({ page: 'main', act, ms, dead: false, prf: null }); window.RUNS = []; }, [act, ms]); await sleep(60); await p.evaluate(() => window.C.setState({ page: 'live' })); await p.waitForFunction(() => window.RUNS.length > 0, null, { timeout: first ? 3000 : 350 }).catch(async () => { await p.evaluate(() => document.querySelector('.lv-f .n-b').click()); }); await sleep(100); first = 0;
      await p.evaluate(([ev, done]) => { const g = window.RUNS[window.RUNS.length - 1]; ev.concat(done ? [{ ph: 'done' }] : []).forEach((e) => window.EV.push(Object.assign({ k: 'prf', g }, e))); }, [ev, done]); await sleep(1100); return see(); };
    const no = ['yt', 'ig', 'tt', 'tg'].flatMap((s) => [{ w: 'd', s, r: -1 }, { w: 'v', s, r: -1 }]), yes = [{ w: 'v', s: 'yt', r: 300 }];
    let r = await go('ru1', 0, [{ pg: { ms: 96, l: 0, u: 1, g: 1 } }], false); chk(T + 'ms saýtlary garaşman görünýär', r.ms === '96 ms', r);
    r = await go('ru1', 0, [{ pg: { ms: 96, l: 0, u: 1, g: 1 } }].concat(no), true); chk(T + 'Russiýa: saýt ýok, oýun bar — «jogap bermeýär» diýilmeýär', /good/.test(r.cls) && !r.btn && /Russi|Росси|Rusya/.test(r.s), r); chk(T + 'Russiýa: PUBG setiri we ms galýar', r.ms === '96 ms' && !r.pb, r); chk(T + 'kesilmeýär', !r.cut.length && r.wide <= w, r);
    r = await go('ru1', 0, no.concat([{ pg: { ms: -1, l: 0, u: 0, g: 1 } }, { al: 1 }]), true); chk(T + 'nokat jogapsyz, serwer diri — PUBG serweri «geçmeýär» däl', /good/.test(r.cls) && r.ms === '—' && /PUBG serweri|сервер PUBG|PUBG sunucusu/.test(r.pg) && !r.pb, r); chk(T + 'kesilmeýär 2', !r.cut.length && r.wide <= w, r);
    r = await go('ru1', 88, no.concat([{ pg: { ms: -1, l: 0, u: 0, g: 1 } }, { al: 1 }]), true); chk(T + 'Ýewropa ölçelmedi — serweriň öz ms-i', r.ms === '88 ms', r);
    r = await go('ru1', 0, [{ pg: { ms: 120, l: 0, u: 0, g: 1 } }].concat(no), true); chk(T + 'diňe HTTP jogap berdi — «gowy» diýilmeýär', r.ms === '120 ms' && /не измерен|ölçelmedi|ölçülemedi/.test(r.pg) && !/Gowy|Хорошо|İyi/.test(r.pg) && !r.cut.length, r);
    r = await go('ru1', 0, [{ pg: { ms: 300, l: 0, u: 1, g: 1 } }].concat(yes), true); chk(T + 'PUBG serwerinde «PUBG serwerine geç» teklip edilmeýär', r.ms === '300 ms' && !r.pb, r);
    r = await go('de1', 0, no, false); chk(T + 'hiç saýt açylmady, barlag gutarmady — «işleýär» diýilmeýär', /off/.test(r.cls) && !/VPN i|VPN р|VPN ç/.test(r.t), r);
    r = await go('de1', 0, no.concat([{ pg: { ms: -1, l: 0, u: 0, g: 0 } }]), true); chk(T + 'hiç zat jogap bermeýär — başga serwer', /bad/.test(r.cls) && r.btn && !r.pg, r);
    r = await go('de1', 0, no.concat([{ al: 1 }]), true); chk(T + 'Germaniýa: diri, saýt açmaýar', /good/.test(r.cls) && r.s && !/Russi|Росси|Rusya/.test(r.s), r);
    r = await go('de1', 0, yes.concat([{ pg: { ms: 100, l: 0, u: -1, g: 0 } }]), true); chk(T + 'adaty serwer oýun geçirmeýär — düwme bar', r.pb && r.ms === '—', r);
    await p.evaluate(() => { window.S.dead = true; window.C.setState({ dead: true }); }); await sleep(300); r = await see(); chk(T + 'baglanyş ölen — gyzyl', /bad/.test(r.cls), r); chk(T + 'JS ýalňyşlyk ýok', !errs.length, errs); await cx.close(); } }));
  await b.close(); srv.kill(); console.log(ok + ' ✅ / ' + bad + ' ❌'); process.exit(bad ? 1 : 0);
})();
