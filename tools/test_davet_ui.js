// Dost kody (ref) — programmanyň ekrany. Ulanylyşy: cd android/app/src/main/assets/ui && python3 -m http.server 8765 &
//   node tools/test_davet_ui.js /tmp  (Playwright; 45 sn garaşmak synagda 0,5 sn)
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const out = process.argv[2];
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  const errs = []; p.on('pageerror', (e) => errs.push(String(e)));
  await p.addInitScript(() => {
    window.SENT = []; window.EV = [];
    const st = window.setTimeout; window.setTimeout = (f, ms, ...a) => st(f, ms === 45000 ? 500 : ms, ...a);
    const S = { st: 'off', ms: 0, left: 3600, kexp: -1, sel: '', selp: true, act: '', dn: 0, up: 0, dl: -1, sess: 60 };
    const f = { state: () => JSON.stringify(S), info: () => JSON.stringify({ dev: '0123456789ab', code: 'TM-ABCDE', ver: '1.47.75', lang: 'tk', news: [], prem: false, pexp: -1, pfree: true, roles: {} }),
      servers: () => JSON.stringify({ list: [], pings: {} }), mig: () => '{}', dmList: () => '[]',
      take: () => { const x = JSON.stringify(window.EV); window.EV = []; return x; }, send: (j) => { window.SENT.push(j); } };
    window.NB = new Proxy(f, { get: (t, k) => t[k] || (() => '{}') });
  });
  await p.goto('http://127.0.0.1:8765/index.html'); await p.waitForTimeout(1500);
  const msg = () => p.evaluate(() => { const el = [...document.querySelectorAll('#rc1')][0]; const box = el && el.closest('div').parentElement.parentElement; const m = box && [...box.querySelectorAll('div')].find((d) => /Barlan|Jogap gelmedi|Kabul|nädogry/.test(d.textContent) && d.children.length === 0); return m ? m.className + ' | ' + m.textContent : '(yok)'; });
  await p.evaluate(() => window.C.setState({ page: 'invite', refIn: 'TM-AAAAA' })); await p.waitForTimeout(400);
  await p.evaluate(() => window.C.submitRef()); await p.waitForTimeout(150);
  console.log('1 gönderildi:', JSON.stringify(await p.evaluate(() => window.SENT.filter((j) => j.includes('"ref"')))), '|', await msg());
  await p.waitForTimeout(900);
  console.log('2 45 sn sonra (cevap yok):', await msg());
  await p.screenshot({ path: out + '/ref_slow.png' });
  await p.evaluate(() => window.C.submitRef()); await p.waitForTimeout(150);
  console.log('3 tekrar bastı:', await msg(), '| ref sayısı:', await p.evaluate(() => window.SENT.filter((j) => j.includes('"ref"')).length));
  await p.evaluate(() => { window.EV.push({ k: 'in', m: { k: 'refok', c: 'TM-AAAAA' } }); }); await p.waitForTimeout(2500);
  console.log('4 geç gelen refok:', await msg(), '| refSet:', await p.evaluate(() => window.C.state.refSet));
  await p.waitForTimeout(900);
  console.log('5 refok sonrası:', await p.evaluate(() => { const t = document.body.innerText; return JSON.stringify({ kabul: t.includes('Kabul edildi: TM-AAAAA'), jogapYok: t.includes('Jogap gelmedi'), barlan: t.includes('Barlanýar') }); }));
  await p.screenshot({ path: out + '/ref_ok.png' });
  console.log('hatalar:', errs);
  await b.close();
})();
