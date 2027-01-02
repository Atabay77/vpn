// 02.01.2027 — Global chatda AI-nyň goşýan «Premium nädip almaly?» 1-2-3 suraty (subbot.py → GAI_PREM_IMG). Programmanyň öz ekranlaryndan alynýar.
// Suratda BAHA ÝOK (bahalar /fiyat bilen üýtgeýär) we hiç kimiň ady ýok. Ulanylyşy: node tools/prem_surat.js <bukja> → <bukja>/prem.png we subbot.py-daky GAI_PREM_IMG täzelenýär (python3 + Pillow)
const { chromium } = require('playwright'); const { spawn, spawnSync } = require('child_process'); const path = require('path'), fs = require('fs');
const UI = path.join(__dirname, '../android/app/src/main/assets/ui'), PORT = 8851, OUT = process.argv[2] || '/tmp/prem_surat', ME = '0123456789ab', SL = 'a00000000001'; fs.mkdirSync(OUT, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)), uri = (b) => 'data:image/png;base64,' + b.toString('base64');
const page = (A) => `<!doctype html><meta charset=utf-8><link rel=stylesheet href=fonts.css><style>*{box-sizing:border-box;margin:0}
body{width:480px;background:#060b1c;color:#f4f1ea;font:600 17px/1.35 Manrope,sans-serif;padding:26px 18px 20px}h1{font:800 27px/1.2 Montserrat,sans-serif;text-align:center;color:#ffd98a;margin-bottom:20px}
section{background:#101735;border-radius:22px;padding:16px;margin-bottom:14px}section>div{display:flex;gap:12px;align-items:center;margin-bottom:12px}section i{flex:none;width:38px;height:38px;border-radius:50%;background:linear-gradient(#ffd98a,#c98b2c);color:#1b1204;font:800 19px/38px Montserrat,sans-serif;text-align:center}
img{display:block;width:100%;border-radius:14px}</style><h1>Premium nädip almaly?</h1>` + A.map((q, n) => `<section><div><i>${n + 1}</i><p>${q[0]}</p></div><img src="${uri(q[1])}"></section>`).join('');
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: UI, stdio: 'ignore' }); await sleep(800); const b = await chromium.launch();
  try {
    const cx = await b.newContext({ viewport: { width: 390, height: 800 }, deviceScaleFactor: 2 }), p = await cx.newPage();
    await p.addInitScript(([ME, SL]) => {
      Date.prototype.getHours = () => 23;   // gije reňki
      window.I = { dev: ME, code: 'TM-ABCDE', ver: '', lang: 'tk', news: [], prem: false, pfree: true, online: 1200, inApp: 2300, roles: { [SL]: ['s', 'Satyjy'] }, tr: {}, sct: {} };
      window.S = { st: 'off', ms: 0, left: 3600, kexp: -1, sel: '', act: '', dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: 0 };
      const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(window.I), servers: () => '{"list":[],"pings":{}}', mig: () => '{}', dmList: () => '[]', keyInfo: () => '{}', take: () => '[]' };
      window.NB = new Proxy(f, { get: (t, k) => t[k] || (() => '{}') });
    }, [ME, SL]);
    await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await p.waitForFunction(() => window.C); await sleep(1500);
    // görkezilýän ýer — gyzyl-bürünç çarçuwa
    const ring = (q) => p.evaluate((q) => { const r = document.querySelector(q).getBoundingClientRect(), d = document.createElement('div'); d.className = 'RNG'; d.style.cssText = `position:fixed;z-index:9999;left:${r.left - 5}px;top:${r.top - 5}px;width:${r.width + 10}px;height:${r.height + 10}px;border:3.5px solid #ff4b3a;border-radius:20px;pointer-events:none`; document.body.appendChild(d); }, q),
      off = () => p.evaluate(() => document.querySelectorAll('.RNG').forEach((e) => e.remove())), box = (q) => p.evaluate((q) => { const L = q.map((x) => document.querySelector(x).getBoundingClientRect()); return [Math.min(...L.map((r) => r.top)), Math.max(...L.map((r) => r.bottom))]; }, q);
    const clip = async (t, h) => p.screenshot({ clip: { x: 0, y: Math.max(0, t), width: 390, height: h } }), A = [];
    await p.evaluate(() => { const y = document.querySelector('.h2-pr').getBoundingClientRect().bottom; document.querySelectorAll('.h2 *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.top > y && r.height < 70) e.style.visibility = 'hidden'; }); const w = document.createTreeWalker(document.querySelector('.h2-pr'), 4); for (let n; (n = w.nextNode());) if (/\d/.test(n.nodeValue)) n.parentElement.style.display = 'none'; });
    await ring('.h2-pr'); { const q = await box(['.h2-pr']); A.push(['Baş sahypada «Premium» düwmesine basyň', await clip(0, q[1] + 14)]); } await off();
    await p.evaluate(() => window.C.setState({ psh: true, pstep: 1, pplan: 'm' })); await sleep(700);
    const noPr = () => p.evaluate(() => { document.querySelectorAll('.pr-p,.pr-t em,.pr-n s').forEach((e) => { e.style.display = 'none'; }); document.querySelectorAll('.pr-n').forEach((e) => { if (/\d/.test(e.textContent)) e.textContent = 'Iň uzak möhlet'; });
      const w = document.createTreeWalker(document.querySelector('.n-sh'), 4); for (let n; (n = w.nextNode());) n.nodeValue = n.nodeValue.replace(/\s*·?\s*\d+\s*TMT/, ''); });
    await noPr(); await ring('.n-shf .n-b'); { const q = await box(['.pr-pl']), w = await box(['.n-shf .n-b']); const a = await clip(q[0] - 14, q[1] - q[0] + 24), c = await clip(w[0] - 12, w[1] - w[0] + 24); A.push(['Möhleti saýlaň we «Premium satyn al» basyň', a, c]); } await off();
    await p.evaluate(() => window.C.setState({ pstep: 2 })); await sleep(600); await noPr(); await ring('.n-shb .n-l'); { const q = await box(['.n-shb']); A.push(['Satyjyny saýlaň we oňa ýazyň — töläniňizden soň Premium özi açylýar', await clip(q[0], q[1] - q[0])]); }
    const txt = await p.evaluate(() => document.querySelector('.n-sh').textContent); if (/\d+\s*TMT/.test(txt)) throw new Error('baha galdy: ' + txt);
    const html = page(A), w = await cx.newPage(); await w.setViewportSize({ width: 480, height: 900 });
    const two = html.replace(uri(A[1][1]) + '">', uri(A[1][1]) + '" style="border-radius:14px 14px 0 0"><img style="border-radius:0 0 14px 14px" src="' + uri(A[1][2]) + '">');
    await w.route('**/_s.html', (r) => r.fulfill({ contentType: 'text/html', body: two })); await w.goto('http://127.0.0.1:' + PORT + '/_s.html'); await w.evaluate(() => document.fonts.ready); await sleep(400); await w.screenshot({ path: OUT + '/prem.png', fullPage: true });
    const o = spawnSync('python3', ['-c', `
import re, sys, io, base64
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB"); im = im.resize((720, round(im.height * 720 / im.width)), Image.LANCZOS); b = io.BytesIO(); im.save(b, "WEBP", quality=82, method=6)
s = open(sys.argv[2], encoding="utf-8").read(); s2, n = re.subn(r'(?m)^GAI_PREM_IMG = "[^"]*"', lambda m: 'GAI_PREM_IMG = "data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode() + '"', s); assert n == 1
open(sys.argv[2], "w", encoding="utf-8").write(s2); print("surat", im.size, len(b.getvalue()), "baýt")`, OUT + '/prem.png', path.join(__dirname, '../subbot.py')], { encoding: 'utf8' }); console.log(o.stdout + o.stderr);
  } finally { await b.close(); srv.kill(); }
})().catch((e) => { console.log(e); process.exit(1); });
