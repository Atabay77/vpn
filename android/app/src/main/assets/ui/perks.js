/* 25.12.2026 (1.50.0): profilde «onlaýn / soňky giren wagty» we wersiýa, eýesiniň aýratyn görnüşi, Premium-yň täze mümkinçilikleri
   (söhbetde öz reňki, «Profilime kim seretdi»). Hasap şu ýerde, görnüşi ui.css-iň soňunda («perks»), app.js renderVals-dan çagyrylýar. */
(function () {
  'use strict';
  const L3 = (l, tk, ru, tr) => (l === 'ru' ? ru : l === 'tr' ? tr : tk), two = (n) => (n < 10 ? '0' : '') + n;
  const SEEN = {};   // telefon → [iň soňky giren wagty (0 — içerde), haçan soraldy]
  let PS = {}, PV = null, pvAt = 0;   // başgalaryň Premium reňkleri; meniň profilime seredenler
  const NAMES = [['Adaty', 'Обычный', 'Normal'], ['Altyn', 'Золото', 'Altın'], ['Ot', 'Огонь', 'Ateş'], ['Gül', 'Роза', 'Gül'], ['Ametist', 'Аметист', 'Ametist'], ['Asman', 'Небо', 'Gökyüzü'], ['Zümerret', 'Изумруд', 'Zümrüt'], ['Buz', 'Лёд', 'Buz'], ['Älemgoşar', 'Радуга', 'Gökkuşağı']];
  const N = NAMES.length - 1;   // bot: PST_N

  /** Botdan gelen habarlar. Üýtgeşme bolsa true. */
  function ev(m, LS) {
    if (m.k === 'lvs') { const tn = Date.now(), A = m.a || {}; let ch = false;
      Object.keys(A).forEach((d) => { const a = +A[d]; if (!(a >= 0)) return; SEEN[d] = [a === 0 ? 0 : tn - a * 1000, tn]; });
      if (m.s) { Object.keys(m.m || {}).forEach((d) => { const n = +m.s[d] || 0; if ((PS[d] || 0) !== n) { ch = true; if (n) PS[d] = n; else delete PS[d]; } }); if (ch) LS.set('pstl', PS); }
      return true; }
    if (m.k === 'pst') { LS.set('pst', m.ok ? +m.n || 0 : 0); return true; }
    if (m.k === 'pvs') { PV = { n: +m.n || 0, p: !!m.p, l: Array.isArray(m.l) ? m.l : [], at: Date.now() }; return true; }
    return false;
  }
  const load = (LS) => { PS = LS.get('pstl', {}) || {}; };
  /** Profil açylanda botdan soramaly my (60 sn-dan köne bolsa). */
  const stale = (d) => !SEEN[d] || Date.now() - SEEN[d][1] > 60000;

  const ago = (ms, l) => { const mn = Math.floor(ms / 60000); return mn < 60 ? L3(l, Math.max(1, mn) + ' min öň', Math.max(1, mn) + ' мин назад', Math.max(1, mn) + ' dk önce') : ''; };
  const when = (t, l) => { const now = Date.now(), a = ago(now - t, l); if (a) return a; const x = new Date(t), hm = two(x.getHours()) + ':' + two(x.getMinutes()), k = (q) => q.getFullYear() + '-' + q.getMonth() + '-' + q.getDate();
    if (k(x) === k(new Date(now))) return L3(l, 'şu gün ' + hm, 'сегодня в ' + hm, 'bugün ' + hm); if (k(x) === k(new Date(now - 86400000))) return L3(l, 'düýn ' + hm, 'вчера в ' + hm, 'dün ' + hm);
    const dt = two(x.getDate()) + '.' + two(x.getMonth() + 1); return x.getFullYear() === new Date(now).getFullYear() ? dt + ' ' + hm : dt + '.' + x.getFullYear(); };
  /** {on, t, cls} — profiliň ýokarsyndaky ýagdaý. */
  function seen(d, l) { const q = SEEN[d]; if (!q) return { on: false, t: '', cls: '' };
    const onl = q[0] === 0 && Date.now() - q[1] < 360000; if (onl) return { on: true, t: L3(l, 'Häzir onlaýn', 'В сети', 'Çevrimiçi'), cls: 'on' };
    return { on: true, t: L3(l, 'Soňky gezek ', 'Был(а) ', 'Son görülme ') + when(q[0] || q[1], l), cls: '' }; }

  const mineSt = (LS) => Math.min(N, Math.max(0, +LS.get('pst', 0) || 0));
  /** Söhbetdäki reňk: 0 — ýok. */
  const style = (d, me, prem, LS) => (!prem ? 0 : d === me ? mineSt(LS) : Math.min(N, PS[d] || 0));

  /** o = { C, NB, INFO, LS, me, own (eýesi hökmünde görünýär), isOwn (eýesi), ava, page, up (açyk profil), isPrem } */
  function vals(r, s, o) {
    const l = s.lang, C = o.C, prem = !!o.INFO.prem;
    const vf = { t: L3(l, 'Tassyklanan hasap', 'Подтверждённый аккаунт', 'Onaylı hesap'), s: L3(l, 'Türkmen VPN-iň resmi eýesi', 'Официальный владелец Türkmen VPN', 'Türkmen VPN’in resmî sahibi') };
    r.vf = vf;
    // başga adamyň profili
    if (r.isUprof && r.up) { const q = seen(o.up, l), u = r.up; u.seOn = q.on; u.seT = q.t; u.seC = q.cls; u.tpOn = !!(q.on || u.verOn); u.frN = u.isO ? 'o' : u.rkT; u.gpC = u.isP ? 'pf-gp' : ''; u.sp = !u.isO && +u.rkT >= 10 && u.hasRk; }
    // öz profilim
    r.meOw = o.own; r.meFr = o.own ? 'o' : r.meFrN; r.meGpC = prem && !o.own ? 'pf-gp' : ''; r.meSeT = L3(l, 'Häzir onlaýn', 'В сети', 'Çevrimiçi'); r.meVerT = 'v' + (o.INFO.ver || '?'); r.meSp = !o.own && +r.meFrN >= 10; r.meRkOn = !o.own;
    if (!o.own && prem && mineSt(o.LS)) r.meNcls = 'pn' + mineSt(o.LS);
    const on = o.page === 'profile'; r.psOn = on && !o.isOwn;
    if (r.psOn) {
      const sv = prem ? mineSt(o.LS) : 0, sel = s.psSel == null ? sv : s.psSel;
      r.psT = L3(l, 'Söhbetdäki reňkiň', 'Ваш цвет в чате', 'Sohbetteki rengin'); r.psS = L3(l, 'Adyň we habaryň hemmelere şu reňkde görünýär', 'Так ваше имя и сообщения видят все', 'Adın ve mesajın herkese bu renkte görünür');
      r.psNm = C.meName || '…'; r.psNc = sel ? 'pn' + sel : ''; r.psBc = sel ? 'pb' + sel : ''; r.psMsg = L3(l, 'Salam! Habarym indi şeýle görünýär', 'Привет! Теперь мои сообщения такие', 'Selam! Mesajlarım artık böyle');
      r.psLk = !prem; r.psBuy = L3(l, 'Premium al we reňkiňi aç', 'Купить Premium и включить цвет', 'Premium al, rengini aç'); r.psCur = NAMES[sel][l === 'ru' ? 1 : l === 'tr' ? 2 : 0];
      r.psL = NAMES.map((n, i) => ({ cls: 'pc' + i + (i === sel ? ' on' : ''), a: n[l === 'ru' ? 1 : l === 'tr' ? 2 : 0], p: i === sel ? 'true' : 'false',
        go: () => { if (!prem) { C.setState({ psSel: i }); return; } if (i === mineSt(o.LS)) return; o.LS.set('pst', i); C.setState({ psSel: null, psTk: Date.now() }); try { o.NB.send(JSON.stringify({ k: 'pst', n: i })); } catch (e) {} } }));
    } else r.psL = [];
    // «Profilime kim seretdi»
    if ((on || s.pvOn) && Date.now() - pvAt > 60000) { pvAt = Date.now(); try { o.NB.send(JSON.stringify({ k: 'pvq' })); } catch (e) {} }
    r.pvT = L3(l, 'Profilime kim seretdi', 'Кто смотрел мой профиль', 'Profilime kim baktı'); r.pvS = L3(l, 'Soňky 7 günde', 'За последние 7 дней', 'Son 7 günde'); r.pvN = PV ? String(PV.n) : '…'; r.pvNOn = !!PV;
    r.pvGo = () => C.setState({ pvOn: true }); r.pvX = () => C.setState({ pvOn: false }); r.pvOn = !!s.pvOn;
    if (r.pvOn) { const full = prem || o.isOwn, L = PV && full ? PV.l : [];
      r.pvL = L.map((q) => Object.assign(o.ava(q[0]), { name: String(q[1] || '?'), t: when(PV.at - (+q[2] || 0) * 1000, l), go: () => { C.setState({ pvOn: false }); C.openProf(q[0]); } })); r.pvHas = r.pvL.length > 0; r.pvLk = !full; r.pvNo = full && !r.pvHas;
      r.pvNoT = PV ? L3(l, 'Entek hiç kim seretmedi. Global chatda ýazsaň, profiliňe has köp girerler.', 'Пока никто не заходил. Пишите в Global chat — в профиль будут заходить чаще.', 'Henüz kimse bakmadı. Global chat’te yazarsan profiline daha çok girerler.') : L3(l, 'Ýüklenýär…', 'Загрузка…', 'Yükleniyor…');
      r.pvLkT = L3(l, 'Kimleriň seredendigini diňe Premium görýär', 'Кто именно заходил — видно только с Premium', 'Kimlerin baktığını sadece Premium görür'); r.pvBuy = L3(l, 'Premium al', 'Купить Premium', 'Premium al'); r.pvBuyGo = () => C.setState({ pvOn: false, psh: true, pstep: 1 });
    } else { r.pvL = []; r.pvLk = r.pvNo = r.pvHas = false; }
  }
  const feats = (l) => [['brush', L3(l, 'Söhbetde öz reňkiň: 8 owadan öwüşgin', 'Свой цвет в чате: 8 красивых оттенков', 'Sohbette kendi rengin: 8 güzel ton')], ['eye', L3(l, 'Profiliňe kim seredenini görýärsiň', 'Видно, кто заходил в ваш профиль', 'Profiline kimlerin baktığını görürsün')]];
  window.PERKS = { ev, load, stale, seen, when, style, vals, feats, N };
})();
