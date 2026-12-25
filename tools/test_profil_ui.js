// 1.50.0 UI synagy: profilde onlaýn / soňky giren wagty we wersiýa (ýokarda), koddan çyzylan çarçuwalar, eýesiniň belgisi, Premium reňkleri, «Profilime kim seretdi».
// Ulanylyşy: node tools/test_profil_ui.js [UI papkasy]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path'), fs = require('fs');
const UI = process.argv[2] || path.join(__dirname, '../android/app/src/main/assets/ui'), PORT = 8813;
let ok = 0, bad = 0; const chk = (n, c, x) => { if (c) ok++; else bad++; console.log((c ? '✅ ' : '❌ ') + n + (c ? '' : '   → ' + JSON.stringify(x))); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)), ME = '0123456789ab', D = (i) => 'a' + String(i).padStart(11, '0');
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' }); await sleep(800);
  const b = await chromium.launch(), errs = [];
  const open = async (inf, ls) => { const cx = await b.newContext({ viewport: { width: 390, height: 762 } }), p = await cx.newPage(); p.on('pageerror', (e) => errs.push(String(e))); p.on('response', (r) => { if (r.status() >= 400 && !/favicon/.test(r.url())) errs.push(r.status() + ' ' + r.url()); });
    await p.addInitScript(([ME, inf, ls]) => {
      Object.keys(ls).forEach((k) => ['tv.' + k, 'tv_' + k, k].forEach((q) => localStorage.setItem(q, JSON.stringify(ls[k]))));
      window.EV = []; window.CALLS = []; window.I = Object.assign({ dev: ME, code: 'TM-ABCDE', ver: '1.50.0', lang: 'tk', news: [], prem: false, online: 40, inApp: 95, roles: {}, setup: 1, fs: true }, inf);
      window.S = { st: 'off', ms: 0, left: 3600, kexp: -1, sel: '', selp: false, selb: false, act: '', dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: 0 };
      const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(window.I), servers: () => '{"list":[],"pings":{}}', mig: () => '{}', dmList: () => '[]', keyInfo: () => '{}', take: () => { const x = JSON.stringify(window.EV); window.EV = []; return x; } };
      window.NB = new Proxy(f, { get: (t, k) => t[k] || ((...a) => { window.CALLS.push([k, ...a]); return '{}'; }) });
    }, [ME, inf || {}, ls || {}]);
    await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await p.waitForFunction(() => window.C); await sleep(900);
    p.ev = async (...e) => { await p.evaluate((x) => { window.EV.push(...x); }, e); await sleep(650); }; p.set = async (o) => { await p.evaluate((x) => window.C.setState(x), o); await sleep(350); };
    p.tx = (s) => p.evaluate((q) => { const e = document.querySelector(q); return e ? e.textContent.trim() : null; }, s); p.has = (s) => p.evaluate((q) => document.querySelectorAll(q).length, s);
    p.sent = (k) => p.evaluate((q) => window.CALLS.filter((x) => x[0] === 'send').map((x) => { try { return JSON.parse(x[1]); } catch (e) { return {}; } }).filter((x) => x.k === q), k);
    p.prof = async (d) => { await p.evaluate((x) => window.C.openProf(x), d); await sleep(350); }; return p; };
  const T = Math.floor(Date.now() / 1000) - 500, m = (i, d, t, x) => Object.assign({ id: 'm' + i, i: d, n: 'Adam' + i, t, time: T + i, lv: 5 }, x || {});
  try {
    // çarçuwa faýllary
    const miss = []; for (let i = 1; i <= 20; i++) if (!fs.existsSync(UI + '/img/fr/f' + i + '.svg')) miss.push(i); chk('20 derejäniň çarçuwasy bar, eýesiniňki hem; chat üçin aýratyn çyzgy ýok (profildäki bilen bir faýl)', !miss.length && !fs.readdirSync(UI + '/img/fr').some((q) => /^s/.test(q)) && ['fo', 'or', 'oc1', 'oc2'].every((q) => fs.existsSync(UI + '/img/fr/' + q + '.svg')), miss);
    // 1) başga adamyň profili
    let p = await open({ roles: { [D(9)]: ['o', 'Owner'] }, pdevs: [D(2), D(3)] }); await p.prof(D(1)); let q = await p.sent('lvof'); chk('profil açylanda sorag: p=1, diňe şol adam', q.filter((x) => x.p === 1).length === 1 && q.filter((x) => x.p)[0].d.join() === D(1), q);
    chk('jogap gelýänçä ýagdaý ýazylmaýar', !(await p.has('.pf-se')), await p.tx('.pf-tp'));
    const L = (d, a, x) => ({ k: 'in', m: Object.assign({ k: 'lvs', m: { [d]: 5 }, v: { [d]: '1.49.6' }, a: a == null ? {} : { [d]: a } }, x || {}) });
    await p.ev(L(D(1), 0)); chk('onlaýn', (await p.tx('.pf-se')) === 'Häzir onlaýn' && (await p.has('.pf-se.on')) === 1, await p.tx('.pf-se')); chk('wersiýa ýokarda, hemmelere görünýär', (await p.tx('.pf-vr')) === 'v1.49.6', await p.tx('.pf-vr'));
    const y = await p.evaluate(() => ['.pf-vr', '.pf-av', '.pf-n'].map((s) => document.querySelector(s).getBoundingClientRect().top)); chk('ýerleşiş: wersiýa → surat → ady', y[0] < y[1] && y[1] < y[2], y);
    for (const [a, re] of [[420, /^Soňky gezek 7 min öň$/], [20, /1 min öň/], [93600 * 6, /^Soňky gezek \d\d\.\d\d(\.\d{4})?( \d\d:\d\d)?$/]]) { await p.ev(L(D(1), a)); chk('soňky giren wagty: ' + a + ' s', re.test(await p.tx('.pf-se')) && !(await p.has('.pf-se.on')), await p.tx('.pf-se')); }
    await p.evaluate(() => { const n = Date.now; window.__o = 0; Date.now = () => n() + window.__o; }); await p.ev(L(D(1), 0)); await p.evaluate(() => { window.__o = 400000; }); await p.set({ zz: 1 }); chk('köne «onlaýn» 6 minutdan soň «6 min öň» bolýar', /Soňky gezek 6 min öň/.test(await p.tx('.pf-se')), await p.tx('.pf-se')); await p.evaluate(() => { window.__o = 0; });
    // çarçuwa suratyň tegelegine laýyk
    const geo = (av, fr) => p.evaluate(([a, f]) => { const A = document.querySelector(a).getBoundingClientRect(), F = document.querySelector(f).getBoundingClientRect(); return [F.width / A.width, F.left + F.width / 2 - A.left - A.width / 2, F.top + F.height / 2 - A.top - A.height / 2].map((x) => +x.toFixed(2)); }, [av, fr]);
    let g = await geo('.pf-av .avbig', '.pf-av .avfrb'); chk('çarçuwa suraty doly gurşaýar (1.9×, merkezi bir)', Math.abs(g[0] - 1.9) < .02 && Math.abs(g[1]) < .6 && Math.abs(g[2]) < .6, g);
    // 2) söhbet
    await p.ev({ k: 'g', list: [m(1, D(1), 'adaty adam'), m(2, D(2), 'reňkli premium'), m(3, D(9), 'eýesi ýazdy', { ow: 1 }), m(4, ME, 'öz habarym'), m(5, D(3), 'reňksiz premium')] }, { k: 'in', m: { k: 'lvs', m: { [D(1)]: 5, [D(2)]: 6, [D(9)]: 20, [D(3)]: 7, [ME]: 8 }, v: {}, a: {}, s: { [D(1)]: 4, [D(2)]: 3 } } }); await p.set({ page: 'global' });
    const row = (t) => p.evaluate((q) => { const e = [...document.querySelectorAll('.gm')].find((x) => x.textContent.includes(q)); if (!e) return null; const f = e.querySelector('.avfr'); return { gb: e.querySelector('.gb').className, av: e.querySelector('.avw').className, fr: f ? f.getAttribute('src') : '', tick: e.querySelectorAll('.vtk').length, rk: e.querySelectorAll('.rkmini').length, nm: e.querySelector('.gnm>span').className }; }, t);
    let r = await row('eýesi ýazdy'); chk('eýesi: gök belgi, öz çarçuwasy, öz gutusy, dereje nyşany ýok', r && r.tick === 1 && /fo\.svg/.test(r.fr) && /gb-ow/.test(r.gb) && !r.rk && /own-nm/.test(r.nm), r);
    r = await row('reňkli premium'); chk('Premium-yň saýlan reňki', r && /pb3/.test(r.gb) && /pn3/.test(r.nm) && /av-gp/.test(r.av) && !r.tick, r); r = await row('reňksiz premium'); chk('reňk saýlamadyk Premium — adaty guty, altyn şöhle', r && !/pb\d/.test(r.gb) && /av-gp/.test(r.av), r);
    r = await row('adaty adam'); chk('Premium däl adama reňk berilmeýär (bot iberse-de)', r && !/pb\d/.test(r.gb) && !/pn\d/.test(r.nm) && !/av-gp/.test(r.av) && /\/f\d+\.svg/.test(r.fr), r);
    g = await geo('.gm .av30', '.gm .avfr'); chk('söhbetde çarçuwa surata laýyk', Math.abs(g[0] - 1.9) < .03 && Math.abs(g[1]) < .6 && Math.abs(g[2]) < .6, g); chk('söhbet setirlerinde animasiýa ýok', (await p.evaluate(() => [...document.querySelectorAll('.gm *,.gm')].filter((e) => getComputedStyle(e).animationName !== 'none' && getComputedStyle(e).animationIterationCount === 'infinite').length)) === 0);
    await p.prof(D(9)); await p.ev(L(D(9), 0)); chk('eýesiniň profili: orbita, ýyldyz, «Tassyklanan hasap», dereje ýok', (await p.has('.pf .ow-o')) === 4 && (await p.has('.ow-s')) === 8 && /Tassyklanan hasap/.test(await p.tx('.ow-vf')) && !(await p.has('.pf .rkcard')), [await p.has('.ow-o'), await p.has('.ow-s')]); await p.close();
    // 3) öz profilim — mugt
    p = await open(); await p.set({ page: 'profile' }); chk('öz profilimde onlaýn + wersiýa', (await p.tx('.pf-vr')) === 'v1.50.0' && (await p.has('.pf-se.on')) === 1); chk('mugt: 9 reňk + «Premium al» düwmesi', (await p.has('.ps-b')) === 9 && /Premium al/.test(await p.tx('.ps-c .n-bv')));
    await p.evaluate(() => document.querySelectorAll('.ps-b')[4].click()); await sleep(300); chk('mugt: diňe görüp bolýar, bota gitmeýär', /pb4/.test(await p.evaluate(() => document.querySelector('.ps-p .gb').className)) && !(await p.sent('pst')).length);
    q = await p.sent('pvq'); chk('«kim seretdi» bir gezek soraldy', q.length === 1, q.length); await p.ev({ k: 'in', m: { k: 'pvs', n: 12, p: 0, l: [] } }); chk('mugt: sany görünýär', (await p.tx('.pv-n')) === '12', await p.tx('.pv-n'));
    await p.evaluate(() => window.C.setState({ pvOn: true })); await sleep(350); chk('mugt: atlar gulply + satyn almak düwmesi', (await p.has('.pv-lk')) === 1 && !(await p.has('.n-sh .n-av'))); chk('Android «yza» penjiräni ýapýar', (await p.evaluate(() => window.NBack())) !== false && !(await p.has('.pv-lk')) || (await sleep(350), !(await p.has('.pv-lk'))));
    await p.close();
    // 4) öz profilim — Premium
    p = await open({ prem: true, pexp: Date.now() + 9e8, pdevs: [ME] }); await p.set({ page: 'profile' }); await p.evaluate(() => document.querySelectorAll('.ps-b')[2].click()); await sleep(350); q = await p.sent('pst'); chk('Premium: reňk saýlandy we iberildi', q.length === 1 && q[0].n === 2 && /pn2/.test(await p.evaluate(() => document.querySelector('.pf-n span').className)), q);
    await p.ev({ k: 'in', m: { k: 'pst', ok: true, n: 2 } }); await p.ev({ k: 'g', list: [m(4, ME, 'öz habarym')] }); await p.set({ page: 'global' }); chk('öz habarym hem şol reňkde', /pb2/.test(await p.evaluate(() => document.querySelector('.gm .gb').className)));
    await p.set({ page: 'profile', pvOn: true }); await p.ev({ k: 'in', m: { k: 'pvs', n: 2, p: 1, l: [[D(1), 'Merdan <b>x</b>', 120], [D(2), 'Selbi', 90000]] } }); chk('Premium: atlar + wagtlar, HTML däl', (await p.has('.n-sh .n-r')) === 2 && !(await p.has('.n-sh .n-r b b')) && /2 min öň/.test(await p.tx('.n-sh .n-r')), await p.tx('.n-sh')); await p.evaluate(() => document.querySelector('.n-sh .n-r').click()); await sleep(400);
    chk('basylanda şol adamyň profili açylýar', (await p.evaluate(() => window.C.state.upDev)) === D(1) && (await p.evaluate(() => window.C.state.page)) === 'uprof'); await p.ev({ k: 'in', m: { k: 'pst', ok: false } }); await p.set({ page: 'profile', pvOn: false }); chk('bot kabul etmedi — reňk aýrylýar', !/pn\d/.test(await p.evaluate(() => document.querySelector('.pf-n span').className))); await p.close();
    // 5) eýesi, belgisini öçürende
    for (const on of [true, false]) { p = await open({ roles: { [ME]: ['o', 'OWNER'] }, prem: true, pdevs: [ME] }, { ownTag: on, lvl: { lv: 13, xp: 9120, cur: 8000, next: 12000 } }); await p.set({ page: 'profile' }); const x = await p.evaluate(() => ({ fr: document.querySelector('.pf .avfrb').getAttribute('src'), o: document.querySelectorAll('.ow-o').length, t: document.querySelectorAll('.pf-n .vtk').length, rk: document.querySelectorAll('.rkcard').length }));
      chk('eýesi, OWNER ýazgysy ' + (on ? 'ýanyk' : 'öçük'), on ? /fo\.svg/.test(x.fr) && x.o === 4 && x.t === 1 && !x.rk : /f13\.svg/.test(x.fr) && !x.o && !x.t && x.rk === 1, x);
      if (on) { await p.evaluate(() => document.documentElement.classList.add('lite')); await sleep(200); chk('gowşak telefonda eýesiniň hereketleri öçük', (await p.evaluate(() => ['.pf-3d', '.ow-ry', '.ow-o'].filter((s) => getComputedStyle(document.querySelector(s)).animationName !== 'none').length)) === 0); } await p.close(); }
    chk('JS ýalňyşlyk / tapylmadyk faýl ýok', !errs.length, errs.slice(0, 4));
  } catch (e) { bad++; console.log('❌ synag ýykyldy', String(e).slice(0, 400)); }
  await b.close(); srv.kill(); console.log(ok + ' ✅ · ' + bad + ' ❌'); process.exit(bad ? 1 : 0);
})();
