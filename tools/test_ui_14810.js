// 1.48.10 — täze baş ekran («Ateşden doglan»): hiç zat ýitmedimi, çakyşýarmy, kesilýärmi, düwmeler işleýärmi.
// Ulanylyşy: node tools/test_ui_14810.js [surat bukjasy] [port]   (hakyky program faýllary, ýasama NB; internet gerek däl)
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path');
const UI = path.join(__dirname, '../android/app/src/main/assets/ui'), OUT = process.argv[2] || '', PORT = +process.argv[3] || 8792, DEV = '0123456789ab', DAY = 86400000;
let ok = 0, bad = 0; const fails = {}, why = {};
const chk = (nm, c, x) => { if (c) ok++; else { bad++; const k = nm.replace(/^\[.*?\] ?/, '').replace(/^.*: \] /, ''); fails[k] = (fails[k] || 0) + 1; (Array.isArray(x) ? x : []).forEach((q) => { const w = k + ' | ' + JSON.stringify(q); (why[w] = why[w] || []).push(nm.split(':')[0]); }); if (fails[k] <= 4) console.log('❌ ' + nm + (x !== undefined ? ' — ' + JSON.stringify(x).slice(0, 420) : '')); } };
const ROLES = {
  free: { I: { prem: false } }, free0: { I: { prem: false, pfree: false } }, synag: { I: { prem: false, tr: { on: true, at: 0, h: 48, m: 20 } } }, acar: { I: { prem: false }, S: { left: -1, kexp: 'key' } },
  prem: { I: { prem: true, pexp: 'p30' }, S: { left: -1 } }, prem0: { I: { prem: true, pexp: -1 }, S: { left: -1 }, LS: { lvl: { lv: 13, xp: 9000, next: 12000 }, tags: { [DEV]: 'Uzyn_nik_ady_12' } } },
  eye: { I: { prem: true, pexp: -1, roles: { [DEV]: ['o', 'Owner'] } }, S: { left: -1 }, LS: { ownTag: true } }, eye2: { I: { prem: true, pexp: -1, roles: { [DEV]: ['o', 'Owner'] } }, S: { left: -1 }, LS: { ownTag: false, lvl: { lv: 20, xp: 99999 } } },
  satyjy: { I: { prem: true, pexp: 'p120', roles: { [DEV]: ['s', 'Satyjy'] } }, S: { left: -1 }, LS: { lvl: { lv: 17, xp: 20000, next: 30000 } } },
};
const ST = { off: { st: 'off' }, wait: { st: 'wait' }, on: { st: 'on', ms: 1482, act: 'de1', dn: 23400000, up: 310000 }, dead: { st: 'on', ms: 82, act: 'ae1', dead: true }, hold: { st: 'off', ks: true } };

