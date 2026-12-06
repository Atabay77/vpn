# Global chat / admin paneli yavaşlığı — nasıl çözüldü (5 Aralık 2026, kullanıcı onayladı)

## Belirti
- Global chat'te yazılan mesaj ⏳'de 30 sn – birkaç dakika bekliyordu, başkalarının mesajları gelmiyordu.
- Admin paneli 0/0/0 (yüklenmemiş) görünüyordu.
- Telefon → 45.92.160.234 (ön VPS) bağlantısı 0.09 sn'de kuruluyordu ama cevap 11–20 sn'de geliyordu.

## Yol (mesaj nereden geçiyor)
telefon → **45.92.160.234:8090 (ön VPS)** → **23.95.197.251:8090 (baza, relay + bot)** → bot → chat → diğer telefonlar (long-poll).
23.95 ve 81.26 Türkmenistan'dan VPN'siz açılmıyor (`c=0`) — telefonlar sadece ön VPS üzerinden geçebiliyor, ön VPS şart.

## Kök nedenler ve çözümler (sırayla, hepsi gerekli)
1. **Ön VPS'teki Python yönlendirici tıkanmıştı (ASIL NEDEN).** 45.92 tek çekirdek: CPU %98.6, Recv-Q 498, kendi `/health` 12.5 sn.
   Çözüm: `tools/on_nat.sh` — Python yönlendirici yerine Linux çekirdeği (iptables DNAT) :8090 → 23.95:8090. CPU harcamıyor.
   Sonuç: telefon → 45.92 cevap 11–20 sn → ~0.5 sn; 23.95 `/health` 0.003 sn.
   Yeni ön VPS'te `tools/on_vps_kur.sh` en sonda bunu (5/5 adım) kendisi kuruyor. **Ön VPS'e tekrar Python yönlendirici koyma.**
   `on_nat.sh` sadece ön VPS'te çalıştırılır (23.95'te çalıştırılırsa kendisi durur).
2. **Relay her sorguda 2000 mesajı baştan tarıyordu** (commit 408dc19, `relay/relay.py`). Yüzlerce telefon long-poll yapınca
   tek çekirdek doluyordu. Çözüm: bekleyen sorgular sadece yeni mesajlara bakıyor. `/health` 13 sn → ms.
   `/health` SİLİNMEZ: bot, `kur.sh`, `on_vps_kur.sh` ve testler kullanıyor.
3. **Bot, relay'den gelen paketteki diğer işleri bitirmeden yeni mesaj almıyordu** (commit e4db639, `subbot.py`).
   Çözüm: relay'i okuma işlemekten ayrı; chat mesajı hemen işleniyor, diğerleri (kalp atışı, admin paneli, hediye) ayrı sırada.
   "relay → bot" 2–10 sn → <1 sn hedefi.
4. **Telefondaki gönderme kuyruğu tıkanıyordu** (1.47.60, commit 4a04ce9).
   - Bir mesaj gidemezse arkadakiler beklemiyor.
   - Sunucunun asla kabul etmeyeceği mesaj (4xx) bir kez denenip atılıyor.
   - 10 dk'dan eski chat mesajı, 90 sn'den eski admin paneli isteği gönderilmiyor (panel açıkken her dakika istek birikip chat'in önüne geçiyordu).
   - Uygulama 8 sn bekleyip vazgeçiyordu, sunucu 13 sn'de cevap veriyordu → mesajlar tekrar tekrar sıraya giriyordu (1. madde ile çözüldü).

## Teşhis araçları (tekrar yavaşlarsa önce bunlar)
- Botta `/chathiz`: her mesajın yolu (relay / baza), telefon, sürüm, telefonda bekleme, relay → bot, toplam süre, kuyruk, hata (⚠️). 👑 = owner.
  Çok büyük sayılar (80000+ sn) eski sürümlü telefonlarda günlerce bekleyen mesajlardır — gerçek durumu göstermez.
- VPS'lerde: `curl -fsSL https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q/tools/diag_chat.sh | bash`
  (CPU, Recv-Q, bağlantı sayısı, `/health` süresi).
- Telefonda Termux, VPN kapalı:
  `for i in 1 2 3 4 5; do curl -s -m 20 -o /dev/null -w "c=%{time_connect} t=%{time_total}\n" http://45.92.160.234:8090/health; done`
  `t` ≈ 0.1–0.5 sn olmalı. `c` küçük `t` büyükse → sorun sunucuda (ön VPS ya da baza), internet değil.

## Gerçekçi hedef
Mesaj başına 1–2 sn. Telefon → sunucu ~0.5 sn Türkmen internetinin kendisi; daha aşağısı için sunucunun TM içinde olması gerekir.
WebSocket o gün gerekmedi (sorun sunucudaydı); ileride düşünülürse: TM'de uzun bağlantılar 1–2 dk'da sessiz kopuyor,
relay her bağlantıya thread açıyor — önce relay asyncio'ya geçmeli.

## Ayrı ama karıştırılan: «kutular» (görüntü) sorunu
Admin/sunucular/chat sayfalarında kutuların anlık eski haline dönmesi YAVAŞLIK DEĞİL, çizim sorunu:
- 1.47.63: sayfa / kart / mesaj giriş animasyonları kapatıldı.
- 1.47.68: sayfalarda kutular opak gradient (`--pnlO`), gölgesiz; arka plan fotoğrafı hareketsiz.
- 1.47.71: ana sayfanın Global chat / Sunucu seç / bağlantı kartları HER ZAMAN şeffaf (`.ayna` sınıfı) — kullanıcının isteği: «şeffaf ayna gibi».
