// 1.48.7: 🔑 düwmesi ähli ýagdaýlarda (Premium bar/ýok/♾, satyjy, eýesi, RU/TR, ID+@nik) hiç zat bilen çakyşmaýar; ýokarky bölegiň suratlary.
// Ulanylyşy: node tools/test_ui_1487.js android/app/src/main/assets/ui /tmp/out  (Playwright; http.server özi açylýar)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const UI = require('path').join(__dirname,'../../../android/app/src/main/assets/ui'), OUT = require('os').tmpdir(), PORT = 8821;
let ok = 0, bad = 0;
const chk = (n, c, x) => { if (c) ok++; else bad++; console.log((c ? '✅ ' : '❌ ') + n + (c ? '' : '   → ' + JSON.stringify(x))); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const LIST = [
  { key: 'p1', flag: '🇩🇪', country: 'Germany', title: 'p1', proto: 'VLESS', game: false, free: false },
  { key: 'p2', flag: '🇳🇱', country: 'Netherlands', title: 'p2', proto: 'VLESS', game: false, free: false },
  { key: 'p3', flag: '🇫🇮', country: 'Finland', title: 'p3', proto: 'VLESS', game: false, free: false },
  { key: 'p4', flag: '🇫🇷', country: 'France', title: 'p4', proto: 'VLESS', game: false, free: false },
  { key: 'f1', flag: '🇹🇷', country: 'Turkey', title: 'f1', proto: 'VLESS', game: false, free: true },
  { key: 'f2', flag: '🇵🇱', country: 'Poland', title: 'f2', proto: 'VLESS', game: false, free: true },
  { key: 'f3', flag: '🇸🇪', country: 'Sweden', title: 'f3', proto: 'VLESS', game: false, free: true },
  { key: 'g1', flag: '🇷🇺', country: 'Russia', title: 'g1', proto: 'VLESS', game: true, free: false },
  { key: 'g2', flag: '🇷🇺', country: 'Russia 2', title: 'g2', proto: 'VLESS', game: true, free: false },
];
const PINGS = { p1: 120, p2: -1, p4: -1, f1: 200, f2: -1, g1: 150, g2: -1 };   // p3, f3 — ölçenmedik

async function page(b, opt) {
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const errs = []; p.on('pageerror', (e) => errs.push(String(e)));
  await p.addInitScript((o) => {
    if (o.tags) try { localStorage.setItem('tv.tags', JSON.stringify(o.tags)); } catch (e) {}
    Date.prototype.getHours=function(){return o.hr};window.SENT = []; window.EV = [];
    window.S = { st: 'off', ms: 0, left: 3600, kexp: -1, sel: o.sel || '', selp: false, selb: false, act: '', dn: 0, up: 0, dl: -1, sess: 60, rxT: 0, txT: 0, onAt: 0 };
    window.INFO = Object.assign({ dev: '0123456789ab', code: 'TM-ABCDE', ver: '1.48.6', lang: 'tk', news: [], prem: true, pexp: Date.now() + 5 * 86400000, pfree: true, roles: {} }, o.info || {});
    window.SRV = { list: o.list, pings: o.pings };
    const f = { state: () => JSON.stringify(window.S), info: () => JSON.stringify(window.INFO), servers: () => JSON.stringify(window.SRV), mig: () => '{}', dmList: () => '[]', keyInfo: () => JSON.stringify(o.ki || {}),
      take: () => { const x = JSON.stringify(window.EV); window.EV = []; return x; }, send: (j) => { window.SENT.push(j); }, img: (k, id) => { window.SENT.push('img:' + k + ':' + id); } };
    window.NB = new Proxy(f, { get: (t, k) => t[k] || (() => '{}') });
  }, opt);
  await p.goto('http://127.0.0.1:' + PORT + '/index.html'); await sleep(1500);
  return { p, errs };
}
const rows = (p) => p.evaluate(() => [...document.querySelectorAll('[data-sk]')].map((e) => e.getAttribute('data-sk') + ':' + (e.innerText.match(/(\d+ ms|n\/a|…|—)/) || [''])[0]));
const bodyHas = (p, t) => p.evaluate((x) => document.body.innerText.includes(x), t);



const T0=Date.now();(async()=>{const srv=spawn('python3',['-I','-m','http.server',String(PORT),'--bind','127.0.0.1','-d',UI],{stdio:'ignore'}),s2=spawn('python3',['-I','-m','http.server','8822','--bind','127.0.0.1','-d',__dirname+'/../page'],{stdio:'ignore'});await sleep(700);const R={};
try{const prem={ny:false,prem:true,pexp:Date.now()+30*864e5};
const job=async(n,open,press)=>{const b=await chromium.launch();try{const p=await open(b);const c=await p.context().newCDPSession(p);await c.send('Performance.enable');await c.send('Emulation.setCPUThrottlingRate',{rate:4});await sleep(1300);const g=async()=>{const m=Object.fromEntries((await c.send('Performance.getMetrics')).metrics.map(m=>[m.name,m.value]));return [m.TaskDuration,m.Timestamp]};const seg=async ms=>{const a=await g();await sleep(ms);const z=await g();return ((z[0]-a[0])/(z[1]-a[1])*100).toFixed(1)};
const o=[await seg(2500)];await press(p,'con');o.push(await seg(2800));await press(p,'on');o.push(await seg(2400));await sleep(1500);o.push(await seg(2500));R[n]=o}finally{await b.close()}};
const W=[['Şimdiki',async b=>{const {p}=await page(b,{list:LIST,pings:PINGS,info:prem,hr:23});await sleep(1500);return p},(p,s)=>p.evaluate(x=>Object.assign(window.S,x),s=='con'?{st:'con',sel:'p1',act:'p1'}:{st:'on',ms:120,sel:'p1',act:'p1',onAt:Date.now()-754000,dn:2400000,up:310000,left:-1})]];
for(const d of [1,2,3,4,5])W.push(['Örnek '+d,async b=>{const q=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2});await q.goto('http://127.0.0.1:8822/_lab.html?d='+d+'&st=off');await q.evaluate(()=>window.RDY);await sleep(700);return q},(p,s)=>p.evaluate(s=>set({st:s}),s)]);
const run=async()=>{for(let w;w=W.shift();)await job(...w)};await Promise.all([run(),run()]);
console.log('ana iş %  (4x yavaş işlemci)   kapalı | bağlanıyor | bağlandı anı | bağlı duruyor');for(const n of Object.keys(R).sort())console.log(n.padEnd(10),R[n].map(x=>x.padStart(6)).join(' | '))
}finally{srv.kill();s2.kill();console.log(((Date.now()-T0)/1000).toFixed(0)+' sn')}})()
