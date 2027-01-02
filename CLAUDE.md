# Çalışma notları (kullanıcının kalıcı istekleri)

**Yeni oturum: önce `docs/devir.md` oku.** İçinde VPS'ler (baza 23.95.197.251, ön VPS 45.92.160.234, eskiler), servisler/portlar,
VPS komutları, derleme ortamı (`tools/android_ortam.sh`), imza anahtarı + SUB_URL'nin yeri (Drive gizli klasörü; depoda yok),
yayın adımları, kod haritası ve açık işler var. Altyapı değişince o dosyayı da güncelle.

## Kullanıcıyla konuşma (13.12.2026 — kullanıcı: «unutmayacağın şekilde kaydet»)
- **Her zaman Türkçe** ve kısa yaz (kullanıcı İngilizce bilmiyor; bir kez İngilizce cevap verdim, kızdı).
- **Ayar sayfasına HER ZAMAN doğrudan link ver** (13.12.2026, kullanıcı kızdı: «direk linki varsa neden beni uğraştırıyorsun»): menüde «şuraya git, şuna bas» tarif etme; mümkünse formu dolduran link (ör. GitLab token: `https://gitlab.com/-/user_settings/personal_access_tokens?name=bot&scopes=api`).
- **Kullanıcı «yayınla» demeden `/taze` önerme / yazdırma** («daha bir sürü hata var»). Önce hataları düzelt; yayın kararı kullanıcının.
- Kullanıcı «ön VPS olmadan» dedi: çözümlerde kullanıcıya ön VPS'te iş yaptırma (bot sunucudan sunucuya alabilir).
- Sitenin VPN'siz indirme linki: `/indir` → ayrı Drive dosyası `dl_site` + ayrı anahtar `dl_key` (Drive API kısıtlı, botta kayıtlı; anahtar depoya yazılmaz).
  13.12 durumu: dosya 1.47.93 kondu ama kontrol HTTP 403 — sebep `/indir` çıktısında (Google'ın metni + Drive izinleri). Çözülmeden linki siteye koydurma.
  **13.12 akşam: Drive bırakıldı → GitLab.** Botun Drive'a yüklediği APK 2 dakikada «404» oluyor (Google siliyor; sahibi de göremiyor;
  elle yüklenen eski 1.16 APK'lar duruyor). gitlab.com TM'de VPN'siz AÇIK (Termux: raw → 200). Proje: gitlab.com/atabayllc-group/AtabayLLC-project
  (Genel). Bot: `/indir gitlab <token> <proje linki>` (token sadece botta) → `/taze` ve `/indir` APK'yı GitLab'a koyar; site linki
  `…/-/raw/main/TurkmenVPN.apk` (sabit), uygulamalar `#tvul` = `…/-/raw/<commit>/TurkmenVPN.apk` (Drive `#tvuall` GitLab varken yazılmaz). Drive'a geri dönme.

## Kalite (14.12.2026, kullanıcı: «herzaman böyle yap», «anladın mı?»)
- Her kod / tasarım işini profesyonel tasarımcı ve yazılımcı özeniyle yap: emoji yerine çizilmiş (SVG) ikon, ölçüler / hizalar / renkler uyumlu, her durum
  (Premium var/yok, uzun/kısa metin, dar ekran, TM/RU/TR) düşünülerek; çakışma yok.
- Kullanıcıya vermeden ÖNCE kendin gör: ekran görüntüsü al (Playwright, tüm durumlar), dikkatle bak, hata ve çirkinlik ara, düzelt; sonra teslim et.
  Kendi hatanı bulmaya çalış (kenar durumları, eski sürümler, HTML kaçışları, çakışmalar).

## Ana ekran tasarımı (22.12.2026 — kullanıcı onayladı: «şimdi güzel, bunu kaydet, testte de kullanacağız»)
- Seçilen: **«Ateşten doğan»** (`tools/ana_ekran`, `d2`): kapalıyken Derweze ateşi yanar ve gök boş, basınca Dünya kraterden çıkar, bağlanınca göğe yükselir.
  Dünya her ekranda aynı büyük boyda (300 birim), Premium / Auto / Free / PUBG düğmeleri bağlanma düğmesinin tam üstünde. Kullanıcı istemeden değiştirme.
  **1.48.10'dan beri programda:** hesap `ui/home.js`, ülke yerleri `ui/geo.js`, resimler `ui/img/h2/`, görünüş `main.dc.html` `.h2-…`. Ana ekrana her dokunuştan sonra `node tools/test_ui_14810.js`
  (rol × dil × durum × ekran boyu, ~50 sn) 0 hata vermeli. Ana ekranda dururken sürekli dönen animasyon / canvas ekleme (kasmayı eski küre yapıyordu).
- **1.49.0 (23.12.2026, günlük 167; kullanıcı isteği): bütün sayfalar aynı tarzda.** Ortak stil `ui/ui.css` (`.n-…`: sayfa / kart / satır / düğme / pencere), sayfa mantığı `ui/pages.js`, ikonlar `index.html`'deki SVG sprite (`#i-…`) — emoji ikon
  koyma, kutu içinde kutu yapma; bakır = ana düğme, altın = sadece Premium. Yeni sınıf adı eklemeden önce `.h2-` / `.n-` içinde ara (`h2-sp` çakıştı). Bütün ekranların görüntüsü: `tools/ekranlar.js`.
- **Elle dönen Dünya (`ui/globe.js`):** canvas yasağının tek istisnası — WebGL sadece parmak sürünce çalışır, dururken 0 kare. Dokunduktan sonra `node tools/test_dunya.js <klasör>` 0 hata vermeli (duruş, resimle örtüşme, yerine dönüş).
- **Yılbaşı modu KALDIRILDI (02.01.2027, günlük 198; kullanıcı: «tamamen kaldır, fotoğraflarını da sil»):** kar, şapka, çam ağaçlı arka plan, ❄ düğmesi, yılbaşı müziği yok — geri koyma. Bot `#tvny: 0` satırını SİLME: satır hiç gelmezse 1.47.94–1.50.14 sürümleri modu açık sayar.
- **«VPN barlagy» sayfası** (`Proof.kt` + `pages.js`): sadece gerçek ölçüm ve gerçek sayı (son 10 dk VPN'i açık telefon) — sayıyı şişirme. 1.50.0: ana ekranda sağdaki kalkan düğmesi (üstteki ad / foto profili açar); PUBG satırı = Frankfurt UDP ölçümü, «PUBG'nin kendi sunucusu» deme.

## Çalışma günlüğü (6 Aralık 2026 isteği)
- Her oturumda yapılan HER ŞEY (küçük / gereksiz görünse bile: inceleme, bulgu, değişiklik, commit, açık soru) `README.md` → «Çalışma günlüğü»
  bölümüne ayrıntılı yazılır (en yeni en üstte) ve commit + push edilir. Gizli bilgi (API anahtarı, tam Drive kimliği, şifre) yazılmaz.

## VPS komutları (6 Aralık 2026 isteği)
- Kullanıcıya VPS komutu verirken HER ZAMAN başına hangi sunucuya yazılacağını IP ile yaz: «🖥 VPS 45.92.160.234 (ön VPS)» /
  «🖥 VPS 23.95.197.251 (baza)»; telefon komutları «📱 Termux (VPN kapalı/açık)». Ön VPS'te `unzip` yok (python3 zipfile kullan).
- Termux'ta github.com / raw.githubusercontent.com açılmıyor (Happ açıkken de olmadı); dosyayı ön VPS'ten ver. TM'de indirme ~30 KB/s:
  büyük dosyayı 1 MB parçalara böl (`split`), `curl --retry` ile parça parça indir; `curl -m` sınırı koyma.

## Dosya teslimi
- **Sık sürüm çıkarma (28.12.2026, günlük 197; kullanıcı kızdı: «yeni sürüm yeni sürüm… kullanıcılar bu yeni sürümler yüzünden VPN'i silecek»):** her değişiklikte sürüm artırıp APK derleme. Önce botla çözülebilir mi bak. APK gerektiren iş koda yazılır, test edilir, BİRİKTİRİLİR;
  **02.01.2027 düzeltmesi (günlük 199; kullanıcı: «yeni sürümü ver her zaman ama gerekmedikçe yapma dedim»):** kullanıcının istediği iş uygulama değişikliği gerektiriyorsa yeni APK'yı SORMADAN yap ve aynı cevapta ver («hazırlayayım mı?» diye sorma; birkaç iş tek sürümde).
  İş sadece botla çözülüyorsa ya da küçük / kendi bulduğum bir düzeltmeyse sürüm çıkarma, biriktir; o zaman eldeki son APK'nın linkini ver.
  AI / Mergen «programmaň köne, täzele» sözünü sadece `APP_OLD_VER`'den (1.50.0) eski sürüme söyler (kullanıcı onayladı) — «son sürümden eski herkes»e geri dönme.
- **23.12.2026 isteği:** her iş bitince HER ZAMAN ikisini de ver: en son APK linki + `subbot.py` (dosya değişmemiş olsa bile).
- **APK her zaman GitHub `apk` dalından link olarak verilir** (sohbete dosya olarak GÖNDERME — Claude uygulaması
  dosyayı kendi içinde indiriyor, ilerleme görünmüyor):
  - `apk` dalı «orphan»: içinde sadece en son APK + `SHA256.txt` + `README.txt` durur. Yeni sürümde eski APK silinir,
    dal tek commit'e indirilir (force push serbest — bu dal sadece APK içindir). `claude/inceleme-aagn5q` dalına APK koyma (`*.apk` gitignore'da).
  - Yükledikten sonra linki curl ile indirip SHA-256'yı derlenen dosyayla karşılaştır.
  - Kullanıcıya iki şey ver:
    1. Telefonda indirme: `https://github.com/Atabay77/vpn/raw/apk/TurkmenVPN-<SÜRÜM>.apk`
    2. VPS'e doğrudan indirme (Termius, root):
       `mkdir -p /root/apk && curl -fL -o /root/apk/TurkmenVPN-<SÜRÜM>.apk https://raw.githubusercontent.com/Atabay77/vpn/apk/TurkmenVPN-<SÜRÜM>.apk`
       (`/root/apk` her VPS'te var — `/home/<kullanıcı>` sunucuya göre değişiyor; yeni VPS'te önce `apk_kur.sh`)
       (site — apk_srv — 90 sn sonra yeni sürümü verir; dosya adında sürüm olmalı)
- **VPN'siz test linki (14.12.2026 isteği):** GitHub TM'de kapalı → kullanıcı botta `/indir test` yazar, bot son APK'yı GitLab `test/` klasörüne koyar ve linki verir
  (yayın değil; site/uygulamalar değişmez). APK teslim edince GitHub linklerinin yanında bunu da hatırlat.
- APK: bütün telefonlar için tek dosya (universal) ver, arm64'e ayırma.
- 5 MB'tan küçük dosyalar (subbot.py vb.) sohbete doğrudan dosya olarak gönderilir (bot «subbot» adlı dosyayı tanır).
- Programın abonelik linkindeki API anahtarı koda / depoya yazılmaz.

## AI goldaw (programmanyň «Admine ýaz» AI-sy) — kullanıcının kalıcı isteği
- Programda / botda / kampaniýada (sowgat, töleg tertibi, ýükleme salgysy, täze düwme…) her üýtgeşmede `subbot.py`-daky `APP_AI_RULES`-y
  hem şol bada täzele (ÝYGY SORAGLAR + FAKTLAR) we `subbot.py`-ny gönder — kullanıcı her gezek skrinşot bilen aýtmaly bolmasyn.
- Uly täzelik çykanda «näme täzelik bar?» jogaby hem täzelenmeli: `APP_NEWS_NEW` + `GAI_R_ANS["upd_new"]` (26.12.2026, günlük 189 — 12 gün köne jogap berdi).
- Ýükleme salgysy: da.gd/tmvpn2 (turkmenvpn.ru ýapyldy — AI-da ýazylmaly däl). Goldawda töleg kabul edilmeýär (diňe Premium → satyjy).
- **14.12.2026 — «Final» kuralı KALDIRILDI (kullanıcı: «AI ısrarla 1.47.92 final diyor»):** AI artık 1.47.92 için «Final / son sürüm» demez; «1.47.92'den sonra elle yüklemek gerekmez — yeni sürüm programa kendisi gelir, Sazlamalar'da iner, «Täzele» → «Gurna» bas» der; en yeni sürüm numarasını `upd_link.ver`'den söyler (`app_ai_rules_base`). Aşağıdaki eski Final / TÄZELENME GIZLIN notu geçersiz. Yayın: GitHub `apk` dalına APK + SHA256.txt → botta `/taze` (13.12.2026: ön VPS gerekmez — kullanıcı isteği; docs/devir.md §3).
- ~~**Final (7 Aralık isteği, düzeltilmiş):** AI sadece 1.47.92'ye «Final wersiýa» der. Sonraki sürümler hakkında AI eskisi gibi normal konuşur
  (yeni sürüm maddeleri APP_AI_RULES'a her zamanki gibi eklenir — ama sürüm numarası yazmadan). «Final» yazısı sadece kullanıcıları günde
  birkaç güncellemeyle kızdırmamak için (Habarlar duyurusu).
  **12.12.2026:** AI Global chatta «Final — indi täzelenme gelmez, arka fonda özi ýüklenýär» deyip «gizli bilgi sızdırdı» (kullanıcı) →
  AI artık Final'den sonra güncellemelerin geldiğini / arka planda sessiz indiğini SÖYLEMEZ («TÄZELENME GIZLIN» kuralı); yeni özellik maddelerinde sürüm numarası yok.~~
- Premium töleg usuly (6 Aralık isteği, AI + Global chat AI Premium soraýanlaryň hemmesine aýdýar): satyjy telefon belgisini berýär →
  ulanyjy 0804 arkaly telefon şotundan (balansdan) töleýär → satyjy Premium-y açýar. Belli bir belgi / kart AI-da ýazylmaýar.

## Telegram kanal yazıları
- Kanal için yenilik metni HER ZAMAN tek bir ```bash kod kutusu içinde verilir (kopyalaması kolay; kullanıcı böyle seviyor).
- Tarz (kullanıcının sevdiği): «🆕 Türkmen VPN <SÜRÜM> — täze wersiýa taýýar!» + kısa alt satır, «✨ TÄZELIKLER:», numaralı liste
  «N. <emoji> <Başlyk> — bir setir düşündiriş», sonunda «📢 @TurkmenVPN_Channel». Kısa, her madde tek satır.

## Telegram bot komutları
- `/vpn` botun bütün komutlarını listeler (kayıtlı `CommandHandler`'lardan otomatik). Yeni komut eklerken `subbot.py`'deki `CMD_HELP`'e
  Türkçe kısa açıklamasını da ekle (eklenmezse komutun docstring'inin ilk satırı görünür).

## Çözülmüş sorunlar — geri bozma (kullanıcı: «unutma»)
- **1–2 dakika sonra hiçbir şey açılmıyor, ama ms görünüyor ve sunucu kırmızı olmuyor** (1.47.20'de çözüldü, kullanıcı onayladı):
  sebep DNS'ti. `Cfg.full` DNS'i tek uzun DoH bağlantısıyla (`https://1.1.1.1/dns-query`) çözüyordu; bağlantı 1–2 dakikada
  sessizce kopuyor, Xray ölü bağlantıyı kullanmaya devam ediyordu. Sağlık kontrolü (`measureDelay`) adresi sunucuya çözdürdüğü için
  bunu görmüyordu. Çözüm: DNS sunucuları `tcp://1.1.1.1:53`, `tcp://8.8.8.8:53` (her sorgu yeni bağlantı), DoH sadece yedek.
  DNS'i tekrar tek DoH'a çevirme; `CfgTest.dnsTcpFirst` bunu korur.
- **Siteden inen APK «paket geçersiz / поврежден»** (çözüldü): Chrome dosyayı 3 parçaya bölüp paralel indiriyor, Türkmen internetinde
  orta parça kopunca 12 MB sıfır kalıyordu (boyut doğru görünür). Çözüm: `relay/apk_srv.py` tam (Range'siz) cevapta
  `Accept-Ranges` göndermez; Range isteklerine 206 verir (kaldığı yerden devam çalışır). Bunu geri ekleme.
- **Global chat / admin paneli yavaş (mesaj ⏳'de 30 sn – dakikalar, panel 0/0/0)** (5 Aralık 2026 çözüldü, kullanıcı onayladı).
  Ayrıntı ve teşhis komutları: `docs/chat_yavaslik.md` — chat/admin yavaşlığında ÖNCE onu oku. Özet, 4 düzeltme birlikte:
  1. Asıl neden: ön VPS (45.92)'deki Python yönlendirici tıkanmıştı (CPU %98, Recv-Q 498). Çözüm `tools/on_nat.sh`: çekirdek iptables
     DNAT :8090 → baza. Ön VPS'e Python yönlendiriciyi geri koyma. **13.12.2026'dan ön VPS sadece APK/site** (kullanıcı isteği):
     telefonlar her şeyi (kodlar, DM, chat yedeği) doğrudan bazadan alır (`app_relay_pub` = baza); `on_vps_kur.sh` DNAT'ı KALDIRIR. Ön VPS'i relay'e geri bağlama.
     **İstisna (13.12.2026): köprü** `relay/kopru/` (Render, sadece nginx) — VPS değil; `/kopri` ile https adres. Ön VPS (http IP) yine relay'e bağlanmaz.
  2. `relay/relay.py`: bekleyen sorgular sadece yeni mesajlara bakar (önce her sorguda 2000 mesaj taranıyordu). `/health` silinmez.
  3. `subbot.py`: relay'i okuma işlemekten ayrı, chat mesajı diğer işlerin arkasında beklemez.
  4. Uygulama (1.47.60): gidemeyen mesaj kuyruğu tıkamaz, 4xx atılır, eski chat (10 dk) / admin (90 sn) istekleri gönderilmez.
  Teşhis: botta `/chathiz`, VPS'te `tools/diag_chat.sh`. «Kutular eski haline dönüyor» ayrı bir çizim sorunudur, yavaşlık değil.
- **Admin paneli / Premium verme / isim değiştirme yavaş (22.12.2026, günlük 151):** telefon istekleri tek sırada ping raporlarının arkasında bekliyordu.
  Şimdi 4 ayrı sıra (`app_lane_put`: adm / user / view / tele); her sıra kendi içinde SIRALI kalmalı (`app_adm` eski `ts`'i atar — istek başına create_task yapma).
  `app_x_report` `app_mut_later` ile yazar, admin bildirimi `bg_notify` ile fonda. Tek sıraya geri dönme. Teşhis: `/chathiz` (sıra), `/yer` (disk / RAM).
- **Bot komuta cevap vermiyor (23.12.2026, günlük 170; düzeltme canlıda henüz doğrulanmadı):** bot çökmemişti — Telegram'a giden cevap 5 sn'de zaman aşımına uğrayıp sessizce kayboluyordu (muhtemel sebep: VPS'te RAM + tek çekirdek dolu). Bekleme sınırı 20–30 sn (geri indirme), `on_error` kurucuya sebebi yazar,
  `mallopt` + `mem_trim` + `hunt_slim` RAM'i düşük tutar (kod avında dosyaların bütün kodlarını listede biriktirme), sürekli dönen işlerde `load_db()` değil `load_db_ro()` (değiştirme!). Teşhis: önce `/yer` (RAM, takılma, hangi satır), cevap yoksa `tools/bot_teshis.sh`. Dokunduktan sonra `python3 tools/test_cevap_bot.py <klasör>` 0 hata.
- **Ping kuralları (1.47.74):** ölçülmeyen sunucuya ASLA -1 («n/a») yazma — `State.pings` bota gider (`report` → `pr`), bot -1'e göre
  kod siler (yeni kod avı kodu tek telefonun -1'iyle hemen silinir). 1.47.72–73 bunu yapıyordu; bot bu sürümlerin -1'ini saymaz
  (`app_fail_ok`). Açılan Premium kodlar `Sub.list`'in EN SONUNA eklenir (`Sub.expandPrem`) — gruplar `State.groups`
  ([Premium + PUBG], [Free]).
- **Ping ölçümü (1.47.77, Termux testiyle kanıtlandı — `tools/tm_ping_test.py`, README günlüğü 10–11):** HEPSİNİ BİRDEN ölçme —
  TM interneti (~30 KB/s) tıkanır (33 birden: 12/33, 165 birden: 0/33). Bir deneme yetmez: aynı kod bir turda x/400, diğerinde ms.
  Kural: Free ve Premium AYRI ve SIRAYLA (`State.measureAll`, `State.order`: Premium'lu telefonda önce Premium+PUBG, diğerlerinde önce Free) —
  1.47.77–79'daki «aynı anda» `/olcum` ile çürütüldü (24 eşzamanlı ölçüm: Premium 4/40, Termux'ta tek başına 12–14/33; README günlüğü 15). Aynı anda en çok `State.PAR`=12,
  her koda `State.TRIES`=3 deneme (`Pinger.run(tries)`). «Premium hepsi birden, sınırsız» (1.47.74–76) geri getirme; `MeasureOrderTest.limitedParallel` / `sequentialUserFirst` korur.
  Ölçüm sorunu çıkınca önce telefonda Termux testi (`--app`, `--par`, `--tek`) — dosyalar ön VPS'ten (CLAUDE.md «VPS komutları»).
  1.47.78+: telefon ölçüm zaman çizelgesini bota gönderir — önce botta `/olcum` çıktısına bak (Premium / Free ayrı, Xray hataları).
  **1.48.10 `Sweep.kt` (README günlüğü 161; gerçek telefonda `/olcum` ile doğrulanacak):** önce TCP kapı bakışı (24'ü birden; kapalı kod ölçüm yeri tutmaz), herkese bir deneme, sonra cevap vermeyene 2. / 3.; eşzamanlı ölçüm hatta göre
  2–12 (`State.PAR` üst sınır aynı); bu telefonda son çalışan 20 kod önde. -1 yalnız son denemeden sonra yazılır. `SweepTest` korur.
- **1.50.0 kuralları (25.12.2026, günlük 180; kullanıcı istekleri — geri alma):** profil çerçevesi FOTOĞRAF değil, `tools/cerceve.js` ile kodla çizilir (fotoğraf çerçeveye geri dönme; yeni rütbe = o dosyaya ekle). Chatta ve profilde AYNI çizim (kullanıcı: «ayni yap», günlük 181): profil `f<k>.svg`, chat aynı SVG'den üretilen `c<k>.webp` (chatta SVG koyma — her görünüşte yeniden çizilir, kasar). Chat için ayrı sade tasarım yapma. Mavi tik sadece sahipte. Silinen mesaj herkesten silinmeden ekrandan gitmez. Arka plana atınca bağlanma sürer.
  Son giriş / sürüm sadece profil açılınca sorulur, liste dosyasına koyma; «Profilime kim seretdi» adları sadece Premium'a. Toplu uzatma (`app_pext`) satış sayısına yazılmaz. Dokunduktan sonra `node tools/test_profil_ui.js`, `test_profil_bot.py`, `test_pext_bot.py`.
- **«0 sunucu» (25.12.2026, günlük 180):** teşhis botta `/sifir` (sebep kodu: NET / WAGT / TLS / SYR / LIB / HTTP / BOS). `sec.c` Context gelmeden çağrılırsa bozuk kalmaz (`ctxSet`), `Box` Keystore'suz telefonda yedek anahtar, `net.xml` + `roots.pem`, GitLab `seed.txt` — kaldırma. `dc.js`'te `async` / yeni JS yok.
- **PUBG oyun süresi (25.12.2026, günlük 180):** sıralama kişi başı ortalama süreyle (`plt`, `app_play_k`), kalabalıkla DEĞİL. Uzun oynanan sunucu ilk sıra (`app_play_good`: ≥2 oyuncu, ≥18 dk). `test_pubg_bot.py` + `PlayTest` korur.
- **Hysteria (25.12.2026, günlük 180):** sadece kendi VPS'imizde (`tools/hysteria_kur.sh` → `/hysteria` «Link ekle»); VLESS / SS kodu Hysteria'ya çevrilemez. Pinsiz `insecure=1` link programda çalışmaz → bot parmak izini kendisi alıp koda ekler (günlük 181: `hy_learn` / `hy_get`; `app_sync` ağa çıkmaz, sadece hafızadakini koyar; alınmış parmak izi hatayla silinmez — bozma). Baza VPS'e kurma (IP TM'de kapalı, RAM dar). 26'dan eski Xray hy2 bilmez → `xray_hy_bin`. Test: `tools/test_hysteria_bot.py <klasör> <eski xray> <yeni xray> <hysteria> <aioquic klasörü>`.
- **Hysteria önceliği KALDIRILDI (28.12.2026, günlük 196; kullanıcı: «Al eski kurala dön, Hysteria önceliğini boş ver»):** otomatik bağlanma (Premium / Auto / Free) sunucunun türüne bakmaz (1.50.14'te `State.hyFirst` silindi, botta `app_hy_top` silindi; çabuk kopan blok kuralı Hysteria'ya da uygulanır). Kullanıcı istemeden geri getirme. `HyEqualTest` korur.
  Eski sürümler (1.50.2–1.50.13) önce Hysteria'ya kendisi bağlanır. BULMA tarafı duruyor (bağlanma önceliği değil): kod avında Hysteria önce denenir, tek telefonun n/a'sıyla silinmez, kalıcı `seen` yasağı yok, 150 kişilik listeye önce girer (`hunt_codes`). `tools/test_hy_av_bot.py <klasör>` korur; teşhis `/hysteria`.
  **26.12.2026 (günlük 187):** kanalın son 20 yazısını okumak yetmez — Hysteria kanalın İÇİNDE aranır (`hunt_tg_hy`, `?q=hy2`; ölçüldü: 43 → 108 sunucu); sonucu kanalın normal hesabına (`c` / `z` / `tm`) karıştırma. Yeşil Free Hysteria (≥2 telefon, ortanca < 300) Premium'da da görünür (`app_hy_prem` → `#tvboth`), Free'den ÇIKMAZ;
  Premium'u olmayana sadece adı (kilitli) gider — kodunu `#tvy`'nin Premium bölümüne / açık meta'ya yazma. `tools/test_liste_bot.py <klasör>` korur.
- **Kopan bağlantı (25.12.2026, günlük 183; kullanıcı: «daha kesintisiz çalışsın»):** telefon internet değiştirince ya da sunucu susunca AYNI sunucuya yeniden bağlanılır (`Keep` / `Svc.again`; başka sunucuya geçme yok — sahibin kararı). Hysteria `keepAlivePeriod` 10 sn — kaldırma (loopback'te 30 sn sessizlikte kopuyordu; telefonda 15 sn'lik kontrol yüzünden kazanç küçük). Yenilemeden önce telefonun kendi interneti sorulur (`State.online`) — bu şartı kaldırma, açık bağlantıları boşuna keser. `KeepRuleTest` + `CfgTest` korur; teşhis `/kirmizi` («kurtulan x/y»).
- **02.01.2027 kuralları (günlük 198; kullanıcı istekleri — geri alma):**
  - Son sunucudan kaçınma SADECE VPN kapatıldıktan sonra 60 sn içinde yeniden açılırsa (`State.AVOID_MS`, `offMark` / `avoidNow`); daha geçse önerilen sunucuya bağlanır. Süre bağlanmanın başında bir kez hesaplanır (bekleme sırasında dolmasın). `RecentTest` korur.
  - **«Chat bazadan» (`/baza`, `bz_set`; eski adı «Her şey bazadan», günlük 204; kullanıcı: «amacım chat hızlı olsun, yavaşlıyorsa sadece chat ve hususy habarlarda çalışsın»):** sadece Global chat'i taşır — hususy habarlar, kodlar, istekler zaten her zaman bazada; modu başka işe genişletme. Açıkken `#tvgc` gönderilmez; bütün köprüler ölürse chat Google'a kendisi döner.
    Bildirim için `#tvfcm` + `#tvfs` Google chat projesinden gönderilir (`#tvdb` varken) — kaldırma: yoksa yeni kurulan telefon bildirim kaydı yapamaz. Kapatınca liste birebir eski hal. Karar için `/baza` iki yolun ortanca hızını gösterir (`bz_speed`).
  - Chat kapatma (`/chatkapat`, `gch_set`, `#tvgoff`): kimse susturulmaz (`gmutes` KULLANMA), geçmiş okunur, sahip yazar, Mergen susar; eski sürüm sabit mesajı ve «Habar gitmedi»yi görür (`gfail` `srv`).
  - Premium'dan gün eksiltme (`app_prem_cut_run`, `/premeksi`, programda sahibin profil sayfası): satış sayısına yazılmaz, aynı istek iki kez düşmez, süresiz ve deneme Premium'una uygulanmaz.
  - En çok oynanan Free PUBG sunucuları (`app_pg_shared`, en çok 5, oyuncu sayısına göre) Premium PUBG'de de: `#tvpgp` sadece Premium zarfında. Bunu `#tvboth` ile yapma (öbür listelere de girer).
  - `python3 tools/test_chat_gun_bot.py <klasör>` ve `node tools/test_ui_1515.js` 0 hata.
- **Sabit mesaj (02.01.2027, günlük 201; kullanıcı: «tek seferlik berkidilsin, her zaman orada dursun, Telegram gibi»):** periyodik yeniden yazmaya dönme; tam metin `f` + fotoğraf `app_pin_keep` (5 günde bir, AI'den bağımsız). Sabit yokken sahte şerit koyma.
- **Gün ekle / eksilt (günlük 201; kullanıcı: «2 side olsun»):** profilde yan yana, sahip + satıcı. Satıcı sadece kendi müşterisine (`app_prem_mine`), ekleme en çok 30 gün, satış sayılmaz, sahibe bildirim gider — bu sınırları ve bildirimi kaldırma.
- **Premium fiyatları (02.01.2027, günlük 200):** normal fiyat `/fiyat` ile bottan değişir (`pbase`, `app_base()`) — fiyatı koda / AI metnine / resme sabit yazma, `APP_PLANS`'i doğrudan okuma (sadece varsayılan). Chatteki «Premium nädip almaly?» resmi fiyatsızdır: `node tools/prem_surat.js <klasör>` (ekran tasarımı değişince yeniden çalıştır). `python3 tools/test_fiyat_bot.py <klasör>` 0 hata.
- **Çabuk kopan IP blokları (27.12.2026, günlük 191; loglarla kanıtlı):** en hızlı ping ≠ iyi sunucu. `app_red_grp` (/24 + port) → `#tvtop`'a girmez, `#tvred` → `Sub.shaky`: sadece SIRADA geriye düşer, listeden silinmez (zayıf internette sadece onlar çalışabilir) — tek sunucu hesabına dönme, gizlemeye çevirme. 28.12.2026'dan beri Hysteria da bu kurala dahil. `TopTest` + `test_liste_bot.py` korur; teşhis `/kirmizi`.
  Köprü / relay açık bağlantı sınırını bot yükseltir (`srv_fds`) — kaldırma.
- **PUBG ölçümü (25.12.2026, günlük 184; kullanıcı: «Rusya en iyi sunuculardan ama ms vermedi diyor»):** ölçüm noktasının susması «oyun geçirmiyor» DEĞİLDİR — `Proof` bota sadece iyi haber (`pu` > 0) yollar, kötü haber sadece oyun sırasındaki `udpWatch`'tan; oyunda çalışmış kodu `chk` oyu düşürmez.
  Ölçüm sitelerden önce, `Cfg.EU_UDP` 4 bağımsız nokta (tek firmaya indirme). Dört site ✕ = sunucu ölü değil (Rusya). `PlayTest`, `ProofTest`, `node tools/test_ui_1504.js`, `test_pubg_bot.py` korur; teşhis `/pubgms`.
- **Ana ekran sayıları ve ID (25.12.2026, günlük 183):** rozet sırasındaki «… VPN-de» = sadece `INFO.online` (VPN açık); üstte «ID - isim» herkeste. Sekmeler Serwerler / Premium aljaklar'da kayar (`.n-sg.sl`) — düz sekmeye dönme. `node tools/test_ui_1503.js` 0 hata.
- **Bağlı sunucunun kutusu (26.12.2026, günlük 186; kullanıcı isteği):** «Serwerler»de bağlı satır hep en üstte, yeşil kutuda «Bagly»; cevap yoksa kırmızı. İşaret `s.act` ile konur, `s.si` ile DEĞİL (listede yoksa 0'a düşer, yanlış satırı gösterir). `node tools/test_ui_1506.js` 0 hata.
- **Bağlandıktan 3–4 dakika sonra düğme kırmızı (22.12.2026, günlük 161):** `Health.kt` — tek adresin iki kez susması YETMEZ: iki ayrı adres cevapsız + sunucudan veri gelmiyor + kendi ölçümümüz sürmüyor, iki kez üst üste.
  VPN açıkken otomatik ölçüm 10 dakikada bir (2 dakikaya geri indirme: hattı kendi ölçümümüz tıkıyordu). Sebep takibi botta `/kirmizi`. `HealthRuleTest` korur.

- **Premium sırası + zayıf internet (1.48.12, 23.12.2026, günlük 165; kullanıcı isteği):** Premium otomatik: yeşil abonelik (psubs) → yeşil kanal (`#tvboth`) → sarı abonelik → sarı kanal → kırmızılar (`State.premKnown`);
  en iyi 3'ü birden denenir, en çok 2 sn (`State.race`; cevap vermeyene -1 YAZILMAZ). Zayıf internette kutu boş kalmasın diye ortalama ms listenin içinde gelir ve telefonda kalır (`#tvms`, `Sub.avg`, bot `app_ms_line`):
  sadece gösterme / seçme için, `State.pings`'e yazma (bota geri gider, ölü kod yaşar). `WeakNetTest` ve `test_liste_bot.py` korur.
- **PUBG kodları (23.12.2026, günlük 168; kullanıcı: «nerdeyse hiç pubg sunucusu yok»):** aday = listedeki BÜTÜN kodlar (`app_pg_pick`); UDP testi STUN ile, 53. porta DNS sorusu YETMEZ (Cloudflare Worker DNS'e cevap verir, oyunu geçirmez). VPS'in
  ulaşamadığı kod «geçmiyor» değil «bilinmiyor»; STUN susarsa kimse elenmez. Ad = veri: Free «🎮 tm» + GERÇEK bayrak (🇷🇺 yazılırsa «Awtomatik»ten çıkar), Premium «🎮 pv» — Premium koda ASLA «tm» yazma (Free'ye düşer). Free ≤12, Premium ≤8 (telefon PUBG düğmesinde
  hepsini ölçer; oyun kodu elle seçilince büyük test yapılır). Sınır altında <6 kod kalırsa ≤500 ms'e kadar doldurulur, `/pubgms N` yazılmışsa doldurulmaz. Seçilen 2 saat kalır. Dokunduktan sonra `python3 tools/test_pubg_bot.py <klasör> <xray>` 0 hata. Teşhis `/pubgms`, geri dönüş `/pubgms eski`.
- **Premium / Auto / Free kayan renk (1.49.2, 24.12.2026, günlük 172; kullanıcı: «eskisi gibi yap»):** `.h2-th` düğmeden düğmeye kayar, seçili düğme `h2-son` (`h2-gld` değil); parıltı geçişte bir kez (sürekli döndürme). Düz butona geri dönme.
- **Dost kodu hilesi (24.12.2026, günlük 172):** `app_same_boot` (aynı model + açılış anı) ve `ack` = 0 gelince «mute» yeniden gönderme — kaldırma. Teşhis `/davetler`; «aynı cihaz» = aynı model / sürüm / bellek izi, tek başına ban sebebi değil.
- **Sahte davet geri alma (25.12.2026, günlük 176; kullanıcı isteği):** `/davetler` 🧹 → önizleme → `app_ref_void` + kişiye ban uyarısı. Şartlar (`app_ref_fakes`) hepsi birden; «aynı model» tek başına yetmez — gevşetme. Premium'a dokunma, ban otomatik değil (karar sahibin). `test_davet_bot.py` korur.
- **Günlük hediye (25.12.2026, günlük 175):** 7 gün telefonun tarihine göre değil botun tarihine göre (`app_gift_early`, son 7 günde ≥5 gün, `dm`) — telefondan gelen tarihe / sayaca güvenme. `test_liste_bot.py` korur.
- **Fotoğraf susturması (24.12.2026, günlük 173; kullanıcı isteği):** uygunsuz / alaycı fotoğraf 6 saat, sıradan kişi fotoğrafı önce uyarı (`app_gpic_*`). AI görmediyse ya da emin değilse ceza yok — susturulan VPN de kullanamaz. Dokunduktan sonra `python3 tools/test_owner_bot.py <klasör>` 0 hata.
- **Kod seçimi (25.12.2026, günlük 179; kullanıcı: «bloke saatleri belki işine yarar ama tam o saatte olur diyemem»):** saate göre önceden kod değiştirme yok — o anki duruma bakılır: `app_cut` (≥4 sağlam telefon üst üste n/a → Awtomatik'in önünden çıkar), `life_rank` (uzun yaşayan önde),
  `hunt_back` (tek telefonun n/a'sıyla atılan kod, ≥2 telefonda ms verince geri gelir — geri alma, kanıtlı hata), `app_weak` yalnız listedeki kodlarla. Saatlik ölümler sadece kayıtta (`/omur`). Toplu geri dönüş `/omur eski`. `test_kodawy_bot.py` + `test_liste_bot.py` korur.
- **Mergen söz vermez (25.12.2026, günlük 179; kullanıcı: «oyun oynayacağım, ID yolla, özelden yaz diye kandırıyor»):** `gai_vow` her cevabın SON süzgeci (API / hazır / öğrenilmiş) — kaldırma, sadece prompt'a bırakma. Dokunduktan sonra `python3 tools/test_soz_bot.py <klasör>` 0 hata.
- **Bütün loglar tek dosyada (25.12.2026, günlük 179):** bot menüsü «🧾 Loglar (txt)» / `/loglar`. Kullanıcıdan log isterken tek tek komut değil bunu iste. Yeni teşhis defteri = `DIAG_CAP` (diskte kalır) + `log_raw`; yeni gizli bilgi türü = `log_secrets` / `LOG_SEC`. Test `tools/test_loglar_bot.py <klasör>`.
- **Programa dönünce donma (1.49.6, 25.12.2026, günlük 179):** profil fotoğrafları ayrı anahtarlarda (`tv.ph.<telefon>`) — tek büyük `tv.ph`'ye dönme (her fotoğrafta hepsi yeniden yazılıyordu). Kotlin olayları sadece `drain()` ve `Msg.squeeze`'ten geçer. `node tools/test_ui_1496.js` + `SqueezeTest` korur; teşhis `/donma` (`ph18:850` = 18 fotoğraf 850 ms, `r` = çizim).
- **Liste gelince donma (1.50.13, 28.12.2026, günlük 195):** `Server.key` / `hp` bir kez hesaplanır (`by lazy`) — `get()`'e dönme (her soruda adres baştan çözülüyordu, 160 sunucuda 160 × 160). `SrvKeyTest` korur; teşhis `/donma`: `srv1:850[800+50]` = liste + haberler.
- **Kod seli (28.12.2026, günlük 195):** bir turda en çok 1 000 kod, önce ölmüşler en çok 300 ve yenilerden sonra — 3 000'e geri çıkma (tur 40 dk sürüyordu). `test_kodawy_bot.py` korur; hangi kaynak doldurdu: loglarda «uly nobat».
- **Online sayısı sadece canlı kanaldan (25.12.2026, günlük 178):** liste dosyasındaki `#tvon` / `#tvin` bayattır, uygulamada okuma (300 → 80 düşüyordu); `OnlineTest` korur.
- **İki ayrı sayı (24.12.2026, günlük 173):** `on` / `#tvon` = VPN açık (kanıt sayfası), `in` / `#tvin` = programın içinde (ana ekranda Global chat yerinde). Karıştırma, şişirme. İçerideki işareti habar sunucusundan gelir — ntfy.sh TM'de kapalı. Ana ekranda son iki mesaj akar.
- **Sahip bildirimleri (24.12.2026, günlük 173; kullanıcı Telegram'a az giriyor, APK'da duruyor):** önemli yeni bildirim eklerken `notify_founders(…)` sesli ya da `own={}` / `own={"d": cihaz}` ver — programdaki kalkan düğmesine de düşer. İçeriği `app_send` ile YOLLAMA (herkes çözebilir); sadece `app_adm` «own». UI testi: `node tools/test_ui_1493.js`.
- **Mergen kendini düzeltir (24.12.2026, günlük 174; kullanıcı: «her gün akıllansın, model değişince sıfırdan başlamasın»):** `glrn_review_job` kontrol + düzeltme + ders (`ai_lessons`), `miss` = API'siz bilinmeyen soru; hepsi her modele gider. Kontrol edilmemiş cevap eşiği 0.65, doğrudan yazılmayan soruda sadece kontrol edilmiş + 0.8 — düşürme.
  Dokunduktan sonra `python3 tools/test_owren_bot.py <klasör>` 0 hata. Teşhis `/mergen ogren`, `/mergen ders`.
- **Yıldızlı oylama sorusu geri gelmesin (24.12.2026, kullanıcı):** ana ekranda kart yok; «Baha ber» sadece menüde.
- **Susturma bildirimi (günlük 174):** önemli bildirimlerdeki susturulanlar `gmlog`'dan gelir (`own_list`) — susturma için ayrıca `own_add` yapma. Sebep / mesaj sadece admin kanalından (`own`, `minfo`), herkese açık profile ya da `app_send`'e koyma.
- **AI sırası (23.12.2026, günlük 168):** ana site → eklenen siteler (`/aikey site ANAHTAR`, `ai_prov`) → hepsi doluysa otomatik API'siz (`ai_auto`), açılınca kendisi döner. Eklenen sitede ortanca fiyatın üstü model seçilmez (kullanıcı: «sadece chat için en güçlü modeli kullanıp
  limiti tüketmesin»). Kurucunun `/apikapat` seçimini otomatik mod değiştirmez.
- **`dc.js` öğelerinin kendi alanları (23.12.2026, günlük 163):** `el.__h / __a / __k / __tag` dc.js'indir — `app.js`'te öğeye bu adlarla değer yazma (chat yeni mesajda aşağı inmiyordu; şimdi `__sh`).
  Chat'e her dokunuştan sonra `node tools/test_ui_14811.js` 0 hata vermeli.
- **n/a kodlar (13.12.2026, README günlüğü 106):** kanal kodları da 10 dk kuralına tabi (`app_ch_ms_ok` içinde `app_dead10`) — «son 3 saatte ms»
  tek başına yetmez, engelli kod 3 saat listede kalıyordu (koddan kanıtlı — geri alma). Ek koruma (VARSAYIM, veriyle doğrulanacak): TM dışı
  telefonların (reach testinde TM'de kapalı sitelerden ≥5'i açık: yurt dışı / başka VPN) ping raporu sayılmaz (`app_notm_devs`, `reach_n`).
  Karar `/natest` çıktısına göre: n/a kodlara ms diyenler 🌍 değilse korumayı değil başka nedeni ara; şüphede `/natest kapat`.
- **Çoğu telefonda n/a kod (22.12.2026, günlük 155):** `app_cm_bad` ≥30 telefonun %10'undan azında ms veren kod avı kodunu 2 saat listeden gizler (silmez), yerine sıradaki
  onaylı kod girer. `app_dead10` («hiç yerde») tek başına yetmez: 2–3 telefonun ms'i ölü kodu listede tutuyordu. Kanal / Premium / elle eklenen koda uygulanmaz.
- **Global chat küfür susturması seviyeli (13.12.2026, kullanıcı isteği):** hafif 2 sa, normal 6 sa, anneye/aileye 24 sa (`gm_bad_level`). Tek süreye geri indirme.
  `amyňa/amyna` kelime sınırlı — sınırı kaldırma (adamyna, egzamina yanlış susturuluyordu). Hafif hakaret (samsyk, esek, haywan) susturulmaz.
  14.12.2026: sögünç / 18+ / 31-69 susturmasında o kişinin son 3 dk mesajları + Mergen'in onlara cevabı da silinir, Mergen ona cevap vermez (`app_g_purge`);
  «ejen + sik-» her yazılışta (`GM_BAD_MOM`) — `GM_BAD_L3`'ü `gm_hard`'a koyma («ejem ebemlere gitdi» yanlış tutulur).
- **Mergen çağrısı / model** (13.12.2026 akşam): «Ai» / «bot» Mergen'i çağırmaz (`GAI_TAG`); model adı cevapta çıkarsa `GAI_LEAK` süzgeci keser — kaldırma.
  Susturulan VPN kullanamaz: uygulama tarafı (1.48.3, `Lic.muted`); bot `until` SANİYE gönderir. **25.12.2026: aktif Premium'u olan susturulsa da VPN çalışır** (kullanıcı isteği).
- **Mergen kimliği** (13.12.2026, kullanıcı isteği): sabit kimlik `GAI_ID` / botta `/mergen kimlik` (`gai_id`) — kişisel soruya ondan cevap verir; «kişisel ayrıntı söyleme» kuralına geri dönme.
- **Mergen'in yazı tarzı** fiji chatinden (`GAI_STYLE_TG`); chat dışa aktarımı depoya KONMAZ. Ad/foto botta `/mergen` (bazada `gai_nm` / `gai_ph`) — koda sabit yazma, `gai_name()/gai_logo()` kullan.

- **VPN sadece Türkmenistan'daki kullanıcılar için (13.12.2026, kullanıcı: «yurt dışındakiler ilgilendirmiyor»):** kod seçimi / silme / ms kararları
  yalnız TM telefonlarının ölçümüne dayanır; yurt dışı (ya da başka VPN açık) telefonların raporu sayılmaz (`nt` 1.48.4+, `app_notm_devs`).
  Yurt dışı kullanıcılar için ayrı iş / özellik yapma.
- **Free göni birikme + n/a gizli (14.12.2026, kullanıcı isteği):** Free (PUBG dışı) Premium gibi ilk ms veren koda bağlanır (`State.freeFirst`;
  bağlanma öncesi indirme testi YOK — güvenlik bağlandıktan ~20 sn sonra `health()` dlOk). Free'nin bilerek beklemesi: toplam 5–10 sn (`State.freeHold`, 1.50.9; kullanıcı 25 ve 26.12.2026: «5–10 saniyede bağlansın», «2 saniyede bağlanıyor, bekletmiyor») — kısaltma; Premium, sunucu değiştirme ve kopan bağlantı beklemez.
  Serwer listesinde n/a satırı gösterilmez (sadece görüntü — ölçüm / rapor / «-1 yazma» kuralları aynı; ms verince kendisi görünür).
  Bağlanınca kart: «Hiç zat açylmaýarmy? VPN-i öçürip, täzeden birikdiriň» (Free + Premium; 7 sn, ✕; 1.50.5: küçük, ortada — kullanıcı «küçült» dedi, büyütme).
- **Kod avı hunisi + telefon kontrolü (13.12.2026 akşam, README günlüğü 111):** zaman aşımı / taşma → 6 saatlik `_wait` (kalıcı `seen` DEĞİL;
  `seen` sadece VPS testinde ölen). Hiç çalışmamış kod tek telefonun raporuyla silinmez (`pm>=2` ya da 48 sa'te ≥2 telefon). `HUNT_AGG` toplayıcıları
  ölü sayılmaz. 1.48.4 Probe: TCP elek → Pinger + kontrol kodları (`pm`), ölçülemeyen kod raporlanmaz; kendi ms kalabalık ms'inin önünde.
- **Kod avı (23.12.2026, günlük 162):** VPS'te iki kez açılmayan adres 3 gün bekler (`_dead`), kalıcı `seen` sadece telefonda çalışmayanlar içindir. Bir adresin 3 koda kadarı denenir ama havuzda / telefonda
  bir adres = bir kod (sonuçlar host:port ile gelir — bozma). Ortak ms ortancadır. Sunucu ömrü: `/omur`. Test: `tools/test_kodawy_bot.py <iş klasörü> [xray]`.
- **Liste işareti `sv` (22.12.2026, günlük 160):** `RUN["sub_dig"]` sadece gerçek değişiklikte yenilenir (`app_sub_sv`; dosyanın tam özetine geri dönme — her telefon dakikada ~190 KB indiriyordu).
  Bu yüzden telefona anahtar veren her yeni iş: ÖNCE liste yazılır (`app_key_fast` / `app_sync(True, True)`), SONRA o telefona «prem» ya da «lvl + key» gider — yoksa anahtar 5 dakika geçerli olmaz.
  Kodların sırası zayıf telefon puanına göre (`app_weak`); teşhis `/zayif`, `/kirmizi`.
- **API-siz Mergen niyetleri (14.12.2026, README günlüğü 118):** `gai_intent` / `GAI_R_ANS` elle yazılmış cevaplar; fiji çiftleri DOĞRUDAN kullanılmaz
  (gürültülü, bağlamsız — kanıtlandı). Mergen'e yazılıp anlaşılmazsa susmaz (soru → «bilemok», değilse 👍). Şahsi niyetler sadece Mergen'e yazılınca.
  Regex'ler `gai_norm` SONRASI metne bakar — çift harf teklenir («hello» → «helo»), regex'e çift harf yazma.
  **Mergen bilgileri** (14.12 akşam, günlük 121): iş/okul/takım/yemek… `GAI_FACTS`, sahibi botta `/mergen bilgi` — cevaplara koda sabit yazma, `{alan}` şablonu kullan.
  Mergen cevap verdiyse o kişinin (sahip dahil) 3 dk içindeki alıntısız mesajı ona yazılmış sayılır (`app_gai_pick`) — geri alma.
  **API cevaplarından öğrenme** (14.12, günlük 128): `gai_learn.json` + `glrn_*`; API'siz Mergen'e yazılan bağlamsız soruda, kurallar boş kalınca (24.12: günlük 174'e bak), eşik 0.65 — eşiği düşürme (korpusta yanlış çiftler); sahip `/mergen ogren`.
  Emoji seyrek (14.12, kullanıcı: «çoğu yerde lazım değil, bazen kullan»): `gai_emo_thin` 4 yazılı cevabın birinde bırakır; susturma mesajında 😤 yok.
- **Mergen kesin süzgeçleri (13.12.2026 akşam):** `gai_fix` — «Men bar» sadece kim-bar sorusuna; konum «Asgabat, Parahat 7»; düşündim / ok / bolya /
  sag bol → 👍 tepki (`app_gai_react`). Sadece prompt'a geri bırakma (model kuralı tutmuyor). Raytingde Mergen'in sayısı derejesinin balından: `APP_LVL[lv-1] // 50` (her dost +50 bal; 14.12 akşam kullanıcı: «bal kaçsa ona göre insan sayısı»), yeri o sayıya göre — öndekinin sayısını kopyalamaya geri dönme; sadece görüntü (ödül yok).
  Chat kuralları sabit mesajı `/kurallar` (`gpin`; 14.12: 02.01.2027: bot artık yeniden YAZMAZ — bir kez sabitlenir, kalıcı, aşağıya bak; `#tvpin` `pi` → 1.48.5+ basınca resmi açar; programdan yeniden sabitlenen kurallar da tanınır `app_is_rules_pin`); Global chat balonunda satır sonu görünmez — tek paragraf yaz; bant kendi başına okunmalı
  (uygulama son 400 mesajı tutar); kurallarda «18+» yazma (yazan susturulur).
- **Premium sadece satıcı profilden (14.12.2026, kullanıcı isteği, günlük 129–130):** Premium varken açar yazılamaz (eski açar durur, Premium bitince devam);
  Premium açar telefondan çözülmez (`kunbind`), başka telefona bağlanmaz (`ka` → kbad), uygulamada `pprof`. Programdaki «Satyn al» siparişi kapalı (`buy` → off).
  «Kodlar 3-5 minut» yazısı kaldırıldı (sadece «Internetiňiz ýok») — geri koyma.
## Türkmenistan'da VPN'siz açılan siteler
- Liste ve test yöntemi: `docs/tm_acik_siteler.md` (kullanıcının telefonundan test). Dosya / site / sunucu seçerken önce ona bak.
- **13.12.2026 (kullanıcı: «aklında tut»):** baza 23.95.197.251 ve ön VPS 45.92.160.234 TM'de TAMAMEN kapalı (her port RST). 181 adreslik test
  (`tools/tm_host_test.sh`, sonuç `docs/tm_acik_siteler.md` 4. test): açık tüneller srv.us, localhost.run (x.lhr.life), zrok (x.share.zrok.io),
  playit (at.ply.gg), devtunnels (use), loca.lt; kapalı: x.onrender.com, vercel, netlify, Cloudflare, Gcore, deno, hf.space, koyeb, pinggy, serveo.
  VPN'siz köprü planı: baza → srv.us tüneli (sabit adres, kartsız) → botta `/kopri`.
  **1.48.0: çoklu köprü** — srv.us (`tmkopri`) + localhost.run (`tmkopri-lhr`) + `/kopri ekle`; bot dışarıdan ölü olanı çıkarır, TM engelini telefon kendisi
  kontrol edip (`/health` + SID) sıradakine geçer (`Bridge.kt`, `#tvrels`). Tek köprüye geri indirme; SID kontrolünü kaldırma (başkasının tüneline bağlanır). Yeni adres seçmeden önce o dosyaya bak (aynı adresi tekrar test ettirme).
- Önemli: github.com ve raw.githubusercontent.com TM'de VPN'siz AÇILMIYOR; turkmenvpn.ru alan adı engelli. İndirme: `da.gd/tmvpn2` → sites.google.com;
  APK artık Google Drive'dan `www.googleapis.com` ile (13.12.2026: `/taze` Drive'a da yükler, site linki `/indir`) — ön VPS IP'si TM'de kapalı. drive.google.com / drive.usercontent KAPALI, link hep googleapis olmalı.

## Meýilnama (ders planı) / slaýt işleri — VPN dışı
- Kurallar ve araçlar depoda DEĞİL, Google Drive'da gizli klasörde: «… düzgünler we gurallar (gizli)».
  Bu tür iş gelince ÖNCE oradaki «Düzgünler — meýilnama, raspisanie, slaýt» belgesini oku (araçlar: `araclar.zip`).
  Bu işin isim / birlik bilgilerini bu depoya yazma (depo açık).
- **13.12.2026 isteği:** raspisanie yapınca HER ZAMAN o haftanın meýilnamalarını da birlikte yap (ayrıca istenmesini bekleme). Sadece docx.
- **02.01.2027 isteği:** bütün meýilnamalarda (ve habarnama gibi belgelerde; raspisanie kendi ölçüsünde kalır) sayfanın dört kenarı da **2 sm**; araç / eski örnek başka kenar koyarsa değiştir. Fotoğraftan belge yazarken üstü çizili satırı yazma. Her şey üstündekine hizalı ve kenara tam yapışık: imzada görev satırı sağ kenarda biter, rütbe onun ilk harfiyle aynı yerden başlar, ad onunla aynı yerde biter.
- **22.12.2026 isteği:** kullanıcı ayrıca istemeden SLAYT / PROJEKTÖR RESMİ YAPMA (aşağıdaki 13.12 kuralı sadece istenince geçerli). Raspisanie HER ZAMAN
  pazartesiden başlar. Hepsi TEK zip'te; Word adında tarih + tema: `GG.AA.YYYY - Tema N - <tema adı>.docx`. Resmî raspisanie fotoğrafı verilirse gün / saat ondan alınır.
- **13.12.2026 isteği (slayt yerine resim):** ynsanperwerlik derslerine pptx/tasarım slaydı YAPMA. Meýilnamanın kendi metni (Tema, Okuw soraglary,
  Esasy bölüm — sözü sözüne) büyük yazıyla PNG resimler (1920×1080) olur; esgerler projektörde bakıp deftere yazar. Araç: Drive gizli klasörde `surat3.py`.
  13.12 isteği: FOTO sadece metinle İLGİLİ sayfada (yanında, metin öbür tarafta); ilgisiz sayfa tam genişlik sadece metin. En sonda «Sapak ýolbaşçysy» + rütbe/ad sayfası.
