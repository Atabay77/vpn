// 1.49.6 UI synagy: fondan gaýdyp gelende doňma ýok — suratlar aýratyn açarlarda, ýygnanan wakalar bir gezekde we bölünip işlenýär.
// Ulanylyşy: node tools/test_ui_1496.js [UI papkasy]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path');
const UI = process.argv[2] || path.join(__dirname, '../android/app/src/main/assets/ui'), PORT = 8797;
let ok = 0, bad = 0; const chk = (n, c, x) => { if (c) ok++; else bad++; console.log((c ? '✅ ' : '❌ ') + n + (c ? '' : '   → ' + JSON.stringify(x))); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)), ME = '0123456789ab', D = (i) => 'a' + String(i).padStart(11, '0');
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' }); await sleep(800);
  const b = await chromium.launch(); let errs = [];
  const cx = await b.newContext({ viewport: { width: 390, height: 844 } });
  let ctx = cx; const open = async (seed) => { const p = await ctx.newPage(); p.on('pageerror', (e) => errs.push(String(e)));
    await p.addInitScript(([ME, seed]) => {
      window.EV = []; window.CALLS = []; window.SETS = []; window.N = { srv: 0 }; window.S = { st: 'off', ms: 0, left: 3600, kexp: -1, sel: '', selp: false, selb: false, act: '', dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: 0 };
      const si = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { window.SETS.push([k, v.length]); return si.call(this, k, v); };
      if (seed && !sessionStorage.getItem('seed')) { sessionStorage.setItem('seed', '1'); Object.keys(seed).forEach((k) => localStorage.setItem(k, seed[k])); window.SETS.length = 0; }
      const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify({ dev: ME, code: 'TM-ABCDE', ver: '1.49.6', lang: 'tk', news: [], prem: false, online: 40, inApp: 95, roles: {}, setup: 1, fs: true }), servers: () => { window.N.srv++; return '{"list":[],"pings":{}}'; },
        mig: () => '{}', dmList: () => '[]', keyInfo: () => '{}', take: () => { const x = JSON.stringify(window.EV); window.EV = []; return x; } };
      window.NB = new Proxy(f, { get: (t, k) => t[k] || ((...a) => { window.CALLS.push([k, ...a]); return '{}'; }) });
    }, [ME, seed || null]);
    await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await p.waitForFunction(() => window.C); await sleep(900);
    p.ev = async (...e) => { await p.evaluate((x) => { window.EV.push(...x); }, e); await sleep(700); }; p.ls = () => p.evaluate(() => { const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k === 'tv.ph' || k.indexOf('tv.ph.') === 0) o[k] = localStorage.getItem(k); } return o; });
    p.set = async (o) => { await p.evaluate((x) => window.C.setState(x), o); await sleep(350); }; return p; };
  try {
    // hakyky JPEG-ler: kiçi (128) we uly (köne wersiýa — 60 KB)
    const mk = await b.newPage(), jpg = (z, n) => mk.evaluate(([z, n]) => { const c = document.createElement('canvas'); c.width = c.height = z; const g = c.getContext('2d'); let s = n + 1; for (let y = 0; y < z; y += 4) for (let x = 0; x < z; x += 4) { s = (s * 16807) % 2147483647; g.fillStyle = 'hsl(' + (s % 360) + ',70%,50%)'; g.fillRect(x, y, 4, 4); } return c.toDataURL('image/jpeg', 0.8); }, [z, n]);
    const sm = [], big = await jpg(420, 7); for (let i = 0; i < 6; i++) sm.push(await jpg(64, i)); console.log('   kiçi surat', sm[0].length, '· uly', big.length); chk('synag suraty hakykatdan uly', big.length > 40000, big.length);
    const now = Date.now(), old = { [D(1)]: { d: sm[0], at: now - 1000 }, [D(2)]: { d: big, at: now - 2000 }, [D(3)]: { d: '', at: now - 3000 }, [D(4)]: null, [D(5)]: { d: 5 } };
    // 1) köne ýeke ýazgy bölünýär
    let p = await open({ 'tv.ph': JSON.stringify(old) }), L = await p.ls(); chk('köne «tv.ph» bölündi we pozuldy; bozuk ýazgylar taşlandy', !('tv.ph' in L) && Object.keys(L).sort().join() === [1, 2, 3].map((i) => 'tv.ph.' + D(i)).join(), Object.keys(L));
    chk('kiçi surat üýtgemän geçdi', JSON.parse(L['tv.ph.' + D(1)]).d === sm[0]); const sh = JSON.parse(L['tv.ph.' + D(2)] || '{}').d || ''; chk('uly surat 128-lige kiçeldi', /^data:image\/jpeg/.test(sh) && sh.length < 24000 && await mk.evaluate((d) => new Promise((r) => { const i = new Image(); i.onload = () => r(i.width === 128 && i.height === 128); i.src = d; }), sh), sh.length);
    const T = Math.floor(now / 1000) - 5000, msg = (i, d, t) => ({ id: 'm' + i, i: d, n: 'Adam' + i, t, time: T + i });
    await p.set({ page: 'global' }); await p.ev({ k: 'g', list: [msg(1, D(1), 'salam'), msg(2, D(2), 'nähili')] });
    const pics = () => p.evaluate(() => [...document.querySelectorAll('img')].map((e) => e.getAttribute('src') || '').concat([...document.querySelectorAll('[style*="data:image"]')].map((e) => (e.getAttribute('style').match(/data:image[^"')]+/) || [''])[0])).filter((x) => /^data:image/.test(x)));
    let P = await pics(); chk('chatda iki adamyň suraty görünýär', P.includes(sm[0]) && P.includes(sh), P.map((x) => x.length)); if (process.env.SHOT) await p.screenshot({ path: process.env.SHOT });
    // 2) täze surat — diňe öz açary ýazylýar
    await p.evaluate(() => { window.SETS.length = 0; }); await p.ev({ k: 'ph', dev: D(6), d: sm[1], v: 1 }); let W = await p.evaluate(() => window.SETS.filter((x) => /^tv\.ph(\.|$)/.test(x[0])));
    chk('täze surat: ýeke ýazgy, diňe şol adamyňky', W.length === 1 && W[0][0] === 'tv.ph.' + D(6) && W[0][1] < sm[1].length + 60, W);
    await p.ev({ k: 'ph', dev: D(1), d: '', v: 0 }); L = await p.ls(); let q = JSON.parse(L['tv.ph.' + D(1)]); chk('surat gelmedi — köne surat galýar, 30 minutdan ýene soralýar', q.d === sm[0] && Math.abs(Date.now() - q.at - 5.5 * 3600000) < 5000, q.at);
    await p.ev({ k: 'ph', dev: D(7), d: big, v: 1 }); L = await p.ls(); q = JSON.parse(L['tv.ph.' + D(7)]); chk('uly surat gelende hem kiçeldilip ýazylýar', q.d.length < 24000 && q.d.length > 1000, q.d.length);
    await p.ev({ k: 'prof', dev: D(8), th: sm[2], n: 'Z', dm: true, part: 1 }); chk('profilden gelen surat hem ýatda', JSON.parse((await p.ls())['tv.ph.' + D(8)] || '{}').d === sm[2]);
    // 3) täzeden açylanda ýerinde
    await p.close(); p = await open(); await p.set({ page: 'global' }); await p.evaluate(() => { window.CALLS.length = 0; }); await p.ev({ k: 'g', list: [msg(1, D(6), 'salam'), msg(2, D(7), 'nähili'), msg(3, D(9), 'täze')] }); P = await pics(); const ask = await p.evaluate(() => window.CALLS.filter((c) => c[0] === 'getPhoto').map((c) => c[1]));
    chk('programma täzeden açyldy — suratlar ýatda, diňe täze adamyňky soralýar', P.includes(sm[1]) && ask.join() === D(9), [P.length, ask]);
    // 4) çäk: 200 adam; iň köneleri pozulýar
    await p.ev(...Array.from({ length: 230 }, (_, i) => ({ k: 'ph', dev: D(100 + i), d: sm[i % 6], v: 1 }))); await sleep(1500); L = await p.ls(); chk('iň köp 200 surat, iň täzeleri galýar, açarlar hem pozulýar', Object.keys(L).length === 200 && ('tv.ph.' + D(329)) in L && !(('tv.ph.' + D(6)) in L), Object.keys(L).length);
    // 4b) çäk uly suratlary kiçeldilenden soňky ululygy bilen sanaýar: köne ýatdaky 80 uly surat we ýatdaky kiçilerden artyk gelen ulylar ýitmeýär
    await p.close(); const mid = await jpg(330, 9), o80 = {}; for (let i = 0; i < 80; i++) o80[D(400 + i)] = { d: mid, at: now - i * 1000 }; console.log('   köne ýat', Math.round(JSON.stringify(o80).length / 1024), 'KB'); const cx2 = await b.newContext({ viewport: { width: 390, height: 844 } }); ctx = cx2; p = await open({ 'tv.ph': JSON.stringify(o80) }); await sleep(2500);
    L = await p.ls(); chk('köne 80 uly suratyň hemmesi galdy, hemmesi kiçeldi', Object.keys(L).length === 80 && Object.keys(L).every((k) => { const d = JSON.parse(L[k]).d; return d.length > 1000 && d.length < 24000; }), [Object.keys(L).length, Math.max(...Object.keys(L).map((k) => L[k].length))]);
    await p.ev(...Array.from({ length: 70 }, (_, i) => ({ k: 'ph', dev: D(500 + i), d: sm[i % 6], v: 1 }))); await p.ev(...Array.from({ length: 20 }, (_, i) => ({ k: 'ph', dev: D(600 + i), d: big, v: 1 }))); await sleep(2500);
    L = await p.ls(); chk('150 suratyň üstüne 20 uly surat — hiç biri pozulmady, uly görnüşi hiç wagt ýazylmaýar', Object.keys(L).length === 170 && !(await p.evaluate(() => window.SETS.some((x) => x[0].indexOf('tv.ph.') === 0 && x[1] > 24100))), Object.keys(L).length);
    // 5) fonda ýygnanan wakalar
    await p.set({ page: 'global' });
    const gl = (n) => Array.from({ length: 5 }, (_, i) => msg(i + 1, D(200 + i), 'habar' + i + '-' + n)); await sleep(1300);
    await p.evaluate(() => { window.N.srv = 0; }); const E = []; for (let i = 0; i < 23; i++) E.push({ k: 'online', n: 100 + i, in: 200 + i }, { k: 'srv' }); for (let i = 0; i < 4; i++) E.push({ k: 'g', list: gl(i), del: i < 2 ? ['m' + (i + 1)] : [] }); E.push({ k: 'online', n: 7, in: 321 });
    await p.ev(...E); const st = await p.evaluate(() => ({ n: window.N.srv, ev: window.__evs, tx: document.querySelector('#app').innerText })); chk('23 «srv» — sanaw bir gezek okalýar', st.n === 1, st.n);
    chk('soňky chat sanawy, iki gezekde pozulanlaryň ikisi hem ýok', /habar2-3/.test(st.tx) && /habar4-3/.test(st.tx) && !/habar0/.test(st.tx) && !/habar1/.test(st.tx) && !/-2\b/.test(st.tx), st.tx.slice(0, 300));
    chk('/donma üçin: sahypa, her görnüşiň sany we wagty, çyzylyş', /^global ev3 (?=.*online1:\d+)(?=.*srv1:\d+)(?=.*g1:\d+).* r\d+$/.test(st.ev), st.ev);
    await p.set({ page: 'main' }); chk('soňky onlaýn sany', /321 onlaýn/.test(await p.evaluate(() => (document.querySelector('.h2-in') || {}).textContent)));
    await sleep(1300); await p.evaluate(() => { window.N.srv = 0; }); await p.ev({ k: 'srv' }, { k: 'srv', manual: true, ok: true }, { k: 'srv' }); chk('el bilen täzelemek ýitmeýär', (await p.evaluate(() => window.N.srv)) >= 2 && !(await p.evaluate(() => window.C.state.refreshing)));
    // 6) uly partiýa bölünýär, hiç waka ýitmeýär; bir ýalňyş beýlekileri saklamaýar
    await p.evaluate(() => { window.MX = 0; let l = performance.now(); window.TK = setInterval(() => { const n = performance.now(); window.MX = Math.max(window.MX, n - l); l = n; }, 5); }); const cdp = await ctx.newCDPSession(p); await cdp.send('Emulation.setCPUThrottlingRate', { rate: 6 });
    await p.evaluate(([n, d]) => { for (let i = 0; i < n; i++) window.EV.push({ k: 'ph', dev: 'b' + String(i).padStart(11, '0'), d: d[i % 6], v: 1 }); window.EV.push({ k: 'online', n: 9, in: 555 }); }, [150, sm]); await sleep(6000); await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 }); await sleep(600);
    const r6 = await p.evaluate(() => { let n = 0; for (let i = 0; i < localStorage.length; i++) if (localStorage.key(i).indexOf('tv.ph.b') === 0) n++; clearInterval(window.TK); return { n, mx: Math.round(window.MX), t: (document.querySelector('.h2-in') || {}).textContent }; });
    chk('150 surat + 1 waka: hemmesi işlendi, ekran 400 ms-dan köp saklanmady (6 esse haýal prosessor)', r6.n === 150 && /555/.test(r6.t) && r6.mx < 400, r6);
    chk('ýalňyşlyk ýok', !errs.length, errs.slice(0, 3)); errs = []; await p.evaluate(() => { window.C.say = () => { throw new Error('synag ýalňyşy'); }; }); await p.ev({ k: 'dlsw' }, { k: 'online', n: 9, in: 777 });
    chk('bir waka ýalňyş berse — galanlary işlenýär, ýalňyşlyk gizlenmeýär', /777/.test(await p.evaluate(() => (document.querySelector('.h2-in') || {}).textContent)) && errs.length === 1 && /synag/.test(errs[0]), errs);
    await p.ev(...'online srv g ph prof dm img adm spd prf dmst gmen story diag keyok refok'.split(' ').map((k) => ({ k: 'zz' + k, dev: D(1) })), { k: 'online', n: 1, in: 2 }); const lev = await p.evaluate(() => window.__evs); chk('/donma setiri telefonyň 120 harplyk çägine sygýar (« @14999ms» bilen)', lev.length + 9 <= 120 && / r\d+$/.test(lev), [lev.length, lev]);
    // 7) ýat dolsa (kwota) — programma işlemegini dowam edýär
    await p.evaluate(() => { Storage.prototype.setItem = () => { throw new DOMException('x', 'QuotaExceededError'); }; }); errs = []; await p.ev({ k: 'ph', dev: D(900), d: sm[3], v: 1 }); await p.set({ page: 'global' }); await p.ev({ k: 'g', list: [msg(9, D(900), 'salam')] }); P = await pics();
    chk('ýat doly — surat şonda-da görünýär, ýalňyşlyk ýok', P.includes(sm[3]) && !errs.length, errs);
  } catch (e) { bad++; console.log('❌ ' + (e.stack || e)); } finally { await b.close(); srv.kill(); }
  console.log(`[${ok}, ${bad}]`); process.exit(bad ? 1 : 0);
})();
