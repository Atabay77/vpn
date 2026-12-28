// 1.50.12 — düwmeleriň üstündäki gar (ui/snow.js): üýşýärmi, basanda dökülýärmi, dynç wagty 0 kadrmy, düwmä päsgel bermeýärmi, ❄ öçende ýitýärmi.
// Ulanylyşy: node tools/test_gar.js [surat bukjasy]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const path = require('path'), fs = require('fs');
const UI = path.join(__dirname, '../android/app/src/main/assets/ui'), OUT = process.argv[2] || '', PORT = 8600 + Math.floor(Math.random() * 90), DEV = '0123456789ab', DAY = 86400000;
const src = fs.readFileSync(path.join(__dirname, 'test_ui_14810.js'), 'utf8'), init = (0, eval)('(' + /const init = ([\s\S]*?\n\});?\n/.exec(src)[1].replace(/;$/, '') + ')');   // ýasama NB — şol bir synagdan
let ok = 0, bad = 0; const chk = (n, c, x) => { if (c) ok++; else { bad++; console.log('❌ ' + n + (x !== undefined ? ' → ' + JSON.stringify(x) : '')); } };
const LV = { lvl: { lv: 13, xp: 9000, next: 12000 } }, R = { free: { I: { prem: false, news: [] }, LS: LV }, prem: { I: { prem: true, pexp: 'p30' }, S: { left: -1 }, LS: LV }, eye: { I: { prem: true, pexp: -1, roles: { [DEV]: ['o', 'Owner'] } }, S: { left: -1 }, LS: Object.assign({ ownTag: true }, LV) } };
const st = (p) => p.evaluate(() => window.SNOW.st());
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 600));
  const b = await chromium.launch(); if (OUT) fs.mkdirSync(OUT, { recursive: true });
  const open = async (role, lang, hr, ny, H, S0, W) => {
    const cx = await b.newContext({ viewport: { width: W || 390, height: H || 762 }, deviceScaleFactor: 2, hasTouch: true }), p = await cx.newPage(); p.er = []; p.on('pageerror', (e) => p.er.push(String(e))); p.on('console', (m) => { if (m.type() === 'error' && !/favicon|404/.test(m.text())) p.er.push(m.text()); });
    await p.addInitScript(() => { window.RAF = 0; const q = window.requestAnimationFrame; window.requestAnimationFrame = (f) => { window.RAF++; return q.call(window, f); }; const d = CanvasRenderingContext2D.prototype.clearRect; window.DRW = 0; CanvasRenderingContext2D.prototype.clearRect = function () { window.DRW++; return d.apply(this, arguments); }; });
    await p.addInitScript(init, [R[role], lang, hr, ny, DEV, DAY]); if (S0) await p.addInitScript((q) => { Object.assign(window.S, q); }, S0);
    await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await p.waitForFunction(() => document.querySelector('.h2-cb'), null, { timeout: 9000 }); return p; };
  const shot = async (p, n) => { if (OUT) await p.screenshot({ path: OUT + '/' + n + '.png' }); };
  const jobs = [];
  // 1) üýşmek → basmak → täzeden üýşmek → dynç
  jobs.push(async () => {
    const p = await open('free', 'tk', 23, true); await p.waitForTimeout(2000); await shot(p, 'a_2sek'); const s1 = await st(p); chk('2 sek: gar başlady', s1.t && s1.p.some((q) => q.mx > 0.4) && s1.p.every((q) => q.mx < 5), s1);
    await p.waitForTimeout(6000); await shot(p, 'b_8sek'); await p.evaluate(() => window.SNOW.run(60)); await p.waitForTimeout(700); await shot(p, 'c_doly'); const s2 = await st(p); chk('doly: 7 düwmede hem gar', s2.p.length === 7 && s2.p.every((q) => q.full && q.mx > 2.5), s2); chk('doly: sagat durdy', !s2.t && !s2.r, s2);
    const d0 = await p.evaluate(() => window.DRW); await p.waitForTimeout(2500); chk('dynç: 0 çyzgy', (await p.evaluate(() => window.DRW)) === d0);
    const pw = await p.locator('.h2-bar').boundingBox(); await p.mouse.move(pw.x + 90, pw.y - 4); await p.mouse.down(); await p.waitForTimeout(130); await shot(p, 'd_dokuldi'); const s3 = await st(p); chk('basanda böleklere bölündi', s3.r && s3.n > 3, s3); await p.mouse.move(pw.x + 190, pw.y - 4, { steps: 9 }); await p.waitForTimeout(120); await shot(p, 'e_syrdy'); await p.mouse.up();
    await p.waitForTimeout(1500); await shot(p, 'f_yzy'); const s4 = await st(p); chk('1,5 sek-den bölekler gutardy, gar täzeden üýşýär', !s4.r && !s4.n && s4.t, s4); chk('ýalňyş ýok', !p.er.length, p.er);
    // düwmeler öňki ýaly basylýar
    await p.evaluate(() => { window.CALLS.length = 0; }); await p.touchscreen.tap(195, pw.y - 78 + 0); await p.waitForTimeout(300); chk('birikdirme düwmesi basylýar', (await p.evaluate(() => window.CALLS.length)) > 0);
    await p.locator('.h2-bb').first().click(); await p.waitForTimeout(400); chk('Serwerler açyldy, gar ýok', !(await p.locator('.h2-kr').count())); await p.evaluate(() => window.C.setState({ page: 'main' })); await p.waitForTimeout(300); const s5 = await st(p); chk('yza gelende gar ýerinde', s5.p.length >= 6 && s5.p.some((q) => q.mx > 2.5), s5);
    await p.locator('.h2-fbr').first().click(); await p.waitForTimeout(300); chk('❄ öçdi — gar ýok', !(await p.locator('.h2-kr').count()) && !(await st(p)).t); await shot(p, 'g_ocuk'); await p.locator('.h2-fbr').first().click(); await p.waitForTimeout(500); const s6 = await st(p); chk('❄ ýandy — başdan üýşýär', s6.t && s6.p.every((q) => q.mx < 1), s6);
    chk('ýalňyş ýok (soň)', !p.er.length, p.er); await p.context().close(); });
  // 2) ýagdaýlar: gar düwmäniň üstünden çykmaýar, goňşa degmeýär (ölçeg canvas-dan)
  const V = [['free', 'ru', 13, 640], ['prem', 'tr', 19, 762], ['eye', 'tk', 23, 900], ['eye', 'ru', 13, 640], ['prem', 'tk', 23, 700, { st: 'on', ms: 82, act: 'de1', onAt: 1 }], ['free', 'tr', 23, 800, { st: 'on', ms: 82, act: 'de1' }], ['free', 'ru', 19, 762, { st: 'wait' }], ['prem', 'ru', 23, 762, { st: 'on', ms: 82, act: 'ae1', dead: true }], ['free', 'tk', 13, 762, null, 360], ['eye', 'tr', 23, 850, null, 412]];
  V.forEach((v, i) => jobs.push(async () => {
    const p = await open(v[0], v[1], v[2], true, v[3], v[4], v[5]); await p.waitForTimeout(900); await p.evaluate(() => window.SNOW.run(60)); await p.waitForTimeout(v[4] ? 2600 : 300); await p.evaluate(() => window.SNOW.run(60)); await shot(p, 'v' + i + '_' + v.slice(0, 4).join('_') + (v[4] ? '_' + v[4].st : ''));
    const q = await p.evaluate(() => {   // gar pikselleri düwmäniň üstki gyrasyndan näçe aşak düşýär we ýazga degýärmi
      const R = document.querySelector('.h2').getBoundingClientRect(), s = R.width / 390, out = []; const txt = []; const w = document.createTreeWalker(document.querySelector('.h2'), NodeFilter.SHOW_TEXT); let n;
      while ((n = w.nextNode())) { if (!n.nodeValue.trim()) continue; const e = n.parentElement, c = getComputedStyle(e); if (c.visibility === 'hidden' || +c.opacity < 0.1 || e.closest('.h2-tag') || e.closest('.h2-slot')) continue; const g = document.createRange(); g.selectNodeContents(n); [].forEach.call(g.getClientRects(), (r) => { if (r.width) { const k = (r.height - parseFloat(c.fontSize) * 0.74 * s) / 2; txt.push([n.nodeValue.trim().slice(0, 14), r.left, r.right, r.top + k, r.bottom - k]); } }); }
      document.querySelectorAll('.h2-kr').forEach((c) => { const r = c.getBoundingClientRect(), k = c.width / r.width, d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; const a = (x, y) => d[(y * c.width + x) * 4 + 3];
        txt.forEach((t) => { let m = 0; for (let y = Math.max(0, Math.ceil((t[3] - r.top) * k)); y < Math.min(c.height, (t[4] - r.top) * k); y++) for (let x = Math.max(0, Math.ceil((t[1] - r.left) * k)); x < Math.min(c.width, (t[2] - r.left) * k); x += 2) if (a(x, y) > 120) m++; if (m) out.push([t[0], m]); }); });
      return out; });
    chk(v.join(' ') + ': gar ýazga degmeýär', !q.length, q); chk(v.join(' ') + ': ýalňyş ýok', !p.er.length, p.er); const s = await st(p); chk(v.join(' ') + ': ähli gar doly', s.p.length >= 6 && s.p.every((z) => z.full), s); await p.context().close(); }));
  // 3) ýeňil görnüş we «hereket az» sazlamasy
  jobs.push(async () => { const p = await open('free', 'tk', 23, true); await p.evaluate(() => document.documentElement.classList.add('lite')); await p.waitForTimeout(1500); const s = await st(p); chk('lite: gar üýşýär', s.t && s.p.length === 7, s); await p.context().close(); });
  jobs.push(async () => { const p = await open('free', 'tk', 23, false); await p.waitForTimeout(700); chk('Ýeni ýyl ýok — canvas ýok', !(await p.locator('.h2-kr').count())); await p.context().close(); });
  let i = 0; await Promise.all([0, 1, 2, 3].map(async () => { while (i < jobs.length) { const j = jobs[i++]; try { await j(); } catch (e) { bad++; console.log('❌ ' + String(e).slice(0, 300)); } } }));
  console.log('Jemi: ' + ok + ' ✅ / ' + bad + ' ❌'); await b.close(); srv.kill(); process.exit(bad ? 1 : 0);
})();
