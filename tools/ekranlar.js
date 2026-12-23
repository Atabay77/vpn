// 1.49.0 — programmanyň ÄHLI sahypalarynyň we penjireleriniň suraty + gutudan çykma / kesilme / gysylma barlagy.
// Ulanylyşy: node tools/ekranlar.js <surat bukjasy> [diller: tk,ru,tr] [roller: eye,free,...] [ekran atlary] [boý: 762] [ui bukjasy]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path'), fs = require('fs');
const OUT = process.argv[2] || '/tmp/ekranlar', LANGS = (process.argv[3] || 'tk').split(','), ROLES = (process.argv[4] || 'eye').split(','), ONLY = (process.argv[5] || '').split(',').filter(Boolean), H = +process.argv[6] || 762;
const UI = process.argv[7] || path.join(__dirname, '../android/app/src/main/assets/ui'), PORT = 8700 + Math.floor(Math.random() * 90), DEV = '0123456789ab', HR = +process.env.HR || 23, SCALE = +process.env.SCALE || 1;
fs.mkdirSync(OUT, { recursive: true });

const init = ([role, lang, DEV, HR]) => {
  Date.prototype.getHours = function () { return HR; };
  const DAY = 86400000, now = Date.now(), ts = Math.floor(now / 1000), own = role === 'eye', prem = role !== 'free' && role !== 'synag', sel = role === 'satyjy';
  const D = (i) => ('a' + i.toString(16) + 'c0ffee00112233').slice(0, 12), NM = ['XMAN_33', 'Wiska', 'Niýaz', 'Bravo_Lion', 'Näzik', 'KerimBek', 'Aýna_Gül', 'Dowlet777', 'GoldenEagle_12', 'Merdan', 'Selbi', 'OnurKaplan', 'Rahym', 'Jeren', 'UzynAtlyUlanyjy_2026'];
  const roles = {}; roles[D(1)] = ['s', 'Niýaz']; roles[D(5)] = ['s', 'KerimBek']; roles[own ? DEV : D(0)] = ['o', 'Owner']; if (sel) roles[DEV] = ['s', 'Satyjy']; roles['0000000000a1'] = ['a', 'Mergen'];
  const news = [['Türkmen VPN 1.49.0 — täze wersiýa taýýar!', 'Ähli sahypalar täze görnüşde. Bagly wagtyňyz Dünýäni barmagyňyz bilen aýlap bilýärsiňiz.\nda.gd/tmvpn2'], ['Premium arzanladyş', '1 aý — 70 TMT, 1 ýyl — 500 TMT. Diňe şu hepde.'], ['Haýsy oýny köp oýnaýarsyňyz?', 'Saýlaň:']].map((q, i) => ({ id: 'n' + i, ts: ts - i * 9000, j: JSON.stringify({ t: q[0], x: q[1], btn: i === 1 ? ['prem', 'chat'] : [], poll: i === 2 ? { o: ['PUBG', 'CS 2', 'Brawl Stars'], n: [412, 96, 230] } : undefined }) }));
  const I = { dev: DEV, code: 'TM-ABCDE', ver: '1.49.0', lang, news, prem, pexp: prem ? now + 360 * DAY - 9e6 : -1, pfree: true, online: 1248, ny: true, roles, ai: true, rt: { a: 4.4, c: 253, s: [186, 17, 9, 5, 21], l: [{ d: D(3), n: 'Bravo_Lion', r: 5, t: 'Gaty gowy işleýär, YouTube çalt açylýar. Sag boluň!' }, { d: D(7), n: 'Dowlet777', r: 5, t: 'PUBG-da 90 ms, öň beýle bolmandy' }] },
    pbuy: NM.map((n, i) => ({ d: D(i + 2), n })), pp: [35, 70, 500, 50, 100, 700], tr: { on: true, at: role === 'synag' ? now - 3 * 3600000 : 0, h: 48, m: 20 }, sct: { [D(1)]: { tg: 'https://t.me/x', imo: 'https://imo.im/x', link: 'https://link.tm/x' } }, bans: [], ubans: [D(9)], tg: 'https://t.me/x', dl: 'https://da.gd/tmvpn2', adm: own, admMe: own ? { role: 'f', perm: 'all', name: 'Owner' } : sel ? { role: 'h', perm: 'sel', name: 'Satyjy' } : {}, kson: false, nkb: false,
    gpin: { t: 'Chat düzgünleri', n: 'Mergen', i: '0000000000a1', id: 'pin1', pi: '1' }, osel: true, pdevs: [DEV, D(2), D(4), D(6)] };
  const F = [['🇩🇪', 'Germany'], ['🇳🇱', 'Netherlands'], ['🇫🇮', 'Finland'], ['🇫🇷', 'France'], ['🇸🇪', 'Sweden'], ['🇵🇱', 'Poland'], ['🇹🇷', 'Turkey'], ['🇺🇸', 'United States'], ['🇬🇧', 'United Kingdom'], ['🇨🇦', 'Canada'], ['🇦🇪', 'United Arab Emirates'], ['🇷🇺', 'Russia'], ['🇷🇺', 'Russia'], ['🇰🇿', 'Kazakhstan']];
  const list = F.map((f, i) => ({ key: f[0] + '|1.1.1.' + i + ':443', flag: f[0], country: f[1], title: 'Türkmen VPN ' + (i + 1), proto: ['VLESS', 'Shadowsocks', 'Hysteria'][i % 3], game: i === 11 || i === 12, ru: i === 11 || i === 12, free: i < 5, lock: i >= 5 && !prem, both: i < 2 }));
  const pings = {}; list.forEach((s, i) => { pings[s.key] = [82, 140, 260, 380, 95, 520, 130, 910, 210, 330, 118, 74, 96, 160][i]; });
  window.SRV = { list, pings }; window.INFO = I;
  window.S = { st: 'off', ms: 0, left: prem ? -1 : 2846, kexp: -1, sel: '', selp: prem, selb: false, act: '', dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: 0, pubg: false }; window.S0 = JSON.stringify(window.S); window.ACT = list[0].key;
  // — ýerli ýatda —
  localStorage.clear(); const set = (k, v) => { for (const q of ['tv.' + k, 'tv_' + k, k]) localStorage.setItem(q, JSON.stringify(v)); };
  set('lvl', { lv: 13, xp: 9120, cur: 8000, next: 12000 }); set('nick', own ? 'Atabay' : 'GoldenFalcon_21'); set('tags', { [DEV]: 'atabk', [D(2)]: 'xman3', [D(3)]: 'bravo' }); set('ownTag', role === 'eye' && !window.OWN0); set('first', now - 40 * DAY); set('top', [['Merdan', 214, 18, D(9)], ['Aýna_Gül', 121, 15, D(8)], ['Mergen', 90, 14, '0000000000a1'], ['Niýaz', 64, 12, D(1)], ['Rahym', 31, 9, D(12)]]);
  { const lv = {}, vb = {}; for (let i = 0; i < 16; i++) { lv[D(i)] = [i === 0 ? 20 : 3 + i, now]; vb[D(i)] = ['1.48.12', now]; } set('lvb', lv); set('verb', vb); }
  const day = (t) => { const x = new Date(t); return x.getFullYear() + '-' + (x.getMonth() + 1) + '-' + x.getDate(); };
  const use = {}; for (let i = 0; i < 24; i++) use[day(now - i * DAY)] = [320e6 + (i * 7919 % 13) * 91e6, 20e6]; set('usage', Object.fromEntries(Object.entries(use).map(([k, v]) => [k, Math.round(v[0] / 1024)]))); { const uh = {}; for (let i = 0; i < 24; i++) uh[day(now) + '-' + i] = (i * 53 % 17) * 9000; set('usageH', uh); }
  set('hist', [0, 1, 2, 3, 4].map((i) => ({ f: F[i][0], n: F[i][1], at: now - i * 7e6, dur: 1800 + i * 900, ms: 80 + i * 20, mb: 120 + i * 33 })));
  const dms = [[D(1), 'acc', 'Salam! 1 aýlyk — 70 TMT, belgimi iberýärin', 2], [D(3), 'acc', 'Sag bol dost 👍', 0], [D(6), 'in', '', 0], ['0000000000a1', 'acc', 'Bolýa, garaşýan', 0], [D(14), 'acc', 'Uzyn habar: şu wagt PUBG serwerine girip bilemok, näme etmeli diýip soramakçydym', 11]];
  const meta = {}; dms.forEach((q, i) => { meta[q[0]] = { lt: now - i * 5e6, un: q[3], ls: q[2] }; }); set('dmMeta', meta);
  const EV = window.EV = [];
  const gm = [[D(2), 'Salam hemmä! Täze wersiýa gowy eken'], [D(3), 'PUBG-da 90 ms, zor'], ['0000000000a1', 'Salam, garaşyň 1 minut — ms beren serwere birikýär'], [DEV, 'Hemmäňize sag boluň'], [DEV, 'Kim synap gördi?'], [D(8), 'Men synadym, YouTube derrew açyldy. Dünýä aýlanýan eken indi, juda owadan bolupdyr!'], [D(5), 'Premium gerek bolsa ýazyň'], [D(9), 'spam spam'], [D(4), 'Näme üçin mende 300 ms?'], [D(3), 'Awtomatik goý, özi saýlaýar']];
  EV.push({ k: 'g', list: gm.map((q, i) => ({ id: 'g' + i, i: q[0], n: q[0] === DEV ? 'Atabay' : q[0] === '0000000000a1' ? 'Mergen' : NM[+('0x' + q[0][1]) - 2] || 'Niýaz', t: q[1], time: ts - 900 + i * 70, lv: q[0] === DEV ? 13 : 5 + i, v: '1.48.12', rp: i === 5 ? { n: 'Bravo_Lion', t: 'PUBG-da 90 ms, zor', id: 'g1' } : undefined })) });
  EV.push({ k: 'dm', peer: D(1), full: 1, st: 'acc', list: [[DEV, 'Salam, Premium almakçy'], [D(1), 'Salam! 1 aýlyk — 70 TMT'], [D(1), 'Telefon belgiňizi ýazyň, 0804 arkaly töleýärsiňiz'], [DEV, 'Bolýar, häzir']].map((q, i) => ({ id: 'd' + i, t: ts - 600 + i * 60, f: q[0], x: q[1] })) });
  [2, 3, 5].forEach((i) => EV.push({ k: 'prof', dev: D(i), n: NM[i - 2], dm: 1 }));
  if (own || sel) { const us = {}; for (let i = 0; i < 14; i++) us[D(i)] = { name: NM[i], code: 'TM-7K3Q' + i, model: 'Samsung Galaxy A' + (14 + i), ver: '1.48.12', lang: ['tk', 'ru'][i % 2], first: '02.11.2026', seen: '14:2' + (i % 10), l: ts - i * 300, key: i % 3 ? '—' : '12 gün', inv: i, ban: i === 9, xp: 900 * i };
    const A = { me: I.admMe, tk: [], us, preq: [{ id: 'q1', dev: D(4), n: 'Näzik', plan: 'm', ts: ts - 400, at: '14:20', st: 'new' }, { id: 'q2', dev: D(7), n: 'Dowlet777', plan: 'y', ts: ts - 900, at: '14:11', st: 'done', by: 'Niýaz' }], prem: [2, 3, 4, 6].map((i) => ({ dev: D(i), n: NM[i - 2], exp: ts + i * 9e5, left: (i * 7) + ' gün', by: 'Niýaz' })), plans: [[7, 50], [30, 100], [365, 700]], sess: 60, fast: false,
      bans: [{ dev: D(9), n: 'Merdan', code: 'TM-9QQ12', ver: '1.48.11', at: '21.12' }], pay: { t: '', img: '' }, codes: [{ id: 'c1', code: 'ADM-••••-7703', role: 'h', name: 'Niýaz', perm: 'sel', u: D(1), h: [], seen: '14:22', vpn: true, made: 12, ok: true, exp: 0, pg: 7, dn: 'Niýaz' }, { id: 'c2', code: 'ADM-••••-1190', role: 'h', name: 'Kerim', perm: 'all', u: D(5), h: [], seen: '09:10', vpn: false, made: 2, ok: true, exp: 0, pg: 2, dn: 'KerimBek' }], notes: ['Bahalar üýtgedi'],
      sales: [{ n: 'Niýaz', w: 4, m: 21, y: 3, o: 0, t: 28 }, { n: 'Kerim', w: 1, m: 5, y: 0, o: 0, t: 6 }], buys: [2, 3, 4, 6, 7, 8].map((i) => ({ dev: D(i), n: NM[i - 2], d: [7, 30, 365][i % 3], by: 'Niýaz', at: '2' + (i % 4) + '.12' })), aiOn: true, aiKey: true, aiCount: 42, sysOn: true, pgf: true, osel: true, tgu: 'https://t.me/x', pown: false, next: 300, stats: { users: 19842, today: 3120, vpn: 1248, new: 87, keys: 211, open: 0, ai: 42, admins: [2, 5] }, tgsrc: '', hsrc: {}, qsubs: [], qal: [], news: news.map((q) => { const j = JSON.parse(q.j); return { t: j.t, x: j.x, time: '14:00', img: '' }; }) };
    set('admA', A); set('admOn', true); window.ADM = A; EV.push({ k: 'adm', d: Object.assign({ a: 'get' }, A) }); }
  EV.push({ k: 'srv', ok: true });
  const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(window.INFO), servers: () => JSON.stringify(window.SRV), mig: () => '{}', dmList: () => JSON.stringify(dms.map((q, i) => ({ p: q[0], st: q[1], n: q[0] === '0000000000a1' ? 'Mergen' : NM[(+('0x' + q[0][1]) || 2) - 2] || 'Niýaz' }))), keyInfo: () => JSON.stringify(window.KI || {}), take: () => { const x = JSON.stringify(window.EV); window.EV = []; return x; }, img: () => '', musOn: () => false, codeOf: () => 'TM-7K3Q9' };
  set('hist2', [...Array(14)].map((_, i) => ({ at: now - i * 13 * 3600000 - 3e6, f: F[i % 12][0], n: F[i % 12][1], dur: 900 + (i * 1371) % 7200, kb: 90000 + (i * 73311) % 900000 })));
  f.proof = (g) => { const on = window.S.st === 'on', q = [['yt', 1], ['ig', 0], ['tt', 0], ['tg', 0]]; q.forEach((x) => window.EV.push({ k: 'prf', g, w: 'd', s: x[0], r: window.PRF === 'bad' ? -1 : x[1] ? 210 : -1 })); if (on) { q.forEach((x) => window.EV.push({ k: 'prf', g, w: 'v', s: x[0], r: window.PRF === 'bad' ? -1 : 320 })); if (window.PRF !== 'bad') window.EV.push({ k: 'prf', g, loc: 'DE', ip: '1.1.1.1' }); } if (window.PRF !== 'run') window.EV.push({ k: 'prf', g, ph: 'done' }); };
  window.SENT = []; window.NB = new Proxy(f, { get: (t, k) => t[k] || ((...a) => { window.SENT.push([k, a]); return '{}'; }) });
};
const D = (i) => ('a' + i.toString(16) + 'c0ffee00112233').slice(0, 12);
// ady → ýagdaý (setState) ýa-da funksiýa
const SC = {
  esas_ocuk: {}, esas_acyk: { _on: 1 }, menyu: { menu: true }, dil: { fan: true },
  serw_free: { page: 'servers', svTab: 'free' }, serw_prem: { page: 'servers', svTab: 'prem' }, serw_pubg: { page: 'servers', svTab: 'pubg' }, serw_bagly: { page: 'servers', svTab: 'prem', _on: 1 },
  tizlik: { page: 'speed' }, tizlik_on: { page: 'speed', _on: 1 }, sazla: { page: 'settings' }, acar: { page: 'key' }, barada: { page: 'info' }, cagyr: { page: 'invite' }, paylas: { page: 'invite', sharing: true }, habarlar: { page: 'news' }, komek: { page: 'help' }, gecmis: { page: 'history' }, sowgat: { page: 'gift' }, baha: { page: 'rate' },
  dm_sanaw: { page: 'dms' }, dm: { page: 'dm', dmPeer: D(1) }, dm_hayys: { page: 'dm', dmPeer: D(6) }, vip: { page: 'vip' }, dereje: { page: 'rank' }, dereje_p: { page: 'rank', rkm: { t: 13, up: false } }, profil: { page: 'profile' }, profil2: { page: 'uprof', upDev: D(3) }, profil_mergen: { page: 'uprof', upDev: '0000000000a1' }, chat: { page: 'global' }, chat_menyu: { page: 'global', _long: 1 },
  prem: { psh: true, pstep: 1 }, prem2: { psh: true, pstep: 2 }, satyjy: { scSel: D(1) }, isle: { rq: true, rqTab: 'req' }, isle_prem: { rq: true, rqTab: 'prem' }, isle_satuw: { rq: true, rqTab: 'sales' }, acar_p: { keyOv: true }, tg: { tgSh: 'https://t.me/TurkmenVPN_Channel' }, sorag: { _ask: 1 }, toast: { _say: 1 }, yitdi: { _dead: 1 },
  adm: { page: 'admin', admOn: true, admTab: 'us' }, adm_ad: { page: 'admin', admOn: true, admTab: 'ad' }, adm_bot: { page: 'admin', admOn: true, admTab: 'bot' }, adm_u: { page: 'adm_u', admOn: true, admU: D(3) }, adm_b: { page: 'adm_b', admOn: true }, adm_ai: { page: 'adm_ai', admOn: true }, adm_bn: { page: 'adm_bn', admOn: true }, adm_l: { page: 'adm_l', admOn: true }, adm_x: { page: 'adm_x', admOn: true }, adm_k: { page: 'adm_k', admOn: true }, adm_or: { page: 'adm_or', admOn: true }, adm_giris: { page: 'global', admAsk: true },
  subut: { page: 'live' }, subut_on: { page: 'live', _on: 1 },
};
/** Gutudan çykýan / kesilen / gysylan zatlar. */
const probe = () => {
  const out = [], W = 390, H = innerHeight, vis = (e) => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && +c.opacity > 0.05; };
  const inScroll = (e, ax) => { for (let p = e.parentElement; p; p = p.parentElement) { const c = getComputedStyle(p); if ((ax === 'x' ? c.overflowX : c.overflowY) !== 'visible') return true; } return false; };
  const nm = (e) => (e.tagName.toLowerCase() + '.' + String(e.getAttribute('class') || '').trim().split(/\s+/).slice(0, 3).join('.') + ' «' + (e.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 30) + '»');
  document.querySelectorAll('#app *').forEach((e) => {
    if (e.closest('svg') || e.closest('.h2') || e.closest('.snow') || !vis(e)) return; const r = e.getBoundingClientRect(), c = getComputedStyle(e);
    const own = [...e.childNodes].some((n) => n.nodeType === 3 && n.nodeValue.trim());
    if (own) { const g = document.createRange(); g.selectNodeContents(e); const q = [...g.getClientRects()].filter((x) => x.width > 0); if (q.length) { const l = Math.min(...q.map((x) => x.left)), rr = Math.max(...q.map((x) => x.right)), t = Math.min(...q.map((x) => x.top)), b = Math.max(...q.map((x) => x.bottom));
      if ((l < -1 || rr > W + 1) && !inScroll(e, 'x')) out.push('ekrandan çykýar: ' + nm(e));
      const box = e.closest('button,.glass,.t-card,.t-row') || e, br = box.getBoundingClientRect(); if (box !== e || c.overflow === 'visible') if ((rr > br.right + 1.5 || l < br.left - 1.5) && c.textOverflow !== 'ellipsis') out.push('gutudan gapdala çykýar: ' + nm(e));
      if (b - t > 2 && (e.tagName === 'BUTTON' || e.closest('button')) && b > br.bottom + 1.5) out.push('gutudan aşak çykýar: ' + nm(e)); } }
    if (c.textOverflow === 'ellipsis' && e.scrollWidth > e.clientWidth + 1) out.push('… kesildi: ' + nm(e));
    if (e.parentElement) { const pc = getComputedStyle(e.parentElement); if (pc.display === 'flex' && pc.flexDirection === 'column' && c.flexShrink !== '0' && e.scrollHeight > e.clientHeight + 2 && c.overflowY !== 'visible' && c.overflowY !== 'auto') out.push('GYSYLDY: ' + nm(e)); }
    if (e.tagName === 'BUTTON' && r.bottom > 0 && r.top < H && (r.height < 27 || r.width < 27) && !e.closest('.mseg')) out.push('kiçi düwme ' + Math.round(r.width) + '×' + Math.round(r.height) + ': ' + nm(e));
  });
  return [...new Set(out)];
};
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 700));
  const b = await chromium.launch(), rep = {}; let shots = 0; const jobs = [];
  for (const role of ROLES) for (const lang of LANGS) jobs.push(async () => {
    const cx = await b.newContext({ viewport: { width: 390, height: H }, deviceScaleFactor: SCALE }), p = await cx.newPage(), errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 300))); p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text().slice(0, 300)); }); p.on('response', (r) => { if (r.status() >= 400 && !/favicon/.test(r.url())) errs.push(r.status() + ' ' + r.url()); });
    if (process.env.UNDEF) await p.route('**/dc.js', async (rt) => { let q = fs.readFileSync(UI + '/dc.js', 'utf8'); q = q.replace("const ks = path.split('.'); let v;", "const ks = path.split('.'); let v; if (!scope.some((o) => o && ks[0] in o) || (ks.length === 2 && !(ks[1] in Object(scope.slice().reverse().find((o) => o && ks[0] in o)[ks[0]] || { [ks[1]]: 1 })))) (window.UND = window.UND || {})[path] = (window.C && window.C.state.page) + (window.C && window.C.state.psh ? '/psh' : '');"); rt.fulfill({ contentType: 'text/javascript', body: q }); });
    await p.addInitScript(init, [role, lang, DEV, HR]); await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await p.waitForFunction(() => window.C && document.querySelector("#app").children.length, null, { timeout: 9000 }).catch((e) => { console.log("AÇYLMADY", [...new Set(errs)].slice(0, 6)); process.exit(1); }); await p.waitForTimeout(1500);
    await p.evaluate(() => { window.C.setState({ page: 'main' }); window.BASE = { page: 'main', menu: false, fan: false, psh: false, rq: false, scSel: null, keyOv: false, tgSh: null, cf: null, ma: null, toast: '', sharing: false, rkm: null, ask: null, admAsk: false, upDev: null, dmPeer: null }; });
    for (const nm of Object.keys(SC)) { if (ONLY.length && !ONLY.includes(nm)) continue; if (/^(adm|isle)/.test(nm) && nm !== 'adm_giris' && role !== 'eye' && role !== 'satyjy') continue;
      const st = Object.assign({}, SC[nm]), fl = {}; Object.keys(st).filter((k) => k[0] === '_').forEach((k) => { fl[k] = st[k]; delete st[k]; });
      await p.evaluate(([st, fl]) => { window.S = Object.assign(JSON.parse(window.S0), fl._on || fl._dead ? { st: 'on', ms: 82, act: window.ACT, dn: 2340000, up: 31000, rxT: 186e6, txT: 9e6, onAt: Date.now() - 1260000, dead: !!fl._dead } : {}); window.C.setState(Object.assign({}, window.BASE, st)); if (fl._ask) window.C.confirm('Hakykatdanam programmadan çykmakçymy? VPN öçer.', 'Hawa', () => {}, true); if (fl._say) window.C.say('✓ Göçürildi: TM-ABCDE'); }, [st, fl]);
      await p.waitForTimeout(fl._on || fl._dead ? 3000 : nm === 'subut' ? 900 : 420);
      if (fl._long) { await p.evaluate(() => { const e = document.querySelectorAll('.gb-o')[1]; if (e) { const r = e.getBoundingClientRect(); ['pointerdown'].forEach((t) => e.dispatchEvent(new PointerEvent(t, { bubbles: true, clientX: r.left + 20, clientY: r.top + 10 }))); } }); await p.waitForTimeout(900); }
      const f = OUT + '/' + nm + (ROLES.length > 1 ? '_' + role : '') + (LANGS.length > 1 ? '_' + lang : ''); await p.screenshot({ path: f + '.png' }); shots++;
      const pr = await p.evaluate(probe); if (pr.length) rep[nm + ' ' + role + ' ' + lang] = pr;
      // uzyn sahypa — aşagyny hem al
      if (process.env.FULL) { const n = await p.evaluate(() => { const L = [...document.querySelectorAll('.pg,.pg *,.psh,.n-pg,.n-shb,.n-dr,.rkm,.tgc *')].filter((e) => { const c = getComputedStyle(e); return /auto|scroll/.test(c.overflowY) && e.scrollHeight > e.clientHeight + 40 && e.clientHeight > 200; })[0]; window.SCR = L; return L ? Math.min(4, Math.ceil((L.scrollHeight - L.clientHeight) / (L.clientHeight - 60))) : 0; });
        for (let i = 1; i <= n; i++) { await p.evaluate((i) => { window.SCR.scrollTop = i * (window.SCR.clientHeight - 60); }, i); await p.waitForTimeout(160); await p.screenshot({ path: f + '~' + i + '.png' }); shots++; } if (n) await p.evaluate(() => { window.SCR.scrollTop = 0; }); }
    }
    if (process.env.UNDEF) { const u = await p.evaluate(() => window.UND || {}); rep['BELLI DÄL ' + role + ' ' + lang] = Object.keys(u).map((k) => k + ' @' + u[k]); }
    if (errs.length) rep['ÝALŇYŞ ' + role + ' ' + lang] = [...new Set(errs)]; await cx.close(); });
  let i = 0; await Promise.all([0, 1, 2, 3].map(async () => { while (i < jobs.length) await jobs[i++](); }));
  const n = Object.values(rep).reduce((a, q) => a + q.length, 0); fs.writeFileSync(OUT + '/hasabat.json', JSON.stringify(rep, null, 1)); console.log(shots + ' surat, ' + n + ' bellik'); if (process.env.V) Object.keys(rep).forEach((k) => { console.log('— ' + k); rep[k].slice(0, +process.env.V || 8).forEach((x) => console.log('   ' + x)); });
  await b.close(); srv.kill(); process.exit(0);
})();