const init = ([role, lang, hr, ny, DEV, DAY]) => {
  Date.prototype.getHours = function () { return hr; };
  const I = Object.assign({ dev: DEV, code: 'TM-ABCDE', ver: '1.48.10', lang, news: [], prem: false, pexp: -1, pfree: true, online: 1248, ny, roles: {} }, role.I || {}); const pd = /^p(\d+)$/.exec(I.pexp); if (pd) I.pexp = Date.now() + pd[1] * DAY;
  const S = Object.assign({ st: 'off', ms: 0, left: 2846, kexp: -1, sel: '', selp: !!I.prem, selb: false, act: '', dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: 0 }, role.S || {}); if (S.kexp === 'key') S.kexp = Date.now() / 1000 + 9 * 3600;
  window.INFO = I; window.S = S; window.S0 = JSON.stringify(S); window.CALLS = [];
  window.SRV = { list: [['de1', '🇩🇪', 'Germany'], ['tr1', '🇹🇷', 'Turkey'], ['ae1', '🇦🇪', 'United Arab Emirates 2'], ['ru1', '🇷🇺', 'Russia']].map((q) => ({ key: q[0], flag: q[1], country: q[2], title: q[2], proto: 'VLESS', free: true, game: q[0] === 'ru1' })), pings: { de1: 82, tr1: 95, ae1: 130, ru1: 210 } };
  localStorage.clear(); for (const k in role.LS || {}) for (const q of ['tv.' + k, 'tv_' + k, k]) localStorage.setItem(q, JSON.stringify(role.LS[k]));
  const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(window.INFO), servers: () => JSON.stringify(window.SRV), mig: () => '{}', dmList: () => '[]', take: () => '[]', img: () => '', musOn: () => false };
  window.NB = new Proxy(f, { get: (t, k) => t[k] || ((...a) => { window.CALLS.push([k, a]); return '{}'; }) });
};
/** Ekrandaky her bölek: ady → selektor; talap: görünýär, ekranyň içinde, ortasyna basanda şol düwme basylýar, biri-biriniň üstüne çykmaýar, ýazgy kesilmeýär. */
const probe = (exp) => {
  const vis = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; }, out = { miss: [], hit: [], edge: [], cut: [], over: [] };
  const W = 390, H = innerHeight; const root = document.querySelector('.h2'); if (!root) return { miss: ['.h2'], hit: [], edge: [], cut: [], over: [] };
  for (const [nm, sel] of exp) { const e = [...root.querySelectorAll(sel)].filter(vis)[0]; if (!e) { out.miss.push(nm); continue; } if (e.tagName !== 'BUTTON') continue; const sl = e.closest('.h2-slot'); if (sl) e.scrollIntoView({ block: 'nearest' }); const r = e.getBoundingClientRect(), t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); if (!t || !(e === t || e.contains(t))) out.hit.push(nm + ' ← ' + (t && (t.getAttribute('class') || t.tagName))); }
  const sl0 = root.querySelector('.h2-slot'); if (sl0) sl0.scrollTop = 0;
  const txt = (e) => { const g = document.createRange(); g.selectNodeContents(e); const q = [...g.getClientRects()].filter((r) => r.width > 0); if (!q.length) return null; return { left: Math.min(...q.map((r) => r.left)), right: Math.max(...q.map((r) => r.right)), top: Math.min(...q.map((r) => r.top)), bottom: Math.max(...q.map((r) => r.bottom)) }; };
  const box = []; const add = (nm, e, r) => { if (e && vis(e)) box.push([nm, r || e.getBoundingClientRect(), e]); };
  root.querySelectorAll('.h2-hdr>*').forEach((e, i) => add('hdr' + i, e)); root.querySelectorAll('.h2-chips>*').forEach((e, i) => add('chip' + i, e)); root.querySelectorAll('.h2-fb').forEach((e, i) => add('fb' + i, e));
  const st = root.querySelector('.h2-stt'); add('ýagdaý', st, txt(st)); const hn = root.querySelector('.h2-hint'); if (hn) add('maslahat', hn, txt(hn)); add('wagt', root.querySelector('.h2-time')); const sl = root.querySelector('.h2-slot'); if (sl && sl.children.length) add('kartalar', sl);
  root.querySelectorAll('.h2-row>*').forEach((e, i) => add('hatar' + i, e)); root.querySelectorAll('.h2-ib>*').forEach((e, i) => add('ikon' + i, e, (() => { const a = e.querySelector('svg').getBoundingClientRect(), b = txt(e.querySelector('span')); return { left: Math.min(a.left, b.left), right: Math.max(a.right, b.right), top: a.top, bottom: b.bottom }; })())); add('düwme', root.querySelector('.h2-cb')); add('zolak', root.querySelector('.h2-bar'));
  const tg = root.querySelector('.h2-tag'); if (tg && getComputedStyle(tg).opacity === '1' && getComputedStyle(tg).display !== 'none') add('bellik', tg);
  const pn = root.querySelectorAll('.h2-pin'); if (tg) pn.forEach((e, i) => { if (getComputedStyle(e).display !== 'none' && !root.className.includes('h2-dead')) { const r = e.getBoundingClientRect(), t0 = root.querySelector('.h2-time'), q = t0 && t0.getBoundingClientRect(); if (q && r.top < q.bottom - 1 && r.bottom > q.top + 1 && r.left < q.right && r.right > q.left) out.over.push('baýdak' + i + ' × wagt'); } });
  for (const [nm, r] of box) if (r.left < -0.5 || r.right > W + 0.5 || r.top < -0.5 || r.bottom > H + 0.5) out.edge.push([nm, Math.round(r.left), Math.round(r.right), Math.round(r.top), Math.round(r.bottom)]);
  for (let i = 0; i < box.length; i++) for (let j = i + 1; j < box.length; j++) { const a = box[i][1], b = box[j][1]; if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) out.over.push(box[i][0] + ' × ' + box[j][0]); }
  root.querySelectorAll('.h2-hdr *,.h2-chips *,.h2-stx *,.h2-slot *,.h2-row *,.h2-ib *,.h2-bar *').forEach((e) => { if (!e.firstChild || e.closest('svg') || !vis(e)) return; const c = String(e.className); if (/h2-m3|h2-big/.test(c) || e.matches('.h2-id small')) return; const isT = [...e.childNodes].some((n) => n.nodeType === 3 && n.nodeValue.trim()); if (isT && (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflowX === 'hidden' || (() => { const p = e.closest('button,.h2-card,.h2-time') || root, q = p.getBoundingClientRect(); return [...e.childNodes].some((n) => { if (n.nodeType !== 3 || !n.nodeValue.trim()) return false; const t = txt(n); return t && (t.left < q.left - 0.5 || t.right > q.right + 0.5); }); })())) out.cut.push(c + ': ' + e.textContent.trim().slice(0, 34)); });
  return out;
};
const need = (rn, st, r) => {
  const L = [['profil', '.h2-av'], ['habarlar', '.h2-hdr button:nth-of-type(2)'], ['dil', '.h2-hdr button:nth-of-type(3)'], ['menýu', '.h2-hdr button:nth-of-type(4)'], ['dereje', /^eye$/.test(rn) ? '.h2-chips .h2-vip' : '.h2-chips .h2-rk'],
    ['gizle', '.h2-ibl button:nth-child(1)'], ['açar', '.h2-ibl button:nth-child(2)'], ['Telegram', '.h2-ibr button:nth-child(1)'], ['aýdym', '.h2-ibr button:nth-child(2)'], ['düwme', '.h2-cb'], ['PUBG', '.h2-pg'], ['serwer', '.h2-bb:nth-child(1)'], ['Global chat', '.h2-bb:nth-child(2)'], ['ýagdaý ýazgysy', '.h2-stt']];
  if (rn !== 'free0') L.push(['Premium', '.h2-chips>button:first-child']);
  if (r.I.prem) L.push(['seg Premium', '.h2-s0'], ['seg Auto', '.h2-s1'], ['seg Free', '.h2-s2']);
  if (!/^eye/.test(rn)) L.push(['ID', '.h2-id']); if (/^eye|satyjy/.test(rn)) L.push(['aljaklar', '.h2-fbl']); if (r.ny) L.push(['❄️', '.h2-fbr']);
  if (st === 'on' && !r.I.prem) L.push(['wagt', '.h2-time b']); if (st === 'on' && /^free|synag/.test(rn)) L.push(['uzalt', '.h2-ext']);
  if (st === 'dead') L.push(['serwerler (gyzyl)', '.h2-red .h2-gld'], ['täzeden birik', '.h2-red .h2-ol']); if (st === 'hold') L.push(['KS täzeden', '.h2-red .h2-gld'], ['KS aç', '.h2-red .h2-ol']);
  return L;
};
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 700));
  const b = await chromium.launch(); const t0 = Date.now(); let steps = 0;
  const open = async (rn, lang, hr, ny, H, still) => { const cx = await b.newContext({ viewport: { width: 390, height: H } }), p = await cx.newPage(), errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 200))); p.on('response', (r) => { if (r.status() >= 400 && !/favicon/.test(r.url())) errs.push(r.status() + ' ' + r.url()); });
    await p.addInitScript(init, [ROLES[rn], lang, hr, ny, DEV, DAY]); await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await p.waitForFunction(() => window.C && document.querySelector('.h2')); if (still) await p.addStyleTag({ content: '.h2 *,.h2 *::before,.h2 *::after{transition:none!important;animation:none!important}' }); await p.waitForTimeout(still ? 1300 : 900); return { p, cx, errs }; };
  const jobs = [];
  for (const rn of Object.keys(ROLES)) for (const lang of ['tk', 'ru', 'tr']) jobs.push(async () => {
    const ny = jobs.length % 2 === 0 || rn === 'satyjy', r = Object.assign({ ny: true }, ROLES[rn]), { p, cx, errs } = await open(rn, lang, 23, true, 844, true);
    const tag = '[' + rn + ' ' + lang + '] ';
    for (const st of Object.keys(ST)) { await p.evaluate((x) => { window.S = Object.assign(JSON.parse(window.S0), x); }, ST[st]); await p.waitForTimeout(1150);
      for (const H of [560, 615, 693, 760, 844, 960]) { await p.setViewportSize({ width: 390, height: H });
        for (const card of st === 'on' ? [0, 1] : st === 'off' ? [0, 2] : [0]) { await p.evaluate((c) => window.C.setState({ tipAt: c === 1 ? Date.now() + 60000 : 0, rateCount: c === 2 ? 0 : 9, rateNext: 0 }), card); await p.evaluate(() => new Promise((r2) => requestAnimationFrame(() => requestAnimationFrame(r2)))); steps++;
          const L = need(rn, st, r); if (card === 1) L.push(['maslahat kartasy', '.h2-card .h2-x']); if (card === 2) L.push(['ýyldyz', '.h2-strs button:nth-child(5)'], ['soňra', '.h2-card .h2-ol']);
          const o = await p.evaluate(probe, L), T = tag + st + ' H' + H + (card ? ' karta' + card : '') + ': ';
          chk('[' + T + '] hemme düwme bar', !o.miss.length, o.miss); chk('[' + T + '] düwme basylýar', !o.hit.length, o.hit); chk('[' + T + '] ekranyň içinde', !o.edge.length, o.edge); chk('[' + T + '] çakyşma ýok', !o.over.length, o.over); chk('[' + T + '] ýazgy kesilmeýär', !o.cut.length, o.cut); } } }
    chk(tag + 'ýalňyşlyk ýok', !errs.length, errs); await cx.close(); });

  // her düwme öz işini edýärmi
  const CL = [
    ['.h2-av', (q) => q.page === 'profile'], ['.h2-hdr button:nth-of-type(2)', (q) => q.page === 'news'], ['.h2-hdr button:nth-of-type(3)', (q) => q.fan], ['.h2-hdr button:nth-of-type(4)', (q) => q.menu], ['.h2-chips>button:first-child', (q) => q.psh], ['.h2-chips>button:nth-child(2)', (q) => q.page === 'rank'], ['.h2-id', (q) => q.calls.includes('copy')],
    ['.h2-fbr', (q) => q.ny === false], ['.h2-fbl', (q) => q.rq], ['.h2-ibl button:nth-child(1)', (q) => q.ask], ['.h2-ibl button:nth-child(2)', (q) => q.keyOv], ['.h2-ibr button:nth-child(1)', (q) => q.tgSh], ['.h2-ibr button:nth-child(2)', (q) => q.calls.includes('mus')], ['.h2-cb', (q) => q.calls.includes('toggle')],
    ['.h2-s0', (q) => q.autoP && !q.autoB && q.pick === -1], ['.h2-s1', (q) => q.autoB], ['.h2-s2', (q) => !q.autoP && !q.autoB && q.pick === -1], ['.h2-pg', (q) => q.calls.includes('pubg')], ['.h2-bb:nth-child(1)', (q) => q.page === 'servers'], ['.h2-bb:nth-child(2)', (q) => q.page === 'global'],
    ['.h2-ext', (q) => q.page === 'invite', 'free', 'on'], ['.h2-red .h2-gld', (q) => q.page === 'servers', 'satyjy', 'dead'], ['.h2-red .h2-ol', (q) => q.calls.includes('connect'), 'satyjy', 'dead'], ['.h2-red .h2-gld', (q) => q.calls.includes('connect'), 'satyjy', 'hold'], ['.h2-red .h2-ol', (q) => q.calls.includes('vpnOff'), 'satyjy', 'hold'],
    ['.h2-card .h2-cbt', (q) => q.calls.includes('update'), 'satyjy', 'off', { upd: '9.9.9' }], ['.h2-card .h2-x', (q) => !q.warn, 'acar', 'off', null, {}, 'warn'], ['.h2-card .h2-gld', (q) => q.page === 'invite', 'acar', 'off', null, {}, 'warn'],
    ['.h2-card .h2-gld', (q) => q.page === 'news', 'free', 'off', null, { newsBan: true, bcast: [{ id: 7, t: 'Uzyn habar ady — täze serwerler goşuldy we çaltlandy' }] }], ['.h2-card .h2-x', (q) => !q.newsBan, 'free', 'off', null, { newsBan: true, bcast: [{ id: 7, t: 'Täze' }] }],
    ['.h2-card .h2-x', (q) => !q.tip, 'free', 'on', null, { tipAt: 9e15 }], ['.h2-strs button:nth-child(4)', (q) => q.page === 'rate' && q.stars === 4, 'free', 'off', null, { rateCount: 0, rateNext: 0 }], ['.h2-card .h2-ol', (q) => q.rateNext > Date.now(), 'free', 'off', null, { rateCount: 0, rateNext: 0 }] ];
  const groups = {}; CL.forEach((c, n) => { const rn = c[2] || 'satyjy'; let k = 0; while ((groups[rn + '#' + k] || []).length >= 6) k++; (groups[rn + '#' + k] = groups[rn + '#' + k] || []).push([n, c]); });
  if (process.env.SHOTS) { jobs.length = 0; for (const k in groups) delete groups[k]; }   // diňe surat
  Object.keys(groups).forEach((gk) => jobs.unshift(async () => { const rn = gk.split('#')[0]; const { p, cx, errs } = await open(rn, 'tk', 11, true, 760, true);
    for (const [n, c] of groups[gk]) { const nm = '[' + rn + ' ' + (c[3] || 'off') + '] basmak ' + c[0];
      await p.evaluate(([x, sx, set]) => { window.S = Object.assign(JSON.parse(window.S0), x, sx || {}); window.C.setState(Object.assign({ page: 'main', fan: false, menu: false, psh: false, rq: false, keyOv: false, tgSh: '', ask: null, tipAt: 0, rateCount: 9, newsBan: false, warnHidden: false, pick: -1, autoP: true, autoB: false }, set || {})); window.C.setState({ cf: null, confirm: null }); }, [ST[c[3] || 'off'], c[4], c[5]]); await p.waitForTimeout(1300);
      if (c[5]) { await p.evaluate((set) => window.C.setState(set), c[5]); await p.waitForTimeout(120); }
      const before = await p.evaluate(() => { window.CALLS = []; return document.body.innerHTML.length; }); const e = await p.$(c[0]); if (!e) { chk(nm + ' — düwme ýok', false); continue; } await e.click({ timeout: 3000 }).catch((x) => chk(nm + ' — basylmady', false, String(x).slice(0, 200))); await p.waitForTimeout(350);
      const q = await p.evaluate(() => { const s = window.C.state; return { page: s.page, fan: s.fan, menu: s.menu, psh: s.psh, rq: s.rq, keyOv: s.keyOv, tgSh: !!s.tgSh, pick: s.pick, autoP: s.autoP, autoB: s.autoB, newsBan: s.newsBan, warn: !!document.querySelector('.h2-card .h2-x'), tip: !!document.querySelector('.h2-card .h2-x'), rateNext: s.rateNext, stars: s.stars, ny: document.documentElement.classList.contains('ny'), calls: window.CALLS.map((x) => x[0]), len: document.body.innerHTML.length }; }); q.ask = q.len > before + 200;
      chk(nm, c[1](q), q); }
    chk('[' + rn + '] ýalňyşlyk ýok', !errs.length, errs); await cx.close(); }));
  let i = 0; await Promise.all(Array.from({ length: 8 }, async () => { while (i < jobs.length) await jobs[i++](); }));
  console.log(steps + ' ýagdaý, ' + ((Date.now() - t0) / 1000).toFixed(0) + ' sn');

  if (OUT) { const shot = async (n, rn, lang, hr, ny, H, st, set, w) => { const { p, cx } = await open(rn, lang, hr, ny, H, false); await p.evaluate((x) => { window.S = Object.assign(JSON.parse(window.S0), x); }, ST[st]); if (set) await p.evaluate((x) => window.C.setState(x), set); await p.waitForTimeout(w || 4200); if (set) { await p.evaluate((x) => window.C.setState(x), set); await p.waitForTimeout(400); } await p.screenshot({ path: OUT + '/' + n + '.png' }); await cx.close(); };
    const Q = JSON.parse(process.env.SHOTS || '[]'); let k = 0; await Promise.all(Array.from({ length: 5 }, async () => { while (k < Q.length) await shot(...Q[k++]); })); }
  await b.close(); srv.kill(); console.log(ok + ' ✅ / ' + bad + ' ❌'); if (bad) { console.log(fails); for (const w in why) console.log(why[w].length + '× ' + w + '  ' + why[w].slice(0, 2).join(' ')); } process.exit(bad ? 1 : 0);
})().catch((e) => { console.log('❌ HARNESS', e); process.exit(2); });
