/* 1.49.0: täze sahypalaryň (ui.css) goşmaça bahalary: ikon atlary, toparlar, emojisiz ýazgylar we «VPN barlagy» sahypasy.
   Esasy hasap app.js-de galýar — bu ýerde diňe görnüş üçin gerek zat goşulýar. app.js renderVals-yň iň soňunda çagyrýar. */
(function () {
  'use strict';
  const T = {
    tk: { live: 'VPN barlagy', now: 'adam häzir VPN ulanýar', nowS: 'Soňky 10 minutda VPN-i açyk telefonlar. San her minut täzelenýär.', gen: 'Umumy', sec: 'VPN we howpsuzlyk', look: 'Görnüş', none: 'Entek habar ýok', on: 'Açyk', off: 'Öçük', free: 'Mugt kod',
      nick: 'Nik (hemmelere görünýän ady)', tg: '@ belgisi (sizi şunuň bilen tapýarlar)', rk: 'Dereje', chk: 'Kodlar barlanýar. Işleýänleri (ms) şu ýerde özi peýda bolar', find: 'Nik ýa-da @belgi…',
      ok: 'VPN işleýär', wait: 'Birikýär…', chking: 'Saýtlar barlanýar…', bad: 'Bu serwer jogap bermeýär', badS: 'Başga serwer saýlaň — köplenç şol bada açylýar.', offT: 'VPN öçük', offS: 'Birikdiriň: haýsy saýtlaryň VPN bilen açylýandygyny öz telefonyňyzda görersiňiz.',
      by: '{n}/4 saýt VPN bilen açyldy', h1: 'Şu telefonda, häzir', c1: 'VPN-siz', c2: 'VPN bilen', y: 'açylýar', n: 'açylmaýar', again: 'Täzeden barla', run: 'Barlanýar…', at: 'Barlandy: {t}', ip: 'Saýtlar sizi şu ýurtda görýär', con: 'VPN-e birik', d1: '+1 gün', other: 'Başga serwer',
      my: 'Siziň ulanyşyňyz · soňky 7 gün', ses: 'Birikme', time: 'Wagt', net: 'Internet', sv: 'Işleýän serwer', h2: 'Şonda-da açylmasa',
      st: ['VPN-i öçürip, täzeden birikdiriň — başga serwere birikýär.', 'Serwerlerden ms-i pes (ýaşyl) başga birini saýlaň.', 'Wi-Fi-dan mobil internete (ýa-da tersine) geçip görüň.', 'Ýene bolmasa Global chatda telefonyňyzy we operatoryňyzy ýazyň.'], pg: 'PUBG · Ýewropa', pgw: 'Oýun ýoly ölçelýär…', pgg: ['Gowy — oýnap bilersiňiz', 'Oýnap bolýar, kähalat sägiňýär', 'Haýal — oýunda sägiňer'], pgl: 'Paketleriň {n}%-i ýitýär — oýun sägiňer', pgu: 'Bu serwer oýun geçirmeýär. PUBG serwerine geçiň', pgx: 'Ölçäp bolmady — täzeden barlaň', pgn: 'Ýewropa nokady jogap bermedi. San — serweriň öz ms-i', pgh: 'Ýewropa çenli ýol. Oýun paketi ölçelmedi — oýunda synap görüň', pgp: 'Ýewropa nokady jogap bermedi. Bu PUBG serweri — oýunda synap görüň', okRu: 'Russiýa bu saýtlary özi çäklendirýär. Saýtlar üçin başga ýurt saýlaň.', okNo: 'Serwer jogap berýär, ýöne bu saýtlary açmaýar. Saýtlar üçin başga serwer saýlaň.', pgB: 'PUBG serwerine geç', lvS: 'Saýtlaryň VPN bilen açylýandygyny we näçe adamyň ulanýandygyny görüň', chat: 'Chatda sora' },
    ru: { live: 'Проверка VPN', now: 'человек сейчас в VPN', nowS: 'Телефоны, где VPN был включён за последние 10 минут. Число обновляется каждую минуту.', gen: 'Общие', sec: 'VPN и безопасность', look: 'Вид', none: 'Новостей пока нет', on: 'Вкл', off: 'Выкл', free: 'Бесплатно',
      nick: 'Ник (имя, которое видят все)', tg: '@метка (по ней вас находят)', rk: 'Уровень', chk: 'Коды проверяются. Рабочие (с ms) появятся здесь сами', find: 'Ник или @метка…',
      ok: 'VPN работает', wait: 'Подключение…', chking: 'Проверяем сайты…', bad: 'Этот сервер не отвечает', badS: 'Выберите другой сервер — обычно всё сразу открывается.', offT: 'VPN выключен', offS: 'Подключите: вы увидите на своём телефоне, какие сайты открываются через VPN.',
      by: 'Через VPN открылось {n} из 4', h1: 'На этом телефоне, сейчас', c1: 'Без VPN', c2: 'С VPN', y: 'открыт', n: 'закрыт', again: 'Проверить снова', run: 'Проверяем…', at: 'Проверено: {t}', ip: 'Сайты видят вас в этой стране', con: 'Подключить VPN', d1: '+1 день', other: 'Другой сервер',
      my: 'Ваше использование · 7 дней', ses: 'Подключений', time: 'Время', net: 'Интернет', sv: 'Рабочих серверов', h2: 'Если всё равно не открывается',
      st: ['Выключите VPN и подключите снова — подключится другой сервер.', 'Выберите на странице серверов другой, с низким ms (зелёный).', 'Переключитесь с Wi-Fi на мобильный интернет или наоборот.', 'Не помогло — напишите в Global chat ваш телефон и оператора.'], pg: 'PUBG · Европа', pgw: 'Измеряем путь игры…', pgg: ['Хорошо — можно играть', 'Играть можно, иногда лагает', 'Медленно — в игре будет лагать'], pgl: 'Теряется {n}% пакетов — игра будет лагать', pgu: 'Этот сервер не пропускает игру. Перейдите на сервер PUBG', pgn: 'Точка в Европе не ответила. Число — ms самого сервера', pgh: 'Путь до Европы. Игровой пакет не измерен — проверьте в игре', pgp: 'Точка в Европе не ответила. Это сервер PUBG — проверьте в игре', okRu: 'Россия сама ограничивает эти сайты. Для сайтов выберите другую страну.', okNo: 'Сервер отвечает, но эти сайты не открывает. Для сайтов выберите другой сервер.', pgx: 'Не удалось измерить — проверьте снова', pgB: 'Перейти на сервер PUBG', lvS: 'Посмотрите, что сайты открываются через VPN и сколько людей им пользуется', chat: 'Спросить в чате' },
    tr: { live: 'VPN kontrolü', now: 'kişi şu an VPN kullanıyor', nowS: 'Son 10 dakikada VPN’i açık olan telefonlar. Sayı her dakika yenilenir.', gen: 'Genel', sec: 'VPN ve güvenlik', look: 'Görünüm', none: 'Henüz haber yok', on: 'Açık', off: 'Kapalı', free: 'Ücretsiz kod',
      nick: 'Takma ad (herkesin gördüğü isim)', tg: '@etiket (sizi bununla bulurlar)', rk: 'Seviye', chk: 'Kodlar kontrol ediliyor. Çalışanlar (ms) burada kendiliğinden görünecek', find: 'Takma ad veya @etiket…',
      ok: 'VPN çalışıyor', wait: 'Bağlanıyor…', chking: 'Siteler deneniyor…', bad: 'Bu sunucu yanıt vermiyor', badS: 'Başka sunucu seçin — çoğu zaman hemen açılır.', offT: 'VPN kapalı', offS: 'Bağlanın: hangi sitelerin VPN ile açıldığını kendi telefonunuzda görürsünüz.',
      by: 'VPN ile 4 siteden {n} tanesi açıldı', h1: 'Bu telefonda, şu an', c1: 'VPN’siz', c2: 'VPN ile', y: 'açılıyor', n: 'açılmıyor', again: 'Tekrar kontrol et', run: 'Deneniyor…', at: 'Kontrol: {t}', ip: 'Siteler sizi bu ülkede görüyor', con: 'VPN’e bağlan', d1: '+1 gün', other: 'Başka sunucu',
      my: 'Sizin kullanımınız · son 7 gün', ses: 'Bağlantı', time: 'Süre', net: 'İnternet', sv: 'Çalışan sunucu', h2: 'Yine de açılmazsa',
      st: ['VPN’i kapatıp yeniden bağlanın — başka sunucuya bağlanır.', 'Sunucular sayfasından ms değeri düşük (yeşil) başka birini seçin.', 'Wi-Fi’dan mobil internete (ya da tersine) geçip deneyin.', 'Yine olmazsa Global chat’e telefonunuzu ve operatörünüzü yazın.'], pg: 'PUBG · Avrupa', pgw: 'Oyun yolu ölçülüyor…', pgg: ['İyi — oynayabilirsiniz', 'Oynanır, bazen takılır', 'Yavaş — oyunda takılır'], pgl: 'Paketlerin %{n}’i kayboluyor — oyun takılır', pgu: 'Bu sunucu oyunu geçirmiyor. PUBG sunucusuna geçin', pgx: 'Ölçülemedi — tekrar deneyin', pgn: 'Avrupa noktası yanıt vermedi. Sayı, sunucunun kendi ms’i', pgh: 'Avrupa’ya kadar yol. Oyun paketi ölçülemedi — oyunda deneyin', pgp: 'Avrupa noktası yanıt vermedi. Bu bir PUBG sunucusu — oyunda deneyin', okRu: 'Rusya bu siteleri kendisi kısıtlıyor. Siteler için başka ülke seçin.', okNo: 'Sunucu yanıt veriyor ama bu siteleri açmıyor. Siteler için başka sunucu seçin.', pgB: 'PUBG sunucusuna geç', lvS: 'Sitelerin VPN ile açıldığını ve kaç kişinin kullandığını görün', chat: 'Sohbette sor' }
  };
  // ýazgynyň başyndaky emoji (ikon şablonda çyzylýar); noE — islendik ýerindäki
  const E = '(?:[\\uD83C-\\uD83E][\\uDC00-\\uDFFF]|[\\u2300-\\u2BFF]|[\\uFE0F\\u200D])', RX0 = new RegExp('^(?:' + E + '|\\s)+'), RXA = new RegExp(E + '+ ?', 'g');
  const cut = (t) => String(t == null ? '' : t).replace(RX0, ''), noE = (t) => String(t == null ? '' : t).replace(RXA, '').trim();
  const SITES = [['yt', 'YouTube', 'play'], ['ig', 'Instagram', 'cam'], ['tt', 'TikTok', 'music'], ['tg', 'Telegram', 'tg']];
  const EM = { '⚡': 'zap', '🌍': 'globe', '⏱': 'timer', '🎮': 'pad', '👑': 'crown', '📊': 'bars', '🤖': 'bot', '📢': 'mega', '💎': 'gem', '🩼': 'ban', '🧹': 'eraser', '🔑': 'key', '👮': 'shield', '📡': 'radio', '🌐': 'globe', '📱': 'phone', '🔗': 'link', '📄': 'doc', '🖥': 'monitor' };
  const ico = (e, d) => EM[String(e || '').replace(/\uFE0F/g, '')] || d;
  const two = (x) => (x < 10 ? '0' : '') + x;
  const hrs = (x, tx) => (x < 3600 ? Math.round(x / 60) + ' ' + tx.mm : Math.round(x / 3600) + ' ' + tx.hh);
  let C = null, K = '', TO = 0;

  /** «VPN barlagy»: şol 4 saýta VPN-siz we VPN arkaly hakyky sorag (Proof.kt); netijeler ýeke-ýekeden «prf» wakasy bilen gelýär. */
  function run(NB, force) {
    const p = C.state.prf; if (p && p.run && !force) return;
    const id = Date.now(); C.setState({ prf: { id, run: true, via: C.state.st === 'on', d: {}, v: {} } });
    clearTimeout(TO); TO = setTimeout(() => { const q = C.state.prf; if (q && q.id === id && q.run) C.setState({ prf: Object.assign({}, q, { run: false, at: Date.now() }) }); }, 45000);   // Proof.run iň köp ~35 sn
    try { NB.proof(String(id)); } catch (e) {}
  }
  function ev(p, e) {
    if (!p || String(p.id) !== String(e.g)) return p;   // köne barlagyň netijesi
    p = Object.assign({ d: {}, v: {} }, p);
    if (e.s) { const w = e.w === 'v' ? 'v' : 'd'; p[w] = Object.assign({}, p[w]); p[w][e.s] = +e.r || -1; }
    if (e.loc) { p.loc = String(e.loc).toLowerCase(); p.ip = e.ip || ''; }
    if (e.pg) p.pg = e.pg; if (e.al) p.al = 1;
    if (e.ph === 'done') { p.run = false; p.at = Date.now(); }
    return p;
  }

  /** PUBG (Ýewropa) setiri: telefon → VPN → Frankfurt, oýun ýaly UDP bilen (Play.kt). u: 1 — UDP geçýär, -1 — geçmeýär, 0 — belli däl; g — birikdirilen serwer PUBG serweri; sm — serweriň öz ms-i. */
  function game(g, run, t, sm) {
    if (!g) return { ms: run ? '…' : '—', c: 'mu', s: run ? t.pgw : t.pgx };
    if (g.u < 0) return { ms: '—', c: 'bad', s: t.pgu, b: 1 };
    if (!(g.ms > 0)) return { ms: sm > 0 ? sm + ' ms' : '—', c: 'mu', s: sm > 0 ? t.pgn : g.g ? t.pgp : t.pgx };
    if (!(g.u > 0)) return { ms: g.ms + ' ms', c: 'mu', s: t.pgh };   // diňe HTTP jogap berdi — «gowy» diýip bolmaýar
    const q = g.ms <= 130 ? 0 : g.ms <= 220 ? 1 : 2, l = +g.l || 0;
    return { ms: g.ms + ' ms', c: q === 2 || l >= 25 ? 'bad' : q || l >= 10 ? 'mid' : 'ok', s: l >= 10 ? t.pgl.replace('{n}', String(l)) : t.pgg[q], b: !g.g && (q === 2 || l >= 25) };
  }

  function live(r, s, o, t) {
    const p = s.prf || { d: {}, v: {} }, on = s.st === 'on', key = s.st + (on ? s.onAt || '' : '');
    if ((on || s.st === 'off' || s.st === 'fail') && K !== key) { K = key; setTimeout(() => { if (C.state.page === 'live') run(o.NB, true); else K = ''; }, on ? 1500 : 60); }
    const cell = (w, k) => { const v = p[w][k]; return v > 0 ? { t: t.y, c: 'ok', u: 'ok' } : v < 0 ? { t: t.n, c: 'bad', u: 'x' } : { t: p.run && (w === 'd' || p.via) ? '…' : '—', c: 'mu', u: '' }; };
    const good = SITES.filter((q) => p.v[q[0]] > 0).length, tried = SITES.filter((q) => p.v[q[0]] !== undefined).length, g0 = p.pg || {}, alive = !!(p.al || p.loc || g0.ms > 0 || g0.u > 0),   // saýtlar açylmasa hem serwer diri bolup biler (Russiýa — oýun serweri)
      zero = on && !!p.via && !good && tried > 0 && (tried === 4 || !p.run), fail = on && ((zero && !p.run && !alive) || !!s.dead);
    const now = Date.now(), H = (s.hist2 || []).filter((h) => h && now - h.at < 7 * 86400000), cur = r.cur || {}, g = game(p.pg, p.run, t, s.ms), wt = zero && p.run && !alive && !fail;
    r.lv = {
      cls: !on || wt ? 'off' : fail ? 'bad' : 'good', u: !on ? 'power' : fail ? 'warn' : wt ? 'shield' : 'shieldok', t: s.st === 'wait' ? t.wait : !on ? t.offT : fail ? t.bad : wt ? t.run : t.ok,
      s: !on ? t.offS : fail ? t.badS : p.via && good ? t.by.replace('{n}', String(good)) : p.run ? t.chking : zero ? (cur.fc === 'ru' ? t.okRu : t.okNo) : '',
      cur: on && !fail && !!cur.name, curN: cur.name || '', curMs: s.ms > 0 ? s.ms + ' ms' : '', hasFc: !!cur.fc, fc: cur.fc || 'xx',
      btnOn: !on && s.st !== 'wait' || fail, btn: fail ? t.other : t.con, bu: fail ? 'server' : 'power', go: () => { if (fail) C.setState({ page: 'servers' }); else o.NB.connect(); },
      h1: t.h1, c1: t.c1, c2: t.c2, rows: SITES.map((q) => ({ n: q[1], u: q[2], d: cell('d', q[0]), v: cell('v', q[0]) })),
      ipOn: !!p.loc && p.via && on, ipT: t.ip, ipFc: p.loc || 'xx', ipA: p.ip || '', ipN: (p.loc && o.cname && o.cname(p.loc)) || String(p.loc || '').toUpperCase(),
      pg: on && !!p.via && !fail, pgT: t.pg, pgM: g.ms, pgC: g.c, pgS: g.s, pgB: !!g.b && !s.pubg && !p.run, pgBt: t.pgB, pgGo: () => r.pgGo && r.pgGo(),
      again: p.run ? t.run : t.again, aCls: p.run ? 'spin' : '', re: () => run(o.NB), at: p.at && !p.run ? t.at.replace('{t}', two(new Date(p.at).getHours()) + ':' + two(new Date(p.at).getMinutes())) : '',
      nOn: o.online > 0, n: String(o.online).replace(/\B(?=(\d{3})+$)/g, ' '), nT: t.now, nS: t.nowS,
      my: t.my, st: [[t.sv, String(o.good)], [t.ses, String(H.length)], [t.time, hrs(H.reduce((a, h) => a + (+h.dur || 0), 0), r.tx)], [t.net, o.szKB(H.reduce((a, h) => a + (+h.kb || 0), 0))]].map((q) => ({ k: q[0], v: q[1] })),
      h2: t.h2, steps: t.st.map((x, i) => ({ n: String(i + 1), t: x })), other: t.other, svGo: () => C.setState({ page: 'servers' }), chat: t.chat, chGo: () => C.setState({ page: 'global' })
    };
  }

  const OT = { tk: ['Möhüm bildirişler', 'Bildiriş ýok. Möhüm zatlar (ses öçürmeler, şübheli çagyryşlar, Premium satuwy, AI limiti, ýalňyşlyklar) şu ýere gelýär.', 'Profili', 'Suraty', 'Bildirişleri görmek üçin admin paneline giriň', 'şu gün'],
    ru: ['Важные уведомления', 'Уведомлений нет. Сюда приходит важное: муты, подозрительные приглашения, продажи Premium, лимит AI, ошибки.', 'Профиль', 'Фото', 'Чтобы видеть уведомления, войдите в панель администратора', 'сегодня'],
    tr: ['Önemli bildirimler', 'Bildirim yok. Önemli şeyler (susturmalar, şüpheli davetler, Premium satışı, AI limiti, hatalar) buraya gelir.', 'Profil', 'Fotoğraf', 'Bildirimleri görmek için admin paneline girin', 'bugün'] };
  // 1.49.4: ses öçürmek — sebäbi, galan wagty, düwmeler (bildirişler sahypasy we profil)
  const MT = { tk: { off: '{n} — sesi öçürildi', why: 'Sebäbi', who: 'Kim öçürdi', bot: 'Bot (söz süzgüji)', ai: 'AI', you: 'Eýesi (chatda)', wr: 'Ýazany', last: 'Soňky ýazan habary', saw: 'AI-nyň suratda göreni', left: 'Ýene {t} ýazyp bilmez', was: 'Häzir ýazyp bilýär', ban: 'VPN-den doly gadagan edilen', none: 'Sesi öçürilmedik',
      open: 'Sesini aç', h6: '+6 sag', d1: '+1 gün', m6: '6 sag öçür', b1: 'Doly gadagan', b0: 'Gadagany aýyr', pr: 'Premium-y aýyr', api0: 'API-siz et', api1: 'API aç', f: ['Hemmesi', 'Ses öçürilenler', 'Beýlekiler'], ok: 'Edildi', g: 'gün', s: 'sag', d: 'min', n: 'Bu bölümde bildiriş ýok.', prev: 'Öňki ses öçürme' },
    ru: { off: '{n} — мут', why: 'Причина', who: 'Кто выдал', bot: 'Бот (фильтр слов)', ai: 'AI', you: 'Владелец (в чате)', wr: 'Написал(а)', last: 'Последнее сообщение', saw: 'Что AI увидел на фото', left: 'Не может писать ещё {t}', was: 'Сейчас может писать', ban: 'Полностью заблокирован(а) в VPN', none: 'Мута нет',
      open: 'Снять мут', h6: '+6 ч', d1: '+1 день', m6: 'Мут 6 ч', b1: 'Полный бан', b0: 'Снять бан', pr: 'Убрать Premium', api0: 'Без API', api1: 'Включить API', f: ['Все', 'Муты', 'Остальные'], ok: 'Готово', g: 'дн', s: 'ч', d: 'мин', n: 'В этом разделе пусто.', prev: 'Прошлый мут' },
    tr: { off: '{n} — susturuldu', why: 'Sebep', who: 'Kim susturdu', bot: 'Bot (kelime filtresi)', ai: 'AI', you: 'Sahip (chatte)', wr: 'Yazdığı', last: 'Son yazdığı mesaj', saw: 'AI’nın fotoğrafta gördüğü', left: '{t} daha yazamaz', was: 'Şu an yazabiliyor', ban: 'VPN’den tamamen banlı', none: 'Susturulmamış',
      open: 'Sesini aç', h6: '+6 sa', d1: '+1 gün', m6: '6 sa sustur', b1: 'Tamamen banla', b0: 'Banı kaldır', pr: 'Premium’u al', api0: 'API’siz yap', api1: 'API’yi aç', f: ['Hepsi', 'Susturulanlar', 'Diğerleri'], ok: 'Tamam', g: 'gün', s: 'sa', d: 'dk', n: 'Bu bölümde bildirim yok.', prev: 'Önceki susturma' } };
  const MW = { tk: { bad: 'Sögünç', 18: '18+ söz', vpn: 'VPN kody / linki', id: 'ID ýa-da telefon belgisi', code: 'Çagyryş kody', 3169: '31 / 69 degişme', sell: 'VPN / kod satmak', pic: 'Gelşiksiz ýa-da masgara surat', spam: 'Spam', adm: 'Admin öçürdi' },
    ru: { bad: 'Мат', 18: '18+', vpn: 'VPN-код / ссылка', id: 'ID или номер телефона', code: 'Код приглашения', 3169: 'Шутки 31 / 69', sell: 'Продажа VPN / кодов', pic: 'Неприличное или издевательское фото', spam: 'Спам', adm: 'Мут от админа' },
    tr: { bad: 'Küfür', 18: '18+ söz', vpn: 'VPN kodu / linki', id: 'ID ya da telefon numarası', code: 'Davet kodu', 3169: '31 / 69 şakası', sell: 'VPN / kod satışı', pic: 'Uygunsuz ya da alaycı fotoğraf', spam: 'Spam', adm: 'Admin susturdu' } };
  const mt = (l) => MT[l] || MT.tk;
  const left = (u, l) => { const t = mt(l), m = Math.max(1, Math.ceil((u - Date.now() / 1000) / 60)), g = Math.floor(m / 1440), h = Math.floor(m % 1440 / 60); return g ? g + ' ' + t.g + (h ? ' ' + h + ' ' + t.s : '') : h ? h + ' ' + t.s + (m % 60 ? ' ' + m % 60 + ' ' + t.d : '') : m + ' ' + t.d; };
  const said = (q) => String(q.x || '').replace(/^📷 \[surat\]\s*/u, '');   // suratyň ýerine goýlan bellik — tekst däl
  const muted = (u) => +u > Date.now() / 1000;
  const why = (q, l) => ((MW[l] || MW.tk)[q.k] || noE(q.w) || '?') + (q.m ? ' · «' + q.m + '»' : '');
  const who = (q, l) => { const t = mt(l), s = String(q.s || ''); return s === 'bot' ? t.bot : /^AI/.test(s) ? t.ai : /^👑/u.test(s) ? t.you : noE(s) || '?'; };
  /** 1.49.4: profilde — sesi öçürilenmi, sebäbi, kim, näme ýazdy (eýesi / adminler; maglumat diňe admin kanalyndan). */
  function mute(up, mi, l) {
    const t = mt(l), q = mi && mi.L && mi.L[0], on = mi && muted(mi.u), kv = [], Q = [];
    if (mi) up.miSt = mi.ban ? t.ban : on ? t.left.replace('{t}', left(mi.u, l)) : t.none; else up.miSt = '';
    up.miC = mi && (mi.ban || on) ? 'bad' : '';
    if (q) { const d = new Date(q.t * 1000); kv.push([on ? t.why : t.prev, why(q, l)], [t.who, who(q, l) + ' · ' + two(d.getDate()) + '.' + two(d.getMonth() + 1) + ' ' + two(d.getHours()) + ':' + two(d.getMinutes())]); if (q.o) kv.push([t.saw, q.o]); if (said(q)) Q.push({ k: t.wr, t: said(q) }); }
    if (mi && mi.last && !(q && q.x === mi.last)) Q.push({ k: t.last, t: mi.last });
    up.miHas = kv.length > 0; up.miRows = kv.map((x) => ({ k: x[0], v: x[1] })); up.miQ = Q; return on;
  }
  /** 1.49.3: eýesiniň bildirişleri — düwme (baş ekran, menýu) we sahypa. */
  function own(r, s, w) {
    const l = s.lang, t = OT[l] || OT.tk, u = mt(l), day = (x) => { const d = new Date(x * 1000), n = new Date(), c = two(d.getHours()) + ':' + two(d.getMinutes()); return d.toDateString() === n.toDateString() ? t[5] + ' ' + c : two(d.getDate()) + '.' + two(d.getMonth() + 1) + ' ' + c; };
    r.ownBtn = w.ok && s.page === 'main' && (window.__H || 844) >= 600;   // gaty pes ekranda (560) kartalaryň üstüne düşýär — menýuda bar
    r.ownHas = w.n > 0; r.ownN = w.n > 9 ? '9+' : String(w.n); r.goOwn = () => C.goOwn(); r.ownT = t[0];
    r.isOwn = s.page === 'own' && w.ok; if (r.isOwn) r.pageTitle = t[0];
    const f = s.ownF || 0, all = r.isOwn && w.adm ? w.l : [], L = all.filter((q) => !f || (f === 1) === !!q.mu), ai = all.find((q) => q.k === 'ai');
    r.ownNeed = r.isOwn && !w.adm; r.ownNeedT = t[4]; r.ownNeedGo = () => C.setState({ page: 'admin' }); r.ownNone = r.isOwn && w.adm && !L.length; r.ownNoneT = f && all.length ? u.n : t[1];
    r.ownFs = all.some((q) => q.mu) && all.some((q) => !q.mu); r.ownF = u.f.map((x, i) => ({ t: x, c: f === i ? 'chip-on' : '', p: f === i ? 'true' : 'false', go: () => C.setState({ ownF: i }) }));
    const SN = {};   // düwmeler adamyň iň täze bildirişinde (şol bir adam üçin gaýtalanmasyn)
    r.ownL = L.map((q) => {
      const m = q.mu, st = q.d && w.st[q.d], on = st && muted(st.u), b = [], nm = noE((m && m.n) || (st && st.n) || '') || '?', add = (i, x, go, c) => b.push({ i, t: x, go, c: c || '' });
      if (st && !st.own && !SN[q.d]) { SN[q.d] = 1;
        if (on) { add('vol', u.open, () => w.act('gmute', { dev: q.d, m: 0 })); add('timer', u.h6, () => w.act('gmute', { dev: q.d, m: 360, add: 1 })); add('timer', u.d1, () => w.act('gmute', { dev: q.d, m: 1440, add: 1 })); }
        else if (m && !st.ban) add('mute', u.m6, () => w.act('gmute', { dev: q.d, m: 360 }));
        if (q.k === 'prem' && st.pr) add('crown', u.pr, () => w.ask('prem', nm, () => w.act('punprem', { dev: q.d })), 'chip-r');
        add(st.ban ? 'unlock' : 'ban', st.ban ? u.b0 : u.b1, () => w.ask(st.ban ? 'ban0' : 'ban1', nm, () => w.act('ban', { dev: q.d, on: !st.ban })), st.ban ? '' : 'chip-r'); }
      if (q === ai && w.api != null) add(w.api ? 'bot' : 'zap', w.api ? u.api0 : u.api1, () => w.act('gaiapi', { on: !w.api }));
      const x = m ? u.why + ': ' + why(m, l) + '\n' + u.who + ': ' + who(m, l) + (m.o ? '\n' + u.saw + ': ' + m.o : '') : noE(q.x).replace(/^[ \t]+/gm, '');
      return { t: m ? u.off.replace('{n}', nm) : noE(q.t), x, hasX: !!x, q: m && said(m), hasQ: !!(m && said(m)), at: day(+q.ts || 0) + (q.n > 1 ? ' · ×' + q.n : ''), nw: +q.id > (+s.ownFrom || 0), cls: +q.id > (+s.ownFrom || 0) ? 'nw-new' : '',
        hasSt: !!st && (st.ban || on || !!m), st: st ? (st.ban ? u.ban : on ? u.left.replace('{t}', left(st.u, l)) : u.was) : '', stC: st && st.ban ? 'bad' : on ? 'on' : '',
        act: !!(q.d || q.pi || b.length), hasD: !!q.d, prof: () => C.openProf(q.d), profT: t[2], hasP: !!q.pi, img: () => w.img(q.pi), imgT: t[3], b }; });
  }
  /** o = { C, NB, INFO, A, SV, online, withFc, hfmt, szKB } */
  function vals(r, s, o) {
    C = o.C; const tx = r.tx, t = T[s.lang] || T.tk, pg = s.page, set = (k) => () => C.setState({ page: k, menu: false, fan: false }), has = (k) => Array.isArray(r[k]) && r[k].length > 0;
    r.isLive = pg === 'live'; if (r.isLive) { r.pageTitle = t.live; live(r, s, o, t); } else r.lv = { rows: [], st: [], steps: [] };
    own(r, s, o.own || { ok: false, l: [], n: 0 });
    r.pageTitle = cut(r.pageTitle); r.ttlCls = r.pageTitle.length > 17 ? 'sm' : '';
    r.goLive = set('live'); r.lvT = t.live; r.lvS = t.lvS;
    // serwerler
    r.svTabs = (r.svTabs || []).map((q) => Object.assign({}, q, { t: cut(q.t), vip: q.k !== 'free' })); r.hasSrv = has('srvList'); r.hasGl = has('gList'); r.svEmptyT = cut(r.svEmptyT); if (s.st === 'on' && r.cur && r.cur.name && r.sCur) r.sCur = Object.assign({}, o.withFc(r.cur), { sub: [r.sCur.name !== r.cur.name && r.sCur.name, s.ms > 0 && s.ms + ' ms'].filter(Boolean).join(' · ') });   // birikilen bolsa — bagly serwer
    r.svOwnNote = cut(r.svOwnNote); r.autoFreeT = t.free;
    // sazlamalar
    if (pg === 'settings') { const U = [[tx.s_lang, 'globe', 0], [tx.s_snd, 'vol', 0], [tx.s_ref, 'ref', 0], [tx.s_upd, 'dl', 0], [tx.s_key, 'key', 1], [tx.ks_t, 'shieldok', 1], [tx.ks_sys, 'gear', 1], [tx.s_tile, 'lay', 1], [tx.s_diag, 'pulse', 1], [tx.dg_t, 'eyeoff', 2], [tx.ow_t, 'crown', 2]];
      const g = [[], [], []], seen = [];
      U.forEach((u) => { const q = (r.opts || []).find((x) => x.t === u[0]); if (q) { seen.push(q); g[u[2]].push(Object.assign({}, q, { u: u[1], s: cut(q.s), ar: q.icCls === 'spin' ? 'ref' : 'go' })); } });
      (r.opts || []).forEach((q) => { if (seen.indexOf(q) < 0) g[0].push(Object.assign({}, q, { u: 'gear', s: cut(q.s), ar: 'go' })); });
      r.optG = [{ t: '', l: g[0] }, { t: t.sec, l: g[1] }, { t: t.look, l: g[2] }].filter((x) => x.l.length); } else r.optG = [];
    // barada, habarlar, taryh, sowgat, baha
    r.infoRows = [[t.live, 'shieldok', 'live'], [tx.p_news, 'bell', 'news'], [tx.p_help, 'help', 'help'], [tx.p_rate, 'star', 'rate']].map((q) => ({ t: q[0], u: q[1], go: set(q[2]) }));
    if (o.INFO.tg) r.infoRows.splice(3, 0, { t: 'Telegram', u: 'tg', go: () => o.NB.open(o.INFO.tg) });
    r.news = (r.news || []).map((n) => (n.btns ? Object.assign({}, n, { title: cut(n.title), btns: n.btns.map((b) => Object.assign({}, b, { t: cut(b.t) })) }) : Object.assign({}, n, { title: cut(n.title) }))); r.newsNone = !r.news.length; r.newsNoneT = t.none;
    if (r.refLeftText === '♾') r.refLeftText = '∞'; r.kDays = (r.kDays || []).map((q) => (q.t === '♾' ? Object.assign({}, q, { t: '∞' }) : q));
    r.hasHist = has('histRows'); r.histRows = (r.histRows || []).map(o.withFc); if (r.cur) r.cur = o.withFc(r.cur);
    r.claimCls = s.claimed ? '' : 'n-b1'; r.stars = (r.stars || []).map((q, i) => Object.assign({}, q, { on: i < s.stars ? 'on' : '' })); r.rateCls = s.stars ? 'n-b1' : '';
    // profil
    r.mePbg = r.hasBg ? 'pf-bgd' : ''; r.meFrOn = r.meFrN && +r.meFrN > 0 ? 'frd' : ''; r.mePrem = !!o.INFO.prem; r.mePremT = 'PREMIUM'; r.pfPhT = cut(r.me && r.me.hasPh ? tx.pf_photoCh : tx.pf_photo); r.pfAnyDel = !!(r.hasBg || (r.me && r.me.hasPh)); r.pfNkL = t.nick; r.pfTgL = t.tg;
    r.pfStats = (r.pfStats || []).map((q, i) => Object.assign({}, q, { u: ['cal', 'clock', 'users', 'key'][i] || 'info', v: q.v === '♾' ? '∞' : q.v }));
    r.rkRows = (r.rkRows || []).map((q) => Object.assign({}, q, { isOk: q.st === '✓', isLk: q.st === '🔒', stT: q.st === '✓' || q.st === '🔒' ? '' : q.st, pk: (q.pk || []).map((x) => Object.assign({}, x, { t: noE(x.t) })) })); r.rkmPk = (r.rkmPk || []).map((x) => Object.assign({}, x, { t: noE(x.t) }));
    ['gPinH', 'pinOvH'].forEach((k) => { if (r[k]) r[k] = cut(r[k]); });
    { const u = r.up; u.pbg = u.bgImg && u.bgImg !== 'none' ? 'pf-bgd' : ''; u.frOn = u.hasRk || u.isO ? 'frd' : ''; u.rkLv = t.rk + ' ' + (u.rkT || ''); u.anyRow = !!(u.idOn || u.uiOn || u.hasMute || u.canBlk);
      ['muteT', 'blockT', 'fbT', 'uiT', 'selT', 'premNow'].forEach((k) => { if (u[k]) u[k] = cut(u[k]); }); if (u.roles) u.roles = u.roles.map((q) => Object.assign({}, q, { t: cut(q.t) })); }
    // hususy habarlar
    r.dmQph = t.find; r.dmHas = has('dmRows'); r.dmSHas = has('dmSRows'); r.dmRows = (r.dmRows || []).map((q) => Object.assign({}, q, { selOn: q.sel ? 'on' : '' })); if (r.pk && r.pk.muteT) r.pk.muteT = cut(r.pk.muteT);
    // menýu
    { const M = {}; (r.menuItems || []).forEach((m) => { M[m.t] = m; });
      const it = (k, u) => { const m = M[tx['p_' + k]]; return m && { k, u, t: m.t, go: m.go, cls: k === pg ? 'mi-on' : '', badge: !!m.badge && k !== 'global', bt: k === 'invite' ? t.d1 : cut(m.bt), bc: m.bc || '' }; };
      const lv = { u: 'shieldok', t: t.live, go: r.goLive, cls: pg === 'live' ? 'mi-on' : '', badge: o.online > 0, bt: String(o.online), bc: 'mbadge-g' };
      r.mTiles = [it('servers', 'server'), lv, it('speed', 'gauge'), it('global', 'chat'), it('dms', 'dm'), it('invite', 'adduser')].filter(Boolean);
      r.mRows = [pg !== 'main' && it('main', 'home'), it('admin', 'shield'), o.own && o.own.ok && { u: 'own', t: r.ownT, go: r.goOwn, cls: pg === 'own' ? 'mi-on' : '', badge: o.own.n > 0, bt: r.ownN, bc: '' }, it('news', 'bell'), it('gift', 'gift'), it('vip', 'crown'), it('rate', 'star'), it('help', 'help'), it('settings', 'gear'), it('info', 'info')].filter(Boolean); }
    // Premium
    { const FT = r.pFeat || []; r.pFeat = FT.map((q) => ({ u: ico(q.i, 'ok'), t: q.t })).concat(PERKS.feats(s.lang).map((q) => ({ u: q[0], t: q[1] }))); r.trU = s.trBusy ? 'ref' : r.trCan ? 'gift' : 'timer'; r.trBtnT = cut(r.trBtnT); r.rtPct = o.INFO.rt ? Math.round((+o.INFO.rt.a || 0) * 20) : 0;
      r.pSellHas = has('pSellers'); r.pPickT = cut(r.pPickT); r.rqHas = has('rqList'); r.rpHas = has('rpList'); r.slHas = has('slList'); r.byT = cut(r.byT); r.rqTabs = (r.rqTabs || []).map((q) => Object.assign({}, q, { t: cut(q.t) })); }
    // admin
    r.usResOn = has('usRes'); r.usHas = has('usList'); r.auTkOn = has('auTk'); r.xHas = has('xList'); r.bnHas = has('bnList'); r.aiHas = has('aiList'); r.aiSwCls = s.aiOn ? 'sw-on' : ''; r.bcSCls = s.bcT && s.bcX ? 'n-b1' : ''; r.bcAiT = cut(r.bcAiT); r.probeT = cut(r.probeT);
    r.codeList = (r.codeList || []).map((c) => Object.assign({}, c, { u: ico(c.icon, 'shield'), stT: cut(c.stT), info: noE(c.info) })); r.keyList = (r.keyList || []).map((k) => Object.assign({}, k, { sub: noE(k.sub) }));
    r.botTiles = (r.botTiles || []).map((b) => { const g = /🟢/.test(b.t), x = /🔴/.test(b.t); return Object.assign({}, b, { u: ico(b.i, 'bot'), t: noE(b.t).replace(/:$/, ''), pOn: g || x, pT: g ? t.on : t.off, pC: g ? 'on-g' : 'on-n' }); });
    r.srcList = (r.srcList || []).map((q) => Object.assign({}, q, { u: ico(q.i, 'server') })); r.alogRows = (r.alogRows || []).map((q) => Object.assign({}, q, { x: cut(q.x) }));
    r.banNc = /unban|✅/.test(r.banT || '') ? 'n-bg' : 'n-bd'; r.banT = cut(r.banT);
    // penjireler
    r.cfOk = cut(r.cfOk); r.cfCls = s.cf && s.cf.danger ? 'n-bd' : 'n-b1'; r.bcBtns = (r.bcBtns || []).map((q) => Object.assign({}, q, { t: cut(q.t) }));
    if (r.toast) {   // 25.12.2026 (eýesi: «bildirim yazı ekranını / sunucu ve chat girişini kapatıyor»): ýokarda — baş ekranda ýagdaý ýazgysynyň ýerinde, sahypalarda başlygyň aşagynda
      const er = /^(⚠|❌|⛔|🚫|🔇)/.test(r.toast), ok = /^(✓|✅|🗑|🔓|📊|🧹)/.test(r.toast);
      r.toastI = er ? 'i-warn' : /^🗑/.test(r.toast) ? 'i-trash' : ok ? 'i-ok' : r.toastGo ? 'i-chat' : 'i-bell'; r.toastCls = (er ? 'er' : ok ? 'ok' : '') + (r.isMain ? ' mn' : ''); r.toast = cut(r.toast);
    } else { r.toastCls = ''; r.toastI = 'i-bell'; }
  }
  /** 1.50.3: süýşýän saýlaw (.n-sg.sl > .n-th) — saýlanan düwmäniň ýerine goýýar. Ölçeg diňe saýlaw / ýazgy üýtgände okalýar; ilkinji gezek süýşmän goýulýar. */
  let slV = 0;
  function slide() {
    const L = document.querySelectorAll('.n-sg.sl');
    for (let i = 0; i < L.length; i++) {
      const g = L[i], th = g.querySelector('.n-th'), b = g.querySelectorAll('button'); let k = -1; for (let j = 0; j < b.length; j++) if (b[j].classList.contains('on') || b[j].classList.contains('chip-on')) k = j;
      const sg = k + '|' + slV + '|' + g.textContent; if (!th || th.__sg === sg) continue;
      const pk = th.__sk; if (k < 0) { th.style.opacity = '0'; th.__sg = sg; th.__sk = -1; continue; }
      const w = b[k].offsetWidth; if (!w) continue; const mv = pk >= 0 && pk !== k;
      if (!mv) th.classList.add('n-t0');
      th.style.left = b[k].offsetLeft + 'px'; th.style.width = w + 'px'; th.style.opacity = '1';
      if (!mv) { void th.offsetWidth; th.classList.remove('n-t0'); } else { const a = th.classList.contains('n-sa'); th.classList.toggle('n-sa', !a); th.classList.toggle('n-sz', a); }
      th.__sg = sg; th.__sk = k;
    }
  }
  const slR = () => { slV++; slide(); };
  if (window.DC) { DC.after.push(slide); window.addEventListener('resize', slR); if (document.fonts && document.fonts.ready) document.fonts.ready.then(slR); }

  window.PAGES = { vals, ev, run, mute, mt, T, liveT: (l) => (T[l] || T.tk).live };
})();
