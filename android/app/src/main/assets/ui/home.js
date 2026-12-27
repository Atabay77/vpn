/* 1.48.10: baş ekran «Ateşden doglan» — hasap bölegi. Görnüşi main.dc.html-de (.h2 …), ýurt nokatlary geo.js-de, asyl tasarym tools/ana_ekran (2-nji nusga). */
(function () {
  'use strict';
  const L = { tk: ['Açar', 'onlaýn', 'Habar ýazyň', 'VPN-de', 'Protokol'], ru: ['Ключ', 'онлайн', 'Напишите в чат', 'в VPN', 'Протокол'], tr: ['Anahtar', 'çevrimiçi', 'Mesaj yazın', 'VPN’de', 'Protokol'] };
  const G = window.GEO || {}, TM = G.TM || [620.8, 410.5, ''], K = 0.3, f = (x) => Math.round(x * 10) / 10, RT = {};
  let TK = '', TA = false;   // soňky habar we animasiýa klasy (a / b — her täze habarda bir gezek)
  let LR = null, RN = '';   // LR — soňky ýol, RN — ekrana goýlan ýol

  /** Kwadrat Bezye: çyzyk we uzynlygy (stroke-dasharray üçin; pathLength köne WebView-de ýok). */
  function arc(x, y, h) {
    const cx = (TM[0] + x) / 2, cy = (TM[1] + y) / 2 - Math.hypot(x - TM[0], y - TM[1]) * h; let l = 0, px = TM[0], py = TM[1];
    for (let i = 1; i <= 24; i++) { const t = i / 24, u = 1 - t, qx = u * u * TM[0] + 2 * u * t * cx + t * t * x, qy = u * u * TM[1] + 2 * u * t * cy + t * t * y; l += Math.hypot(qx - px, qy - py); px = qx; py = qy; }
    l = Math.ceil(l) + 2;
    return { d: 'M' + TM[0] + ' ' + TM[1] + 'Q' + f(cx) + ' ' + f(cy) + ' ' + x + ' ' + y, l: '--l:' + l + 'px;--nl:-' + l + 'px' };
  }
  function route(fc) {
    const k = String(fc || '').toUpperCase(); if (RT[k]) return RT[k];
    const c = k === 'TM' ? null : G[k]; if (!c) return (RT[k] = { on: false, x: TM[0], y: TM[1], o: '', s: '', sl: '', d: '', dl: '', pin: '', fc: fc || 'xx' });
    const a = arc(c[0], c[1], 0.58), b = arc(c[0], c[1], 0.139);
    return (RT[k] = { on: true, x: c[0], y: c[1], o: c[2] || '', d: a.d, dl: a.l, s: b.d, sl: b.l, pin: 'left:' + c[0] / 10 + '%;top:' + c[1] / 10 + '%', fc });
  }
  /** Ýurduň belligi: nokadyň aşagynda; Türkmenistanyň üstüni ýapsa — gapdala; ekrandan çykmaýar (şaryň guty koordinaty, 300×300, çepi 45). */
  function tag(rt, w) {
    const x = rt.x * K, y = rt.y * K, tx = TM[0] * K, ty = TM[1] * K, top = Math.min(y + 18, 236), h = w / 2;
    if (Math.abs(top + 11 - ty) < 32 && x - h < tx + 12 && x + h > tx - 12)
      return x <= tx ? 'right:' + f(300 - Math.max(w - 37, Math.min(x + w * 0.1, tx - 12))) + 'px;top:' + f(top - 5) + 'px' : 'left:' + f(Math.min(337 - w, Math.max(x - w * 0.1, tx + 12))) + 'px;top:' + f(top) + 'px';
    return 'left:' + f(Math.max(h - 37, Math.min(337 - h, x))) + 'px;top:' + f(top) + 'px;transform:translate(-50%,0)';
  }
  /** Beýiklige görä ýerler (390 inli ekran): gorizont, şaryň merkezi, çykýan ýeri. */
  function geom(H, prem) {
    const u = Math.max(390 / 1080, H / 1935), v = Math.max(390 / 1080, H / 2500), hz = H - 877 * u, ns = Math.max(0, 202 - (H - 1530 * v)), tp = Math.min(H < 760 && prem ? 153 : 182, H - 446);
    const Y = tp + 150 + Math.max(0, (H - 576 - tp) * 0.22), sy = H - 1530 * v + ns;
    return { ns, Y, v: '--Y:' + f(Y) + 'px;--a:' + f(H + 30 - Y) + 'px;--b:' + f(Math.max(hz + 84, Y + 96) - Y) + 'px;--hz:' + f(hz) + 'px;--sy:' + f(sy) + 'px;--s:' + f(sy - Y) + 'px' };
  }
  const strip = (t) => String(t || '').replace(/^[^\wА-яЁёÀ-ž]+/, '');

  /** r — ekran bahalary, s — ýagdaý, o = { H, prem, sess (minut), online } */
  function vals(r, s, o) {
    const tx = r.tx, on = s.st === 'on', dead = !!s.dead && on, T = L[s.lang] || L.tk, g = geom(o.H, o.prem), cur = r.cur || {}, off = r.offCard || {};
    // täze ýol: ilki ýerine goýulýar (h2-nort), indiki kadrda açylýar — şonda çyzyk çyzylyp, baýdak Dünýä göge göterilenden soň çykýar
    if (on) LR = route(cur.fc);
    const rt = LR || route(''), nw = on && rt.on && RN !== rt.fc; if (!on) RN = ''; else if (nw) { RN = rt.fc; requestAnimationFrame(() => requestAnimationFrame(() => DC.schedule())); }
    const ms = on && s.ms > 0 ? s.ms + ' ms' : '…', nm = String(cur.name || '');
    r.h2Ms = ms; r.h2MsOk = ms !== '…' && !dead; r.h2MsC = s.ms >= 800 ? 'h2-r' : s.ms >= 300 ? 'h2-y' : '';
    r.h2Prt = on ? o.prt || '' : ''; r.h2PrtL = T[4];   // 1.50.8 (eýesi): haýsy protokol bilen birikdi (diňe hakyky bagly serweriňki)
    r.h2Rt = Object.assign({ tag: rt.on ? tag(rt, 20 + nm.length * 7.1 + (r.h2MsOk ? 6 + ms.length * 7 : 0)) : '' }, rt); r.h2Tm = TM[2] || '';
    r.h2Time = on && !dead && !o.prem && r.timer !== '♾'; r.h2Hint = !!r.hintText && !r.h2Time;
    r.h2ArcOn = r.h2Time && r.showUl && o.sess > 0; r.h2Arc = r.h2ArcOn ? f(414.7 * Math.max(0, Math.min(1, s.left / (o.sess * 60)))) : 0;
    // kartalaryň çak beýikligi (3 dilde ölçeldi): iň ýokarkysy ýurduň belligine ýetse — bellik gizlenýär (ady aşakda hem bar)
    const cd = [r.deadOn && 111, r.ksHold && 95, r.tipOn && 80, r.noSv && 112, r.showUpd && 61, r.showNewsBan && 61, r.showWarn && 61].concat((r.qAlerts || []).map(() => 61)).filter(Boolean);
    const lo = o.H < 760 && !r.h2Time, top = o.H - 284 - Math.min(o.H - (lo ? 434 : 474), cd.reduce((a, h) => a + h + 8, -8)), card = cd.length && rt.on && top < g.Y - 150 + parseFloat((/top:([\d.]+)/.exec(r.h2Rt.tag) || [0, 0])[1]) + 29;
    r.h2Cls = 'h2 h2-' + (on ? 'on' : s.st === 'wait' ? 'con' : 'off') + (o.H < 760 ? ' h2-sm' : '') + (lo ? ' h2-lo' : '') + (dead ? ' h2-dead' : '') + (card ? ' h2-cd' : '') + (rt.on && !nw ? '' : ' h2-nort'); r.h2V = g.v;
    // 1.50.11 (eýesi): Premium düwmesi — aşaky setir: galan gün / mugt synag / iň arzan baha (hemmesi botdan)
    { const p0 = (r.pPlans || [])[0] || {}, li = s.lang === 'ru' ? 0 : s.lang === 'tr' ? 1 : 2, tr = !o.prem && r.trCan; r.h2PrC = o.prem ? 'h2-prh' : 'h2-vip'; r.h2PrD = !o.prem && !tr && p0.save || '';
      r.h2PrS = o.prem ? (r.premPillS === '♾' ? ['Бессрочно', 'Süresiz', 'Möhletsiz'][li] : r.premPillS) : tr ? r.trM + [' мин бесплатно', ' dk ücretsiz', ' min mugt'][li] : p0.price ? [ 'от ' + p0.price + ' TMT', p0.price + ' TMT’den', p0.price + ' TMT-dan'][li] : ''; }
    r.h2Rkl = (!o.prem && /\S{9}/.test(r.rkName || '') ? 'h2-rk0 ' : '') + (String(r.rkName || '').length > 10 ? 'h2-rkl' : '');   // h2-rk0: Premium düwmesiniň ýanynda sygmaýan uzyn söz — diňe nyşan we san
    r.h2M0 = r.pmCls ? 'h2-son' : ''; r.h2M1 = r.bhCls ? 'h2-son' : ''; r.h2M2 = r.frCls ? 'h2-son' : ''; r.h2Sg = r.pmCls ? 'h2-g0' : r.bhCls ? 'h2-g1' : r.frCls ? 'h2-g2' : 'h2-gx';
    r.h2Pon = s.pubg ? 'h2-pon' : ''; r.h2PgA = s.pubg ? 'true' : 'false'; r.h2PgS = String(r.pgSub || '').replace('● ', '');
    r.h2Dg = r.dgCls ? 'h2-act' : ''; r.h2Mu = r.muCls === 'mu-on' ? 'h2-act' : ''; r.h2Key = T[0];
    r.h2VnOn = o.vpn > 0; r.h2Vn = String(o.vpn).replace(/\B(?=(\d{3})+$)/g, ' '); r.h2VnT = T[3]; r.h2VnL = r.h2Vn + ' — ' + T[3];   // 1.50.3 (eýesi): diňe VPN-i açyk telefonlar («VPN barlagy» sahypasyndaky san); chatyň ýanyndaky san — programmanyň içindäkiler
    const sv = on ? cur : s.pick >= 0 ? off : {};
    r.h2SvF = sv.fc || ''; r.h2SvE = !sv.fc && sv.f ? sv.f : ''; r.h2SvB = !sv.f;
    r.h2Gift = strip(r.autoFreeT); r.h2Cap = r.homeFree ? '' : tx.sv_pickL; r.h2Q = strip(tx.q_title);
    r.h2Onl = s.lang === 'ru' ? 'Общий чат' : tx.p_global; r.h2In = o.online > 0 ? String(o.online).replace(/\B(?=(\d{3})+$)/g, ' ') : ''; r.h2InT = T[1]; r.h2InOn = !!r.h2In; { const lv = String(o.live || '').split(' '); r.h2Lv1 = lv[0] || ''; r.h2Lv2 = lv.slice(1).join(' '); r.h2LvC = (r.nyOk ? 'h2-lv2' : '') + (o.H < 640 && cd.length ? ' h2-lv0' : ''); r.h2Me = o.me || 'Profil'; r.h2Mc = r.h2Me.length > 15 ? 'h2-ml' : ''; }   // 25.12.2026 (eýesi): «VPN barlagy» sagdaky nyşan, ýokarky ýazgy profili açýar
      // 1.49.3 (eýesi): san ýene Global chat ýerinde — programmanyň içindäkiler (VPN öçük hem); ýokarda diňe «VPN barlagy»
    const tk = (r.ticker || []).filter((q) => q.n && q.n !== '🌐').slice(-2), id = tk.length ? tk[tk.length - 1].id : ''; r.h2Tk = tk.length ? tk.map((q) => ({ n: q.n + ':', t: String(q.t || '').replace(/\s+/g, ' ') })) : [{ n: '', t: T[2] }];
    if (id !== TK) { if (TK) TA = !TA; else TA = null; TK = id; } r.h2TkC = TA == null || !id ? '' : TA ? 'h2-fa' : 'h2-fb2';   // 1.49.3: soňky iki habar; täzesi gelende bir gezek aşakdan süýşýär
    if (window.GLOBE) window.GLOBE.sync(on, rt.on ? rt.fc : '', (o.co || {})[String(rt.fc || '').toUpperCase()]);   // 1.49.0: elde aýlanýan Dünýä
  }
  window.HOME = { vals, geom, route, tag };
})();
