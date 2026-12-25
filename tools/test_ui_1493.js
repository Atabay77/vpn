// 1.49.3 UI synagy: ady basyp saklamak → @ady, «Ýaz» düwmesi derrew, baş ekranda akýan chat we içerdäkiler sany, eýesiniň bildirişleri.
// Ulanylyşy: node tools/test_ui_1493.js [UI papkasy]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path');
const UI = process.argv[2] || path.join(__dirname, '../android/app/src/main/assets/ui'), PORT = 8795;
let ok = 0, bad = 0; const chk = (n, c, x) => { if (c) ok++; else bad++; console.log((c ? '✅ ' : '❌ ') + n + (c ? '' : '   → ' + JSON.stringify(x))); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)), A = 'a00000000001', B = 'a00000000002', Z = 'a00000000003', ME = '0123456789ab';
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' }); await sleep(800);
  const b = await chromium.launch(); const errs = [];
  const open = async (own) => { const cx = await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true }), p = await cx.newPage(); p.on('pageerror', (e) => errs.push(String(e)));
    await p.addInitScript(([own, ME]) => {
      window.EV = []; window.CALLS = []; window.S = { st: 'off', ms: 0, left: 3600, kexp: -1, sel: '', selp: false, selb: false, act: '', dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: 0 };
      window.INFO = { dev: ME, code: 'TM-ABCDE', ver: '1.49.3', lang: 'tk', news: [], prem: false, online: 40, inApp: 95, roles: own ? { [ME]: ['o', 'Eye'] } : {}, adm: own, admMe: own ? { role: 'f', name: 'Eye' } : null, setup: 1, fs: true };
      const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(window.INFO), servers: () => '{"list":[],"pings":{}}', mig: () => '{}', dmList: () => '[]', keyInfo: () => '{}', take: () => { const x = JSON.stringify(window.EV); window.EV = []; return x; } };
      window.NB = new Proxy(f, { get: (t, k) => t[k] || ((...a) => { window.CALLS.push([k, ...a]); return '{}'; }) });
    }, [own, ME]);
    await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await p.waitForFunction(() => window.C); await sleep(700);
    p.ev = async (...e) => { await p.evaluate((x) => { window.EV.push(...x); }, e); await sleep(700); }; p.calls = (k) => p.evaluate((k) => window.CALLS.filter((c) => c[0] === k), k);
    p.set = async (o) => { await p.evaluate((x) => window.C.setState(x), o); await sleep(350); }; return p; };
  const hold = (p, sel, ms) => p.evaluate(async ([sel, ms]) => { const q = [...document.querySelectorAll(sel)], e = q[q.length - 1], r = e.getBoundingClientRect(), t = new Touch({ identifier: 1, target: e, clientX: r.left + 5, clientY: r.top + 5 });
    e.dispatchEvent(new TouchEvent('touchstart', { bubbles: true, touches: [t], changedTouches: [t] })); await new Promise((r2) => setTimeout(r2, ms)); e.dispatchEvent(new TouchEvent('touchend', { bubbles: true, touches: [], changedTouches: [t] })); e.click(); await new Promise((r2) => setTimeout(r2, 250)); }, [sel, ms]);
  try {
    const T = Math.floor(Date.now() / 1000) - 600, g = (id, i, n, t) => ({ id, i, n, t, time: T });
    let L = [g('m1', A, 'Merdan', 'salam'), g('m2', B, 'Ak Gül', 'nähili'), g('m3', ME, 'Men', 'gowy')], p = await open(false);
    await p.ev({ k: 'g', list: L });
    const fl = () => p.evaluate(() => ({ t: [...document.querySelectorAll('.h2-flw .h2-m3')].map((e) => e.textContent.trim()), c: document.querySelector('.h2-fl2').className, n: (document.querySelector('.h2-in') || {}).textContent, lv: document.querySelector('.h2-lvb').textContent }));
    let f = await fl(); chk('baş ekranda soňky 2 habar', f.t.length === 2 && /nähili/.test(f.t[0]) && /gowy/.test(f.t[1]), f); chk('Global chat ýerinde — içerdäkiler (95), ýokarda san ýok', f.n === '95 onlaýn' && !/\d/.test(f.lv), f);
    L = L.concat([g('m4', A, 'Merdan', 'täze habar')]); await p.ev({ k: 'g', list: L }); const f2 = await fl(); chk('täze habar chate girmän akýar, bir gezek süýşýär', /täze habar/.test(f2.t[1]) && /gowy/.test(f2.t[0]) && f2.c !== f.c, f2);
    await p.ev({ k: 'g', list: L }); const f3 = await fl(); chk('täze habar ýok — animasiýa gaýtalanmaýar', f3.c === f2.c, f3);
    await p.ev({ k: 'online', n: 41, in: 1234 }); f = await fl(); chk('san minutda täzelenýär', f.n === '1 234 onlaýn', f); await p.ev({ k: 'online', n: 41, in: 0 }); f = await fl(); chk('köne bot («in» ýok) — VPN sany', f.n === '41 onlaýn', f);
    // @ady
    await p.set({ page: 'global' }); await p.ev({ k: 'in', m: { k: 'utag', d: B, t: 'akgul' } });
    const gi = () => p.evaluate(() => ({ v: document.getElementById('gin').value, f: document.activeElement && document.activeElement.id, pg: window.C.state.page, rx: window.C.state.rxFor, ma: window.C.state.ma }));
    await hold(p, `.gnm[data-nm="${A}"]`, 520); let q = await gi(); chk('ady basyp saklamak → «@Merdan », fokus, başga zat açylmaýar', q.v === '@Merdan ' && q.f === 'gin' && q.pg === 'global' && !q.rx && !q.ma, q);
    chk('klawiatura soraldy', (await p.calls('kbd')).length === 1); await hold(p, `.gnm[data-nm="${A}"]`, 520); q = await gi(); chk('ikinji gezek — gaýtalanmaýar', q.v === '@Merdan ', q);
    await p.evaluate(() => { window.C.setState({ gIn: 'salam' }); }); await sleep(200); await hold(p, `.gnm[data-nm="${B}"]`, 520); q = await gi(); chk('ýazylan tekst galýar; boşlukly nik — @belgisi', /^salam @\S+ $/.test(q.v), q);
    await hold(p, `.gnm[data-nm="${A}"]`, 120); const q2 = await gi(); chk('gysga basmak @ goýmaýar', q2.v === q.v, q2);
    await p.evaluate(async (sel) => { const e = document.querySelector(sel), r = e.getBoundingClientRect(), t = (y) => new Touch({ identifier: 2, target: e, clientX: r.left + 5, clientY: y }), y0 = r.top + 5;
      e.dispatchEvent(new TouchEvent('touchstart', { bubbles: true, touches: [t(y0)], changedTouches: [t(y0)] })); e.dispatchEvent(new TouchEvent('touchmove', { bubbles: true, touches: [t(y0 + 12)], changedTouches: [t(y0 + 12)] })); await new Promise((r2) => setTimeout(r2, 650)); e.dispatchEvent(new TouchEvent('touchend', { bubbles: true, touches: [], changedTouches: [t(y0 + 12)] })); }, `.gnm[data-nm="${A}"]`);
    const q3 = await gi(); chk('chat süýşürilende (barmak adyň üstünde) @ goýulmaýar', q3.v === q.v, q3);
    await p.evaluate(() => window.C.setState({ rxFor: null })); await p.click('.tgsend'); await sleep(400); const gm = (await p.calls('send')).map((c) => JSON.parse(c[1])).filter((x) => x.k === 'gmen'); chk('iberilende şol adama bildiriş (telefon belgisi bilen)', gm.length === 1 && gm[0].md.length === 1 && gm[0].md[0] === B, gm);
    // «Ýaz»
    const wr = () => p.evaluate(() => [...document.querySelectorAll('.n-b1')].some((e) => e.textContent.trim() === 'Ýaz' && e.getBoundingClientRect().height > 0));
    await p.evaluate((d) => window.C.openProf(d), Z); await sleep(300); chk('profil heniz ýüklenmedi — «Ýaz» bar', await wr());
    await p.ev({ k: 'prof', dev: Z, th: '', n: 'Z', dm: true, part: 1 }); chk('1-nji bölek — «Ýaz» bar', await wr()); await p.ev({ k: 'prof', dev: Z, th: '', n: '', ph: '', bg: '' }); chk('internet ýok (dm belli däl) — «Ýaz» galýar, ady ýitmeýär', await wr() && await p.evaluate(() => /Z/.test(document.querySelector('.n-pg').textContent)));
    await p.ev({ k: 'prof', dev: Z, th: '', n: 'Z', dm: false }); chk('hat açary hakykatdan ýok — «Ýaz» ýok, sebäbi ýazylýar', !(await wr()));
    await p.set({ page: 'main' }); chk('adaty ulanyjyda eýesiniň düwmesi ýok', !(await p.$('.h2-fbo'))); await p.set({ page: 'own' }); chk('adaty ulanyjy sahypany görmeýär', !/Möhüm/.test(await p.evaluate(() => document.querySelector('#app').innerText)));
    // eýesi
    p = await open(true); await p.evaluate(() => { window.C.setState({ page: 'main' }); }); await p.ev({ k: 'adm', d: { a: 'get', ok: true, me: { role: 'f', name: 'Eye' }, us: { x1: { name: 'Q' } } } }); await p.set({ page: 'main' });
    chk('eýesinde düwme bar, san ýok', !!(await p.$('.h2-fbo')) && !(await p.$('.h2-fbo .h2-bdg')));
    await p.ev({ k: 'in', m: { k: 'own' } }); const ad = (await p.calls('adm')).map((c) => JSON.parse(c[1]).a); chk('belgi geldi — sanaw soralýar', ad.includes('own'), ad);
    const own = [{ id: 12, ts: T, t: '🕵️ Şüpheli <b>davet</b>', x: 'a\nb', d: A }, { id: 11, ts: T, t: '🖼 Foto', x: 'x', d: B, pi: 'abcd' }]; await p.ev({ k: 'adm', d: { ok: true, a: 'own', own } });
    chk('düwmede 2 täze, panel ýagdaýy bozulmady', (await p.evaluate(() => document.querySelector('.h2-fbo .h2-bdg').textContent)) === '2' && await p.evaluate(() => { window.C.setState({ page: 'admin', admTab: 'us' }); return true; })); await sleep(300); chk('admin paneli açylýar', await p.evaluate(() => window.C.state.page === 'admin' && window.C.state.admOn)); await p.set({ page: 'main' });
    await p.click('.h2-fbo'); await sleep(400); let tx = await p.evaluate(() => ({ t: document.querySelector('.n-pg').innerText, n: document.querySelectorAll('.n-pg .nw').length, d: document.querySelectorAll('.n-pg .dotnew').length })); chk('sahypa: 2 bildiriş, täze bellikli, HTML ýazgy bolup görünýär', tx.n === 2 && tx.d === 2 && tx.t.includes('<b>davet</b>'), tx);
    await p.evaluate(() => { [...document.querySelectorAll('.n-pg .chip')].find((e) => /Suraty/.test(e.textContent)).click(); }); await sleep(200); chk('«Suraty» — surat soralýar', (await p.calls('img')).some((c) => c[2] === 'abcd')); await p.ev({ k: 'img', kind: 'g', id: 'abcd', d: 'data:image/png;base64,iVBORw0KGgo=' }); chk('surat açylýar', await p.evaluate(() => !!window.C.state.zoom)); await p.set({ zoom: '' });
    await p.evaluate(() => { [...document.querySelectorAll('.n-pg .chip')].find((e) => /Profili/.test(e.textContent)).click(); }); await sleep(300); chk('«Profili» — şol adamyň profili', await p.evaluate((d) => window.C.state.page === 'uprof' && window.C.state.upDev === d, A)); await p.evaluate(() => window.C.goBack()); await sleep(300); chk('yza — bildirişlere', await p.evaluate(() => window.C.state.page === 'own'));
    await p.set({ page: 'main' }); chk('okaldy — san ýitdi', !(await p.$('.h2-fbo .h2-bdg'))); await p.ev({ k: 'go', page: 'own' }); chk('telefon bildirişinden — sahypa açylýar', await p.evaluate(() => window.C.state.page === 'own' && document.querySelectorAll('.n-pg .nw').length === 2));
    // 1.49.4: ses öçürilenler, düwmeler, profildäki sebäp, ýyldyz karty ýok
    const adm = async () => (await p.calls('adm')).map((c) => JSON.parse(c[1])).filter((x) => x.a !== 'own'), chip = (rx) => p.evaluate((rx) => { const e = [...document.querySelectorAll('.n-pg .chip, .n-pg .n-b')].find((x) => new RegExp(rx).test(x.textContent)); if (e) e.click(); return !!e; }, rx), U = Math.floor(Date.now() / 1000);
    const mu = [{ id: 30, ts: T, d: A, mu: { n: 'Merdan', x: 'sen <img src=x onerror=window.XSS=1> samsyk', w: 'sögünç', s: 'AI', u: U + 7200, k: 'bad', m: 'samsyk' } }, { id: 29, ts: T, d: B, k: 'prem', t: '👑 Premium berdi' }, { id: 28, ts: T, k: 'ai', t: 'AI limiti' }, { id: 27, ts: T, d: A, t: 'Şüpheli' }];
    const st = { [A]: { u: U + 7200, ban: false, pr: false, n: 'Merdan' }, [B]: { u: 0, ban: false, pr: true, n: 'Bagt' } }; await p.ev({ k: 'adm', d: { ok: true, a: 'own', own: mu, st, api: 1 } });
    const pg = () => p.evaluate(() => document.querySelector('.n-pg').innerText); let t9 = await pg();
    chk('ses öçürilen: ady, sebäbi, ýazany, galan wagt', /Merdan — sesi öçürildi/.test(t9) && /Sögünç · «samsyk»/.test(t9) && /onerror/.test(t9) && /Ýene (2 sag|1 sag 59 min)/.test(t9) && !(await p.evaluate(() => window.XSS)), t9);
    chk('şol bir adamyň düwmeleri bir gezek', (t9.match(/Sesini aç/g) || []).length === 1, t9);
    await chip('\\+6 sag'); await sleep(200); let la = (await adm()).pop(); chk('«+6 sag» — uzaltmak haýyşy', la.a === 'gmute' && la.m === 360 && la.add === 1 && la.dev === A && la.lt === 'own', la); chk('galan wagt derrew täzelendi', /Ýene (8 sag|7 sag 59 min)/.test(await pg()));
    await chip('Sesini aç'); await sleep(200); la = (await adm()).pop(); chk('«Sesini aç»', la.a === 'gmute' && la.m === 0, la); chk('ýagdaýy: ýazyp bilýär', /Häzir ýazyp bilýär/.test(await pg()));
    let n0 = (await adm()).length; await chip('Doly gadagan'); await sleep(300); chk('doly gadagan — ilki sorag', (await adm()).length === n0 && await p.evaluate(() => /Merdan — VPN-den doly gadagan edilsinmi/.test(document.body.innerText)));
    await p.evaluate(() => { [...document.querySelectorAll('button')].filter((e) => /VPN-den doly gadagan et/.test(e.textContent)).pop().click(); }); await sleep(300); la = (await adm()).pop(); chk('tassyklandy — gadagan gitdi', la.a === 'ban' && la.on === true && la.dev === A && la.lt === 'own', la);
    await chip('API-siz et'); await sleep(200); la = (await adm()).pop(); chk('AI bildirişi — API-siz et', la.a === 'gaiapi' && la.on === false, la);
    await chip('Ses öçürilenler'); await sleep(200); t9 = await pg(); chk('süzgüç: diňe ses öçürilenler', /Merdan/.test(t9) && !/AI limiti/.test(t9), t9);
    await p.ev({ k: 'adm', d: { ok: true, a: 'own', act: 'ban', err: 'bolmaýar', own: mu, st, api: 1 } }); chk('ýalňyşlyk görkezilýär, ýagdaý botdan', await p.evaluate(() => /bolmaýar/.test(document.body.innerText)) && /Ýene/.test(await pg()));
    await p.evaluate((d) => window.C.openProf(d), A); await sleep(300); la = (await adm()).pop(); chk('profil açylanda sebäbi soralýar', la.a === 'minfo' && la.dev === A, la);
    await p.ev({ k: 'adm', d: { ok: true, a: 'minfo', mi: { dev: A, u: U + 7200, ban: false, last: 'soňky söz', L: [{ t: T, x: 'gaty söz', k: 'bad', s: 'bot', u: U + 7200 }] } } }); t9 = await pg(); chk('profilde: sebäbi, ýazany, soňky habary', /Sögünç/.test(t9) && /gaty söz/.test(t9) && /soňky söz/.test(t9) && /Bot \(söz süzgüji\)/.test(t9), t9);
    await chip('\\+1 gün'); await sleep(200); la = (await adm()).pop(); chk('profilden uzaltmak', la.a === 'gmute' && la.m === 1440 && la.add === 1 && la.lt === 'mi', la); chk('panel maglumaty ýerinde', await p.evaluate(() => window.C.state.admOn));
    const p2 = await open(false); await p2.set({ page: 'main', rateCount: 0, rateNext: 0 }); chk('ýyldyz bilen baha soragy çykmaýar', !(await p2.$('.h2-strs')) && !/baha/i.test(await p2.evaluate(() => document.querySelector('.h2').innerText)));
    await p2.evaluate((d) => window.C.openProf(d), A); await sleep(300); chk('adaty ulanyjy sebäbi soramaýar / görmeýär', !(await p2.calls('adm')).length && !/Sebäbi/.test(await p2.evaluate(() => document.querySelector('.n-pg').innerText))); await p2.set({ page: 'rate' }); chk('«Baha ber» sahypasy menýuda galýar', !!(await p2.$('.n-pg')));
    chk('JS ýalňyşlyk ýok', !errs.length, errs);
  } finally { await b.close(); srv.kill(); }
  console.log(ok + ' ✅ / ' + bad + ' ❌'); process.exit(bad ? 1 : 0);
})();
