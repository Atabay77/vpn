# Türkmen VPN — devir notu (yeni sohbet için)

Son güncelleme: 6 Aralık 2026 (APK 1.47.90). Yeni oturumda önce `CLAUDE.md` (kalıcı kurallar), sonra bu dosya.
**Depo herkese açık:** şifre, imza anahtarı, abonelik linki (API anahtarlı), VPS root şifreleri BURAYA YAZILMAZ.

## 1. Sunucular

| IP | Rol | Üzerinde çalışan | Not |
|---|---|---|---|
| **23.95.197.251** | **Baza** (ana VPS) | Telegram bot: systemd `subbot` → `/root/subbot.py`, veri `/root/subbot.json`; habar serweri (relay): systemd `tvrelay` → `/opt/tvrelay/relay.py`, port **8090**, veri `/var/lib/tvrelay` | Bütün veri burada. TM'den VPN'siz açılıyor. `/root/env.txt` (bot gizli ayarları) ve `/root/drive-sa.json` (Drive servis hesabı) gizli: okuma, paylaşma. |
| **45.92.160.234** | **Ön VPS** (2 Aralık 2026'dan beri) | 13.12.2026'dan SADECE APK + site (relay geçirmez; `on_vps_kur.sh` eski `tvfwd` DNAT'ını kaldırır). `tvapk` :8091 ve `tvapk80` :80 (APK + web sitesi, `/opt/tvapk`); APK'lar `/root/apk` | Veri tutmaz, istenince değiştirilir. Python yönlendirici (tvrelay UPSTREAM) geri konmaz. |
| 81.26.177.63 | Eski ön VPS | turkmenvpn.ru (Caddy → 8091) | turkmenvpn.ru TM'de engelli, kullanılmıyor. Uygulamada hâlâ yedek adres (SEEDS). |
| 51.250.91.150 | Daha eski APK/site sunucusu | apk_srv :8091 | Kullanılmıyor. |
| 144.31.5.17:5051 | happvpn paneli (üçüncü taraf) | Kod kaynağı (abonelik) | Bizim sunucumuz değil. |
| 23.26.0.128, 85.198.90.231 | Eski VPS'ler | — | Kullanıcı sohbette root şifrelerini yazmıştı: o şifreleri ASLA kullanma / tekrarlama. |

### Akış
- Telefon → `http://23.95.197.251:8090` (relay, doğrudan baza) ↔ bot (aynı VPS). 13.12.2026'ya kadar ön VPS DNAT ile geçiriyordu; artık `app_relay_pub`
  her zaman bazayı verir (`relay_pub` yok sayılır), ön VPS sadece APK/site. Global chat: önce Firebase (`#tvgc`), o durursa baza relay.
  **Köprü (13.12.2026, `relay/kopru/`, Render free):** TM'de baza IP'si tamamen engelli → VPN'siz telefonlar `https://<ad>.onrender.com` (nginx → baza :8090).
  Botta `/kopri https://…` (https `relay_pub` = köprü; http ön VPS adresi yok sayılır), `/kopri off`. Köprü düşerse `relay_fo` → baza. Render paneli TM'de kapalı (VPN ile). Render kart istiyor → kartsız seçenek `relay/vercel/` (Vercel Hobby rewrite, 120 sn) — ama *.vercel.app TM'de KAPALI (13.12 testi). Geniş test: `tools/tm_host_test.sh`.
  **Çoklu köprü (1.48.0):** gerçek köprü srv.us (`tools/kopri_tunel.sh`, `tmkopri`) + localhost.run (`tools/kopri_lhr.sh`, `tmkopri-lhr`, adres `/var/lib/tvrelay/kopri_lhr.url`).
  Bot her dakika hepsini SID ile kontrol eder (`kopri_loop`), abonelikte `#tvrels: SID url…`; TM'de biri engellenirse telefon (`Msg.bridgeProbe`, `Bridge.kt`) sırayla dener, çalışana geçer.
  Hesaplı tüneller (zrok, playit, devtunnels) botta «🌉 Köprüler» → «Köprü ekle» (ya da `/kopri ekle https://…`) ile eklenir; limiti dolan köprüden sonrakine geçer. İkinci liste kaynağı: bot GitLab'a `seed.txt` yazar (`gl_seed`, en sık 30 dk) — Drive açılmayan telefon oradan alır. Açık/kapalı adres listesi: `docs/tm_acik_siteler.md` 4. test.
  Admin paneli 1.48.0+: köprü son 90 sn'de cevap verdiyse köprüden, yoksa Firebase.
  Admin paneli (1.47.97+): VPN kapalı / relay çalışmıyorsa istek Firebase `gq/` (k=adm), cevap `gs/a<telefon>` (bot `GC_ADM`, `app_adm_out`).
- Relay adresi uygulamaya abonelik dosyasındaki `#tvrel:` satırıyla gelir. Bot yazar, botta ayarı: 📡 Habar serweri →
  🌐 Öňdäki VPS-i çalyş → `http://IP:8090` (ya da 🗄 Baza). Otomatik geçiş KAPALI: `app_relay_fo_loop` (1.47.17) kodda duruyor ama başlatılmıyor.
  (📡 Habar serweri'nde «Öňdäki VPS-i çalyş» düğmesi kaldırıldı.)
- Uygulamadaki sabit yedek adresler (`Sub.kt` SEEDS): `http://23.95.197.251:8090`, `http://81.26.177.63:8090`.
- Abonelik dosyası (kodlar + `#tv…` meta satırları) Google Drive'da. Bot servis hesabıyla yazar, uygulama `SUB_URL`
  ile okur (googleapis + API anahtarı, derlemede koda gömülür).
- Diğer kanallar: Firestore (`Fs.kt`, `Chat.kt`, `#tvfs:` meta; TM'de VPN'siz açılır: Global chat fotoğrafı, DM) ve FCM bildirimleri (`Push.kt`).
- **Global chat Google'da (13.12.2026, kod hazır, kurulum bekliyor):** botta `/gfire` (`/gchat` başka: chat kaydı dosyası) (ayrı Firebase projesi; `#tvgc: proje anahtar appid`).
  Telefon mesajı Firestore `gq/` koleksiyonuna yazar → bot dinler (`google-cloud-firestore` paketi, yoksa yoklama), kontrol eder (`app_gpost`), siler →
  relay `…g` konusuna koyar + FCM topic (`…g`) ile açık uygulamalara dağıtır + `gs/last` (son 80 satır + sq + silinenler, ≤10 sn'de bir). Uygulama: `Gc.kt`,
  `Msg.gcPush/gcRead/gcLive`. FCM gelmezse / Google 429 verirse telefon eski yola (baza relay) döner. Sadece chat taşındı:
  fotoğraf (`gi/`), DM, profil, liste VPS'te. Test: `python3 tools/test_gchat_bot.py /tmp/w_gc`, `GcTest`. Gerçek projede henüz denenmedi.
- İndirme adresi (kullanıcıya / AI'ya): `da.gd/tmvpn2` → sites.google.com. github.com ve raw.githubusercontent.com TM'de VPN'siz açılmıyor.

## 2. VPS komutları (Termius, `sudo -i`)
- **Yeni ön VPS** (sadece APK + site; eski DNAT varsa kaldırır; bazada çalıştırılırsa durur) → sonra botta `/vpsip IP`:
  `curl -fsSL https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q/tools/on_vps_kur.sh | sh`.
  Sonra botta 📡 Habar serweri → 🌐 Öňdäki VPS-i çalyş → `http://IP:8090`. Kontrol (Termux, VPN kapalı): `curl -m 10 http://IP:8090/health`.
- Çekirdek yönlendirme ayrıca: `tools/on_nat.sh` (geri almak: `| sh -s geri`).
- Baza relay kurma/güncelleme: `curl -fsSL https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q/relay/kur.sh | sh`.
- APK + site dağıtıcı: `relay/apk_kur.sh` (aynı curl biçimi). `/root/apk` içindeki en yeni sürümü verir (yeni dosyayı 90 sn sonra görür).
  Tam cevapta `Accept-Ranges` göndermez (CLAUDE.md: «paket geçersiz» sorunu).
- APK'yı VPS'e koymak: `mkdir -p /root/apk && curl -fL -o /root/apk/TurkmenVPN-<SÜRÜM>.apk https://raw.githubusercontent.com/Atabay77/vpn/apk/TurkmenVPN-<SÜRÜM>.apk`.
  VPS'teki sürümü görmek: `ls /root/apk`.
- **Botu yeni VPS'e taşıma:** bot her 6 saatte Telegram'a `Backup_YYYY-MM-DD_HHMM.zip` gönderir. Zip'i yeni VPS'e koy, sonra
  `bash bot_kur.sh Backup_....zip` (`relay/bot_kur.sh`). Eski VPS'teki bot kendini durdurur.
- **Bot güncelleme:** kullanıcı `subbot.py`'yi Telegram'da bota dosya olarak gönderir (bot «subbot» adlı dosyayı tanır).
  Ona hem dosya gönderilir hem link verilir: `https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q/subbot.py`.
- Teşhis:
  - **bot yavaş / cevap kayboluyor** → önce botta `/yer` (RAM, diske taşan RAM, takılma anları + satırı); test: `tools/test_cevap_bot.py`;
  - **bot hiç cevap vermiyor** → `tools/bot_teshis.sh` (baza, root; sebebi yazar + botu yeniden açar): `curl -fsSL https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q/tools/bot_teshis.sh | bash`;
  - chat / admin yavaş → önce `docs/chat_yavaslik.md`; `tools/diag_chat.sh`, botta `/chathiz`;
  - bot CPU → `tools/prof_bot.sh`;
  - TM'den hangi veri merkezine erişiliyor → `tools/tm_vps_test.sh` (Termux, VPN kapalı).

## 3. Derleme ve yayın (APK)
**Ortam** (temiz oturumda bir kez, ~15–20 dk): `cd /home/user/vpn && sh tools/android_ortam.sh`.
Kurulanlar: Android SDK `/opt/android-sdk` (platform 35, build-tools 35.0.0, NDK 27.2.12479018) ve `android/app/libs/libv2ray.aar`.
libv2ray, Xray çekirdeğidir; `2dust/androidlibxraylite` kaynağından gomobile ile derlenir. Depoda yok.

**Gizliler** (depoda YOK; scratchpad'e koy, `S=<scratchpad>`):
- **İmza anahtarı:** Google Drive'daki gizli klasör «TurkmenVPN-yedek (gizli — paylasmayin)».
  - İçinde: `yol2.jks`, `yol2-pass.txt`, `BUILD-NOTLAR.txt`, `sub-url.txt`.
  - Drive bağlayıcısıyla indir (`download_file_content`; dosya tool-results altına kaydedilir, yolunu sonuç söyler) → `$S/sign/yol2.jks`
    ve `$S/sign/pass.txt`. Alias `yol`. `yol2.jks` dosyasının SHA-256'sı `45d4c1830c98f028908791eaf75b7ee1037c6ae9ae155841554e61fad1be9284`
    olmalı (6 Aralık'ta bu yolla indirilip doğrulandı).
  - Sertifika SHA-256: `38:D5:32:22:70:90:30:11:BD:B2:46:C0:E6:29:9E:A7:93:48:E4:F6:2A:5F:2B:D4:90:FD:7F:5F:7D:DC:AE:26`.
    APK'da `apksigner verify --print-certs` ile aynı olmalı.
  - Bu anahtar kaybolursa telefonlar güncellenemez. Yeni anahtar ÜRETME, Drive'dan al.
- **SUB_URL** (programın abonelik linki):
  - Kaynak: aynı klasördeki `sub-url.txt`, ya da botta «🔗 Programın dosya linki».
  - Koy: `$S/sign/sub.txt`.
  - Koda, depoya, commit mesajına, kullanıcıya giden metne yazılmaz.

**Derleme** (sürüm: `android/app/build.gradle.kts` → `versionCode` +1, `versionName`; paket `tm.yol.app`):
```
cd /home/user/vpn/android && ANDROID_HOME=/opt/android-sdk SIGN_KEYSTORE=$S/sign/yol2.jks SIGN_PASS="$(cat $S/sign/pass.txt)" \
  SIGN_ALIAS=yol SUB_URL="$(tr -d '\n' < $S/sign/sub.txt)" ./gradlew --no-daemon -q :app:testReleaseUnitTest :app:assembleRelease
```
- Çıktı: `android/app/build/outputs/apk/release/app-universal-release.apk` (tek universal APK).
- Test sonucu: `android/app/build/test-results/testReleaseUnitTest/*.xml`. 1.47.74'te 76 test, 0 hata.

**Yayın** (`apk` dalı orphan: tek commit, içinde sadece en son APK + `SHA256.txt` + `README.txt`; force push serbest):
```
cd /home/user/vpn && git fetch origin apk && git worktree add -B apk $S/apkwt origin/apk     # ilk kez
cd $S/apkwt && git rm -q *.apk && cp /home/user/vpn/android/app/build/outputs/apk/release/app-universal-release.apk TurkmenVPN-$V.apk \
  && sha256sum TurkmenVPN-$V.apk > SHA256.txt && sed -i -E "s/1\.47\.[0-9]+/$V/g" README.txt \
  && git add -A && git commit -q --amend -m "TurkmenVPN $V" && git push -q -f origin HEAD:apk
```
- Sonra iki linki curl ile indir, SHA-256'yı karşılaştır (CLAUDE.md'deki iki link). CDN aynı ad yeniden yüklenince birkaç dakika eskisini verebilir: eşleşene kadar bekle.
- Her program değişikliğinde `subbot.py`'deki `APP_AI_RULES`'ı da güncelle ve `subbot.py`'yi gönder.
- **Kullanıcılara yayın (13.12.2026'dan):** APK'yı GitHub `apk` dalına koy (her zamanki gibi: APK + `SHA256.txt`) → botta `/taze`. Bot `SHA256.txt`'den
  sürümü/dosyayı bulur, APK'yı indirip SHA'yı karşılaştırır, Drive'a yükler (`gh_apk`). **Ön VPS gerekmez** (kullanıcı isteği); `apk` dalı okunamazsa eski yol (ön VPS) yedek.
  Site düğmesi (da.gd/tmvpn2 → Google Sites): `/indir` linki = ayrı Drive dosyası `dl_site` + ayrı anahtar `dl_key` (Drive API kısıtlı). `/indir` site dosyasını
  yayındaki sürüme getirir, `/taze` da yeniler; link değişmez. `upd.all`'da eski 1.28.1 vardı — siteye o verilmez.
  İlk `/taze` (1.47.92) = **Final**: zorunlu güncelleme + «Habarlar»'da «🏁 Final wersiýa — iň soňky täzelenme» (`upd_final`).
  Sonraki her `/taze` (1.47.93+) = **sessiz**: haber yok, kilit Final'de kalır (1.47.92+ sunucu görür), 1.47.92+ uygulamalar arka planda indirir.
  `upd_final` varken bot VPS'teki yeni APK'yı kendiliğinden yaymaz (`app_upd_link_check`) — yayın sadece `/taze` ile.
  **13.12.2026 (1.48.1 bot):** ön VPS TM'de kapalı → `/taze` APK'yı ön VPS'ten indirip Google Drive havuz dosyasına da yükler (`app_publish("all")`,
  `#tvuall: sürüm fid`); uygulamalar `www.googleapis.com/drive/v3/files/<fid>?alt=media&key=<programın anahtarı>` üzerinden VPN'siz indirir (TM'de açık,
  Range/206 çalışır). İndirme sayfası `da.gd/tmvpn2` → sites.google.com/view/turkmen-vpn (düğme 13.12'de `http://46.226.167.208` = apk_srv sayfası).
  Site düğmesi: `/indir` (ayrı, sadece Drive API'ye kısıtlı anahtar `dl_key` — `/indir key AIza…`; programın anahtarı sitede görünmez).
  `/indir test` (14.12.2026): yayınlanmamış son APK (GitHub `apk` dalı) → GitLab `test/TurkmenVPN-<sürüm>.apk` — sahibine VPN'siz link; site / uygulamalar değişmez.
- AI'ye yazılan özel mesajlar ayrı Telegram botuna: botta `/aibot TOKEN TG_ID` (token sadece bazada), `/aibot` durum, `/aibot kapat`.

## 4. Kod haritası
- `android/app/src/main/assets/ui/main.dc.html` + `app.js`: bütün ekranlar (WebView). Şablon kayıp, doğrudan bu dosyalar düzenlenir.
  - Ana ekran (1.48.10, «Ateşten doğan»): yerler / yol / kart hesabı `home.js` (`HOME.vals`), ülke noktaları `geo.js` (üreten: `tools/ana_ekran/py/geo_app.py`), resimler `img/h2/`, görünüş `main.dc.html` `.h2-…`.
  - 1.49.0: öteki sayfaların ortak görünüşü `ui.css` (`.n-…`), «VPN barlagy» sayfası `pages.js` + `Proof.kt`, elle dönen Dünya `globe.js` + `img/h2/gl.webp` (üreten: `tools/ana_ekran/py/globe_tex.py`), SVG ikonlar `index.html` sprite'ında.
    Test: `node tools/test_ui_14810.js` (~50 sn; bütün roller × diller × durumlar × ekran boyları). Eski WebView (Android 7) için CSS'te `inset`, `gap`, `clamp`, `aspect-ratio` kullanma.
- `android/app/src/main/java/tm/yol/vpn/`:
  - `Main.kt` (ekran ↔ Kotlin köprüsü, ölçüm başlatma), `Svc.kt` (`object State`: ping/grup/ölçüm sırası, VPN servisi),
    `Pinger.kt` (tek Xray çekirdeğiyle toplu ms ölçümü), `Cfg.kt` (abonelik satırı → Xray JSON; DNS tcp-first).
  - `Sub.kt` (abonelik indirme, `#tvy` çözme, Premium zarfı, SEEDS), `Msg.kt` (bot ile haberleşme), `Chat.kt` / `Fs.kt`
    (Firestore: Global chat foto, DM), `Gc.kt` (Global chat Google'da: `gq/` yazma, `gs/last`, sq boşlukları), `Push.kt` (FCM), `Lic.kt` (key), `Dev.kt` (cihaz parmak izi / klon), `Ec.kt` (DM anahtarı).
  - `Health.kt` (1.48.10: ne zaman «kırmızı» — iki adres + veri akışı + kendi ölçümümüz sürüyor mu), `Sweep.kt` (1.48.10: ölçüm sırası — TCP elek, önce herkese 1 deneme, hatta göre 2–12 eşzamanlı).
  - `Probe.kt` (TM internetinden kod testi), `Reach.kt` (VPN'siz açılan servisler), `Speed.kt`, `Stats.kt`, `Upd.kt` (güncelleme indirme),
    `Tile.kt` (bildirim paneli düğmesi), `Lang.kt` (tm/ru/tr), `Snd.kt`, `Views.kt`, `Dns.kt`.
- Testler `android/app/src/test/...` (Robolectric). Önemli korumalar: `CfgTest.dnsTcpFirst`, `MeasureOrderTest`, `PremFirstTest`, `PingerTest`, `HealthRuleTest`, `SweepTest`.
- `subbot.py` (~14.8k satır, tek dosya bot):
  - `APP_AI_RULES`: programın «Admine ýaz» AI'sı, bölümleri ÝYGY SORAGLAR + FAKTLAR;
  - `CMD_HELP`: `/vpn` listesi;
  - `app_fail_ok`: hangi sürümün n/a (-1) raporu sayılır;
  - `hunt_*`: kod avı;
    (dosyalar: `hunt.json`, `hunt_q.json`, `hunt_seen*.bin` kalıcı yasak, `hunt_dead.json` 3 günlük yasak; sunucu ömrü `hunt.json` içinde `life`, komut `/omur`);
  - relay okuma / gönderme.
- `relay/`: `relay.py` (habar serweri, `/health` silinmez), `apk_srv.py`, `site/` (web sitesi), `kur.sh`, `apk_kur.sh`, `bot_kur.sh`.
- `tools/`: VPS kurulum / teşhis betikleri, `android_ortam.sh` (derleme ortamı). `tmtest.py`: Termux'ta TM test programı.
- `docs/`: `chat_yavaslik.md`, `tm_acik_siteler.md`, bu dosya.

### Bot / ekran nasıl test edilir
Örnek testler: `tools/test_davet_bot.py` (bot, 10 kontrol) ve `tools/test_davet_ui.js` (ekran, Playwright); kullanımı dosyaların başında.
1.50.16 (239, günlük 201, 02.01.2027; son derlenen, test): profilde «Gün goş / Gün aýyr» (sahip + satıcı, satıcı sadece kendi müşterisi), sabit mesaj kalıcı (`app_pin_keep`).
1.50.15 (günlük 198–199, 02.01.2027): bot `/baza` («Chat bazadan»: Global chat Google yerine bazadan; günlük 204), `/chatkapat` (Global chat'i kapat / aç), `/premeksi` (Premium'dan gün eksilt). Testler `tools/test_chat_gun_bot.py <klasör>`, `node tools/test_ui_1515.js [resim klasörü]`. Yılbaşı modu ve `test_gar.js` silindi.
1.50.7 (günlük 187): Hysteria kaynakları `HY_CH` / `HY_SITE` / `HY_CG` / `HUNT_HY_REPO`, kanal içi arama `hunt_tg_hy` (`tools/test_hy_av_bot.py <klasör>`); yeşil Hysteria Premium'da da `app_hy_prem` (`tools/test_liste_bot.py <klasör>`). Durum: `/hysteria`.
1.50.6 (günlük 186): `node tools/test_ui_1506.js` («Serwerler»de bağlı sunucunun kutusu).
1.50.4 (günlük 184): `node tools/test_ui_1504.js` («VPN barlagy», PUBG ms; ölçüm `Proof.kt` / `Play.eu`, noktalar `Cfg.EU_UDP`; botta `/pubgms`).
1.50.3 (günlük 183): `node tools/test_ui_1503.js` (VPN sayısı, «ID - isim», kayan sekmeler), `KeepRuleTest`; aynı sunucuya kendisi yeniden bağlanma `Health.kt` → `Keep`, `Svc.kt` → `again` / `netWatch`. Durum: `/kirmizi`.
1.50.2 (günlük 182): `tools/test_hy_av_bot.py <klasör>` (Hysteria öncelikli kod avı: Clash / sing-box okuma, sıra, telefon kuralı, `#tvtop`). Bağlanma önceliği 1.50.14'te kaldırıldı (günlük 196, `HyEqualTest`). Durum: `/hysteria`.

1.50.1 (günlük 181): bot, bazadaki veritabanı klasörünün yanına kendi `hy_lib/` klasörünü indirir (aioquic, ~20 MB; «insecure» Hysteria sunucularının sertifika parmak izi için) ve `…_hy.json` hafızasını tutar; ikisi de silinebilir, bot yeniden oluşturur. Durum: `/hysteria` ve «Kod avı» paneli.

1.50.0 (günlük 180): `tools/cerceve.js` (bütün profil çerçevelerini yeniden çizer), `tools/hysteria_kur.sh` (kendi VPS'ine Hysteria), testler `test_profil_ui.js`, `test_ui_150.js`, `test_profil_bot.py`, `test_kopri_bot.py`, `test_pext_bot.py`, `test_hysteria_bot.py`. Kod: `ui/perks.js` (renkler, profile bakanlar, sahip), `Play.kt` (oyun süresi, UDP ölçümü).
1.49.6 (günlük 179): `tools/test_ui_1496.js` (fotoğraf önbelleği, biriken olaylar), `tools/test_loglar_bot.py <klasör>` (`/loglar`), `tools/test_soz_bot.py <klasör>` (Mergen söz vermez). Teşhis defterleri baza VPS'te `/root/diag.json` (veritabanının yanında); kullanıcıdan log isterken: botta «🧾 Loglar (txt)».
1.49.4 (günlük 174): `tools/test_owren_bot.py <klasör>` (Mergen'in kendini kontrolü, dersler, API'siz öğrenme); bildirim düğmeleri `test_owner_bot.py` + `test_ui_1493.js` içinde.
1.49.3 (günlük 173): `tools/test_owner_bot.py <klasör>` (fotoğraf, içeridekiler, sahip bildirimleri, şüpheli davet) ve `tools/test_ui_1493.js`. Telefon → bot `k:"on"` (ekran açık, 4 dk'da bir, doğrudan habar sunucusuna);
bot → telefon «…on» konusunda `on` = VPN açık, `in` = programın içinde, listede `#tvon` / `#tvin`; sahip bildirimleri `app["own_ntf"]`, telefona sadece admin kanalından (`app_adm` «own»).
Yeni test için aynı yol: Python ile `subbot.py`'yi `importlib` ile yükle. Veritabanını geçici klasöre yönlendir:
`sb.DB_FILE`, `LOCK_FILE`, `VIP_LOG`, `AUDIT_LOG`, `BACKUP_DIR`. Ortam değişkenleri sahte olabilir: `BOT_TOKEN=x ADMIN_IDS=111 API_KEY=KEY AI_API_KEY=k`.
`sb.app_send = lambda d, o: sent.append((d, o))` ile giden mesajları topla. `await sb.app_on_msg(None, "f", {"dev": "c00000000001", "k": "ref", "c": "TM-AAAAA"})`
ile telefondan mesaj gelmiş gibi yap. Uygulama arayüzü: `assets/ui` klasörünü `python3 -m http.server` ile aç, Playwright'ta sahte `window.NB`
kullan (`send` / `take` / `state` / `info`). Bot mesajı arayüze `{k:'in', m:{...}}` olayı olarak gelir. `window.C` uygulamanın kendisidir.

## 5. Açık işler (6 Aralık 2026)
- **23.12.2026 (README günlüğü 168), canlı VPS / telefonda doğrulanacak:** yeni `subbot.py` kurulduktan ~15 dk sonra botta `/pubgms` — Free / Premium kaç PUBG kodu seçildi, kaçı «UDP geçmiyor»; birkaçında gerçekten PUBG oynat, oyundaki ms'i `/pubgms`
  sayısıyla karşılaştır (sınır `/pubgms N`; sorun çıkarsa `/pubgms eski`). Kod: `subbot.py` «PUBG serwerleri — täze barlag» (`pg_probe` → `app_pg_check` → `app_pg_pick` → `app_pg_names`), bazada `pg`, `pg_sel`, `eu_raw`, `pubg_old`.
  PUBG düğmesi telefonda bütün PUBG kodlarını ölçüp bitmesini bekliyor (≤12 sn, `Main.pubg`) — sonraki APK'da ilk ms'te bitirilebilir.
- **AI sağlayıcıları (23.12.2026):** `/aikey site ANAHTAR` gerçek ikinci siteyle henüz denenmedi; DB `ai_prov`, otomatik API'siz durumu `RUN["ai_auto"]`, `/apikapat durum`. Satış sayısı butonu: `psale_*`, DB `app.psale`.
- 1.47.89: «Ekrany CPU bilen çyz» KALDIRILDI (kullanıcı: hafif görünümde bile aşırı kasıyordu) — `NB.swr`, pref `swr` okunmaz, `html.swr` CSS yok.
  Yerine sadece Hususy habarlar (DM) sayfası eski tarz opak: `.tgc.dmpg` düz `#06100B` zemin (fon fotoğrafı `.tgbg` gizli), mesajlar `.dmbox`
  kutusunda, balonlar opak (karşı `#14301F`, benim yeşil degrade), gölge / yarı saydam / backdrop-filter yok (Playwright: DM'de yarı saydam
  öğe 0). Diğer sayfalar aynı. Telefonda onay bekleniyor; DM yine bozulursa sıradaki şüpheli: `.pg` giriş animasyonu (opacity/transform).
- Bot AI (1.47.89 ile): (1) `ai_own` — sahibin (founder cihazı) Global chat mesajları (12+ harf, son 60; chatta silerse silinir, düzenlerse
  güncellenir) Global chat AI'sına ve «Admine ýaz» AI'sına «EÝESINIŇ GLOBAL CHATDA ÝAZANLARY» olarak gider; panel «👑 Chatte yazdıklarım».
  (2) `ai_gstyle` — günde bir relay'deki son 2000 mesaj (14 gün, isimler U1/U2…, AI'nın kendi / silinen / yasak mesajlar hariç) AI'ya
  «yazış tarzı» çıkarttırılır, Global chat AI istemine eklenir; panel «🗣 Yazış tarzı» (🔄 yeniden öğren). (3) `GAI_RULES`: ADAM ÝALY ÝAZ,
  GAHAR, DIŇE EMOJI, CHATY JANLY SAKLA, TM HACK / MOD şakası, DOŇÝAR → yeni sürüm. İstenen Telegram grupları (fiji_chat1, turkmen_community)
  web'den okunamadı (grup, herkese açık önizleme yok); okumak için o gruplara üye bir Telegram hesabı / dışa aktarma gerekir.
- Bot `app_reward_block` / `app_hw_twin` (6 Aralık): hediye ve dost kodu mod / klon / sanal / aynı telefon hesaplarına verilmez. `/koruma` modların
  kaç farklı telefon olduğunu gösterir. İstemci işaretleri taklit edilebilir — kötüye kullanım sürerse davet edene günlük sınır düşün.
- 1.47.87: bağlanma seçimi sırasında arka plan tam kontrolü yol verir (`Pinger.urgentOn/Off`); test yapılamayan Free'ye bağlanılmaz; bağlanma
  testinde cevap yok = 0. Her bağlanma bota `cs` → `/olcum` «🔌 Birikmeler» (top koda mı, kaç sn, KB/s). Telefonda onay bekleniyor.
- Mod uygulama (TM HACK kanalı): uydurma anahtar «106751970374 gün» = görüntü yaması; Premium kodlar gerçek anahtarsız açılmaz. `/koruma` ile izle.
- 1.48.5 Free göni birikme (14.12.2026, kullanıcı isteği): `State.topFirst` ve Free'nin bağlanma öncesi indirme testi kaldırıldı → `State.freeFirst`:
  taze (≤2 dk, `State.fresh` / `pingTs`) kendi ms'i olan kod (önce top kodlar, yoksa en hızlı), yoksa canlı ping (`PAR`, 2 deneme, ilk ms'te durur).
  `freeOk`: Free (PUBG dışı) = taze ms ya da tek ping; PUBG oyun sunucusu eski büyük testte. Güvenlik: bağlandıktan ~20 sn sonra `health()` 100 KB `dlOk`
  (bozuk kod `bad`; yeniden bağlanınca `avoidRecent`). Bağlanınca 15 sn yeşil kart (`app.js` `tipAt`). Free 3–5 sn bekleme (1.47.94) duruyor.
  Serwer listesinde n/a satırları gizli (`app.js` `vis` — sadece görüntü; ölçüm, rapor, -1 kuralları değişmedi). Arayüz testi: `tools/test_ui_1485.js`.
- (1.48.5'te `freeFirst` ile değişti) 1.47.86 Free bağlanma ~10–15 sn: bağlanma testi `Pinger.dlKbps(winMs)` — başlık ≤`DL_HEAD` 5 sn, sonra `DL_WIN` 5 sn okuma (500 KB beklenmez),
  pencerede `DL_STALL` 3 sn veri yoksa donma (0); `fullCheck(big)` DNS/ülke/UDP indirme ile aynı anda; `topFirst` 3 kod ms verince durur (≤5 sn,
  retry yok); `Svc.start` liste <10 dk ise Free de abonelik beklemez. Testten geçmeyen Free'ye yine bağlanılmaz. Telefonda süre onayı bekleniyor.
  Açılıştaki ilk ölçüm (≤30 sn) sırasında Premium'suz «Birneme garaşyň» uyarısı (`Main.connect`, `State.warming()`) bilerek bırakıldı.
- (1.47.89'da kaldırıldı) 1.47.85 «Ekrany CPU bilen çyz» (Sazlamalar; pref `p/swr`, `NB.swr`, `web.setLayerType(LAYER_TYPE_SOFTWARE)`): kullanıcının telefonunda GPU
  çizimi bozuk — yarı saydam dolgulu kutular (Premium satırları, karşı balonlar, yazma satırı) ve GPU karo sınırını (672 px) kesen kutular çizilmiyor.
  Masaüstü Chromium'da (GPU raster zorlanmış, SwiftShader) aynı sayfa kusursuz → Chromium mantığı değil, cihaz GPU sürücüsü/WebView. Anahtarın
  altında GPU adı + WebView sürümü yazar (teşhis için ekran görüntüsü iste). Açıkken hikâye videoları görünmeyebilir. Kullanıcı onayı bekleniyor;
  işe yararsa aynı GPU'lu telefonlarda otomatik açmayı düşün (önce GPU adını öğren).
- 1.47.85 bot: Premium ortalama ms — yeni ölçüm / `cm_keep` yoksa `hp_ms`'teki son başarılı ölçüm (son sonucu n/a değilse, 3 gün).
- 1.47.84: DM sayfası parça parça çizilmiyordu (1.47.82'deki fon düzeltmesi yetmedi). Ölçüm: DM'de 2 sn'de 184 Paint — sebep ana sayfanın `.sweep`
  ışık animasyonu (background-position, sonsuz) her sayfada sayfayla aynı katmanı her karede yeniden boyatıyordu. Artık sadece `page === 'main'`'de
  (`sweepCls`, `.sweep.sw-off`) → DM'de 0 Paint. Telefonda onay bekliyor. Bir daha «sayfa parça parça çizilmiyor» olursa önce sürekli animasyonları
  (`document.getAnimations()`) ve Paint sayısını ölç (scratchpad `paint.js` yöntemi: CDP Tracing `devtools.timeline`, `Paint` olayları).
- 1.47.84: Global chat AI `GAI_WAIT = 0` — non-soru mesajlar da hemen (zorunlu cevap, «💬 HÖKMAN JOGAP BER»); aynı 10 sn'lik okumada başka biri
  yazdıysa öncekilere cevap yok (eski kural). Spam olursa `GAI_WAIT`'i küçük bir değere (ör. 20) çek.
- 1.47.83: profilde herkesin sürümü — bot `lvof` cevabı (`lvs`) `v: {dev: devs[dev].ver}`; uygulama `VERB` (localStorage `verb`), profil açılınca
  `lvAsk([d], true)` (60 sn genel sınırı yok, kişi başı 20 sn). Önceden sadece Global chat'teki son mesajın `v`'si kullanılıyordu (README 20).
- 1.47.82: Premium ortalama ms (`app_cm(prem=)` çoğunluk kuralı yok, `app_cm_keep` → bazada `cm_keep` 3 gün, pakette önce), Global chat AI gündelik
  sorular (`GAI_Q`: nm, -my/-mi, mu…), DM sayfası bölük çizilmiyordu → chat fonu önceden bulanık resim (`img/bg3_*_c.jpg`, CSS `filter` yok).
  Cihazda onay bekleniyor (README 19).
- 1.47.81: (1) Ortalama ms: bot telefonların `pr` raporlarından (`app_cm_add`, `RUN["cm"]`, son 20 dk, her telefonun son sonucu) ortalamayı
  her dakika relay `…cm` konusuna yayınlar (`app_cm_pack`, ≤5800 B — relay sınırı 8192); uygulama `Msg.crowdNow` → `State.crowd`,
  `Main.servers()` listede kendi ölçümü yerine gösterir (`State.crowdOf`, 12 dk geçerli). Telefonların yarısından fazlası n/a ise ortalama yok.
  (2) Premium hemen: açılış kilidi (`warming`) Premium'a uygulanmaz, elle seçilen Premium abonelik yenilemesini beklemez (`quick`),
  `premFirst` kendi ms yoksa ortalama ms'e göre seçer. (3) Global chat: `gm_hard` (VPN kodu/linki, ID/telefon, TM-kod, 31/69, 18+, küfür) +
  AI moderasyonu → mesaj silinir, `GM_MUTE`=1 saat, sebep kişiye (`mute.why`) ve chat'e (TurkmenVPN notu), kayıt `gmlog` → botta `/aiban`
  («🔊 Kaldır»). AI soru içeren mesajlara (`GAI_Q`, tag "q") hemen cevap verir. Linkler eskisi gibi sadece silinir. Cihazda onay bekleniyor (README 18).
- 1.47.80: Free / Premium SIRAYLA ölçülüyor (`/olcum` verisi: aynı anda ölçümde Premium 4/40). Onay: kullanıcıdan yeni `/olcum` — 👑 satırında
  Premium+PUBG «Pinger ms» sayısı Termux'taki gibi ~12+ olmalı (README günlüğü 15).
- 1.47.79: Premium ölçümünde bölünme paralelliği düzeltildi, admin satırda ms'siz sebep görünür, kutu (backdrop-filter) düzeltmesi,
  Premium etiketleri (`hsrc`) önce — cihazda onay bekleniyor (README günlüğü 14).
- 1.47.78: Premium ms hâlâ geç (kullanıcı, 12:32). Kesin sebep bilinmiyor → telefon `k:"mt"` ile ölçüm zaman çizelgesini gönderiyor; botta `/olcum`.
  Sonraki adım: kullanıcıdan Serwerler sayfasını açıp 2–3 dk beklemesini iste, `/olcum` çıktısına göre düzelt (README günlüğü 12).
- 1.47.78: «en çok kullanılan Free kodlar» (`#tvtop`, bot `app_use_top`, uygulama `State.topFirst` → 1.48.5'ten `State.freeFirst`) — cihazda onay bekleniyor.
- Hususy yazışma sayfasında başlık boş / siyah alan (kullanıcı ekranı 09:21) — çizim sorunu, bakılmadı.
- 1.47.77: Premium n/a / geç ms → Termux testiyle sebep bulundu (hepsi birden ölçüm hattı tıkıyor + tek deneme yetmiyor).
  Free ve Premium ayrı ve aynı anda, aynı anda 12, her koda 3 deneme. Cihazda onay bekleniyor. Ayrıntı: `README.md` günlüğü 8–11.
- Termux ping testi: `tools/tm_ping_test.py` (`--app`, `--par`, `--tek`). Telefona dosya ön VPS 45.92.160.234'ten:
  `/root/tmt` + `python3 -m http.server 8099` (nohup), xray 1 MB parçalar halinde (TM'de github açılmıyor, hız ~30 KB/s).
- 1.47.74 (Premium önce ölçülür, ölçülmeyene -1 yazılmaz): kullanıcı cihazda henüz onaylamadı.
- Davet kodu yazınca bazen «Barlanýar…»da takılı kalıyordu: 1.47.75 + bot düzeltmesi (cihazda onay bekleniyor).
  - Muhtemel sebep (sunucu kaydıyla doğrulanmadı): botta `ref` mesajı, yüzlerce telefonun ping raporlarıyla aynı sıradaydı (`app_relay_loop` → tek işçi); cevap dakikalarca gecikebiliyordu.
    Klon / ban / taşınmış telefona da hiç cevap gitmiyordu.
  - Bot: `ref` sırayı beklemez (`gp` gibi hemen işlenir), aynı kod tekrar gelirse yine `refok` (dosta ödül bir kez — kontrol `app_mut` kilidinde),
    klon / ban / taşınmışa `refbad`.
  - Uygulama: 45 sn cevap yoksa «Jogap gelmedi — internetiňizi barlap, täzeden basyň» (`r_slow`); geç gelen cevap yine işlenir.
- Web sitesi (barındırma / tasarım): yarım. Site şu an ön VPS :80'de (`relay/site`).
