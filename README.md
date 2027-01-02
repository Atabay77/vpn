# Türkmen VPN

Android VPN programı (`android/`), Telegram botu (`subbot.py`), habar serweri ve APK sitesi (`relay/`), VPS betikleri (`tools/`).
Ayrıntılı devir notu: `docs/devir.md`. Kalıcı kurallar: `CLAUDE.md`.

**Depo herkese açık:** şifre, imza anahtarı, abonelik linki / API anahtarı, tam Drive dosya kimliği buraya yazılmaz.

---

## Çalışma günlüğü

Kullanıcının isteği: her oturumda yapılan her şey (küçük / gereksiz görünse bile) buraya ayrıntılı yazılır.
En yeni kayıt en üstte.

### 14 Aralık 2026 — oturum `claude/inceleme-aagn5q`

Kullanıcının 14.12 sabah listesi (10 skrinşot + 5 madde): (1) Free kodlarda da Premium gibi ilk ms verene direkt bağlansın; (2) bağlandıktan sonra
(Premium + Free) ekranda güzel bir bildirim: «Eger işläp hiç zat açmadyk bolsa öçürip täzeden işlediň!» (yazı düzeltilebilir); (3) listede n/a kod
görünmesin — arka planda kontrol edilsin, ms verince görünsün; (4) «Iň köp dost çagyranlar»da Mergen yok — derejesine göre sırada olsun;
(5) dünkü kurallar sabitine basınca «Asyl habar köne — ekranda ýok». Termux `/kodtest`: TCP açık 24/27, Xray ms 3 denemede 20/24, 2 deneme yetti 20/20,
TCP kapalıyken ms 0/3 (iki `aw-taze` ve aw-1 #11 TCP kapalı).

**204.** 02.01.2027 — baza modu: sadece chat (kullanıcı: «baza modunun amacı chat daha hızlı çalışsın, kullanıcılar beklemesin; her şey bazada olunca yavaşlıyorsa sadece chat ve hususy habarlarda çalışsın»). Sadece bot değişti, yeni APK yok.
  - **Koddan:** mod yalnız Global chat'i Google'dan bazaya geçiriyor (ek olarak admin panelinin Google yedeği kapanıyor). Hususy habarlar, sunucu listesi, kodlar, istekler iki durumda da bazada. Yani istenen kapsam zaten buydu; yanıltan addı.
  - **Ölçüm (01.01 günlüğü, son 300 chat mesajı, gönderme → chate konma):** baza yolu ortanca 4,5–6,2 sn, Google yolu 5,3–6,5 sn. İki yolu da kullanan 11 telefonda fark ≈ 0. 28.12 günlüğünde (neredeyse hepsi baza yolu) ortanca 2,3–2,5 sn.
    Bottan sonrası bazada kısa (sunucu → bot ≈ 1 sn, Google'da ≈ 3 sn); zaman telefon → köprü arasında gidiyor. Mesajın öbür telefonlara inme süresi ölçülmüyor. «Bazada yavaşlıyor» da «bazada kesin hızlı» da kanıtlanmadı.
  - **Bulunan hata (koddan kanıtlı, canlıda görülmedi):** mod açıkken Google satırı hiç gitmediği için programı o sırada yeni kuran telefon bildirim (FCM) kaydı yapamıyordu → program kapalıyken hususy habar bildirimi gelmezdi. Düzeltme: bildirim için gereken iki satır (`#tvfcm`, `#tvfs`) mod açıkken de Google chat projesinden gider; veri yine bazada.
  - Düğme / sayfa adı «⚡ Chat bazadan», metin gerçek kapsamı söyler; `/baza` sayfasında son 24 saatin ortanca hızı baza ve Google için yan yana (5 mesajdan azsa «ölçüm az»).
  - Test: `test_chat_gun_bot.py` + diğer bot testleri 0 hata. Canlı botta denenmedi.

**203.** 02.01.2027 — VPN dışı: bir Word belgesi yazıldı; kalıcı kural kaydedildi (bütün meýilnamalarda dört kenar 2 sm, üstü çizili satır yazılmaz, imza bölümü üstündekine hizalı ve sağ kenara yapışık) — CLAUDE.md + Drive kural belgesi.

**202.** 02.01.2027 — 1.50.16 kurulurken «Uygulama yüklenmedi.» (kullanıcının Samsung ekran görüntüsü). İncelendi, kod değişmedi:
  - GitLab `test/` dosyası derlenenle birebir aynı (SHA-256), zip sağlam; imza yayındaki 1.50.14 ile aynı; sürüm kodu 237 → 239; manifestte sürümden başka fark yok. Yani dosyanın kendisinde sorun bulunmadı.
  - Android bozuk dosya, imza çakışması, yer yokluğu ve uyumsuz telefon için ayrı metin yazar; bu genel metin. Muhtemel sebep (VARSAYIM, telefonda doğrulanmadı): Play Protect / Samsung Otomatik Engelleyici ya da kurulumun yarıda kesilmesi.
  - Açık: kullanıcının yeniden denemesinin sonucu ve telefondaki eski sürüm numarası.

**201.** 02.01.2027 — gün ekleme / eksiltme satıcıda da + sabit mesaj kalıcı (kullanıcı: «Sadece eksiltmemi var gün eklemede olsun 2 side olsun», «Gün eksiltme profilde olucak kullanicilarin satyjydada görünücek», «berkidilen habarlara basınca acmiyor … tek seferlik berkidilsin herzaman onda dursun … Telegramdaki gibi»). **1.50.16 (239)** derlendi, test sürümü.
  - **Gün eksiltme, satıcı:** kullanıcı profilinde «Premium ber» kutusunda gün yeri + «Gün aýyr». Satıcı sadece KENDİ müşterisinden eksiltir (Premium'u o açmış ya da son satışı o yapmış — `app_prem_mine`; kural botta, uygulamaya güvenilmez). Admin / satıcı / sahip / kendisi, süresiz Premium — olmaz.
    Her eksiltmede sahibe sessiz bildirim (kim, kimden, kaç gün, yeni bitiş) + programdaki kalkan listesi. Başkasının açtığı Premium'u uzatan satıcı müşterisini «Premium alanlar»da görmüyordu — artık görüyor.
  - **Gün ekleme (`premadd`):** aynı kutuda yan yana «Gün goş» ve «Gün aýyr» (sahip, kendi profilin ve satıcı). Premium'u olan kişinin süresine eklenir; satış sayısına / haftalık–aylık ayrımına yazılmaz, duran açar da o kadar bekler. Satıcı bir kezde en çok 30 gün (`PADD_SEL`), sadece kendi müşterisine; sahibe bildirim gider.
    Sahip: sınır yok; 0 yazıp «Gün goş» = süresiz (eski «Ber» gibi). Premium'u olmayana sahipte eski «Ber» satırı durur. Botta «⏫ Premium uzat» sayfasında «➕ Bir kişiye gün ekle».
  - **Sabit mesaj — neden açılmıyordu:** AI'nin kapalı olması DEĞİL (sabit mesaj bazada durur, bot kodu AI kapalıyken de gönderir). Koddan ve tarayıcı testinden bulunan hatalar: (1) fotoğraflı sabitte fotoğraf bir kez istenip inmezse bir daha istenmiyordu → boş pencere, dönen işaret;
    liste gelmeden istenirse telefon hiç cevap vermiyordu (`Chat.img`); (2) sabit mesaj YOKKEN de «Berkidilen habar» başlıklı hazır bir yazı duruyordu, basınca hiçbir şey olmuyordu. Kullanıcının telefonundaki hangisiydi — bilinmiyor.
    Düzeltme: fotoğraf chat açılınca önceden istenir, gelmezse 20 sn'de bir yeniden + açıklama; sabit yoksa şerit de yok; uzun mesajın tamamı (`f`) sabitle birlikte durur (önce 200 harf; eski sürümden sabitlenince bot kendi hafızasından tamamlar).
  - **Bir kez sabitle, hep dursun:** bot kuralları her 250 mesajda yeniden yazıp eskisini silmiyor artık. Sabit mesajın fotoğrafı relay'de 30 günde silinirdi → `app_pin_keep` 5 günde bir tazeler (AI'den bağımsız). Chat mesajı eskiyip gitse de sabit tam açılır.
  - Yolda bulunan hata: kurallar / Premium rehber resmi ikinci kez yazılınca relay «zaten var» (409) diyordu, bot resimsiz devam ediyordu → `create=False`.
  - Test: `test_chat_gun_bot.py` 104 / 0, `test_ui_1515.js` 119 / 0 (TM / RU / TR, 390 ve 320), diğer bot + ekran testleri 0 hata, Gradle testleri + derleme tamam. Gerçek telefonda denenmedi.

**200.** 02.01.2027 — normal Premium fiyatları bottan değişir (kullanıcı: «Normal premium fiyatlarini degistire biliyormuyuz?»). Yeni sürüm YOK.
  - Önce: normal fiyat kodda sabitti (`APP_PLANS` 50 / 100 / 700), bottan sadece indirim yapılabiliyordu. Şimdi `/fiyat` (ve «📱 Programma» sayfasında «💰 Premium fiyatları» düğmesi; `/indirim` aynı ekranı açar):
    «💰 Normal fiyatı değiştir» → haftalık / aylık / yıllık sorar → özet → yayınla. Duyuru gitmez, üstü çizili yazı çıkmaz. Kayıt: `pbase` (sadece varsayılandan farklı olanlar).
  - Uygulama: `#tvpp` eski = yeni gelince çizgi göstermiyor (1.47.94'ten beri aynı hesap, koddan bakıldı) → APK gerekmedi. Ana ekrandaki «… TMT-dan» ve yıllık «ayda ~…» da kendisi değişir. 1.47.94'ten eski sürümler koddaki eski fiyatı gösterir.
  - İndirim sürerken normal fiyat değişirse: çizili fiyat ve «Habarlar» yazısı düzelir (yeniden bildirim gitmez); artık daha ucuz olmayan indirim kalkar, özet bunu önceden söyler. Uzun süre kısa süreden ucuz yazılırsa uyarı.
  - Sayı kontrolü: «25.5» önceden 255 okunabilirdi (noktasız alınıyordu) → artık kabul edilmez; en çok 10 000.
  - AI / Mergen: fiyat satırı kendisi değişir + «eski konuşmalardaki fiyat eskidir, söyleme» kuralı.
  - **Bulgu:** AI'nin chatte yolladığı «Premium nädip almaly?» resminde eski fiyatlar, eski tasarım ve gerçek bir satıcının adı vardı → `tools/prem_surat.js` ile programın bugünkü ekranlarından yeniden yapıldı: fiyat yok, ad yok.
  - Test: `tools/test_fiyat_bot.py` 37/0, bütün bot testleri 0 hata, `test_chat_gun_bot.py` 62/0; Premium sayfası 60 / 120 / 1000 ile TM / RU / TR görüntüsüne bakıldı. Canlı botta henüz denenmedi.

**199.** 02.01.2027 — **1.50.15 (238) derlendi.** Kullanıcı: «Yeni sürümü ver her zaman ama gerekmedikçe yapma dedim» → kural netleşti (CLAUDE.md): istenen iş uygulama değişikliği istiyorsa APK sormadan verilir, istemiyorsa sürüm çıkmaz.
- İçinde günlük 198'in uygulama işleri: 1 dakika kuralı, Yılbaşı modunun silinmesi, Premium PUBG paylaşımı, kapalı chat ekranı, profilde «Gün aýyr». Yeni özellik eklenmedi.
- AI kuralları 1.50.15'e göre güncellendi (aynı sunucudan kaçınma 1 dakika, Premium PUBG listesi). Yayın yapılmadı; APK `apk` dalında.

**198.** 02.01.2027 — **Yedi istek: her şey bazadan düğmesi, 1 dakika kuralı, Yılbaşı modu kaldırıldı, PUBG paylaşımı, chat kapatma, log kontrolü, Premium'dan gün eksiltme.** Bot hazır; uygulama tarafı kodlandı ve test edildi, sürüm numarası artırılmadı / APK yayınlanmadı (sonraki APK'da).
- **Her şey bazadan** (`/baza` ya da Programma sayfası → 🗄): Google'dan geçen tek yol Global chat ve admin panelinin bir kısmıydı (`#tvgc`); açılınca o satır gönderilmez, yayındaki telefonlar da köprü / baza yoluna geçer. Açmadan önce bazanın haber sunucusu kontrol edilir; bütün köprüler ölürse Google geçici geri gelir. Kapatınca ayarlar birebir eski hali. Bildirimler (FCM) ve APK indirme (GitLab) değişmez.
- **1 dakika kuralı** (`Svc.kt`): son sunuculardan kaçınma sadece kapattıktan sonra 60 sn içinde yeniden açılınca. Daha geç açılırsa önerilen sunucu (Premium: en iyisi; Free: çok kullanılanlardan iyi olanı).
- **Yılbaşı modu** uygulamadan ve bottan silindi: kar, şapka, arka planlar, müzik, ❄ düğmesi, `/yeniyil`. `#tvny: 0` satırı eski sürümler için duruyor. Karlı rütbe simgeleri (16–20) rütbe tasarımı olduğu için kaldı.
- **PUBG:** en çok oyuncusu olan 5 Free PUBG sunucusu (≥2 oyuncu, çabuk bırakılanlar hariç) Premium PUBG listesinde de görünür ve otomatik seçime girer (`#tvpgp`); Free'den çıkmaz. Yayındaki sürümlerde görünmez. Durum `/pubgms`.
- **Chat kapatma** (`/chatkapat` ya da Programma sayfası → 💬): «Chat wagtlaýynça öçürilen»; yazma, tepki, hikâye ekleme kapalı, geçmiş okunur, sahip yazabilir, Mergen susar, kimseye ceza yok. Eski sürümde sabit mesaj olarak görünür, gönderilen mesaj «Habar gitmedi» olur.
- **Gün eksiltme:** botta «Premium uzat → ➖ Bir kişiden gün eksilt» / `/premeksi`, programda sahibin gördüğü profilde gün kutusunun altında «Gün aýyr». Kalan günden çoksa Premium biter. Duraklatılmış hediye açarının süresi de düzelir; satış sayısı değişmez. Düzeltildi: mesaj işleyicisinde eksik `return` ikinci cevap yazdırıyordu.
- **Log (01.01, 15:12):** bütün AI modelleri 429 (aylık ücretsiz hak bitti), fotoğraf / chat denetimi de bu yüzden çalışmıyor; bot RAM 848 MB, 59 takılma (en uzun 10 sn, çoğu kod avı sırasında); admin isteği ortalama 2,9 sn; chat ortanca 3,5 sn; telefonlardan köprüye ulaşan 402/598, Google'a 362/600; köprü tek (yedek çalışmıyor); kırmızı düğme %16; Premium PUBG sadece 3, Free PUBG 12 sunucu.
- Son kontrolde bulundu: chat kapalıyken 1.47.31'den eski sürümlerin Google'a doğrudan yazdığı mesajlar köprüden geçiyordu → kapatıldı (tepki, stiker, fotoğraf, hikâye, düzenleme zaten aynı kapıdan geçiyor). `/indirim` yazılarından «Yeni yıl» çıkarıldı; AI'ye «Premium günüm azaldı» cevabı eklendi. Henüz gerçek telefonda denenmedi: `/baza` açılınca `/chathiz` ile bakılacak.
- Test: yeni `test_chat_gun_bot.py` 62/0, `test_ui_1515.js` 73/0, `ShareTest`; 18 bot testi, `test_hy_av_bot.py`, bütün UI testleri 0 hata. `test_ui_14810.js` artık kar düğmesi yerine «VPN barlagy» düğmesini kontrol ediyor.

**197.** 28.12.2026 — **Kullanıcı: «Yeni sürüm yeni sürüm… ne gerek var, kullanıcılar bu yüzden VPN'i silecek».**
- Kural CLAUDE.md'ye yazıldı: her değişiklikte APK çıkarılmaz, uygulama işleri biriktirilir. 1.50.14 yayınlanmadı (kullanıcılar görmüyor).
- Bakıldı: güncelleme zaten sessiz iniyor (bildirim / zorunluluk yok), inince ana ekranda «Täzele» kartı çıkıyor. İkinci kaynak bot: `app_dev_old` son yayınlanandan bir sürüm bile eski olana «programman köne, ilki täzele» dedirtiyor (son 200 Mergen cevabının 8'i; destek AI'si de aynı talimatı alıyor).
- Kullanıcı «Evet yap» dedi → bot: «köne, ilki täzele» sadece 1.50.0'dan eski sürüme söylenir (`APP_OLD_VER`); diğerlerine normal yardım (destek AI'sine «özi soramasa täzelemegi maslahat berme» talimatı). 1.50.13 donma maddesinden «wersiýasyny barlat» çıkarıldı. APK derlenmedi.
- Test: `test_mergen_rules.py` 141/0 (2 yeni), 18 bot testi + `test_hy_av_bot.py` 0 hata.

**196.** 28.12.2026 — **Hysteria önceliği kaldırıldı, eski kurala dönüldü (1.50.14 / 237 + bot).** %27 kırmızı veren Hysteria sunucusu sorulunca kullanıcı: «Al eski kurala dön, Hysteria önceliğini boş ver».
- **Uygulama:** otomatik bağlanma (Premium / Auto / Free) artık türe bakmıyor: `State.hyFirst` ve ona bağlı her şey silindi (deneme bekleyişi, «UDP kapalı» hafızası, 2 dakikada kapatılanı atlama, ölçümde 8 Hysteria'yı öne alma). Free: çok kullanılanlar, sonra en iyi ms; Premium: renk, kendi aboneliği, ms (1.50.2 öncesindeki gibi). PUBG ve elle seçim aynı.
  Sonradan gelen «çabuk kopan blok geride» kuralı, Free'nin 5–10 saniyelik beklemesi ve kopunca aynı sunucuya dönme duruyor.
- **Bot:** `#tvtop`'a Hysteria kontenjanı yok (`app_hy_top` silindi; en çok kullanılan 15 kod, türü ne olursa olsun), telefona giden listede öne alma yok, çabuk kopan IP bloğu kuralı (`app_red_grp`) Hysteria'yı da sayıyor (böyle bir bloktaki yeşil Free Hysteria Premium'da da gösterilmez).
- **Bilerek bırakılan (öncelik değil, bulma):** kod avında Hysteria'nın önce denenmesi, kanal içi arama, parmak izi, tek telefonun n/a'sıyla silinmeme, 150 yerlik listeye önce girme (onaylı 203 kod var — kaldırılsa bir kısmı listeden düşerdi), yeşil Free Hysteria'nın Premium'da kilitli görünmesi (26.12 isteği).
- **Eski sürümler:** 1.50.2–1.50.13 yüklü telefonlar yine önce Hysteria'ya bağlanır (kural telefonun içinde). AI kuralı buna göre sürümlü yazıldı; «ne yenilik var» cevabından «önce Hysteria'ya bağlanır» çıkarıldı.
- Test: `HyFirstTest` yerine `HyEqualTest` (6), birim testleri 192/0; `test_hy_av_bot.py` 66/0, `test_hysteria_bot.py` 43/0 (ilk denemede testin kendi hatası: kullanım kaydı gecikmeli yazılıyordu), diğer 17 bot testi 0 hata; 14810 4927/0, 14811 15/0, 1493 49/0, 1496 23/0, 1503 109/0, 1504 90/0, 1506 154/0, gar 45/0, Dünya 22/0, profil 34/0.
  Gerçek telefonda denenmedi. APK `apk` dalında (yayınlanmadı), indirilip SHA-256 karşılaştırıldı.

**195.** 28.12.2026 — **Bütün loglar okundu (28.12 13:07): liste gelince donma ve kod avı tıkanması (1.50.13 / 236 + bot).** Kullanıcı `/loglar` dosyasını gönderdi.
- **Donma (uygulama):** 109 JS donmasının süresinin neredeyse tamamı sunucu listesi geldiği andan (`srv`, 56 kez, ortalama ~1,3 sn, en çok 4 sn). Bulunan sebep: `Server.key` / `hp` her sorulduğunda adres baştan çözülüyordu; liste ekrana verilirken her ms için bütün liste aranıyor
  (160 × 160 çözme). Ölçüldü (bu bilgisayarda, telefon çok daha yavaş): 23 ms → 0,55 ms. Şimdi bir kez hesaplanıyor (`by lazy`). Premium kontrolü de liste başına bir kez (`State.allowed(…, prem)`; önce sunucu bazında SHA-256). Sıradan sunucuda Premium hiç sorulmuyor (sonuç aynı).
  **Gerçek telefonda doğrulanmadı:** `/donma` satırında artık `srv1:850[800+50]` = liste + haberler ayrı görünür; 1.50.13'te bu sayı düşmeli.
- **Kod avı (bot):** bir turda 9 533 yeni kod birden geldi, 3 000'i denendi, 0'ı çalıştı, tur ~40 dakika sürdü; 27.12 akşamı da aynısı (15 000 denemede 86 çalışan). Şimdi bir turda en çok 1 000 kod (`HUNT_MAX_TEST`), VPS'te daha önce ölenler yenilerden sonra ve en çok 300 (`HUNT_RETEST`; «öldü» kaydı 6 gün durur,
  yasak yine 3 gün). Hysteria sırası değişmedi. Selin hangi kaynaktan geldiği bu loglardan belli değil → kayıt satırına «uly nobat: … kod, … sanysy «çeşme», öň ölen …» eklendi; bir sonraki logda görünecek.
- **Bulgular (değişiklik yok):** kırmızı düğme 24 saatte 17 487 bağlantıda 2 973 (%17); aynı 26 dakikada 1.50.11 %8 (21/262), 1.50.8 %20 (8/41) — örnek küçük ama 1.50.10'daki «çabuk kopan blok» kuralı doğru yönde. Kırmızıların %43'ü tek Shadowsocks grubundan. Bir Hysteria sunucusu %27 kırmızı (155/578),
  yine de öne alınıyor (sahibin kararı: Hysteria kuralın dışında) → soruldu. Aynı sunucuya yeniden bağlanma %25 kurtarıyor (önce %5). Köprü sınırı düzeltmesi işe yaradı: açık bağlantı 1 042'ye çıktı (eski sınır 1 024). AI'nin aylık ücretsiz hakkı dolu (19.01'de yenilenir), Mergen API'siz cevap veriyor.
  Bot 9 saatte 42 kez takıldı (çoğu kod avı testi sırasında).
- Test: yeni `SrvKeyTest`, `test_kodawy_bot.py` 38/0 (6 yeni); 18 bot testi 0 hata; birim testleri 205/0; gar 45/0, 14810 4927/0, 14811 15/0, 1493 49/0, 1496 23/0, 1503 109/0, 1504 90/0, 1506 154/0, Dünya 22/0, profil 34/0. APK `apk` dalında (yayınlanmadı), indirilip SHA-256 karşılaştırıldı.

**194.** 28.12.2026 — **Yılbaşı modunda düğmelerin üstünde kar birikiyor (1.50.12 / 235).** Kullanıcı, Claude uygulamasındaki kar yığınının ekran görüntüsüyle: «bu tarz butonlara kar toplanmasını sağlayan kod yazabilir misin».
- **`ui/snow.js`:** ana ekranda menü, Premium / rütbe / «VPN-de», Premium-Auto-Free, PUBG, bağlanma düğmesi ve alt kutunun üstünde kar yavaş yavaş birikir (~20 sn'de dolar). Dokunulan / parmakla silinen yerin karı taneler hâlinde dökülür, sonra yeniden birikir.
  Düğmenin köşe eğrisine oturur, kırmızı sayı rozetinin olduğu yerde birikmez, yazıya değmez; başka sayfaya gidip gelince kaybolmaz; ❄ kapatılınca gider. Dokunmayı engellemez (`pointer-events:none`).
- **Kasma:** birikme bitince çizim tamamen durur (0 çizim), dökülürken ~1 sn çalışır. Ekran kartsız tarayıcıda ölçüldü (bir çekirdeğin yüzdesi): karsız 24–25, karlı önce 34–35; canvas'lar üç dar şeride indirilince 30–34. Yani kar yağarken az ek yük var; gerçek telefonda ölçülmedi.
- AI kuralı eklendi (1.50.12: kar sadece süs, ❄ ile kapanır). Sürüm karşılaştırmalı yeni özellik haberine (`APP_NEWS_NEW`) eklenmedi.
- Test: yeni `tools/test_gar.js` 45/0 (birikme, dökülme, dinlenme, düğmeler, 10 durum × dil / rol / ekran boyu); 14810 4927/0, 14811 15/0, 1493 49/0, 1496 23/0 (yedi test aynı anda çalışırken bir kez zamanlama hatası verdi, tek başına temiz), 1503 109/0, 1504 90/0, 1506 154/0, Dünya 22/0; 18 bot testi 0 hata.

**193.** 27.12.2026 — **Bot ana menüsüne «🔗 Premium aboneliği» düğmesi.** Kullanıcı: «Premium'daki aboneliği gösteren buton ekle bota».
- Varsayım: «abonelik» = Premium sunucularının alındığı abonelik linki (`psubs`); satın alan kişiler değil (o «👑 Satılan Premium»). Bilgi önceden sadece «📱 Türkmen VPN programy» sayfasının içinde, linksiz duruyordu.
- `psub_text()`: tam link, kod sayısı, son 3 saatte telefonda ms veren kod sayısı, protokol / ülke dağılımı, kota ve bitiş tarihi (paneller bildiriyorsa, o an sorulur), son okuma hatası. Alt düğmeler: Yenile, Ekle / sil (eski sayfa), Ana menü. Sadece kurucu görür (`FOUNDER_ONLY`).
- Bulgu (değiştirilmedi): otomatik kota uyarısı (`app_quota_check`) Premium aboneliğini kontrol etmiyor, sadece normal abonelikleri.
- Kullanıcı düğmeyi «📱 Türkmen VPN programy» sayfasında aradı («buton nerde») → oraya da kondu («🔗 Premium aboneliğini göster»). Premium aboneliği bir Drive dosyası: kota / bitiş bilgisi yok, kota uyarısı eklemek işe yaramaz.
- `test_admin_bot.py` 36/0 (9 yeni kontrol); bot 18 test 0 hata. APK değişmedi (1.50.11).

**192.** 27.12.2026 — **Ana ekranda sürüm, yeni Premium düğmesi, yıldızlı baha kalktı (1.50.11 / 234 + bot); yeni kanal afişi.** Kullanıcı isteği.
- **Sürüm:** ana ekranda «Türkmen VPN» adının yanında (`.h2-ver`; önce sadece menünün altındaydı).
- **Premium düğmesi** (`.h2-pr`, `home.js` `h2PrS / h2PrD`): daha büyük, taç madalyonlu, iki satır. Premium yoksa tam altın + alt satırda «20 min mugt» (deneme hakkı varsa) ya da «35 TMT-dan −30%» (fiyat / indirim bottan);
  Premium varsa koyu zemin, altın çizgi, kalan gün. Parıltı sadece açılınca 3 kez — eski sürekli «kalp atışı» animasyonu kaldırıldı. Yanına sığmayan uzun rütbe adı (ru «Грандмастер») Premium'suzda sadece rozet + sayı.
- **Yıldızlı baha + yorumlar** Premium sayfasından kaldırıldı; bot `#tvrt` göndermiyor → eski sürümlerde de kaybolur. Menüdeki «Baha ber» ve sahibe gelen bildirim duruyor.
- **Soru: «Free hâlâ direkt bağlanıyor, Premium olduğum için mi?»** Evet: `Svc.kt` beklemesi `!Lic.prem` şartlı — Premium'u açık telefon Free seçse de beklemez. Değiştirilmedi (kural: Premium beklemez). Premium'suz + 1.50.9+ telefonda 5–10 sn.
- Afiş: gerçek arayüzün ekran görüntüsünden (yapay veri; kişi sayısı ve sürüm yazmıyor, eskimesin). Resim depoda değil.
- Testler: `test_ui_14810` 4927/0, 1503 109/0, 1504, 1506, 14811, profil 0 hata; bot 18 dosya 0 hata; birim 203/0. `test_ui_1485 / 1486` açılmıyor (1485 önceki kodda da aynı hata; eski tasarım için yazılmış). APK `apk` dalında (test; yayın kararı kullanıcının).

**191.** 27.12.2026 — **Bütün loglar okundu (26.12 22:48); sebepleri düzeltildi (1.50.10 / 233 + bot).** Kullanıcı: «Once bunu da kontrol et» (yayından önce).
- *En büyük sorun — bağlandıktan 1–2 dakika sonra kırmızı:* 24 saatte 19.396 bağlanma, 2.559 kırmızı (%13; akşam %25–30). Sebep belli birkaç IP bloğu (çoğu Shadowsocks, port 19999): pinge en hızlı cevabı veriyor, sonra kopuyor.
  Aynı 13 dakikada, aynı seçim yolunda («free») kötü bloklar %29, diğerleri %8 kırmızı. Bir sunucuda bağlanma az olduğu için eski kural (`app_red_bad`: tek sunucu ≥%40) görmüyordu.
  Yeni: `app_red_grp` /24 blok + port olarak hesaplar (12 saat, ≥60 bağlanma, ≥10 telefon, ≥%20 ve diğerlerinin ≥2 katı; çıkış %14). O kodlar listede KALIR, sadece geri plana düşer. Log verisiyle deneme: 142 Free kodun 33'ü geride, 109'u önde.
  Kırmızıların en büyük payı telefonun kendi «en hızlı ping» seçiminden geliyordu → liste içinde `#tvred`, uygulamada `Sub.shaky`: başka çalışan (kırmızı olmayan) sunucu varsa ona bağlanır. `APP_USE_TOP` 10 → 15. `/kirmizi` blokları gösterir.
- *Köprü (srv.us) iki kez düştü, ssh «connect_to localhost: unknown host» ile doluydu:* burada aynı yazı açık dosya sınırı dolunca tekrarlandı; logdaki hata numarası farklı («Invalid argument»), yani sebep MUHTEMEL, kesin değil.
  Bot artık sınırı çalışırken 65536'ya çıkarır (`srv_fds`, her dakika; yeniden başlatma gerekmez), «şimdi / en çok / sınır» loglarda SUNUCU bölümünde — sonraki logda doğrulanacak. Kurulum betikleri de düzeltildi (`LimitNOFILE`, `127.0.0.1`, `restart`). Yedek köprü (`tmkopri-lhr`) kapalı duruyor.
- *Küçükler:* AI kotası doluyken chat kontrolü boşuna 3 modele soruyordu (`gmod_ai`); `/yer` toplu logda zaman aşımına uğruyordu (artık `du`).
- *Bakıldı, dokunulmadı:* aynı sunucuya yeniden bağlanma kopanların sadece %5'ini kurtarıyor (49/964) — başka sunucuya geçmek sahibin kararı; Hysteria: 3 günde 4.548 adresten VPS testini 3'ü geçti; bot takılmaları (127, en uzun 8,5 sn) kod avı testi sırasında (2 GB RAM dar);
  Firestore «Listen queries» hataları zaten yedek yolla karşılanıyor; «bad base-64» tek telefonda, tek ölçümde.
- Testler: bot 18 dosya 0 hata; uygulama TopTest'e `shakyOnlyWhenNothingElse`. Birim testleri 203/0/0. APK 1.50.10 `apk` dalında (test; yayın kararı kullanıcının).

**190.** 26.12.2026 — **Free yine bekliyor: 5–10 sn (1.50.9 / 232).** Kullanıcı: «Free sunuculara bağlanırken bekletmiyor, 2 saniyede bağlanıyor».
- Sebep: 25.12'deki «Free'yi 5–10 saniyede bağlanmasını sağla» isteğinde sadece üst sınır yapılmıştı (`FREE_WAIT` 6 sn); en az bekleme 1.48.12'den kalma 1–2 sn'ydi. Varsayım: bu mesaj şikâyet, övgü değil (25.12 isteğiyle uyumlu).
- Düzeltme: `State.freeHold` — basıldıktan sonra en az 5–9 sn (rastgele) + tünelin açılması. Arama zaten uzun sürdüyse ek bekleme yok. Premium, sunucu değiştirme ve kopan bağlantının dikeltilmesi (`wasOn`) beklemez; beklerken basınca iptal olur. Test: `FreeFirstTest.freeHoldFiveToTen`. AI kuralı güncellendi.

**189.** 26.12.2026 — **AI «näme täzelik bar?» sorusuna eski cevabı veriyordu (sadece bot; APK aynı: 1.50.8).** Kullanıcı: «AI'yı bilgilendirdin mi yeni sürümdekiler hakkında?»
- İnceleme: 1.50.0–1.50.8'in kullanıcıya görünen özellikleri AI kurallarında tek tek vardı; ama «Nähili täzelikler bar» maddesi ve API'siz Mergen'in `upd` cevapları 14.12'den kalmaydı («uly üýtgeşik ýok»).
- Düzeltme: `APP_NEWS_NEW` / `APP_NEWS_OLD` + `GAI_R_ANS["upd_new"]`; yeni cevap sadece yayınlanan (ya da soranın telefonundaki) sürüm ≥ `APP_NEWS_VER` (1.50.8) ise. Bütün bot testleri 0 hata (Mergen 139/0, +7 kontrol).
- Aynı gün bakıldı: `da.gd/tmvpn2` → site → GitLab `TurkmenVPN.apk` = 1.50.8, SHA teslim edilen APK ile aynı. `/gonder` en yeni test APK'sını değil yayınlanan sürümü yollar (kullanıcı 1.49.0 gidince şaşırdı) — `CMD_HELP` açıklaması düzeltildi.

**188.** 26.12.2026 — **Ana ekranda bağlanılan protokol (1.50.8 / 231).** Kullanıcı: «Ana ekranda VPN'e bağlandıktan sonra küçük bir yazı ile hangi protokole bağlandığını da göstersin».
- Alttaki sunucu kutusunda ülke ve ms'in altında küçük «Protokol: Hysteria» / «VLESS» / «Shadowsocks» (RU «Протокол»). Sadece VPN açıkken ve gerçekten bağlı sunucudan (`S.act`); sunucu listede yoksa yanlış protokol yazmamak için boş kalır.
- Rusça «Shadowsocks» kutudan taşıyordu, harf arası daraltıldı. Bot: AI kuralına bir satır.
- Kontrol: birim 201/0, 14810 4927/0 (protokol yazısı eklendi), 1506 154/0, 1503 109/0, 1504 90/0, 14811 15/0 (derleme sürerken bir kez 1 hata verdi, boşken 3/3 temiz), AI 49/0, liste 80/0; 3 dilde ekran görüntüsüne bakıldı. Gerçek telefonda henüz denenmedi.

**187.** 26.12.2026 — **Daha çok Hysteria; sarı bile olsa önce Hysteria; yeşil Hysteria Premium'da da, kilitli (1.50.7 / 230).** Kullanıcı: «Free'deki Hysteria Premium'dakilerden bile iyi çalışıyor… Hysteria diye kanallar, siteler, GitHub araştır; sarı bile olsa ping ilk Hysteria sunucularına bağlansın, kırmızı ise bağlanmayabilir (Free + Premium); yeşil ms veren Hysteria Premium'a da girsin ama kilitli olsun; aynı sunucu Free'de de olsun».
- **Araştırma (buradan ölçüldü):** Telegram — 875 ad denendi → 479 gerçek kanal → 172'si kod paylaşıyor → sadece 16'sında Hysteria var; yani yeni kanal eklemek az kazandırıyor. **Asıl kayıp okuma şekliydi:** bot kanalın sadece son 20 yazısını görüyordu, Hysteria kodu çoğu zaman yukarıda kalıyor. Kanalın İÇİNDE arama (`t.me/s/<kanal>?q=hy2` ve `hysteria2`, son 14 gün) 103 kanalda 43 yerine 108 ayrı sunucu buldu; botun yazılan koduyla 20 kanalda tekrar ölçüldü: 40 → 105.
  Siteler — 30'dan fazla site botun kendi okuyucusuyla sayıldı, Hysteria olan sadece 3'ü (nodesradar.com 7–9, outline-keys.com 1, v2cross.com 1). GitHub — depolar buradan AÇILMADI (bu oturumun izni sadece kendi depolarımıza); internet aramasında «Hysteria listesi var» diye geçen 31 depo adı eklendi, içlerine bot kendisi bakacak (yok / boş olanı 7 gün atlar).
- **Bot — kod avı:** `hunt_tg_hy` + `hunt_hys_due` (döngüde en çok 40 kanal; Hysteria bulunan 2 saatte, diğerleri 12 saatte bir; Telegram 429 verirse durur); kanalın normal hesabına (`c`, `z`, `tm`) karışmaz, sadece `hq` / `hqn`. 20 kanal (`HY_CH`), 3 site (`HY_SITE`), ChromeGo ortak ayarları (`HY_CG`, okunamazsa kendisi kapanır). Bilinen depolarda önce okunmamışlar, döngüde 4 (`HUNT_HY_REPO` 13 → 44); «…hysteria2.md» dosyaları da okunur.
- **Bot — Premium:** `app_hy_prem` — son 20 dakikada ≥2 telefonda ortanca < 300 ms veren Free Hysteria, `#tvboth` ile Premium'da da görünür; 400 ms'e kadar kalır (liste titremesin). Premium'u olmayan telefona sadece ADI gider (kilitli satır), kod sadece Free'de — kanal kodlarıyla aynı yol, APK gerekmez. «Premium: diňe abuna» açıksa konmaz. Kilitli adda «PUBG n 🎮» yok: öbür telefonda da normal Premium listesinde duruyor. Rusya ve çok kırmızı / yeni kesilen kod girmez.
- **Bot — «Awtomatik»in önü (`#tvtop`):** ortancası kırmızı (≥ 800 ms) Hysteria artık öne alınmaz (900'e kadar kalır).
- **Uygulama (`State.hyFirst`):** öncelik sadece yeşil ve sarı (< 800 ms) Hysteria'da, renk telefonun KENDİ ölçümünden; kırmızı Hysteria sıradan sunucu gibi renk ve ms ile yarışır, başka cevap veren yoksa ona da bağlanır. `freeFirst`te `#tvtop`taki kırmızı Hysteria da öne geçmez. PUBG düğmesi ve elle seçim aynı.
- `/hysteria`: kanal içi arama sayısı → VPS'te çalışan → telefonlarda onaylı; Premium'da da görünen yeşil Hysteria sayısı. «🧾 Loglar»da kod satırında «Y». AI kuralı güncellendi.
- **Denenemeyen:** burada UDP kapalı → bulunan Hysteria sunucularının Türkmenistan'da çalıştığı ölçülemedi; gerçek sonuç bot birkaç saat çalışınca `/hysteria`da görünür.
- Kontrol: birim testleri 201/0; `test_hy_av_bot.py` 72/0, `test_liste_bot.py` 80/0, diğer 17 bot testi 0 hata, `test_hysteria_bot.py` (gerçek Hysteria + iki Xray sürümü) 56/0; ekran 14810 4927/0, 1503 109/0, 1504 90/0, 1506 109/0, 150 21/0, 1496 23/0, 14811 15/0, 1493 49/0, profil 34/0. «Serwerler» ekranı Premium'lu / Premium'suz görüntüsüyle bakıldı (kilitli satır, Free'de açık). Gerçek telefonda henüz denenmedi.
- **Teslimden önce ek inceleme (kod değişmedi):** 1) eski sürümler kilitli Hysteria satırını okuyor — `hy2` / `hysteria2` ilk sürümden beri tanınıyor, tanınmayan tür hata vermeden atlanıyor; kilitli satır otomatik bağlanmaya ve ölçüme girmiyor (`State.allowed`). 2) «Yeşil» sadece Türkmenistan telefonlarından: yurt dışı 3 telefon 90 ms verince sayılmadı, 2 TM telefonu verince sayıldı (çalıştırılarak bakıldı). 3) Free'de de olduğu için «Premium'u yok ama Premium sunucu kullanıyor» alarmı çıkmaz (`app_pleak_only`).

**186.** 26.12.2026 — **«Serwerler» sayfasında bağlı sunucunun kutusu belirgin (1.50.6 / 229).** Kullanıcı: «Vpnde bağlandığı sunucunun kutusu belirgin olsun, hangi sunucuya bağlandığını görmek için».
- **Neden:** listede sadece ELLE seçilen satır işaretleniyordu; «Awtomatik» ile bağlanınca bağlı sunucu hiç belli değildi.
- Bağlı sunucu listenin en başında, yeşil çerçeveli kutuda, «Bagly» / «Вкл» / «Bağlı» yazısıyla; üstteki kart da yeşil çerçeve + «Birikdirilen serwer». Sunucu cevap vermezse ikisi de kırmızı («Jogap ýok»). Bağlanırken / kapalıyken / listede yoksa işaret yok (`S.act`, başka satır yanlış işaretlenmez).
- Bu satırda «Iň çalt» / «PUBG» rozeti yazılmaz (ülke adı kesiliyordu). Yeni test `tools/test_ui_1506.js` (3 dil × 390 / 360 / 320), `ekranlar.js` durumları `serw_bagly*`. Bot: AI kuralına bir satır.
- Kontrol: 1506 109/0, 14810 4927/0, 1503 109/0, 1504 90/0, 150 21/0, 1496 15/0, 14811 23/0, birim testleri 196/0. Gerçek telefonda henüz denenmedi.

**185.** 26.12.2026 — **«Hiç zat açylmaýarmy» kartı küçüldü (1.50.5 / 228).** Kullanıcı: «Hiç zat açılmaýarmy bildirimini küçült».
- Kart tam genişlik ~78 px yerine ortada, içeriği kadar geniş ve ~46 px; yazı kısaldı («VPN-i öçürip, täzeden birikdiriň»), ikon / ✕ küçüldü, dış parıltı kalktı. Süre (7 sn), ✕ ve her bağlanışta çıkması aynı. TM / RU / TR ekran görüntüsüyle bakıldı.
- Bot değişmedi.

**184.** 25.12.2026 — **«Rusya PUBG için en iyi sunuculardan ama ms vermedi diyor» (1.50.4 / 227).** Kullanıcının ekranı: «VPN barlagy», Rusya sunucusu, dört site de «VPN bilen» ✕, PUBG satırı «ölçelýär…».
- **Kodda bulunan nedenler (kanıtlı):** 1) PUBG ölçümü site denemelerinin bitmesini bekliyordu (14 sn'ye kadar), sonra sırayla denediği yollar 16 sn daha sürebiliyordu; ekranın sınırı 30 sn → ms yetişmiyordu. 2) Dört site de açılmayınca sayfa «Bu serwer jogap bermeýär» deyip PUBG satırını tamamen gizliyordu.
  3) Ölçüm noktaları sadece Amazon + Cloudflare idi. 4) **En zararlısı:** nokta cevap vermeyince telefon bota «UDP geçmiyor» oyu yolluyordu — sayfa açılmasa da, PUBG sunucusuna her bağlanıştan 25 sn sonra (`Proof.game`); 2 telefon = sunucu PUBG listesinden düşüyordu, oyunda gerçekten çalışmış olsa bile.
- **Varsayım (burada denenemez — kapta UDP yok, Rusya çıkışı yok):** Rusya'daki çıkışlar YouTube / Instagram… ile Amazon / Cloudflare'i kısıtladığı için sessiz kalıyor. Bunu gösterecek kayıt eklendi (`pgt`).
- **Uygulama:** ölçüm artık sitelerden ÖNCE; 4 nokta aynı anda (Amazon Frankfurt, Cloudflare, Almanya'da Nextcloud STUN ve PTB saat sunucusu), yetmezse HTTP (Amazon → DENIC Frankfurt). Cloudflare en yakın yerden cevap verdiği için ms sayılmaz, sadece «UDP geçiyor» demektir.
  Site açılmasa da sunucu canlıysa (ms / ülke / ya.ru) «VPN işleýär» + «Russiýa bu saýtlary özi çäklendirýär. Saýtlar üçin başga ýurt saýlaň» yazar, PUBG satırı kalır; sadece HTTP cevap verirse ms gri + «Oýun paketi ölçelmedi» («Gowy» denmez), nokta tamamen susarsa sunucunun kendi ms'i. Hiçbir şey açılmadan önce «VPN işleýär» denmez («Barlanýar…»). PUBG sunucusundayken «PUBG serwerine geç» düğmesi çıkmaz. Rusça sütun yazıları üst üste biniyordu → «открыт / закрыт».
- **Bot:** 1.50.0–1.50.3'ün tek kodluk «geçmiyor» oyu sayılmaz (`app_pu_report`); son 6 saatte oyunda çalışmış kodu kontrol oyu düşüremez, sadece oyun sırasındaki gerçek kopma (`play`) düşürür. `/pubgms` ve «🧾 Loglar»: hangi nokta Rusya'dan / diğerlerinden kaç kez cevap verdi. AI kuralı eklendi.
- Ana ekranda 16 harfli hazır takma adlar («ShadowPanther_35») kesiliyordu → küçük harf (`h2-ml`).
- Testler: `PlayTest` / `ProofTest` yeni 3 test, `tools/test_ui_1504.js`, `test_pubg_bot.py` 6 yeni kontrol. Gerçek telefonda henüz denenmedi.

**183.** 25.12.2026 — **Ana ekranda VPN kullanan sayısı ve «ID - isim», kayan sekmeler, küçük düğmeler, kopan bağlantıyı kendisi yenileme (1.50.3/226).** Kullanıcı: «VPN'i kaç kişi çalıştırıyor sayısını ana ekrana ekle; ana ekranda ID - kullanıcı ismi gözüksün; Premium / Free / Auto geçişini Sunucular ve Premium aljaklar kısmında da yap, düğmeleri küçült; bir yolunu biliyorsan sunucular daha hızlı, daha kesintisiz çalışsın».

*Ana ekran:* üstte her kullanıcıda (sahip dahil) «TM-… - isim»: ID'ye basınca kopyalanır, isme basınca profil. Rozet sırasında ID'nin eski yerinde «● 1 248 / VPN-de» = SADECE VPN'i açık telefonlar (`INFO.online`, «VPN barlagy» ile aynı sayı); basınca o sayfa açılır, 0 ise görünmez. Aşağıdaki Global chat sayısı (içeridekiler) aynı kaldı. Rozetteki @etiket kalktı (profilde var).
Premium / Auto / Free + PUBG sırası 42 → 36 piksel (dokunma alanı küçülmedi).
*Kayan sekme:* Serwerler (Free yeşil, Premium altın, PUBG karışık) ve Premium aljaklar (üst sekmeler + hepdelik / aýlyk): `.n-sg.sl > .n-th`, yeri `pages.js` → `slide()`. İlk açılışta kaymaz, parıltı geçişte bir kez.
*Kesintisizlik (`Health.kt` → `Keep`, `Svc.kt` → `again`):*
- Programda telefonun internet değiştirmesini (Wi-Fi ↔ mobil) izleyen hiçbir şey yoktu. Şimdi izleniyor: 1,5 sn sonra sunucu cevap veriyor mu bakılır; vermiyorsa AYNI sunucuya yeniden bağlanılır (süre, seçim, ekran değişmez). Değişmeden sonraki 30 sn sunucu kırmızı / n/a sayılmaz.
- Sunucu susunca (iki adres cevapsız + veri gelmiyor, telefonun kendi interneti çalışıyor) kırmızı olmadan önce aynı sunucuya bir kez yeniden bağlanır, 2 dakikada en çok bir kez. Başka sunucuya geçme eskisi gibi kapalı (sahibin kararı).
- Hysteria: Xray'de «canlı tut» kapalıydı, 30 sn sessizlikte bağlantı kapanıyordu; `finalmask.quicParams.keepAlivePeriod` = 10 sn. Gerçek Hysteria + Xray ile ölçüldü (40 sn sessizlik): ayarsız istemci 30. saniyede koptu ve yeniden bağlandı, ayarlı kopmadı. Kazanç küçük: VPN açıkken programın 15 sn'lik kontrolü bağlantıyı çoğu zaman zaten canlı tutuyordu.
- Bunlar kopmayı azaltmak içindir; sunucunun hızını (KB/s) artırmaz.
- Yapılmayanlar (kanıt yok): tampon / hız zorlaması, saate göre sunucu değiştirme, TCP zaman aşımı ayarı.
*Bot:* `rv` haberi → `/kirmizi`'de «Kopan bağlantıyı aynı sunucuya kendisi yeniledi: … kurtulan x/y», `/loglar`'da bölüm. AI kuralı `APP_V150_RULE`.
*Test:* `tools/test_ui_1503.js` (yeni), `test_ui_14810.js` 4927 ✅ / 0 ❌, `KeepRuleTest`, `CfgTest.hysteriaKeepAlive`, 20 rütbe × 3 dil rozet sığma ölçümü. *Doğrulanmayan:* internet değişince yeniden bağlanma gerçek telefonda denenmedi — sonucu `/kirmizi` gösterecek.

**182.** 25.12.2026 — **Öncelik Hysteria: bot daha çok Hysteria kodu buluyor, program çalışan Hysteria'ya ms'e bakmadan bağlanıyor (1.50.2/225).** Kullanıcı: «Bana daha fazla hysteria kodu bulmasını sağla, öncelik hysteria olsun; bundan sonra çalışan hysteria kodu varsa en düşük ms'liyi boş verip hysteria'ya bağlansın, Türkmenistan'da en iyi çalışanlar onlar, buna fazla odaklanılsın».

*Varsayım:* otomatik bağlanma (Premium / Auto / Free). Elle seçilen sunucu ve PUBG düğmesi (kendi ms / oyun süresi kuralı) değişmedi.

*Bulgu:* 18 açık listede 850 kadar Hysteria kodu, 290 ayrı adres vardı; asıl kayıp kaynak azlığı değil, botun gördüğünü kaybetmesiydi:
- Öğrenilmiş puan Hysteria'yı sıranın sonuna atabiliyordu (×3 yetmiyordu) → artık ayrı basamak: kuyruk, telefon denemesi, havuz taşması, listeye giriş ve liste sırasında Hysteria hep önde.
- Tek telefonun n/a'sı kodu kalıcı siliyordu; kontrol kodları TCP olduğu için bu UDP hakkında bir şey söylemiyor → Hysteria için 2 telefon gerekir, kalıcı yasak yok (telefonda çalışmayan 3 gün, VPS'te çalışmayan 12 saat bekler; önceki yasaklılar bir kez daha denenir).
- `allow_insecure` yazımı tanınmıyordu (28 kod); işaretsiz ama kendinden imzalı sunuculara parmak izi sorulmuyordu; port aralıklı / portsuz linkler ve obfs parolasında «@» olanlar atılıyordu; aynı portta VLESS varsa Hysteria düşüyordu; Xray JSON'dan obfs / parmak izi / insecure alınmıyordu. Hepsi düzeldi (`hy_norm`, `hy_ins`, `hy_link`).
- VPS'ten son 1 günde hiçbir Hysteria açılmadıysa (UDP kapalı / eski Xray) kodlar «ölü» sayılmıyor: parmak izi gerekmeyenler doğrudan telefonda denenir (en çok 100, `vx`), diğerleri sırada bekler.
- «Yeni kod yok» diye kapatılan GitHub dosyalarından Hysteria verenler kapanmıyor; kapatılmışlar bir kez yeniden okunur.
*Yeni kaynak:* Clash / Mihomo (YAML), sing-box ve Hysteria'nın kendi ayar dosyası okunuyor (`hy_extract`); GitHub'da her turda bir Hysteria araması + bilinen 13 depodan ikisi; sadece Hysteria veren bir liste (`HUNT_AGG` 16); adında hysteria / hy2 geçen ~350 Telegram kanal adı (turda 25); Hysteria paylaşan kanal 20 dakikada bir okunur. Listeye giriş ms sınırı Hysteria için 4000 (diğerleri 2500).
*Eski sürümler:* APK beklemeden Free'de Hysteria'ya yönlendirilir: `#tvtop` (`app_hy_top`) — son 20 dk'da en az 3 telefonda ve ≥%25 çalışan en çok 8 Hysteria, yanında en çok kullanılan başka kodlar (toplam 10, başkası en az 2 — az Hysteria olunca herkes ona yığılmasın); %12'nin altına inince çıkar (liste titremesin).
*Program (`Svc.kt`, `hyFirst`):* bu telefonda son 2 dakikada ms veren Hysteria varsa beklemeden ona (en iyi 3'ünden rastgele, herkes tek sunucuya yığılmasın); yoksa 6 Hysteria + 4 başka sunucu birlikte denenir, başka sunucu önce cevap verse de Hysteria'ya 1,5 sn beklenir. «Çalışıyor» sadece telefonun kendi ölçümü — ortalama ms yetmez (bazı hatlarda UDP kapalı, ölü sunucuya bağlanıp kalırdı). 5 Hysteria üst üste n/a ise, ya da denemede başka sunucu cevap verip hiçbir Hysteria vermediyse (5 dakika, o ağda), Hysteria'ya beklenmez. Bağlandıktan 2 dakika içinde kapatılan Hysteria 10 dakika seçilmez («öçürip täzeden birikdiriň» yine başka sunucu verir). Son 3 sunucu kuralı Hysteria'nın içinde geçerli. Ölçüm sırası: bu telefonda işlediği bilinenler → en umutlu 8 Hysteria → diğerleri.
*Teşhis:* `/hysteria` — görülen → VPS'te çalışan → telefonda onaylı → listede, Hysteria'nın ms verme oranı diğer kodlarla yan yana; `/olcum`'da «🚀 Hysteria» bağlanma yolu. AI kuralı eklendi.

*Test:* yeni `test_hy_av_bot.py` 44 ✅ / 0 ❌, `HyFirstTest` (14), `test_hysteria_bot.py` gerçek Hysteria sunucusuyla 56 ✅ / 0 ❌, diğer bütün bot testleri ve uygulama birim testleri geçti.
*Bilinen sonuç:* çalışan tek Hysteria varsa, 2 dakikadan uzun kullanıp kapatan kişi tekrar açınca yine ona bağlanır.
*Ölçülemeyen:* buradan UDP ve GitHub araması kapalı → depoların kaçının gerçekten Hysteria verdiği ve kaç kodun TM telefonlarında çalıştığı ancak canlıda, `/hysteria`'da görünür. Premium sekmesi avlanan (Free) Hysteria'ları görmez: orada abonelik, kendi VPS'imiz ve iki kanalın kodları var.

**181.** 25.12.2026 — **«Insecure» Hysteria kodları düzeltiliyor (bot) + chatta profildeki çerçevelerin aynısı (1.50.1).** Kullanıcı: «Evet, insecure Hysteria kodlarını düzeltip listeye ekle», «neden büyük profillerin çerçevesi ile küçüklerinki farkli ayni yap».

*Hysteria — sorun:* hazır listelerdeki Hysteria kodlarının çoğu «insecure» (sertifika kendinden imzalı). 18 açık listede 297 adres vardı: 193'ü insecure, 190'ında parmak izi yok. Programdaki Xray parmak izi olmadan bağlanmıyor, bu kodlar boşa gidiyordu.
- Xray yanlış parmak izinde sunucununkini kayda yazmıyor (debug ile bakıldı) → ayrı araç gerekti: `aioquic`. Bot bunu kendi klasörüne bir kez indirir (`hy_lib`, sisteme dokunmaz), ayrı kısa bir işlemde çalıştırır (en çok 45 MB, iş bitince boşalır).
- `hy_learn`: sunucuya bağlanır (düz + salamander), sertifikanın SHA-256'sını alır; `hy_get`: koda `pinSHA256` ekler, `insecure`'ü çıkarır. Hafıza `…_hy.json`, adres + sni + obfs parolası başına: parmak izi / «-» (sertifika gerçek, gerek yok) / boş (cevap yok). Cevapsız 6 saat, alınmış 12 saat sonra tekrar bakılır; alınmış parmak izi hatayla silinmez.
- Kod avı: önceden «çalışmıyor» diye yasaklanan insecure adresler bir kez daha denenir, sırada ×3 öne alınır. Kanal ve Premium abonelik kodları da: `app_sync` ağa çıkmaz, not alır; `app_ru_loop` parmak izini fonda alır, sonra liste yenilenir.
- `/hysteria` «Link ekle»: insecure link artık kabul — parmak izini bot alır; sunucu cevap vermezse sebebi yazar. `/hysteria` ve «Kod avı»nda sayılar: denenen → düzeltilen → VPS'te çalışan → telefonlarda onaylı. `/loglar` dosyasına `/hysteria` da girdi.
- Yayındaki sürümler de yararlanır (`pinSHA256` ve Hysteria ilk sürümden beri okunuyor, Xray çekirdeği aynı) — bu kısım için APK gerekmez.

*Test:* `test_hysteria_bot.py` 54 ✅ / 0 ❌ — gerçek Hysteria sunucusu + programın Xray'i (26.3.27): insecure kod önce bağlanmıyor, düzeltilince bağlanıyor (düz ve salamander); yanlış obfs parolası, sertifika değişmesi, kütüphanenin inmemesi de var. 200 ölü sunucu 32 sn. Botun düzelttiği link uygulamanın kendi ayarından (`Cfg.full`) geçirilip denendi: bağlandı (HTTP 200), parmak izsiz hali bağlanmadı (503). Gerçek `pip` indirmesi 4 sn; VPS'te olmazsa `/hysteria` elle kurma komutunu gösterir. Bütün bot testleri geçti.
*Ölçülemeyen:* buradan dışarı QUIC (UDP) kapalı → açık listelerdeki sunuculardan kaçının düzeleceği bilinmiyor; sayı canlıda `/hysteria`'da görünecek. Hysteria'nın TM'de ne kadar açık olduğu da ancak telefon ölçümünden belli olur.

*Çerçeveler:* chat için ayrı, sade bir çizim (`s*.svg`) vardı; 34 piksel için yapılmıştı. Artık her yerde aynı çizim; `s*.svg` ve `cerceve.js`'teki sade çizimler silindi.
- İlk denemede chat büyük SVG'yi doğrudan kullanıyordu. Ölçüm (6 kat yavaşlatılmış işlemci, 194 px): ağır çerçevede bir çizim 20–31 ms, SVG her görünüşte yeniden çiziliyor. Bu yüzden `cerceve.js` aynı SVG'den hazır resim de üretiyor (`c<k>.webp`, 21 resim, 327 KB): tekrar çizim 0,1 ms (eski sade SVG 8,8 ms, büyük SVG 8,7 ms).
- 20 rütbe + sahip chat boyunda 1× / 2× ekranda, chat (kullanıcı + sahip), rütbe penceresi ve profil görüntüleri kontrol edildi: aynı, net, yılbaşı şapkası yerinde.

**180.** 25.12.2026 — **Kullanıcının uzun listesi: kodla çizilmiş çerçeveler, sahip profili, Premium'a yeni özellikler, köprü düğmesi, toplu Premium uzatma, «0 sunucu», PUBG ölçümü, Hysteria — bot + 1.50.0/223 (test).**
*Susturma:* susturulan Premium kullanıcının VPN'i çalışır (süresi biten Premium'da eski kural). Sesi sahip / admin açınca kişiye bildirim gider (`until:0, by:"o"|"a"` → ekranda yazı, arka planda sistem bildirimi `Svc.notifyUnmute`).
*Ekran:* üstten gelen bildirim artık yazı alanını ve sunucu / chat şeridini kapatmıyor. «Hiç zat açylmaýarmy?» kartı büyük, 7 sn, ✕ ile kapanır. «VPN barlagy» sağ taraftaki kalkan düğmesine taşındı; üstteki ad / fotoğraf profili açar.
*Bağlanma:* arka plana atınca bağlanma sürüyor (servis kendi başına bağlanıyor). Free: `FREE_WAIT` 12 → 6 sn, toplam hedef 5–10 sn (gerçek süre telefonlardan `/olcum` ile doğrulanacak).
*Silme:* silinen mesaj, sunucudan «herkesten silindi» gelene kadar solgun «pozulýar…» diye durur; gelmezse geri gelir ve haber verilir.
*Çerçeveler:* fotoğraf çerçeveler (webp) kaldırıldı, hepsi kodla çizilen SVG (`tools/cerceve.js` → `ui/img/fr/`): 20 derece × normal / küçük + sahip. Fotoğraf = çerçevenin 100/190'ı, boşluk yok. Noel şapkası çerçeveye göre oturur.
*Sahip görünümü:* rütbe yerine mavi tik («Tassyklanan hasap»), safir–altın profil, dönen halka ve ışınlar (chat satırında ve zayıf telefonda `html.lite` hareket yok), kendine ait balon ve yazı stili. OWNER / PREMIUM nişanları yenilendi.
*Profil:* en üstte sürüm ve «Häzir onlaýn / Soňky gezek …», herkese görünür. Son giriş sadece o profil açılınca sorulur (`lvs`), liste dosyasına yazılmaz; sadece kişinin kendi yaptığı isteklerden sayılır (arka plan ölçümü sayılmaz).
*Premium'a yeni:* chatte 8 isim / balon rengi (`pst`), «Profilime kim seretdi» (son 7 gün; adları sadece Premium görür, diğerleri sayıyı). `ui/perks.js`.
*Toplu uzatma:* botta «⏫ Premium uzat» ve programın admin panelinde: haftalık / aylık ayrı, hazır gün düğmeleri + elle sayı, önizleme + onay; sadece süresi devam eden ve satıcıdan alanlar; ayrı defterde, satış sayısına karışmaz.
*Köprü:* botta «🌉 Köprüler»: ekle / sil / öne al, durumu; limiti dolan (429 / 402 / 509) köprüden hemen sonrakine geçer, açılınca döner.
*«0 sunucu»:* (1) kanıtlı hata: program arka planda başlayınca şifre çözücü (`sec.c`) Context gelmeden çağrılırsa bütün oturum bozuk kalıyordu — düzeltildi (bu hata yeni sürümde vardı, eski telefonlardaki asıl sebep olduğu kanıtlı DEĞİL). (2) Zayıf yerler kapatıldı: Keystore bozuk telefonda yedek anahtar (`Box`), eski Android'e güncel kök sertifikalar (`net.xml`, `roots.pem`), ikinci liste kaynağı GitLab (`seed.txt`), `dc.js` eski WebView'de de açılır.
(3) Artık liste gelmezse ekranda sebep kodu olan kart + «Gaýtala»; botta `/sifir` (telefon modeli, Android, sebep). Gerçek sebep yeni sürümden gelen kodlarla görülecek.
*PUBG:* «VPN barlagy»nda PUBG satırı: telefon → VPN → Frankfurt UDP gidiş-dönüş (ms, kayıp, oyun geçiyor mu); sunucu oyunu geçirmiyorsa «PUBG serwerine geç». PUBG'nin kendi Avrupa sunucusunun adresi açık değil — ölçülen Frankfurt'taki AWS / Cloudflare noktası (yaklaşık değer); GameLift noktasının cevap biçimi belgede yok, buradan denenemedi (UDP kapalı), cevap vermezse STUN'a geçer.
Oyun süresi: `Play.kt` iki yönlü düzenli küçük UDP akışından oynama süresini sayar (hangi oyun olduğunu bilmez, içeriğe bakmaz), bot `plt` defterinde 7 gün tutar; ≥2 oyuncunun ortalama ≥18 dk kaldığı sunucu PUBG listesinde ilk sırada, ≥3 kişinin hemen bıraktığı arkaya. Puan kişi başı ortalama — kalabalık sunucu sırf kalabalık diye öne geçmez. `/pubgms`'de «⏱ N dk (M oyuncu)».
*Hysteria:* kullanıcının kurulum komutu `tools/hysteria_kur.sh` oldu (tek satır). Botta `/hysteria` ve «🚀 Hysteria»: linki yapıştır → Premium listesine girer, düğmeyle Free'ye geçer / silinir, telefonlardaki ms görünür. «insecure» linki kabul edilmez (parmak izi olan ilk link gerekir). Başkalarının kodları Hysteria'ya çevrilemez (o sunucuların içine girmek gerekir).
Uçtan uca denendi: kullanıcının orijinal komutu ve depodaki dosya burada çalıştırıldı (systemd / apt / iptables taklit), ikisi aynı biçimde link verdi; orijinal komutun linki uygulamanın kendi ayarıyla (`Cfg.full`) ve uygulamadaki Xray sürümüyle (26.3.27) gerçek Hysteria sunucusuna bağlandı, HTTP ve UDP geçti; yanlış parmak izi ve insecure bağlanmadı. Türkmenistan'dan denenmedi (yeni VPS'in IP'sine bağlı). Bu sırada bulundu: 26'dan eski Xray Hysteria'yı hiç bilmiyor — baza VPS'te eskiyse kod avı bütün hy2 kodlarını «ölü» sayıyordu; bot artık sadece bu kodlar için aynı sürümü kendi klasörüne indirir (`xray_hy`, SHA-256 kontrollü).
*AI:* `APP_V150_RULE` (sadece 1.50.0+ yayınlanınca ya da soranın sürümü öyleyse): yukarıdakilerin hepsi + «0 serwer» kodlarına göre ne yapılacağı.
Testler (0 hata): yeni `test_hysteria_bot` 26, `test_kopri_bot` 27, `test_pext_bot` 25, `test_profil_bot` 23, `test_profil_ui` 34, `test_ui_150` 21, `PlayTest`; bütün bot testleri, ekran testleri (4 925 + 49 + 23 + 15 + Dünya 22), Android testleri; eski tarayıcı Chromium 59 / 61 / 66.
Canlıda doğrulanacak: Free bağlanma süresi, PUBG satırının gerçek telefondaki ms'i, `/sifir` sebepleri, oyun süresi sıralaması.

**179.** 25.12.2026 — **Bütün loglar incelendi: kod seçimi, Mergen'in boş sözleri, donma, bütün loglar tek dosyada — bot + 1.49.6/222.**
Kullanıcı `/natest` çıktısı ve 10 ekran görüntüsü gönderdi; 4 istek: loglardan yeni çözüm (engelleme saatleri «belki işine yarar, ama tam o saatte olur diyemem»), Mergen «oyun oynayacağım, ID at, özelden yaz» diye söz vermesin, logların gösterdiği hatalar, bütün logları tek txt gönderen düğme.
*Loglardan çıkanlar:* `/natest`: 3 günde 4 598 telefon, 157'si TM dışında; 159 koddan 153'ü çoğu telefonda ms veriyor, kalan 6'sını tek bir telefon listede tutuyordu. `/zayif`: 48 zayıf telefonun 13'ünde «0 kod» ölçüm hatasıydı (yeni kod deneyen telefonun çoğu ölü deneme kodları da sayılıyordu).
`/omur` (~41 saat): ortanca ömür 1,2 saat; saatlik ölme ihtimali ilk saatte ~%34, 1–3 saatte ~%15, 3–6 saatte ~%8, 6–24 saatte %2–3, 24 saatten sonra çok az. Günün saatine göre (yaşayan kod sayısına bölününce) sadece 21–24 yüksek, o da iki akşam — tıkanıklık da olabilir. `/kirmizi`: 169 bağlanmada 10 kırmızı, 9'u ilk 1–3 dakikada. `/yer`: RAM 736 MB, takılma yok.
*Kod seçimi (bot; eski programlarda da geçerli, yeni APK gerekmez):* saat ezberlenmiyor, o anki duruma bakılıyor. (1) `app_cut`: sağlam (kendi listesinin yarısı çalışan) en az 4 telefon üst üste n/a derse kod «Awtomatik»in önünden ve ortalama ms'ten hemen çıkar (önce 10–20 dk), ms gelince geri döner. (2) `life_rank`: uzun yaşayan kod önde (24+ / 6+ / 1+ saat).
(3) `hunt_back`: kanıtlı hata — yeni kod tek telefonun n/a'sıyla kalıcı atılıyordu, başka telefonlar ms verse de geri gelmiyordu; şimdi 20 dakikada ≥2 telefon ve ölçenlerin ≥2/3'ü ms verirse döner. (4) `app_weak` telefonu yalnız listedeki kodlarla değerlendirir. (5) `app_cm_bad`: 20 telefonda az ölçülen ama beklenenden çok kötü kod da gizlenir.
Saate göre ölümler `/omur`'da kayıtta (yaş ve TM saati); birkaç hafta sonra kesinleşirse kullanılabilir. Hepsini kapatmak: `/omur eski`, geri: `/omur yeni`.
*Mergen:* `gai_vow` son süzgeç (API, hazır ve öğrenilmiş cevaplar): oyun sözü / 1vs1 / ID isteme / özelden yazdırma sohbete çıkmaz, yerine kısa ret; çağrı ona yazılmamışsa susar. Böyle cevaplar öğrenilmez, eskiler kullanılmaz.
*Hatalar:* `/olcum` (`/donma`, `/sowgatlar`) uzun mesajı HTML etiketinin ortasından kesiyordu — `html_cut`.
*Bütün loglar:* bot ana menüsünde «🧾 Loglar (txt)» ve `/loglar`: bütün teşhis komutları + ham defterler + servis günlükleri tek txt. API anahtarı, şifre / token, VPN kodu, abonelik adresi, açar ve e-posta silinir (`log_secrets`, `log_scrub`); sunucu adresleri ve takma adlar kalır — dosya herkese açık yere konmaz. Teşhis defterleri artık diskte (`diag.json`) — bot yeniden başlayınca kaybolmaz.
*Donma (1.49.6):* bir telefonda programa dönünce 23 sn takılma: arkada biriken 26 olay (18'i profil fotoğrafı) birden işleniyordu; her fotoğrafta kayıtlı 80 fotoğrafın hepsi yeniden diske yazılıyordu. Şimdi her fotoğraf kendi anahtarında (`tv.ph.<telefon>`, en çok 200; eski büyükler 128 noktaya küçülür, sınır küçülmüş boyla sayılır — ilk hâlinde güncellemede 80 fotoğraftan 25'i kalıyordu, düzeltildi), birikenlerden sadece sonuncusu (`Msg.squeeze` + `drain`), bir seferde en çok ~40 ms.
6 kat yavaş işlemcide en uzun takılma: ana ekran 393 → 86 ms, sohbet 530 → 87 ms, büyük fotoğraflarla 2 857–4 457 → 96–131 ms. Güncellemeden sonraki ilk açılış (80 büyük fotoğraf küçülür) bir kez ~0,3 sn uzun (6 kat yavaş işlemcide), sonrakiler aynı. O telefonda sebebin tam bu olduğu kanıtlı değil — `/donma` satırında artık her olayın süresi (`ph18:850`) ve çizim süresi (`r120`) var, tekrar olursa sebep görünür.
Testler: yeni `tools/test_soz_bot.py` 139, `tools/test_loglar_bot.py` 53, `tools/test_ui_1496.js` 23, `SqueezeTest`; bütün bot testleri, ekran testleri (4 925 + 49 + 22 + 15) ve 163 Android testi 0 hata. Canlıda doğrulanacak: `/loglar` çıktısı (yeni kurallar kaç kez iş yaptı), akşam 21–24'te ms payı.

**178.** 25.12.2026 — **İçeridekilerin sayısı uygulama yeniden açılınca düşüyordu (300 → 80) — 1.49.5/221 + bot.**
Sebep (koddan): `Main.onCreate` → `Sub.load` telefonda kayıtlı liste dosyasındaki `#tvin` / `#tvon`'u (saatler öncesinin sayısı olabilir) canlı sayının üstüne yazıyordu; canlı sayı en çok dakikada bir ve chat okumasından sonra soruluyordu.
Düzeltme: sayı sadece canlı kanaldan (`Msg.onlineNow`); son canlı sayı 10 dk saklanır, açılınca hemen gösterilir ve yenisi ayrı iş parçacığında derhal sorulur; 10 dk'dan eskiyse yenisi gelene kadar sayı gösterilmez.
Bot: `in_app` artık dosyada da (`in_app.json`) — bot yeniden başlayınca sayı 5–10 dk düşük kalmaz. Eski uygulamalar için `#tvon` / `#tvin` listede duruyor. Testler: `OnlineTest`, `test_owner_bot.py`.

**177.** 25.12.2026 — **Önemli bildirimlerde «Mail ile Türkmen VPN linki» yok (kullanıcı isteği; sadece bot).** `OWN_SKIP`: programdaki listeye düşmez, telefon çalmaz, eskiler de gizlenir. Telegram bildirimi duruyor; Gmail hataları listede kalır. Test `test_owner_bot.py`.

**176.** 25.12.2026 — **Sahte davetleri geri alma düğmesi + ban uyarısı (sadece bot; kullanıcı onayladı).**
Kullanıcının gönderdiği `/davetler <kod>` çıktısı incelendi: 25 davet iki kısa aralıkta (7 dk'da 15, 5 dk'da 10), hepsi aynı model, <1 saat, VPN 0 gün → sahte.
`/davetler`, `/davetler TM-kod` ve «Şüpheli davet» bildirimlerinde 🧹 düğme: önce ne gideceğini gösterir (davet, puan, dereje, gün), «Geri al ve uyar» ile uygular.
Sahte (`app_ref_fakes`, hepsi birden): 24 saatten eski + 1 saatten az kalmış + VPN hiç açmamış + davet edenle aynı model / cihaz; en az 3 tane. `app_ref_void`: davet `ref_void`'a taşınır (o telefon kodu yeniden kullanamaz), puan −50'şer, davet açarından kullanılmamış sahte günler;
gerçek davet günleri ve Premium'a dokunulmaz (sahte puanla alınmış eski dereje hediyesi Premium günü geri alınmaz). Uyarı kişinin dilinde özel mesajla (olmazsa destek sohbeti). Otomatik ban YOK: uyarılan kişi ≥3 yeni sahte davet yaparsa şüphe puanına bakmadan «🚨 Uyarıldığı halde tekrar yaptı» bildirimi gelir.
Not: VPN günü sayacı 21.11.2026'da eklendi — daha eski davetlerde «VPN 0 gün» kanıt değil, orada fiilen üç şart var. Uyarının gerçek telefona gidişi canlıda henüz denenmedi. Test: `test_davet_bot.py`.

**175.** 25.12.2026 — **Günlük hediye açığı: telefonun tarihini ileri alarak 7 günü 1–2 saatte doldurmak (sadece bot).**
Bir kullanıcı bildirdi, koddan doğrulandı: 7 günlük sayaç telefonda, telefonun tarihiyle sayılıyordu; bot sadece «önceki hediyeden 6 gün geçti mi» diye bakıyordu → ilk hediye (2 günlük açar) birkaç dakikada, sonrakiler 6 günde bir her gün girmeden alınabiliyordu.
Puan / dereje etkilenmiyor: işjeň gün (+10 bal) zaten botun tarihiyle, günde bir.
Düzeltme (`app_gift_early`, `app_day_mask`): bot her telefonun son 14 günde hangi gün göründüğünü kendi tarihiyle tutar (`dm`); hediye için son 7 günde ≥5 ayrı gün görülmüş olmalı (2 gün internetsiz kalan mağdur olmaz).
İlk hafta gün kaydı dolmadığı için eski kullanıcıda toplam işjeň gün sayılır. Reddedilen, bütün sürümlerin anladığı «24 saat sonra tekrar bas» cevabını alır; sebep `/sowgatlar`da 🕒. APK gerekmez. AI kuralına eklendi. Test `test_liste_bot.py` 67 (9 yeni).
Ayrıca soru: `/davetler`deki «aynı model» = davet edenin telefon modeliyle aynı (APK sürümü değil). Açık öneri: sahte davetlerin verdiği gün / puanı geri alan düğme — kullanıcı onayı bekleniyor.

**174.** 24.12.2026 — **Mergen kendi cevaplarını kontrol edip düzeltiyor, yıldız sorusu kalktı, önemli bildirimlerde susturulanlar + düğmeler (1.49.4 + bot).**
Kullanıcı üç şey istedi: AI her gün kendini düzeltsin (model değişince sıfırdan başlamasın; «API'siz AI yazılanları kaydediyor mu?»), yıldızlı oylama bildirimi kalksın, önemli bildirimlerde susturulan kişi + mesajı + düğmeler olsun.
**Bulgu (koddan):** kayıt vardı ama API'siz mod kayıtlara çok az bakıyordu (önce hazır cevaplar, sadece Mergen'e yazılan ve bağlamsız soru); cevapların doğruluğunu kimse kontrol etmiyordu; dosya yazma hatası sessizdi. Bot yeniden başlayınca son konuşma unutuluyordu.
VPS'teki gerçek dosya görülmedi — `/mergen ogren` artık kayıt sayısını, son 24 saati, dosya boyunu ve hatayı gösterir.
(1) **Kendini düzeltme** (`glrn_review_job`, eski `glrn_vary_*` yerine): API açıkken en sık 10 dakikada bir, en çok 20 yeni soru–cevap kuralların tamamıyla kontrol edilir → doğru / düzeltilmiş cevap / kullanılmaz + kısa dersler (`ai_lessons`, en çok 40; link, sayı, küfür içeren ders alınmaz).
Kişinin ve sahibin (👑) cevaptan sonraki sözü de kayda eklenir; sahibin düzeltmesi en önemlisi. API'siz bilinemeyen soru (`miss`) sıraya alınır, API açılınca cevabı öğrenilir. Dersler ve benzer kontrol edilmiş cevaplar her modele gider (model değişince kaybolmaz).
API'siz: kontrol edilmiş cevap, 0.8 benzerlikte Mergen'e doğrudan yazılmayan soruda da ve genel «Mende isleya…» cevabının önünde kullanılır (kontrol edilmemişte eşik 0.65, eskisi gibi). Bot açılınca son 40 dakikanın konuşması okunur. Bozuk dosya üstüne yazılmaz, `.bozuk…` adıyla saklanır.
Günde bir sessiz rapor; `/mergen ders` (liste / sil).
(2) **Yıldız kartı** ana ekrandan tamamen kaldırıldı («Baha ber» sayfası menüde duruyor).
(3) **Önemli bildirimler:** susturulan kişi, sebep, kim susturdu, yazdığı, fotoğrafta AI'nın gördüğü, kalan süre; düğmeler: profil, fotoğraf, susturmayı kaldır, +6 sa, +1 gün, tamamen banla / banı kaldır. Diğer bildirimlerde: Premium ver / al, AI'ı API'siz yap / API'yi aç, profil, ban. Süzgeç: hepsi / susturulanlar / diğerleri. Tam ban önce sorar.
Profilde (sahip, tam admin, chat admin) sebep + son yazdığı (`minfo`); satıcı ve sıradan kullanıcı görmez. Cevaplar hafif (`lt`), 170 KB'lık panel gönderilmez.
Bulunup düzeltilen: AI kontrolü sürerken sahibin kaldırdığı susturma geri geliyordu (`app_gmod_after`); spam susturması günlüğe yazılmıyordu.
Son kontrolde kapatılan: sıradan kullanıcı «👑 EÝESI» yazıp sahip gibi AI'a ders veremez; kendini kontrol sırasında limit dolarsa sohbetin modeli işaretlenmez, 1 saat ara verilir. Susturmalar telefonu çaldırmaz (liste açılınca yenilenir).
Testler 0 hata: yeni `tools/test_owren_bot.py` 38, owner 57, mergen 132, ai 49, admin 27, liste 58, gchat 45, davet 19, nabad 9, cevap 10, kodawy 32, pubg 37, ui_1493 49, ui_14810 4925, ui_14811 15, dunya 22. Gerçek AI ve gerçek telefonda denenmedi (cevapların kalitesi modele bağlı).

**173.** 24.12.2026 — **AI fotoğraf susturması (6 sa), içeridekilerin sayısı + ana ekranda akan chat, @ad, «Ýaz» hemen, sahibin bildirim düğmesi, şüpheli davet uyarısı (1.49.3 + bot).**
Kullanıcı (2 chat ekran görüntüsüyle) altı şey istedi.
(1) **Fotoğraf:** `app_gpic_*` — Global chat'e konan her yeni fotoğraf (yanıt olarak konan ve 5. fotoğraf da) Mergen cevap vermeden önce kısa AI kontrolünden geçer: `ok / gross / mock / person`.
Uygunsuz ya da alaycı → silinir + 6 saat (`GM_MUTE_PIC`, anahtar `pic`, `/aiban`da görünür ve kaldırılır). Alay belirtisi olmayan sıradan kişi fotoğrafı → silinir + uyarı, 7 gün içinde tekrarında 6 saat
(varsayım: AI fotoğraftakinin kim olduğunu bilemez, kendi fotoğrafı da olabilir). Yönetici / satıcı / hikâye muaf; şüphede `ok`; AI görmediyse ceza yok; **API'siz modda kontrol yok**. Mergen artık kişi fotoğrafını övmez.
Kurallar resmi ve metni yenilendi (`GCHAT_RULES_V` 5 → bot kendisi yeniden sabitler).
(2) **Sayı:** eski sayı yalnız VPN'i açık olanlardı ve VPN kapalı telefonun işareti (ntfy.sh) TM'de kapalı olduğu için hiç gelmiyordu. 1.49.3 ekran açıkken 4 dakikada bir `k:"on"` işaretini doğrudan habar sunucusuna (köprü) yollar; bot sadece
bellekte tutar (`app_in_mark`, `app_in_count`: içeridekiler ∪ VPN açıklar, çift sayılmasın diye alt sınır). Yeni alan `in` / `#tvin`; `on` / `#tvon` VPN sayısı olarak kaldı («VPN barlagy» gerçek kalsın). Sayı ana ekranda Global chat yerinde, altında son iki mesaj
akar (yeni mesajda bir kez kayar), sohbet ana ekranda 20 sn'de bir okunur (önce 30; daha sık yapılmadı — habar sunucusu tek çekirdek).
(3) Chat'te ada uzun basınca `@ad` yazı alanına gelir (boşluklu adda @etiketi; bildirim cihaz kimliğiyle gider: `gmen.md`). (4) «Ýaz» profil yüklenirken de görünür; profil iki parça gelir (`Chat.prof`), internet hatası «mektup alamaz» sayılmaz.
(5) **Şüpheli davet:** `app_ref_alert` 30 dakikada bir; puan ≥50 ya da 24 saatte ≥8 yeni kişi; aynı kişi için +3 davette yeniden; ilk çalışmada tek özet. Telegram + uygulama.
(6) **Sahip düğmesi:** ana ekranda kalkan (menüde «Möhüm bildirişler»), `own_ntf` son 60 bildirim: `notify_founders`ın sesli olanları + AI limiti, kod paylaşımı, fotoğraf susturması. İçerik yalnız admin anahtarıyla şifreli gider (`app_adm` «own», sadece rol f);
telefona giden işaret içeriksizdir. Testler: `tools/test_owner_bot.py` 41/0, `tools/test_ui_1493.js` 31/0, 14810 5737/0, 14811 15/0, diğer bot testleri 0 hata. **Gerçek telefonda ve canlı AI ile denenmedi.**

**172.** 24.12.2026 — **«Arkadaşım verileri silip kendi kodunu yazıp zamanını çoğaltıyor» incelemesi + 1.49.2 (Premium / Auto / Free geçiş efekti)**.
- **İddia:** programın verisi silinince kimlik değişmez (`Msg.dev` = ANDROID_ID'den), kendi kodu «own» ile reddedilir. Kodu yazan kişiye hiçbir şey verilmez, gün sadece kodun sahibine gider. Bot testinde 3 deneme → 0 açar. Telefonu tamamen sıfırlamak (yeni ID) → aynı cihaz izi (`hw`) → ret.
- **Bulunan 2 açık (bot; (1) tam kapanmadı — ID değişince telefon yeniden başlatılırsa açılış anı da değişir, (2) kapatıldı):** (1) root'lu telefonda ID + ekran boyutu birlikte değişirse `hw` farklı çıkıyordu → `app_same_boot`: aynı model + aynı açılış anı (±10 sn) = aynı telefon. (2) Chatte susturulan kişi (VPN de kapalı) verileri silince telefondaki yasak kayboluyordu,
  bot onaylanmış mesajı tekrar göndermiyordu → `ack` = 0 gelirse «mute» yeniden gider (10 dakikada bir). Hâlâ mümkün: başka bir gerçek telefon kullanmak; imzayı taklit eden mod.
- Free'nin bir bağlantılık süresi her yeni bağlanmada zaten baştan başlar (tasarım böyle) — veri silmek ek süre vermez.
- **Yeni komut `/davetler`** (`/davetler TM-kod`): dost koduyla gün kazananlar; çağırdıkları hemen kaybolan / VPN hiç açmayan / aynı model / aynı cihaz olanlar ⚠️ üstte. Canlı veride henüz bakılmadı.
- **Uygulama:** eski (`.mseg .mth`) kayan renk geri geldi: Premium altın, Auto yeşil-altın, Free yeşil; parıltı her geçişte bir kez, dururken animasyon 0. Renk karışırken soluk zeytin rengi görünüyordu (alttaki koyu zemin) → düğmenin altına dolu renk kondu, 24 karede bakıldı. Sunucu elle seçilince renk kaybolur (eskisi gibi).
- **Soru «online sayısı kim?»** (kod okundu): sadece VPN'i bağlı telefonlar, son 10 dakika (`app_online_now`, kalp atışında VPN işareti = 1); programı açıp bağlanmayan sayılmaz.
- Testler: davet 19/0, admin 27/0, liste 58/0, gchat 45/0, nabad 9/0, cevap 10/0, mergen 131/0, ekran 5737/0 ve 15/0, Android 157/0. Gerçek telefonda denenmedi. APK 1.49.2 (218) `apk` dalında, inen dosyanın SHA-256'sı aynı, imza aynı.

**171.** 24.12.2026 — **1.49.1: «Premium alanlar» hepdelik / aýlyk, alış ve bitiş zamanı; kapanan istekler soluk; bot takılmasının bir sebebi** (kullanıcı isteği + `/pubgms`, `/yer` çıktıları).
- **Uygulama («Premium alanlar» ve «Satuw»):** iki düğme «Hepdelik · N» / «Aýlyk · N» (yıllık, süresiz ve özel süreliler varsa üçüncü: «Beýleki»). Her satırda «Aldy: tarih · satıcı» ve «Gutarýar: tarih · galan N gün»; 24 saatten az kalan sarı. Satuw'da her kişi bir kez (en son alışı). Saat Türkmenistan saati.
- **«Ýapyldy» satırları:** 1.49.0 yeni tasarımında `.prq-done` stili kaybolmuştu. Şimdi zemin koyu, yüz gri, yazı soluk; yeşil etiket yok.
- **Rusça sekmeler** üst üste biniyordu («Купившие Premium») → sekme genişliği yazıya göre, Rusçada «Купили».
- **Bot:** panel cevabına `ts` / `d` / `exp` (`app_prem_last`: satıcıdan alınan son tarife; sonradan verilen hediye gün tarifeyi değiştirmez). «👑 Satılan Premium» de haftalık / aylık / diğer olarak bölündü: «aldığı → bittiği (kalan)», süresi geçen «bitti».
- **`/yer` (24.12):** açılıştan beri 78 takılma, en uzunu 37 sn; RAM 795 MB + 124 MB diskte. İki uzun takılma `db_lock` içinde kilit dosyasını açan satırda: `open(…, "w")` dosyayı her seferinde sıfıra kesiyor = diske yazma; disk meşgulken bot orada bekliyor. Şimdi `"a"` (kesme yok).
  Veritabanı 6 sn'de bir `json.dump` ile yazılıyordu → `json.dumps` + tek yazma (5 MB'ta 0,40 → 0,05 sn). **Açık:** «ulgam» yazan 37 / 17 / 16 sn'lik takılmaların sebebi bilinmiyor; canlıda `/yer` ile bakılacak.
- **`/pubgms` (24.12):** Free 12 (hepsi 139–201 ms, 23.12'deki 346 / 449 ms'likler çıkmış), Premium hâlâ 3.
- Testler: admin 27/0 (yeni: tarife, tarih, 900 satışta Telegram sınırı 3940 / 4096); ekran görüntüleri TM / RU / TR, 390 ve 320 genişlik, 236 kişi.

**170.** 23.12.2026 (gece) — **Bot cevap vermiyor: cevaplar yolda kayboluyormuş** (kullanıcı VPS çıktısını gönderdi; ayrıca «/pubgms'in çalıştığına emin misin»).
- **VPS çıktısı:** servis hiç durmamış (yeniden açılma 0), chat işi 23:10–23:23 arası sürüyor. Yani bot çökmemiş; **Telegram'a giden cevaplar kaybolmuş** (23:10:18 `telegram.error.TimedOut`). Cevap için sınır 5 sn'ydi (kütüphanenin varsayılanı) ve zaman aşımı sessizce yutuluyordu.
  O sırada VPS dolu: RAM 1833 / 1967 MB + 967 MB diske taşmış, bot 1,15 GB, tek çekirdekte yük 2–2,7; dökümde kod avı turu sürüyordu. Kaynak sıkışıklığının zaman aşımını doğrudan yaptığı kuvvetli ihtimal, canlıda ayrıca kanıtlanmadı.
  İkinci kayıp `/pubgms` (23:24): muhtemelen bot o sırada yeniden açılıyordu (yapıştırılan çıktıda «yeniden açıldı» satırı yok); açılırken bekleyen mesajlar atılır (`drop_pending_updates` — bilerek: yüklenen subbot.py tekrar tekrar işlenmesin).
- **`/pubgms` denetlendi:** metin boş / kısa / en uzun listede Telegram kurallarına uyuyor, 3 sn'den çabuk geliyor. Yapay veriyle komutta hata bulunmadı; canlı veriyle henüz görülmedi. Ama Telegram bir metni reddederse (`BadRequest`, `NetworkError`'un alt sınıfı) bot bunu da sessiz yutuyordu → düzeltildi.
- **Düzeltmeler (subbot.py):** (1) Telegram bekleme sınırı 5 → 20–30 sn. (2) Kurucunun komutu cevapsız kalırsa «⚠️ … cevap gönderilemedi: sebep». (3) RAM: `mallopt` (2 bölge, büyük parçalar mmap) + iş bitince `malloc_trim`; kod avı her dosyadan sadece tanınmayan
  adresleri saklar (`hunt_slim`), dosyaları tek tek okur, 5–15 dakikalık test başlamadan okunanları bırakır. (4) Sürekli dönen işler veritabanının tam kopyasını almıyor (`load_db_ro`). (5) Bot 3 sn'den uzun takılırsa zamanı, RAM'i ve hangi satırda olduğu kaydedilir: `/yer`.
- **Ölçüm (burada, aynı veriyle):** kod avı turunda en yüksek RAM 562 → 286 MB, bitince 364 → 143 MB; bütün bot + 15 000 telefonluk baza: 571 → 369 MB. Canlı VPS'teki düşüş henüz ölçülmedi (`/yer` gösterecek).
- **Kanıt:** eski ve yeni kod avı 3 tur boyunca aynı girdiyle birebir aynı durumu yazdı (kuyruk, havuz, kaynak sayıları; 1,28 MB). Yeni test `tools/test_cevap_bot.py` 10/0 (eski sürümde aynı test 8 sn'lik gecikmede cevabı kaybediyor). Diğerleri: ai 49/0, admin 22/0, mergen 131/0, liste 58/0,
  gchat 45/0, nabad 9/0, davet 10/0, pubg 37/0, kodawy 32/0.
- Açık: günlükte Firestore «Listen queries are not supported for this database» hatası birkaç dakikada bir tekrarlıyor (ayrı konu, dokunulmadı). VPS'te relay 334 MB RAM kullanıyor (incelenmedi).

**169.** 23.12.2026 (gece) — **Bot cevap vermiyor** (kullanıcı ekranı: 23:01 `/aimodel ucuz` «⏳»'de kaldı, 23:07 ikincisi «Uygun ucuz model bulunamadı», 23:09 `/pubgms` ve 23:10 iki `/start` cevapsız). **Kesin sebep henüz bilinmiyor** — VPS kaydı gerekiyor.
- Burada denendi (`main()` sahte Telegram + sahte AI sitesiyle, gerçek komutlar): aynı komutlar hem normal hem site cevap vermezken < 1 sn'de cevap aldı; tek çekirdek + 15 000 telefonluk baza + arka arkaya 240 kodluk PUBG kontrolü altında da öyle (en geç 0,7 sn).
  Olay döngüsü gecikmesi PUBG kontrolünde en çok 7 ms. Kilit sırası (baza / kod avı / liste) tarandı: ters sıra yok. `/pubgms` metni en uzun listede de doğru HTML. Yani 168'deki kod donmayı burada üretmedi; RAM bitmesi, servis çökmesi ya da canlı veriye özgü bir şey olabilir.
- **Yeni `tools/bot_teshis.sh`** (baza VPS, tek komut): servis durumu + kaç kez yeniden açıldı, RAM / CPU, RAM yetmediği için öldürme kaydı, botun o an hangi satırda beklediği (`kill -USR1` → yığın özeti), son kayıtlar; sonra botu yeniden açar. Token / anahtar / mail / kodlar gizlenir.
- **Düzeltildi:** ücretli kota doluyken (ücretsizler çalışıyor) `/aimodel ucuz` «bulunamadı» diyordu → şimdi «kotası dolu, açılınca tekrar yaz» (burada üretildi). Site cevap vermeyince arama yarım saate kadar uzayabiliyordu → `PROV_MAX_T` = 200 sn sınırı, sebep yazılıyor (`/aikey site` için de).
- Testler: `test_ai_bot` 49/0 (2 yeni), `test_admin_bot` 22/0, `test_mergen_rules` 131/0; teşhis betiği gerçek bot süreciyle ve sahte `systemctl` / `journalctl` ile denendi (canlı VPS'te değil).

**168.** 23.12.2026 — **Bot: PUBG sunucuları yeniden, AI limiti dolunca otomatik API'siz, başka siteden AI anahtarı, Premium satış sayısı butonu** (kullanıcının 4 maddelik mesajı; uygulama aynı: 1.49.0).
- **PUBG (kullanıcı: «nerdeyse hiç pubg sunucusu yok, analizi doğru yap»).** Bulunan sebepler: (1) sadece kanal kodları ve adı Rusya olan kod avı kodları PUBG olabiliyordu — listedeki ~150 Free kodun kalanı hiç
  denenmiyordu, Premium aboneliğinde yalnız adında «PUBG / gaming» yazan kodlar; (2) UDP testi 53. porta TEK DNS sorusuydu: Cloudflare Worker kodları DNS'e cevap verir ama oyunun UDP'sini geçirmez (yanlış «olur»), tek paket kaybolunca iyi kod
  «olmaz» oluyordu, VPS'in ulaşamadığı sunucu da «UDP yok» sayılıyordu. **Yeni:** listedeki BÜTÜN kodlar VPS'ten Xray ile denenir (`app_pg_check`, `pg_probe`): iki ayrı yere (Cloudflare 3478, Google 19302) 12'şer STUN paketi → geçiyor mu,
  yüzde kaçı kayboluyor; aynı bağlantıda ikinci HTTPS isteğiyle sunucu → Frankfurt farkı. Üç sonuç: geçiyor / geçmiyor / VPS ulaşamadı (bilinmiyor, 2 saat sonra yeniden). STUN yerleri susarsa hiçbir kod «geçmiyor» yazılmaz, kurucuya haber gider.
- **Seçim** (`app_pg_pick`, her listede): telefonda son 3 saatte ms veren + UDP geçen + oyundaki tahmini ms sınırın altında (≥3 telefonun Frankfurt ölçümü; yoksa telefonların ms'i + sunucu→Frankfurt farkı). Free'de en çok 12, Premium'da en çok 8
  (canlı kodların en çok 1/3'ü; normal liste boşalmaz). Gerçekten oynanan sunucu her testten üstün; 2 telefonda UDP geçmeyen çıkar, yerine sıradaki girer; `ss` kodları telefonda kanıtlanana kadar arkada (TM'de UDP kapalı olabilir). Seçilen en az 2 saat
  kalır (oyunun ortasında değişmesin). Sınırın altında 6'dan az kod kalırsa UDP'si kanıtlı en iyilerle 6'ya kadar doldurulur (en çok 500 ms) — TM telefonlarının gerçek ms dağılımı kayıtlarda yok, ms'ler yüksekse bölüm boş kalmasın;
  kurucu `/pubgms N` yazarsa sınır kesin, doldurma yok. Rusya sadece çıkışı kanıtlıysa. Ad kuralı: Free «{gerçek bayrak} · 🎮 tm», Premium «· 🎮 pv» — Premium koda «tm» yazılırsa Free'ye düşer. UDP geçirmeyen «PUBG» adlı Premium kod normal sunucu olur (en az 3 kalır).
- `/pubgms` yeniden: kaç kod → ms veren → UDP geçen → sınırı aşan, seçilenler (ms, kayıp, kanıt). `/pubgms 200` gerçek ms sınırı (varsayılan 240 = eski kuralın aynısı; eski ekran ölçümün yarısını yazıyordu), `/pubgms eski` / `yeni` kural değiştirir.
  `/pubgfree kapat` artık Free'deki bütün PUBG kodlarını normal koda çevirir (önce sadece kanal kodlarını etkiliyordu).
- Eski «ölçüm ÷ 2» şüpheli: 1.47.31'den beri telefon aynı bağlantıda ikinci isteği ölçüyor; Frankfurt `/ping` adresi HTTPS'te bağlantıyı açık tutuyor (denendi), telefonun kullandığı http'de bu ortamdan (vekil sunucu araya giriyor) doğrulanamadı. Bu yüzden sınır
  değişmedi (ham ölçüm 240 = eski 120 × 2), ekranda ham sayı yazılıyor; oyundaki ms ile karşılaştırıp `/pubgms N` ile ayarlanır.
- **AI limiti:** ana site (ücretli → ücretsiz modeller) → eklenen siteler → hepsi doluysa Mergen kendiliğinden API'siz moda geçer (o mesajlara da hazır cevap), 5→10→20→30 dk'da bir dener, açılınca geri döner; kurucuya sessiz haber. Kullanıcının `/apikapat` ayarına dokunulmaz.
- **Başka site:** `/aikey site.com ANAHTAR` — OpenAI ya da Anthropic biçimi kendisi bulunur; modeller fiyatına göre sıralanır (ortanca fiyatın üstü hiç seçilmez; önce ucuz + fotoğraf okuyan), Türkmence soru + JSON + resim testiyle seçilir. `/aikey yenile N`, `model N MODEL`, `sil N`;
  `/aimodel ucuz` ana sitede ucuz model. Gerçek ikinci site anahtarıyla denenmedi (taklit sunucularla denendi).
- **👑 Satılan Premium butonu** (kurucu ana menüsü): son bakıştan beri yeni satış, bugün / dün / 7 / 30 gün, plan ve satıcıya göre, son 20 satış. Sadece satıcı satışı (deneme, hediye, kurucu verdiği sayılmaz); kendi kaydı `psale`, eski sayılar ilk seferde `prem_log`'dan (son 300 satır).
- Testler: yeni `tools/test_pubg_bot.py` (gerçek Xray + yerel STUN / HTTP, iki Xray sürümü) 37/0, `test_ai_bot` 47/0, `test_admin_bot` 22/0, `test_mergen_rules` 131/0, `test_liste_bot` 58/0, `test_gchat_bot` 45/0, `test_nabad_bot` 9/0, `test_davet_bot` 10/0,
  `test_kodawy_bot` 32/0 (Xray 25.9; 26.11 ile testin kendi yerel sunucusu 127.0.0.1'i engelliyor — 6 sahte hata, eski kodda da aynı). Canlı VPS'te, gerçek STUN yerleriyle (bu ortamda dışarı UDP kapalı) ve gerçek telefonda PUBG oynanarak denenmedi.
- Bilinen bedel: seçilen Free kodu telefonda «oyun» sayılır — listeden elle basılınca bağlanmadan önce eski büyük test yapılır (birkaç saniye geç; «Awtomatik» etkilenmez) ve VPN kapalıyken 30 dk'da bir en çok 8 oyun koduna ~100 KB'lık kontrol gider. Bu yüzden Free'de 12 ile sınırlı.

**167.** 23.12.2026 — **1.49.0 (test APK): bütün VPN yeniden tasarlandı** (kullanıcı, işaretli Premium ekran görüntüsüyle: kırmızı kutuyu sil, sığmayanları düzelt, «Premium alanlar»da süresi
dolan görünmesin, menü düğmesi belirgin olsun, her sayfayı yeniden tasarla, bağlanınca çıkan Dünya elle dönsün, VPN kullanan sayısı + «çalışmıyor» diyene kanıt + AI o sayfaya yollasın, profil çerçeveleri düzgün).
- **Premium penceresi:** işaretli özellik kutusu silindi, fiyat / düğme / yüzler sığıyor. **Bot:** `Premium alanlar` listesi süresi dolanları atıyor (`tools/test_admin_bot.py` 10/0).
- **Menü düğmesi:** sağ üstte bakır dolgulu, kalın 3 çizgi. **Bütün sayfalar / pencereler / chat / profil / DM / rütbe / admin** ana ekranın renk ve yazı tipinde: ortak stil `ui/ui.css` (`.n-…`), çizilmiş SVG ikonlar
  (`index.html` içindeki `#i-…`), kutu içinde kutu yok; düğmelerin işi değişmedi.
- **«VPN barlagy» sayfası:** ana ekrandaki yeşil sayıya («N adam häzir VPN-de») ya da menüden. YouTube / Instagram / TikTok / Telegram bu telefonda gerçekten iki yoldan denenir (VPN'siz ve VPN ile; `Proof.kt`, `NB.proof(id)`,
  sayfa `ui/pages.js`), sitelerin gördüğü ülke, son 10 dakikada VPN'i açık telefon sayısı (kontrol edildi: bot `app_online_now` — tünelin içinden gelen «hb … 1» işaretlerindeki farklı telefonlar,
  her dakika). Sayılar uydurma değil; ölçüm `State.pings`'e yazılmaz.
- **AI / Mergen:** `APP_LIVE_RULE` (1.49.0+ telefonlara) ve API'siz `GAI_LIVE_ANS`: «işlänok» diyene bu sayfa söylenir (TM + RU). Hata bulundu ve düzeltildi: Rusça «не работает» dalı yeni cevaptan önce dönüyordu.
- **Dünya elle dönüyor (`ui/globe.js`):** dururken eski hazır resim (canvas / animasyon yok); parmak sürünce aynı yerde gerçek küre (WebGL) açılır, yol, bayrak ve Türkmenistan birlikte döner, bırakınca biraz akar, 2,6 sn durur,
  yerine döner ve her şey durur (varsayım: yerine dönsün). Küre resimle örtüşüyor (ortalama fark 3,4 / 255). Doku `img/h2/gl.webp` (404 KB; `tools/ana_ekran/py/globe_tex.py`): kaynak bulut resmindeki kesikler dolduruldu,
  kuzey kutbundaki mavi lekeye buz örtüsü. WebGL yoksa hiçbir şey değişmez; yavaş telefonda çözünürlük kendisi düşer (`lite` telefonlarda da açık, ama doku önceden yüklenmez).
  Doku bağlandıktan 2,5 sn sonra arka planda açılır; ilk dokunuş 5× yavaşlatılmış tarayıcıda ~0,15 sn; hazır değilken yapılan hareket kaybolmaz. Gerçek dokunma (touch) + Yılbaşı modu denendi: küre üzerinde aşağı çekmek «yenile»yi açmıyor.
  180° boylamındaki dikey iz giderildi. Hata bulundu: `h2-sp` sınıf adı dönen simgeyle çakışıyordu → `h2-turn`.
- Profil çerçeveleri 1–20 rütbenin hepsinde görüldü, yerinde.
- Testler: arayüz 14810 5737/0, 14811 15/0, 1485 27/0, 1486 18/0, 1487 17/0, yeni `tools/test_dunya.js` 22/0 (14811 bir kez 14/1: altı test aynı anda koşarken kaydırma animasyonu yetişmedi, tek başına 3/3 temiz); bot mergen 131/0, liste 58/0, gchat 45/0, kodawy 25/0, davet 10/0, admin 10/0, nabad 9/0; Kotlin 157/0.
  Gerçek TM telefonunda denenmedi.

**166.** 23.12.2026 — **İnceleme: «her şeyi GitLab üzerinden yapalım mı»** (kod değişmedi; kullanıcı: «kalsın, boş ver» — GitLab yedeği YAPILMAYACAK).
- Şimdi GitLab'da: APK (`/taze`, `/indir`, `/indir test`) ve `/kodtest`. Sunucu listesi: önce baza / köprü, olmazsa Google Drive. Uygulama listeyi GitLab'dan almıyor.
- GitLab belgesi: raw dosya sınırı aynı dosya için dakikada 300, girişsiz bütün proje için dakikada 800 istek (varsayılan değerler); ücretsiz depo 10 GiB.
- Öneri: sunucu listesine 3. yedek olarak GitLab (şifreli, seyrek yazma — her yazma commit, depo büyür). Chat / DM / Premium verme taşınamaz: GitLab dosya deposu, canlı mesaj yok, telefona yazma anahtarı konamaz.
  Tek yer olmamalı: hesap kapanırsa APK + liste birlikte gider.

**165.** 23.12.2026 — **Test APK 1.48.12 + bot** (yayın değil). Kullanıcı: Premium 3 sunucu denesin, Free beklemesi kısalsın, zayıf internette sunucu kutusu boş kalmasın,
  Premium'da önce kendi aboneliği, o yoksa ya da sarı / kırmızıysa kanal kodları.
- **Premium sırası:** yeşil abonelik → yeşil kanal → sarı abonelik → sarı kanal → kırmızı abonelik → kırmızı kanal (sınırlar listedeki renkler: 300 / 800 ms). Son 3 bağlanılan aynı renk içinde arkaya kalır.
- **3 sunucu birden, en çok 2 sn:** ilk sıradakinden kötü olmayan cevap gelirse hemen; yoksa 2 sn dolunca cevap verenlerin en iyisi; hiçbiri vermezse bilinen ms'i en iyi olan. Cevap vermeyene n/a yazılmaz.
  En iyisi kanal koduysa, henüz ölçülmemiş 2 abonelik kodu da aynı anda denenir (cevap verirse ve rengi kötü değilse o seçilir).
- **Bilinen sınır:** listedeki ortalama ms'in yaşı kontrol edilmiyor — liste günlerdir yenilenmediyse eski ms görünebilir.
- **Free beklemesi:** 3–5 sn → 1–2 sn.
- **Kutu neden boş kalıyordu:** ortalama ms telefona sadece canlı kanaldan geliyordu, telefonda saklanmıyordu ve 12 dakikada siliniyordu; zayıf internette hiç gelmeyince bütün satırlar gizleniyordu.
  Şimdi bot ortalamayı listenin içine de koyar (`#tvms`: ölçenlerin yarısında çalışanlar + gerçekten kullanılanlar, en çok 40; az ise en az 3 telefonda çalışanlarla 12'ye tamamlanır). Liste telefonda durduğu için program açılır açılmaz görünür.
  Premium kodların ms'i sadece Premium zarfında. ms değişince telefonlara «listeyi yenile» denmez. Liste metni testte 1–2 KB büyüdü.
- **Zayıf telefonda bağlanma:** önce kendi çalışanları + en çok kullanılanlar denenir, en çok 12 sn (önce hepsi, 22 sn); hiçbiri cevap vermezse çok kullanılan 5 hızlı sunucudan rastgele birine bağlanır (portu kapalı çıkan atlanır).
  «Birneme garaşyň — 1 minutdan» uyarısı ortalaması bilinen sunucu varken çıkmaz. Listeden elle seçilen sunucu 6 sn'de cevap vermezse zayıf telefonda yine ona bağlanır (önce sessizce başkasına geçiyordu). İnternet tamamen kapalıysa bağlanmaz, «Internetiňiz ýok».
- Test: birim 153 / 0 (yeni `WeakNetTest` 11: botun ürettiği gerçek Premium zarfı, yarıda kesilen ölçüm n/a yazmıyor, Premium'suz telefon Premium yoluna girmiyor; eski `SweepTest.everybodyFirstThenRetries` bir turda zamanlama yüzünden düştü, sonraki 3 turda geçti), liste 58 / 0 (8 yeni), nabad 9, gchat 45, davet 10, kodawy 25, ekran testleri 0 hata. **Gerçek telefonda / TM internetinde denenmedi.**

**164.** 23.12.2026 — VPN dışı ders işleri (slayt + ders planları) hazırlandı ve teslim edildi; ayrıntı depoya yazılmaz (kurallar Drive gizli klasöründe).
  Test APK 1.48.11 yeniden derlendi ve `apk` dalına kondu (beklemeden bağlanma sadece Free'de); iki link de indirildi, SHA-256 aynı. Yayın değil; gerçek telefonda denenmedi.

**163.** 23.12.2026 — **Test APK 1.48.11** (yayın değil; kullanıcı: «Apk düzenltmelerini bitir»).
- Global chat son 60 mesajla açılır, yukarı kaydırınca 60'ar eklenir (en çok 300), okunan yer kaymaz; alıntıya basınca çizilmemiş mesaj da bulunur.
- **Eski hata bulundu:** `app.js` chat / özel mesaj öğesinde `__h` alanını kullanıyordu, bu alan `dc.js`'in olay tablosu → «yeni mesaj gelince aşağı in» hiç
  çalışmıyordu; mesajlar chat açıldıktan sonra gelirse ekran en üstte kalıyordu (1.48.10'da da görüldü). Alan `__sh` oldu. dc.js öğelerinde `__h / __a / __k / __tag` kullanma.
- «Aşağı» düğmesindeki yeni mesaj sayısı 300'den çok mesajda hep 0'dı → artık zamana göre sayılır (`C._gTm`).
- Ekran bölümü (WebView) çökerse program ve VPN kapanmaz, ekran yeniden açılır (10 sn içinde ikinci kez olursa sadece ekran kapanır).
- Android programı bellek için kapatırsa «Telefon VPN-i ýapdy. Täzeden birikiň.» bildirimi gelir; kendisi yeniden bağlanmaz (sahibin kuralı).
- Çalışan sunucu hafızası Wi‑Fi ve mobil internet için ayrı (`own_w` / `own_m`). Yeni ölçülmüş Free sunucu varsa liste yenilenmesi 5 sn beklenmez (Premium'da eskisi gibi).
- «use» raporuna 5 dakikadaki en yüksek hız eklendi (`pk`, KB/s).
- Test: birim 142 / 0, `test_ui_14811.js` 15 / 0 (Global chat + özel mesaj), `test_ui_14810.js` 5737 / 0, 1485 / 1486 / 1487 / davet ekran testleri 0 hata. **Gerçek telefonda denenmedi:** bildirim, ekran çökmesi, ağ hafızası.
- Ayrıca VPN dışı ders işi (slayt) teslim edildi; kalan planlar bekliyor.

**162.** 23.12.2026 — **Bot: silme düğmesi + raporlardaki önerilerin bot kısmı** (kullanıcı: «Evet onluda duzelt we onerdigin seyleride yap»).
- **Silme düğmesi:** admin panelindeki «Bu adamyň ähli habarlaryny poz» yeniden çalışıyor. Sebep: `app_g_purge` iki kez tanımlıydı, ikincisi eskisini eziyordu. Şimdi ayrı işlev `app_g_purge_all`
  (son 300 mesaj, hem relay hem Firestore). `test_gchat_bot.py`'ye gerçek admin isteğiyle 6 kontrol; eski botta 3'ü hata veriyor, yenide 45/0.
- **Kod avı, 5 yeni kaynak:** Argh94, mheidari98, OpenRay, V2RayRoot, Leon406 (adresler denendi, hepsi 200). Bugünkü dosyalarda beşi birlikte 22 708 ayrı adres; eskilerle çakışanlar da bu sayıda.
  Leon406'da bir hesap yüzlerce CDN IP'sinde tekrar ediyor → `hunt_thin` her hesaptan en çok 3 adres alır (Reality sunucularına dokunmaz).
- **Adres başına 3 kod:** aynı host:port'taki farklı kodların önce sadece ilki deneniyordu. Şimdi ilk kod açılmazsa ötekiler de denenir, ilk çalışan kalır. Havuzda ve telefonlarda yine bir adres = bir kod.
- **İkinci deneme + 3 gün:** VPS testinde bir kez açılmayan adres kalıcı yasaklanıyordu. Şimdi ikinci kez denenir (tur başına en çok 2 000 kod), yine açılmazsa 3 gün sonra tekrar (`hunt_dead.json`). Telefonda
  çalışmayan kod önceki gibi kalıcı. Eski `hunt_seen` (~224 bin) olduğu gibi duruyor.
- **VMess / Trojan sayımı:** programa eklenmez; her türden 1 000 adres VPS'te denenip kaçının çalıştığı «Kod avı» panelinde görünür, sonra sayım durur. Programa destek ekleyip eklememe kararı bu sayıya göre.
- **Sunucu ömrü (`life_tick`, `/omur`):** her dakika telefon ölçümlerinden sunucunun ne zaman çalışmaya başladığı ve öldüğü yazılır. `/omur`: ortanca ömür, trafiğe / türe / porta / saate göre. 20 ölümden önce hesap göstermez.
- **Ortak ms = ortanca** (önce ortalama: tek telefonun 5 000 ms'i herkesinkini bozuyordu).
- **Gereksiz veritabanı kopyası:** 24 yerde (her dakika dönen işler, «AI açık mı» kontrolü) `load_db` → `load_db_ro`; sadece tek değer okunan yerler, sonucu değiştirilen yerlere dokunulmadı.
- Testler: yeni `tools/test_kodawy_bot.py` 32/0 (gerçek Xray 25.9.11 ile de: vless, vmess, trojan, ss), liste 50/0, nabad 9/0, gchat 45/0, davet 10/0, mergen 127/0. Kaynak kodlar bu ortamdan denenemez (443 kapalı); gerçek sonuç VPS'te görülecek.

**161.** 22.12.2026 — **Test APK 1.48.10** (yayın değil): kırmızı düğme, ölçüm sırası, yeni ana ekran «Ateşten doğan».
- **Kırmızı düğme (`Health.kt`, 10 test):** önce «bir adres iki kez cevap vermedi» = kırmızıydı. Kullanıcı programa geri dönünce program bağlıyken bütün sunucuları (~130) yeniden ölçüyor, 1–3 dakika TM hattını kendisi
  tıkıyordu → cevap 6 saniyeye yetişmiyor → sunucu çalışırken kırmızı. Şimdi kırmızı için: iki ayrı adres de cevapsız **ve** sunucudan veri gelmiyor **ve** o sırada kendi ölçümümüz yok (en çok 90 sn mazeret) — iki kez üst üste.
  Şüphe varsa 4 saniyede bir yeniden bakılır, ilk cevapta hemen yeşil olur. DNS ayrı: 13 sn beklenir (Xray üç DNS sunucusunu 4'er sn dener; eskiden 7 sn'de kesiliyordu), 3 kez.
- VPN açıkken otomatik ölçüm 2 dakika yerine 10 dakikada bir (sunucular sayfası açıkken 2 dakika); ek ölçümler (100 KB indirme listesi, Avrupa pingi, 24 kodluk deneme) VPN açıkken yok / az. Yeni sürüm indirmesi bağlantı şüpheliyken bekler.
- Bağlandıktan sonraki 100 KB denemesi: 12 saniyede yetişmeyen ama akmaya devam eden (≥32 KB) indirme artık «sunucu kötü» sayılmaz (zayıf internet).
- Kırmızı raporuna süre, geçen KB ve «ölçüm var mıydı» eklendi (`/kirmizi`). Anahtar taşıyan her mesajda liste hemen yenilenir (hediye / davet anahtarı 5 dakika beklemesin).
- `tools/android_ortam.sh`: CMake 3.22.1 eklendi (yeni ortamda imzalı derleme onsuz kalıyordu).
- **Ölçüm sırası (`Sweep.kt`, 11 test):** 10 telefonun `/olcum` çıktısı: cevap vermeyen kodların ~%90'ının portu TM'de kapalı (telefon başına 45–130 kod); her biri 12 ölçüm yerinden birini 3 × 7 sn tutuyordu, çalışan kodlar
  arkada bekliyordu (ölçüm 77–190 sn, 2–24 kod hiç ölçülmeden kalıyordu). Şimdi: (1) önce kapı açık mı diye çok hafif bakılır (24'ü birden, 4 sn; açılmayana sonda bir şans daha), kapalı kod ölçüm yeri tutmaz; (2) önce herkese
  bir deneme, ikinci / üçüncü deneme sadece cevap vermeyene; (3) aynı anda kaç ölçüm yapılacağı hattın gücüne göre 2–12 arası kendini ayarlar (zayıf hatta 12 TLS birden hiçbiri yetişmiyordu); (4) bu telefonda son çalışan 20 kod
  en önde, sonra bütün telefonların ortalaması iyi olanlar; (5) ölçüm sürerken liste yenilenirse çıkarılan kodlar ölçülmez; (6) kullanıcı bağlanmaya basınca ölçüm hemen durur, hat bağlantıya kalır.
  Bilgisayarda benzetim (10 telefonun sayılarıyla): normal hatta tam ölçüm ~120 → ~45 sn, çalışanların yarısı 30–65 sn yerine 7–12 sn'de; 5 KB/s hatta 93 çalışandan 1–2 yerine ~70'i bulunuyor. Gerçek telefonda `/olcum` ile kontrol edilecek.
- «Çalışmıyor» (-1) sadece son denemeden sonra yazılır; yarıda kesilen ölçüm yazmaz. Bota sadece son 15 dakikanın sonuçları gider (eski n/a'lar yeniymiş gibi tekrar gitmesin).
- «Awtomatik» Free bağlanırken bu telefonda son çalışan kodları da öne alır; bulunana kadar en çok 22 sn (toplam süre eskisiyle aynı).
- **Yeni ana ekran «Ateşten doğan» programda** (kullanıcının seçtiği 2. örnek; asıl çizim `tools/ana_ekran`): VPN kapalıyken Derweze ateşi yanar, bağlanınca büyük Dünya kraterden çıkıp göğe yükselir; üstünde bağlanılan
  ülkenin bayrağı, adı, ms'i ve Türkmenistan'dan çizilen yol. Premium / Auto / Free / PUBG düğmenin tam üstünde; VPN-i gizle ve Açar solunda, Telegram ve Aýdym sağında; altta sunucu + Global chat; üstte haber, dil, menü,
  Premium, rütbe, TM-ID. Yılbaşı tertibi ve gün / akşam / gece renkleri de var.
  Dosyalar: hesap `ui/home.js`, ülkelerin yeri `ui/geo.js`, resimler `ui/img/h2/`, görünüş `main.dc.html` (`.h2-…`).
  - Eski dönen küre (canvas), kullanılmayan CSS (~12 KB) ve 4 eski arka plan resmi silindi. Diğer 39 sayfa / pencere × gündüz-gece eski hâliyle piksel piksel karşılaştırıldı: aynı.
  - **Kasma ölçümü** (bilgisayarda, 4 kat yavaşlatılmış işlemciyle, ana iş parçacığı): kapalı %24–32 → %1,4; bağlanırken %25–33 → %2,6; bağlanma anı %46–53 → %19,6; bağlı dururken %30–37 → %1,6.
    Yılbaşı tertibinde (kar yağarken) %32–56 → %16–29. Gerçek telefonda ölçülmedi.
  - Yolda düzeltilenler: uzun rütbe adları ve Rusça yazılar sığıyor; uyarı kartı ülke adının üstüne gelirse ad gizlenir (altta da yazıyor); küçük ekranda (560) kart düğmeleri kesilmiyor; bayrak Dünya'dan önce çıkmıyor;
    düğme parıltısı «Telegram» yazısını soldurmuyor; telefonun üst / alt siyah şeridi resme yumuşak geçiyor; sunucu sayısı RU / TR dilinde de çevrili.
  - Test: `tools/test_ui_14810.js` — 9 rol × 3 dil × 5 durum × 6 ekran boyu (1134 durum) + her düğmenin işi: 5737 denetim, 0 hata. `test_ui_1485` 27/0 (sabit kurallar bölümü 1486–1487'de), `1486` 18/0, `1487` 17/0.
    `test_ui_1487b` silindi (sadece eski düğme yerlerini ölçüyordu).
- AI kuralları: düğmelerin yeni yeri (`APP_HOME_RULE`) AI'ye sadece soran 1.48.10+ kullanıyorsa ya da bu sürüm yayınlandıysa verilir — test sürümü Global chatte ağızdan kaçmasın.
- Sürüm karşılaştırmaları kontrol edildi («1.48.10» harf sırasıyla «1.48.9»dan küçük görünür): uygulama (`Upd.newer`), bot (`_vk`, `app_ver_ge`, `VER_FIND`), `/taze` + `/indir test`, `apk_srv` — hepsi sayıyla karşılaştırıyor, sorun yok.
- Son kontrol: telefon birim testleri 141/0; bot testleri `liste` 50/0, `nabad` 9/0, `gchat` 39/0, `davet` 10/0, `mergen` 127/0. İmzalı APK (kod 213, 39 MB) `apk` dalında; telefon ve VPS linkinden indirildi, SHA-256 aynı. **Gerçek telefonda denenmedi** — kullanıcı deneyecek.
- Açık soru (kullanıcıya soruldu): admin panelindeki «Bu adamyň ähli habarlaryny poz» çalışmıyor — `app_g_purge` 14.12'de ikinci kez tanımlandı, eski çağrı hata veriyor. İzin gelmeden düzeltilmedi. → **23.12'de düzeltildi (günlük 162).**

**160.** 22.12.2026 — Kullanıcı `/olcum` ve `/natest` çıktılarını yolladı: «geliştirmek için yapabildiğin her şeyi yap; bazı kişilerde çok az kod ms veriyor, biraz kötü internette de çalışan sunucu bulsa; bağlandıktan
  3–4 dakika sonra düğme kırmızı oluyor diyorlar». Bu kayıt **bot** tarafı (APK gerekmez); telefon tarafı 1.48.10'da.
- **Kanıtlanan sorun — liste boş yere «değişiyordu»:** botun «liste değişti, hemen yenile» işareti dosyanın tamamının özetiydi; ms, çevrimiçi sayısı ya da bir kişinin anahtarı değişince de yeni oluyordu. Yerel denemede
  20 dakikada 20 kez değişti: programı açık olan her telefon dakikada bir ~190 KB indiriyordu (TM hattında 6+ sn) — ölçüm ve bağlantı aynı anda yavaşlıyordu. Şimdi işaret sadece gerçek değişiklikte yenilenir
  (haber, yasak, ayar, sürüm, kanal / elle eklenen / Premium kod): aynı denemede 0 kez. Dosya da iki kat base64'tü → ~%25 küçüldü (telefon 1.2'den beri ikisini de okuyor). `app_sub_sv`, `app_sub_text`.
- Bu değişiklik yüzünden hediye / davet / seviye anahtarı telefonda 5 dakikaya kadar geç geçerli olurdu (eskiden her dakikalık indirme bunu örtüyordu) → bot anahtarı önce listeye yazar, sonra sadece o telefona yeniletir
  (`app_lvl_check(…, key)`). Premium verme / deneme zaten böyleydi — anında kalır; Premium alma ve taşınmada da sıra düzeltildi.
- **Zayıf internet:** kodun puanı artık telefonların ağırlıklı oyu: 100 kodu çalışan telefonun «ms»'i az, sadece 3 kodu çalışanınki çok sayılır (`app_weak`). 150'lik liste ve sıra önce bu puana, sonra ms'e göre. Zayıf telefonların en az
  %10'unda çalışan kod «çoğu yerde n/a» diye gizlenmez. Kodların %3'ünden azı çalışan telefonun n/a'ları kodlara yazılmaz (internet kendisinde yok) — telefonların yarısından çoğu böyleyse yine yazılır (gerçek engel).
- **«Awtomatik» herkesi 3 sunucuya yığıyordu** → 10 sunucu; en az 2 telefonun kullandığı, telefonların yarısından çoğunda ms veren ve sık kırmızı olmayan kodlar.
- **Yeni komutlar:** `/kirmizi` — bağlandıktan kaç dakika sonra, neden (ping / DNS / indirme), hangi sunucuda kırmızı oluyor, o sırada telefon ölçüm mü yapıyordu, kırmızıdan sonra internet çalışmaya devam etti mi (yanlış kırmızı).
  `/zayif` — kaç telefonda kaç kod çalışıyor (operatörle), zayıf internette hangi tür / port / kod çalışıyor, liste boyu. Kayıt sadece bellekte: bot yeniden açılınca sıfırlanır, 2–3 saat sonra bakmak iyi olur.
- Ölçüm çıktılarından not: 10 telefonun hepsinde ücretsiz PUBG kodları 0 ms (hiç çalışmıyor).
- Testler: `tools/test_liste_bot.py` (47 kontrol, 10 tur), `test_nabad_bot.py` 9, `test_gchat_bot.py` 39, `test_davet_bot.py` 10, `test_mergen_rules.py` 127. Davet ve sohbet testleri bu işten önce de kalıyordu: testler eskimişti
  (eski sürümlü telefon taklidi, sabit tarih) — düzeltildi, botta hata yoktu. Hesap yükü: 1500 telefon × 140 kodda 5 dakikada bir ~0,13 sn.
**159.** 22.12.2026 — Ana ekran seçildi: **2 Ateşten doğan** (kullanıcı). İstekleri: Dünya tam ekranda da önizlemedeki gibi büyük olsun; PUBG / Free / Auto / Premium
  bağlanma düğmesinin tam üstünde. Sebep: Dünya'nın çapı ekran yüksekliğine bağlıydı (844'te 286, 640'ta ~165 birim). Şimdi sabit 300 birim; kısa ekranda altı düğmelerin
  arkasına girer. Uyarı kartı düğme sırasının üstüne alındı. Örnek sayfasında iki hata da düzeldi: tam ekranda alt çubuk basık çıkıyordu (aynı sınıf adı), çok kısa ekranda üst kısım
  kesiliyordu. Kontrol: 1200 hâl taşma / çakışma 0; 8 ekran boyunda Dünya / genişlik oranı hep 0,769; açılma ve kapanma kare kare bakıldı. Kaynak `tools/ana_ekran`. APK'ya henüz konmadı.
**158.** 22.12.2026 — Kullanıcı 157'deki «Dünýä» fikrini beğendi, diğer ikisini istemedi: «son dünyalı çok iyi fikirmiş, onu geliştir… ondan farklı farklı tarzlar çıkart, bağlandıktan sonra çıksın mesela, kendi fikirlerini de yap». Beş ayrı dünya ekranı yapıldı, aynı özel artifact güncellendi («Dünyalı ana ekran», sürüm 3). Uygulama koduna dokunulmadı — seçim bekleniyor.
- **1 Gün doğumu:** dev Dünya hep ateşin arkasında; kapalıyken gece ve şehir ışıkları, bağlanınca üstüne gün doğar. **2 Ateşten doğan** (kullanıcının örneği): kapalıyken gök boş, basınca Dünya kraterden çıkar, bağlanınca göğe yükselir; yılbaşında ağacın yıldızı Dünya olur.
  **3 Uzaydan:** kamera Derweze'den uzaya çıkar, bütün Türkmenistan, sonra küre (bağlıyken ateş görünmez). **4 Kıvılcım:** ateşin kıvılcımları noktalı küreyi kurar. **5 Cam küre:** düğmenin kendisi 3B cam Dünya, parmakla döner.
- VPN kapalıyken Derweze ateşi beşinde de yanıyor (kullanıcı isteği). Gece / akşam / gündüz, Premium / Free, TK / RU / TR ve yılbaşı fotoğrafı hepsinde çalışır; yılbaşı göğü yukarı uzatıldı (ağaç başlıkla çakışmasın). Bağlanınca 15 sn'lik «öçürip, täzeden birikdiriň» kartı yerinde.
- Kontrol: 1200 hâl (boy 640–900, 3 dil, 4 durum, Premium / Free, yılbaşı) → 0 taşma / çakışma; sayfa 320–1920 genişlikte taşmıyor; beş ekranın tam ekranı açılıp kapandı. İşlemci (4 kat yavaşlatılmış): kapalıyken ve bağlı dururken beşi de ≈%0 (bugünkü ekran %19 / %35);
  bağlanırken 1–3 ≈%2–3, 4 ≈%48, 5 ≈%99 (test ortamında ekran kartı yok, 3B yazılımla çizildi — gerçek telefonda ölçülmeli; bugünkü ekran %22). Eklenen boyut: 0,4 / 0,4 / 0,85 / 0,1 / 0,1 MB.
- Düzeltilen kendi hatalarım: Cam küre'de kara / deniz tersti; Uzaydan'da yama kenarı görünüyordu; etiket yol çizilmeden beliriyordu; Rusça «Скрыть VPN» sığmıyordu; 640 boyda bayraklar başlığa değiyordu. 3B açılmazsa resimli yedek var.
- Kaynak `tools/ana_ekran/` yenilendi (önceki üç örnek commit `ef4df7d`'de).

**157.** 22.12.2026 — Kullanıcı 156'daki üç örneği beğenmedi: «Hepsi çok kötü, hiç profesyonellik yok mu sende». Haklıydı: fotoğrafın üstünde düz opak kutular vardı, arka plan kaydırılıp büyütülmüştü, özellikler menüye saklanmıştı.
Üçü de sıfırdan yapıldı, aynı özel artifact güncellendi («Üç yeni ana ekran», sürüm 2). Uygulama koduna dokunulmadı — seçim bekleniyor.
- **1 Kadran:** bugünkü düzene en yakını; düğme 3B saat kadranı (gece safir, gündüz firuze, akşam akik, bağlıyken zümrüt), çevresinde göl halkası, yanlarda 4 küçük altın düğme. **2 Gülýaka:** Türkmen yaka takısı; 24 taş bağlanırken tek tek yanar, Free'de kalan süreyle söner.
  **3 Dünýä:** ateşin arkasından dünya doğar, Türkmenistan altın çizgili, sunucular bayrak, bağlanınca yol çizilir; düğme altta. Üçünde fotoğraf ve ateş aynı (`bg3_*` dokunulmadı), kraterin üstünde kutu yok, bugünkü özellikler ekranda.
- Resimler Blender ile çizildi (kaynak `tools/ana_ekran/`). İlk kadranın üst çerçevesi gri, cam altı lekeli çıkmıştı → altın tonlaması ve cam parlaması yeniden yapıldı.
- Bakılan: 162 hâl (3 örnek × TK / RU / TR × 360×640, 390×844, uzun ekran × kapalı / bağlanıyor / bağlı × Premium / Free) — taşan ya da çakışan yazı yok; gece / akşam / gündüz ve yılbaşı fotoğrafı göz ile; sayfa 360–1440 genişlik. Canlı sayfa gerçek görüntüleyicide de açıldı: yazı tipleri, fotoğraflar, «Şimdiki», tam ekran ve 7 düğme çalışıyor, hata yok.
- Kasma ölçümü (işlemci 4 kat yavaşlatılmış): bugünkü ekran boştayken ana iş %24, bağlıyken %35; örnekler ~%0 (sürekli dönen animasyon yok). Örneklerde uygulamanın kendi kodu çalışmıyor → gerçek sayı APK'da yeniden ölçülecek.
- APK'ya geçerken çizilecekler: satıcı istek düğmesi, OWNER etiketi, chat şeridinin yerine gelen kartlar (ölü sunucu, güncelleme, «Birikdi» ipucu, haber, puan), yılbaşı kar düğmesi; yılbaşı fotoğrafı (`ny_*`): 1 ve 2'de ağacın tepesi durum yazısının arkasına geliyor, 3'te dünya ağacın ve sarayın üstüne biniyor → seçilen örnek bu fotoğrafa ayrıca uydurulacak.
- Bağlanırken dönen animasyonların (halka, taş sırası, 3'teki 7 yol) yükü ölçülmedi; eski donmalar da bağlanırkendi → APK'da ölçülecek.

**156.** 22.12.2026 — Test APK'sı onaylandı (ölçüm sırası + PUBG önce + telefon hafızası + yeni ana ekran). Kullanıcı: «arka plandaki ateş VPN kapalıyken de kapanmasın, dokunma; APK'dan önce 3 farklı örnek sun, beğendiğimi yaparız».
Çalışan 3 örnek özel artifact'ta («Üç yeni ana ekran»): **1 Halı** (krem panel, halı nakışı, 24 nakışlı halka), **2 Zümrüt** (şimdiki renkler + yuvarlak düğme, altta kutular), **3 Köz** (ateş ortada ve büyük, bağlan düğmesi en altta geniş). Üçünde ateş hep yanık (fotoğraf değişmiyor), dil / gizle /
Telegram / açar / mugt kod / süs / müzik menüde, Free'de «Wagty uzalt» durum yazısının altında. Bakılan: gece / gündüz / akşam / yılbaşı, Premium / Free, kapalı / bağlanıyor / bağlı, menü, liste; sayfa 360–1700 genişlik. Uygulama koduna dokunulmadı — seçim bekleniyor.
Uygulamaya geçerken: 360×640 kısa ekran, RU / TR metinleri, satıcı / sahibi rolleri, açar süresi, okunmamış sayıları, TalkBack etiketleri.

**155.** 22.12.2026 — Kullanıcı «Kod avı» paneli, `/olcum`, `/natest` çıktılarını gönderdi → okundu, bot tarafında n/a kodlar için ilk düzeltme (dosya verildi, bota yüklemek kullanıcıda).
- **Kod avı (24 sa):** bulunan 3,82 mln, yeni 1906, VPS testi 1908 (geçen 506), programa giren 135, silinen 709; kuyruk 0; kalıcı yasak 224.564. **Onaylı 293 kod var ama listeye `HUNT_KEEP`=150'si giriyor** → listedeki kod sayısını kaynak azlığı değil bu sınır belirliyor.
  Seçim tek telefonun son ms'ine göreydi (`hunt_listed` → `tm`), çoğunlukta çalışıp çalışmadığına bakılmıyordu.
- **`/natest`:** listede 152 kod, 120'si ms, 31'i çoğunda n/a — 31'inin hepsine en az bir telefon ms demiş (ör. ms 4 / n/a 234), bu yüzden `app_dead10` («hiç yerde») tetiklenmiyor. Operatör payı %62–70, büyük fark yok → operatöre göre ayrı ms öncelikten düştü.
- **`/olcum` (1.48.9, 9 telefon):** Free 121–148 kod, ilk ms 1–11 sn, bitiş 78–160 sn; 2 telefonda 38 / 47 kod cevapsız (süre doldu) → 154'teki 151 sn bulgusu 1.48.9'da da geçerli. Free önce ölçüldüğü için Premium'suz telefonda PUBG'nin (1–5 kod) ilk ms'i 95–171. sn'de → APK adayı: PUBG'yi önce ölç.
  Not: «TCP: serwere birikip bolmady» sayısı o turun değil, açılıştan beri birikir (`State.why` listeden çıkan kodu silmez) — oran hesaplama.
- **Yapılan (`subbot.py`):** `app_cm_bad` — son 20 dk'da ≥30 telefon ölçmüş ve %10'dan azı ms vermiş kod avı kodu 2 saat listeye girmez, yerine sıradaki onaylı kod girer; kod havuzdan silinmez. Kodların yarısından fazlası böyleyse (TM interneti kötü) yeni kod gizlenmez.
  Kanal, Premium ve elle eklenen kodlara dokunmaz. `/natest`'te 🙈 satırı. Panelde yanlış «Free'de en fazla 5, Premium'da 150» → «listeye en fazla 150 tanesi girer».
- Test: yeni `tools/test_nabad_bot.py` 9/0 (gerçek `/natest` sayılarıyla). `test_davet_bot.py` değişiklikten önce de aynı yerde düşüyor (eski test). Canlı etki ölçülmedi — yükledikten 1–2 saat sonra `/natest` + `/olcum`.
- Sırada (onay bekliyor): APK'da ölçüm sırası + PUBG önce + telefon hafızası; yeni kaynaklar artık ikinci sırada. «Bütün mesajlarını sil» hatası için soru hâlâ açık.

**154.** 22.12.2026 — Sunucu bulma / ms ölçümü / bağlanma araştırması (kullanıcı: «en önemli kısmı VPN ve sunucular: daha çok sunucu bulma, daha hızlı bağlanma, her telefona göre ya da toplu daha iyi ms yöntemleri araştır»). SADECE ARAŞTIRMA, kod değişmedi. Rapor özel artifact'ta («Sunucu ve ms araştırması»).
- **Ölçüm süre sınırına takılıyor:** `/olcum` kaydı (günlük 18, 1.47.79: 123 kod, 151 sn) = `waitFor(123, 12)` 120 sn + `retry` 30 sn; Premium 40 kod: 51 + 30 = 81 sn (günlük 15). Neden: ölü kod `measure` firstMs 7 sn × `TRIES` 3 = 21 sn bir yuvayı tutuyor.
  Benzetim (PAR=12 aynı, 400 tekrar, çalışan kodların %80'i bulunana kadar): şimdiki 106 sn → önce herkese 1 deneme 61 → + TCP elek 52 → + kalabalıkta çalışan önce 41 (bu satır varsayıma dayalı). 40 kod / 14 çalışan: 32 → 11. Telefonda denenmedi.
- **Kaynaklar (bugün sayıldı, vless / ss / hy2 host:port):** şimdiki 10 toplayıcı 6931 (CDN'siz 5830). MhdiTaheri 0 yeni, MatinGhanbari 10 yeni (gereksiz). Eklenebilir: `Argh94/V2RayAutoConfig` configs/Vless.txt, `mheidari98/.proxy` all, `sakha1370/OpenRay` output/all_valid_proxies.txt,
  `V2RayRoot/V2RayConfig` Config/vless.txt, `Leon406/SubCrawler` sub/share/vless → CDN'siz +6761. Leon406'nın 15647 adresi 7575 hesap, 13078'i CDN türü (tekrarı ayıkla). Sayı = bulunan adres, çalışan değil.
- **Kaçan kodlar:** 1010 host:port'ta 2+ farklı kod (id / sni / host / pbk / sid'e göre), 1596 kod denenmiyor (`hps_of` ilkini alır, VPS'te ölürse host:port kalıcı `seen`). VPS testi tek deneme 6 sn. Sadece vmess / trojan olan 6256 adres hiç okunmuyor (canlı oranı bilinmiyor → önce VPS'te say).
- **Engel türü (dış kaynak, bizim verimizle doğrulanmadı — net4people #523):** TM IP'leri protokole değil trafiğe göre, çoğunlukla günde bir kez (15:00, bazen 17:00 TM) kapatıyor. `APP_USE_TOP`=3 trafiği 3 koda topluyor → önce sunucu ömrü kaydı (GB, yaşam süresi, ölüm saati), kanıtlanırsa 10–15 koda dağıt.
- **ms / bağlanma (koddan):** `State.pings` kalıcı değil ve ağa göre ayrılmıyor; `app_cm` tek ortalama (operatör ayrımı yok); `premFirst` kendi ölçümü yoksa kalabalık ms'i en düşük koda kontrolsüz bağlanıyor, `app_cm_keep` 3 güne kadar eski ms verebiliyor; liste >30 dk ise 5 sn yenileme beklenir. Free 3–5 sn bekleme sahibin isteği.
- **Bu konteynerden kod testi YAPMA:** 443 çıkışını vekil karşılıyor (var olmayan 203.0.113.7:443 «açık»), diğer portlar kapalı → sonuç yanlış. VPS ya da Termux kullan.
- Çelişen öneri yok: tünelde otomatik geçiş, hepsini birden ölçme, Free'de indirme testi, TM dışı telefon ölçümü önerilmedi.
- **Sınırlar:** 151 sn kaydı 1.47.79'dan, 13.12'deki `app_free_ms`'ten (Free'de az ölü kod) önce → 1.48.9'da güncel `/olcum` ile doğrulanmalı. Çoğu çalışan listede (137 / 90) benzetim 86 → 45 sn. Yeni sıra listeyi hızlı doldurur, bağlanmayı hızlandırmaz (ilk ms hepsinde ~1 sn).
  Ağ başına hafıza varsayım (`/natest` operatör satırı gösterir). Premium 3'lü yarış ≤2 sn bekleme ekler, 1.47.81'deki «Premium beklemesin» isteğiyle çelişir → sahibin kararı. CDN kodlarına `S["rate"]` karar versin. Eski iki kaynak çıkarılmayabilir (ETag, zararsız).
- Sıra kesin değil: önce «Kod avı» paneli hunisi (1 sa / 24 sa), güncel `/olcum`, `/natest`.
Önerilen sıra: (1) bot: ömür kaydı, kaynaklar, aynı adresten 3 kod, 3 günlük yasak, vmess / trojan sayımı; (2) APK: ölçüm sırası, ağ başına hafıza, Premium 3'lü yarış, sakin ikinci ölçüm; (3) veri gelince dağıtma, engel saati kontrolü, operatöre göre ms, hız puanı. Karar kullanıcıda.

**153.** 22.12.2026 — Uygulama (1.48.9) + bot analizi (kullanıcı: «eskisi daha iyi gibi; araştırma, testler, sorunlar, kasma, öneriler hepsini yazsın»). SADECE ANALİZ, kod değişmedi.
Karar: eski ana ekran görünümü kalıyor. Rapor özel artifact'ta («Türkmen VPN analizi»). Ölçümler bilgisayarda (Playwright, yazılım çizimi) — telefonda ölçülmedi, sayılar göreli.
- **Kasma (ölçüldü, ana ekran, tek çekirdek yüzdesi):** kapalı 54, bütün animasyonlar durunca 5; bağlı 56 → 10; kar / sweep / mpulse / ldp / flow durunca 33 (o turda taban 60); yeni tasarım örneği 0–7 (köprüsüz).
  Tek tek (kapalı): kar 35, spin 21, sweep 18, mpulse 16, ldp 13, mshine 6, taban 5 (toplanmaz). `html.lite` (zayıf telefon) ana ekranda sadece 60 → 50: kar / sweep / spin / mpulse açık kalıyor.
- **Sayfa açılışı (CPU 6 kat yavaş):** Global chat 300 mesaj 0,72–1,07 sn, 60 mesaj 0,18, boş 0,10 (`app.js` `gl.slice(-300)`; `content-visibility` pek yardım etmedi); servers 150 kod 0,28, 60 kod 0,16.
- **BOT HATASI (kanıtlandı):** `app_g_purge` iki kez tanımlı (5084 ve 14.12'de eklenen 8039); `gdelall` (9104) tek argümanla çağırıyor → TypeError. «Bu kişinin bütün mesajları» 14.12'den beri silinmiyor, uygulama «silindi» diyor.
- **APK:** 38,8 MB; `geoip.dat` + `geosite.dat` (6,9 MB, kodda kullanım yok) + `bg_*.webp` (1,7 MB) gereksiz görünüyor — çıkarınca bağlantı telefonda denenmeli.
- **Koddan:** `onRenderProcessGone` yok (WebView çökerse süreç + VPN gider); `Svc` START_NOT_STICKY, sistem kapatınca haber yok; ağ değişimi dinlenmiyor (15 sn'lik `health`, 2. hatada `dead`) — son madde varsayım, telefonda denenmeli.
- **Arayüz:** Premium / Auto / Free dokunma yüksekliği 20 px (360 ekranda), Telegram / PUBG 28 px; «Birikmek üçin düwmä basyň» 6 fonun 5'inde zor okunuyor.
- **Bot veritabanı (sahte veri):** `load_db()` 381 yerde tam kopya (10 bin telefon 19 ms, 20 bin 48 ms), `load_db_ro()` 77 yerde; diske yazma 185 / 382 ms.
- **Testler:** Kotlin 118/118 (`SUB_URL` sahte), Mergen 127/127, arayüz 1486 / 1487 / 1487b temiz, 892 metin üç dilde tam, 320 / 360'ta taşma yok. Eskimiş testler (hata botta değil): `test_gchat_bot`
  (sabit 13.12 tarihi; düzeltilmiş kopya 39/39), `test_davet_bot` (`sg` / `ver` göndermiyor; düzeltilmiş kopya 10/10), `test_ui_1485` (eski kurallar resmi penceresini arıyor). Lint'in Tile hatası yanlış alarm (SDK 34 ayrımı var).
Önerilen sıra: (1) bot: gdelall + `load_db_ro` + testler; (2) APK: animasyonlar, lite, chat 60 + kaydırınca devam, yazı, dokunma alanı, render çökmesi; (3) geo dosyaları, VPN kapandı bildirimi, ağ değişimi. Karar kullanıcıda.

**152.** 22.12.2026 — Ana ekranın yeniden tasarım ÖRNEĞİ (kullanıcı: «VPN ana ekranını yeniden tasarla, farkı göreyim»). Uygulama koduna dokunulmadı.
Çalışan örnek claude.ai artifact'ında («Yeni ana ekran»), şimdiki ekranın gerçek görüntüleriyle yan yana. Fikir: bağlı değilken Derweze sönük, bağlanınca yanıyor
(aynı fotoğrafın iki hâli, opacity geçişi); altta düz krem panel (Premium / Auto / Free, sunucu, PUBG, Global chat), üstte 4 düğme; gizle / dil / Telegram / açar / süs / müzik menüde;
halka = 24 halı nakışı (bağlanırken dolar, Free'de süreyle söner). Bakılan durumlar: 4 arka plan, Premium / Free, kapalı / bağlanıyor / bağlı, menü, liste; 360×800 iyi.
Uygulamaya geçerken: 360×640 gibi kısa ekranda durum yazısı kraterin üstüne biniyor → kısa ekrana ayrı yerleşim gerek; RU / TR metinleri, satıcı / sahibi rolleri denenmedi. Karar kullanıcıda.

**151.** 22.12.2026 — Bot: admin girişi / Premium verme / isim değiştirme yavaşlığı (kullanıcı: «birine premium vermek için 40 dakika bekledim»).
Bulgu (koddan + sahte bazayla yük testinden; gerçek botta henüz ölçülmedi): telefonlardan gelen bütün istekler tek sırada işleniyordu, admin isteği ping
raporlarının arkasında bekliyordu; 15 dakikadan eski admin isteği cevapsız atılıyor. `subbot.py`: 4 sıra (`app_lane_put` / `app_lane_work`: adm, user, view, tele),
10 dakikadan eski ping raporu atlanır, `msg_since` toplumun admin / kullanıcı işleri bitince ilerler (view / tele bekletmez — yoksa bot yeniden açılınca verilmiş Premium / hediye tekrar işlenirdi), 3 dakikadan eski view isteği atlanır, yedek yol (`m/`) da aynı sıralara gider ve `fs_since`
toplumda bir kez yazılır, ping raporu `app_mut_later` ile toplu yazılır (28 → 1 ms), admin bildirimleri `bg_notify` ile fonda (cevap Telegram'ı beklemez).
Yük testi (12 000 sahte cihaz, saniyede 150 istek): panel 0.7–15.7 → 0.3 sn; Premium 16–31 sn ya da cevap yok → 1.1–1.5 sn; isim 16–31 sn ya da cevap yok → 0.1–0.2 sn.
`/chathiz` başına sıra durumu eklendi. Yeni `/yer`: diskte en büyük dosyalar + RAM; `/yer temizle` sadece botun artıkları (7 günden eski `.broken-*`, 1 günden eski
`.pre-restore` / `.tmp`). «subbot çok MB»: dosya 1.69 MB, içindeki 3 resim (208 KB) kullanılıyor → silinmedi; sunucudaki yer `/yer` çıktısından görülecek.
Testler: `test_gchat_bot` 36 ✅ / 3 ❌ ve `test_davet_bot` (KeyError) eski kodda da aynı; `test_mergen_rules` 127 ✅; yedek yol (`m/`) sahte Firestore ile eski / yeni aynı sonuç.
VPN dışı: ynsanperwerlik T12–T14 resmî raspisanie fotoğrafına göre 22–24.12'ye alındı, tek zip (yeni kurallar CLAUDE.md'de).

**150.** 17.12.2026 — Ayrı AI botu (Mergen'e yazılan DM'ler) sadeleştirildi (kullanıcı: «arka arkaya yazınca sadece son mesajda hepsi görünsün, eskiler durmasın, fotoğraflar buton olsun»).
`subbot.py`: her kişi için botta TEK mesaj (`aibot_show`, `aibot_view`): yeni mesaj gelince / cevap verilince eski mesaj(lar) silinir (`aib_last`),
yenisi bütün yazışmayla gönderilir (👤 kullanıcı, 🆕 yeni gelenler, 🤖 bizim cevap; 3300 harfe sığmayan eskiler «… +N eski mesaj»). Fotoğraflar
otomatik gönderilmez: diskte `aidm_ph/` (7 gün, `aidm_ph_save`), mesajın altında «📷 N» düğmesi → basınca fotoğraf gelir (sonraki yenilemede o da silinir).
«Tüm mesajlar» düğmesi kaldırıldı (hepsi zaten görünüyor); eski mesajlardaki düğme yeni tek mesajla değiştirir. Cevap yazınca: yazılan mesaj ve
«cevabını yaz» isteği silinir, kart 🤖 satırıyla yeniden gelir. Engelle / kaldır kartı yerinde düzenler. Sahte Telegram ile test edildi (2 kişi, fotoğraf,
cevap, eski düğme, engel, 80 mesaj kırpma) — gerçek botta denenmedi. Eski (güncelleme öncesi) fotoğraflar kaydedilmediği için düğmesi yok.

**149.** (17.12.2026) Kullanıcı `/chatai` ekranı: «AI çalışmıyor; pro modeller dolu ama free'ye geçmesi lazımdı; yeni API nasıl eklerim — biri bitince diğerinden devam, aynı site, aynı model».
  - ⚠️ Son hata `okamak: string index out of range` = BENİM 144'teki hatam: `RUN["g_recent"]` adı `app_gmod_core`'da başka yapı için zaten kullanılıyordu
    (mesaj kimliği → …); `app_gmod_after` onu (dev → [(id, ts)]) sanıp çöktü → Mergen döngüsü her turda düştü, AI'ya hiç sorulmadı. 144'teki test RUN'u
    elle doldurduğu için yakalamadı. Ad `g_purge_ids` yapıldı. Test: `app_gmod_core` + `app_gmod_after` gerçek akış, 2 tur (küfür + sonraki susturma) → çökme yok,
    susturulanın önceki mesajı silindi.
  - Kota: `_AI_LIMIT_RE`'ye HTTP 402 / insufficient / balance / credit / quota / exceeded eklendi (önce sadece 429 → ücretsize geçiyordu).
  - Çoklu anahtar: `ai_keys()` = `.env` AI_API_KEY + bazada `ai_keys` (`/aikey ANAHTAR`, mesaj silinir, önce denenir; `/aikey sil N`; liste son 4 hane).
    `ai_req`: anahtarın kotası dolunca 1 sa kapatılır, AYNI model sıradaki anahtarla; hepsi dolunca ücretsiz modeller (her anahtarla). `ai_key()` = kotası açık ilk anahtar.
    Test (sahte istek): KEY1 402 → KEY2 aynı model; sonraki istek doğrudan KEY2; KEY2 de dolunca ücretsiz model. Anahtar depoya yazılmadı.
**148.** (17.12.2026) Kullanıcı: «o 2 kanalın kodları 2 tarafta da olmalı, ama Premium'u olmayanlara Premium'da kapalı (kilitli) olmalı».
  - 147'de Premium'suzlarda Premium bölümünden tamamen çıkmışlardı. Şimdi kanal kodlarının ADLARI da Premium paketinin kilitli ad listesine (`#tvpv`) eklendi
    (`app_prem_env(..., lock=)`): paketi açamayan telefon onları Premium'da kilitli satır olarak görür (VIP kilitli satırları gibi, `10.255.255.255` yer tutucu),
    Free'de açık. Premium'lu telefon paketi açar → `#tvboth` → iki bölümde açık. Kilitli satır n/a süzgecine takılmaz (`app.js` `vis`: `o.tag`).
  - Test: `#tvpv` = [VIP, Kanal]. Telefonda denenmedi.
**147.** (17.12.2026) Kullanıcı: «Premium'u olmayanlarda Premium'daki (free kanaldan alınan) kodlar açık görünüyor; daha hızlı ms kontrolü yapabiliyorsan yap — APK'sız».
  - Neden: kanal kodları (happvpn / supervpntm) `#tvboth` ile herkese gidiyordu; uygulama `both` kodlarını Premium bölümünde açık (kilitsiz) gösterir
    (`Svc.kt` / `Main.kt`: `s.hp in Sub.both`). Premium'suz telefon da görüyordu.
  - Düzeltme (sadece bot): `#tvboth` satırı dış listeden ve `#tvy` içinden kaldırıldı, Premium şifreli paketinin (`#tvpb`) İÇİNE konuldu
    (`app_prem_env(..., extra)`). Uygulama zaten paketi açınca içindeki satırları `meta()` ile okuyor (`Sub.expandPrem` → `fromVps`) → APK gerekmez.
    Premium'suz: kanal kodları sadece Free'de. Premium (ve sahibin admin şifresi): eskisi gibi iki bölümde. `#tvy`'siz eski yol (fid yok) değişmedi.
  - Test: Python'da uygulamanın `openPrem` adımları taklit edildi → paket açılınca `#tvboth` + VIP kodu çıkıyor; VIP kodu yoksa da paket kuruluyor.
  - ms hızı: ölçüm (paralel 12, 3 deneme, zaman aşımları) uygulamada sabit kodlu; bottan değiştirilebilecek bir ayar yok (`#tvpp` fiyat satırı).
    Bot zaten çalışan kodları listenin başına koyuyor (`_rank`). Daha hızlı ölçüm APK ister — yapılmadı. Gerçek botta / telefonda denenmedi.
**146.** (14.12.2026) Kullanıcı `/aiban` + `/chatai` gönderdi.
  - `/aiban`: Muha__7 «kunti» ile İKİNCİ mesajından susturulmuş (6 sa) → 144'teki teşhis doğrulandı (ilk mesaj süzgeçten geçip kaldı; artık son 3 dk silinir).
    «ejesi kunti» (anneye) 6 sa olmuştu: `GM_BAD_L3`'e `ejesi/enesi` + `kunt` eklendi → 24 sa (sadece süre; yakalama değişmedi). Test: «ejesi gowy adam» temiz.
  - `/chatai`: API yok, cevap ort. 22 sn (en uzun 33) — model değil, yol. Bot chati 10 sn'de bir okuyordu: artık telefon mesajı yayınlanınca döngü uyanır
    (en az 2 sn arayla, boşta 10 sn). Test: uyandırınca ~2 sn'de okudu, boşta beklemedi.
  - `/chatai`'ye parçalar: telefon→relay (telefon saatiyle), relay→bot gördü, bot→cevap (relay sunucu saatiyle) — kalan gecikme nerede, bununla bakılacak.
**145.** (14.12.2026) Kullanıcı: «bağlanınca çıkan "hiç zat açylmasa…" bildirimi bir kez geldi, sonra hiç gelmedi».
  - Neden (koddan): kart sadece önceki durum `wait` iken açılıyordu (`app.js` poll, 1 sn'de bir). Free artık direkt bağlandığı için (`State.freeFirst`)
    `wait` 1 sn'den kısa sürüyor, poll onu görmüyor → kart çıkmıyor.
  - Düzeltme: her yeni bağlantıda (`State.onAt` değişti ve 10 sn içinde) kart 3 sn görünür. Program sonradan açılırsa (eski bağlantı) çıkmaz. Otomatik
    yeniden bağlanmada da çıkar. Sadece `app.js` (APK gerekir; derlenmedi — sonraki APK'ya girer).
**144.** (14.12.2026) Kullanıcı: «API'siz bot küfür edince mesajını silmiyor, sadece susturdu; çok yavaş; çoğu mesaja cevap vermiyor; eski kayıtları okuyor mu?»
  - Teşhis (koddan): ekrandaki küfür mesajı süzgeçten geçmiş (yazılış farkı — ör. «sikiyin» `gm_hard`'da yoktu; test: `Ejen sikiyin` → None). Mergen onu
    normal mesaj sanıp (eski sürüm + «işlänok») cevap verdi; «6 sagat» susturması aynı kişinin ikinci mesajından (seviye 2 küfür, anne yok) — o mesaj zaten
    yayınlanmadı, ama ilk mesaj chatte kaldı. Tam metin doğrulanmadı (VARSAYIM) — `/aiban` satırı istenecek.
  - `GCHAT_BAD2` sik- köküne `[iy][yý][iy]n` («sikiyin»); yeni `GM_BAD_MOM`: anne kelimesi + `s[iı]k|ske[yý]|skern` («Ejeň sıkeýin»).
    `GM_BAD_L3` bilerek `gm_hard`'a konmadı: «ejem ebemlere gitdi» yanlış tutulurdu. Zararsız 14 cümle test edildi (ejem götürip, ejem sykdy, skacat…) — hepsi temiz.
  - `app_g_purge`: sögünç / 18+ / 31-69 susturmasında o kişinin son 3 dk mesajları + Mergen'in onlara cevabı silinir (relay `del` + Firestore),
    Mergen'in bekleyen cevapları düşer (`gai_skip`, `gai_wait`). `app_gai_post` hangi mesaja cevap verdiğini `RUN["gai_rp"]`'de tutar.
  - `app_gai_run`: gönderirken yazarı susturulmuşsa cevap yok.
  - Öğrenilen cevaplar (API'siz): eski sürümlü telefonda HER soru dışlanıyordu; artık sadece şikâyette (`gai_is_bad`) dışlanır (orada «täzele» cevabı var).
  - `/chatai`: «küfür susturmasında silinen» sayacı. Yavaşlık: koddan kesin neden yok — döngü 10 sn'de bir okuyor; `/chatai`'deki «⏱ Cevap süresi» istenecek.
  - Test: regex (7 küfür / 14 zararsız), purge akışı (son 3 dk + Mergen cevabı silinir, 5 dk önceki silinmez, başka kişinin kuyruğu kalır; ID susturmasında silme yok),
    susturulana cevap yok. Gerçek botta denenmedi.
**143.** (14.12.2026) Kullanıcı: «hâlâ ana bota geliyor AI'ye yazılanlar» (ekranda eski biçim: «7b968e için cevabını yaz», ⚠️ satırı yok).
Muhtemel nedenler: yeni subbot.py yüklenmedi / `/aibot TOKEN TG_ID` yazılmadı / ayrı bota gönderim hata verdi (ör. o hesap botu hiç başlatmadı → «bot can't initiate
conversation»). Sonuncuyu görünür yaptım: ayrı bota gidemezse ana bot mesajında «⚠️ Ayrı AI botuna gidemedi: <sebep> — /aibot», `/aibot` durumunda da son hata.
Test (sahte): Forbidden hatasında ana bota uyarılı mesaj düştü; normal yol testleri yine geçti.

**142.** (14.12.2026) Mergen 1.47.92'ye ısrarla «Final wersiýa» diyordu, yeni sürümü yazanlara da. Kullanıcı: «1.47.92'den sonra elle yüklemek gerekmez,
yeni sürüm kendisi gelir, bekle ve yükle düğmesine bas — bunu desin; yeni sürümle ilgili bütün bilgileri ver». Değişiklik (`APP_AI_RULES`):
«Final / TÄZELENME GIZLIN» maddesi kaldırıldı → «1.47.92 son sürüm DEĞİL; ondan sonra yeni sürüm programa kendisi gelir (Sazlamalar: «Ýüklenýär… %», sonra
«Täzele» → «Gurna»); «1.47.92 Final» deme». `app_ai_rules_base`: «📦 IŇ TÄZE WERSIÝA: <upd_link.ver>» satırı (şimdi 1.48.9) — en yeni sürüm sorulunca onu söyler;
yeni özellikler FAKTLAR'daki maddelerden (🔑 açarlarym, bildirim paneli düğmesi, Premium sadece satıcıdan…). API'siz öğrenilmiş cevaplardan «final» geçenler
kullanılmaz (`glrn_ok`). Uygulamadaki metin de aynı yolu anlatıyor («arka fonda özi ýükleýär (Sazlamalarda görünýär) … «Täzele» … «Gurna»»).
Ali_06: sahibi Premium'u profilinden kaldırıp yeniden verdi — yeni anahtar mesajı telefona gider; gitmezse günlük 141'deki otomatik yeniden gönderme yakalar.

**141.** (14.12.2026) Üç iş (kullanıcının ekran görüntüleri):
1. **AI'ye yazılan özel mesajlar ayrı bota** (`/aibot TOKEN TG_ID`; token + ID sadece bazada — depoya/günlüğe yazılmaz; komut mesajı bot tarafından silinir).
   Bildirimde kişinin son 5 mesajı (🆕 = yeni), düğmeler: «✍️ Jogap ber», «📜 Tüm mesajlar (N)», «🚫 Engelle» (engellenen kişiden bildirim gelmez,
   mesajlar yine geçmişe yazılır; «✅ Engeli kaldır»). Bildirimi yanıtlamak da AI hesabından cevap gönderir. Geçmiş `aidm_hist.json` (bazada değil; kişi başı 80, 500 kişi).
   Ayrı bot `aibot_loop` ile getUpdates (yalnız kayıtlı TG ID'yi dinler); ayrı bota gönderilemezse eski yol (ana bot). `/aibot kapat`, `/aibot` durum.
2. **Mergen «Surat gelmedi, täzeden ugrat»** (WildFalcon_16 2–3 kez Play Protect ekran görüntüsü attı): suratly istekte model hata vermeden suraty görmüyordu.
   Artık cevap suratly mesaja «surat gelmedi / görünmeýär / ýok / фото не…» derse (`GAI_NOIMG`) o model 6 saat suratlarda atlanır, surat başka modele gider
   (görenler öne dizilir); hiçbiri görmezse surat cevapsız kalır, metinler cevaplanır. Test: kör m1 → m2 görüyor; ikinci turda doğrudan m2.
3. **Ali_06: Premium'u var (chatte PREMIUM), ama Premium sunucuları kilitli, «1 sagat»**: telefonda kayıtlı anahtar Premium anahtarı değil (rozet bottaki
   anahtardan geliyor). Telefon ölçüm raporunda (`mt`, 1.47.78+) `pr=false` derken bot o telefona bağlı çalışan Premium anahtarı görürse anahtarı
   yeniden gönderir (`app_prem_resync`; 6 saatte en çok 1; deneme anahtarı ve yetkililer hariç). Neden kayboldu — kesin bilinmiyor (VARSAYIM: güncelleme/anahtar mesajı).
Not: WildFalcon'un ekranındaki «Вредоносное приложение заблокировано» Play Protect uyarısı — AI kuralında cevabı zaten var (Подробнее → yine de yükle).

**140.** (14.12.2026) Mergen selama «wersiýany täzele» diýýärdi (kullanıcı: «insanlar selam bile dese yeni sürüm diyor»). Sebep: 1.48.9 `/taze`den soň
1.48.9-dan köne her telefon `_old` bellikli — Global chat AI prompty her habaryna «📱 KÖNE WERSIÝA» goşýardy, model ony salama-da ulanýardy.
Düzeltme: `gai_is_bad(t)` (GAI_BAD_Q + GAI_R_SLOW) — bellik diňe şikaýat habarynda (işlänok / açylanok / haýal / не работает). API-siz ýol eýýäm diňe GAI_BAD_Q-da aýdýardy.
Test: «Salam hemma», «Salam», «nahili», «Kim bar» → ýok; «vpn islanok», «haýal», «hic biri acylanok», «не работает» → bar.

**139. `/synag dur` cevap vermiyordu (14.12.2026).**
- Ekran görüntüsü: iki kez `/synag dur`, cevap yok. Neden (koddan, VARSAYIM — botun logunu görmedim): ayar kaydedildikten SONRA cevaptan önce
  `app_sync(True)` bekleniyordu; tam yayın `APP_LOCK`'u bekler (başka yayın sürerken dakikalarca).
- Çözüm: ayar kaydedilir, cevap HEMEN gider, yayın arka planda (`create_task`). Test: 3 sn süren sahte sync ile cevap 0.0 sn'de, ayar `on: False`, sync arkada bitti.
  Not: ilk `/synag dur` büyük ihtimalle ayarı zaten kaydetti (cevap gecikti).

**138. 20 dakikalık deneme Premium'u kapatma (14.12.2026).**
- Soru: «20 dakikalık testi kapatabilir miyiz?» Bulgu: zaten var — botta `/synag dur` (açmak `/synag ac`). Kapalıyken `#tvtr: 0` → uygulamada
  «🎁 … mugt synap gör» düğmesi görünmez (app.js `trOn`), bot `trialme` isteğini reddeder (`app_self_trial` → off). Satıcının 15 dk denemesi ayrı, etkilenmez.
- Eksik: AI kuralları (APP_AI_RULES) hâlâ «20 minut mugt synap gör» anlatıyordu. `app_ai_rules_base`: deneme kapalıysa «MUGT SYNAG HÄZIR ÖÇÜK — teklip etme»
  satırı eklenir (açıkken eklenmez — test edildi).

**137. `/gonder` GitLab adresiyle çalışmıyordu (14.12.2026).**
- Hata (ekran görüntüsü): `/gonder` → «… cevap vermedi (ya da dosya adında sürüm yok)». Neden: sürümü linkteki dosya adından / Content-Disposition'dan
  okuyordu (`apk_head_ver`); GitLab linki `…/raw/<commit>/TurkmenVPN.apk` — adda sürüm yok.
- Çözüm: yayındaki sürüm (`upd_link` ver + url) varsa onu kullanır; yoksa eski yol. İnen dosya «PK» ve ≥5 MB değilse gönderilmez.
- Test: gerçek GitLab linkinden indirip (37 MB) sahte Telegram'a gönderdi; dosyanın SHA-256'sı derlenen 1.48.9 ile aynı (5815480…), chan_apk = 1.48.9.

**136. `/indir gizle` — bot GitLab grup/proje adını kendisi değiştirir (14.12.2026).**
- Kullanıcı: ayar linki 404 («o hesapta yok artık»). Kontrol (girişsiz API): proje duruyor, açık, raw 206 — tarayıcıda BAŞKA bir GitLab hesabı açık
  (yetkisiz hesaba GitLab 404 verir). Proje, token'ı botta olan hesapta.
- Çözüm: `gl_hide()` — botun token'ıyla `PUT /projects/{pid}` (ad/yol `app`) + `PUT /groups/{id}` (ad `TMVPN`, yol `tmvpn-xxxxx`, alınmışsa
  başka rastgele, 6 deneme), sonra `gl_web_fix` + app_sync + yeni link. APK yüklenmez, yayın değil. Kişisel hesapta ise hata mesajı.
- Test (sahte GitLab, ilk grup yolu «alınmış»): proje + grup değişti, gl.web ve upd_link yeni adreste, eski ad yok; 2. kez «zaten değişmiş».
- Gerçekte çalıştı (kullanıcı /taze 1.48.9'dan SONRA yaptı): yeni adres `tmvpn-…/app`; yeni main linki 206 «PK», tam dosyanın SHA-256'sı derlenen 1.48.9 ile aynı;
  eski adres (main ve commit yolu) 301 → yeni adres (takip edince 206) — eski #tvul'u almış telefonlar da indirebilir. Yayın etkilenmedi.

**135. GitLab adresinde sahibin adı — gizleme (14.12.2026).**
- İstek (ekran görüntüsü): sitedeki «Saýta gir / Ýükle» → Google yönlendirme sayfası GitLab linkini gösteriyor, içinde sahibin adı (grup / proje adı).
- Kontrol (girişsiz, herkesin gördüğü): ad SADECE grup ve proje adında/yolunda. Commit yazarı başka bir takma ad (ad değil); README boş; üye listesi girişsiz kapalı (401).
  Kısaltıcı / yönlendirme çözüm değil — Google sayfası ve Chrome indirme listesi son adresi gösterir.
- Çözüm: kullanıcı GitLab'da proje + grup adını/yolunu nötr bir adla değiştirir (doğrudan ayar linkleri verildi). Bot: `gl_web_fix()` — `/projects/{pid}`
  (pid değişmez) yeni `web_url`'yi alır; `gl.web` ve `upd_link.url` (uygulamaların `#tvul`) yeni adrese geçer, app_sync. APK yeniden yüklenmez.
  `/indir`, `gl_put`, `gl_files`, `gl_test_put` başında çağrılır. `/indir` adres değişince «sitedeki düğmeye YENİ linki koy» der.
- Test (sahte GitLab): yeni adres kaydedildi, upd_link yeni adreste, commit/yükleme yok, linklerde eski ad yok; 2. çalıştırmada tekrar mesaj yok.

**134. Bildirim paneli düğmesi programmasız açar / kapatır — uygulama 1.48.9 (14.12.2026).**
- İstek (ekran görüntüsü): perdedeki «Türkmen VPN» düğmesine basınca program açılıyor, sonra bağlanıyor — açmadan çalışsın / kapansın.
- Bulgu: `Tile.onClick` bağlanırken HER ZAMAN `MainActivity` (`Main.GO`) açıyordu. Kapatma yolu zaten doğrudan (`Svc.STOP`) — kodda program açmıyor.
- Çözüm (`Tile.kt`): `direct()` — `Sub.load` (soğuk süreç), sonra Main.connect'in engelleri: göç, ban, susturma, hazır güncelleme, Free açılış
  ölçümü bitmemiş (`warming && !freeReady`), VPN izni yok (`VpnService.prepare != null`) → bunlarda program açılır (eski davranış). Yoksa
  `startForegroundService(Svc)` — sunucu seçimini Svc zaten kendisi yapıyor (premFirst / freeFirst canlı ölçer). Hata olursa (sistem arka plandan
  başlatmaya izin vermezse) yine program açılır. Kapatma da runCatching + yedek.
- APP_AI_RULES: perde düğmesi maddesi. 1.48.9 derlendi (versionCode 212), imza SHA-256 38d53222…, `apk` dalı tek commit, curl SHA aynı.
- Telefonda denenmedi (emülatör yok) — kullanıcı deneyecek.

**133. `/indirtest` menüde; test linki düz link (14.12.2026).**
- İstek: link kod kutusunda değil düz link olsun; `/indir test` menüde `/start` yanında; menüdeki boşluk kalksın.
- Telegram komut adında boşluk olamaz → yeni `/indirtest` (= `/indir test`), `FO_CMDS`'e eklendi (sadece sahiplerin menüsü; herkesin menüsü yine sadece `/start`). CMD_HELP eklendi.
- Link mesajı `<code>` olmadan → Telegram dokunulabilir link yapar.
- Menü altındaki boşluk Telegram uygulamasının kendi paneli (bottan yüksekliği ayarlanamaz) — kullanıcıya söylendi.

**132. `/indir test` — yayınlanmamış APK'ya VPN'siz (GitLab) link (14.12.2026).**
- İstek: «indirme linkini GitHub'dan değil, VPN'siz siteden ver». Bulgu: sitenin linki (GitLab `…/-/raw/main/TurkmenVPN.apk`) sadece YAYINDAKİ sürümü verir
  (`/indir` → `site_apk_pub` = `upd_link`); 1.48.8'i oraya koymak = yayın (kullanıcı «yayınla» demedi). GitLab token'ı sadece botta — Claude yükleyemez.
- Çözüm (bot): `/indir test` → GitHub `apk` dalındaki son APK (`gh_apk`) indirilir, SHA-256 kontrol edilir, GitLab'a `test/TurkmenVPN-<sürüm>.apk` olarak tek commit
  ile konur (önceki test dosyası aynı commit'te silinir — proje büyümez; `gl_test`). `TurkmenVPN.apk`, `gl.ver`, `upd_link`, `#tvul` DEĞİŞMEZ → site ve uygulamalar eski sürümde.
  Link kontrolü Range 0-1 → «PK». CMD_HELP güncellendi.
- Test (sahte GitLab): 1.48.8 → `test/…1.48.8.apk` create; 1.48.9 → create + 1.48.8 delete tek commit; site dosyası ve gl.ver/upd_link aynı kaldı.

**131. Öğrenme sınırsız; 🔑 çizilmiş ikon; açar penceresi sade; satıcıda ID / ❄️ çakışması — bot + uygulama 1.48.8 (14.12.2026).**
- «Öğrenmede limit var mı, limitsiz öğrensin»: tek sınır `GLRN_MAX = 4000` (eskiler siliniyordu) — kaldırıldı. Kayıt büyüyünce arama yavaşlamasın diye
  `glrn_find`'a ön eleme: ortak kelimesi olmayan kayıt atlanır (o durumda benzerlik en çok 0.5 < 0.65 — sonuç değişmez). 20 bin kayıt, en kötü durum: 0.43 sn.
  Not: «kaydedilen 3, kullanılabilir 1» sınır değil — alıntılı / isimli / sayılı / bağlamlı cevaplar bilerek API'siz kullanılmıyor (yanlış yerde yanlış cevap olmasın).
- Açar penceresi: «Häzir işleýär» / «Premium gutaranda…» yazılarının arka kutusu kaldırıldı → renkli nokta + yazı (yeşil / sarı). Premium satırı altın kart, kod yok.
  📋 emoji yerine çizilmiş kopyala ikonu; başlıkta çizilmiş anahtar.
- 🔑 emoji yerine çizilmiş altın SVG anahtar; düğme ❄️/🎵 düğmeleriyle aynı stil (36 px, ince altın çerçeve). Premium yazısı ile arası 10 px, Premium yazısı
  uzayınca / kısalınca / hiç yokken anahtar onun yanında kalır (flex satır).
- Kendi kontrolümde bulunan ESKİ hata: satıcı hesabında ID düğmesi (top 172) ❄️/🎵 düğmelerinin (top 176) üstüne biniyordu → satıcıda ❄️/🎵 218'e iner (`nyTop`).
- Test: `tools/test_ui_1487b.js` — 10 durum (Premium 5 / 120 gün, uzun @nik, Free, Premium yazısı yok, satıcı, sahip ♾, RU, TR): anahtar ve üst bölgedeki
  bütün düğmeler birbiriyle çakışmıyor, aralık 10 px, ekran dışına taşmıyor — 60/0. `test_ui_1487.js` 20/0, `test_ui_1486.js` 18/0. Ekranlara tek tek bakıldı.
- CLAUDE.md: «Kalite» kuralı (profesyonel özen, emoji yerine çizim, her durumu düşün, vermeden önce kendin gör ve hata ara).

**130. Kurallar resmi, «3-5 minut» yazısı kaldırıldı, ana menüde 🔑 açarlarım, Premium sadece profilden — bot + uygulama 1.48.7 (14.12.2026).**
- Kullanıcı (ekran görüntüsü): kurallar penceresinde resim yok, sadece kısa yazı. Neden (koddan): telefondaki sabit kayıt eski botun yazdığı — `f` (tam metin) yok,
  `pi` (resim) yok; bot sabiti sadece 250 mesaj / 4 sa'te yeniler. Çözüm: `GCHAT_RULES_V` 3→4 (bot güncellenince bir kez yeniden sabitler, resim + `f` ile);
  ayrıca kurallar resmi uygulamanın içinde (`assets/ui/img/rules.webp`, botun `GCHAT_RULES_IMG`'i ile aynı) — standart kurallar sabitinde (`n` = «Chat düzgünleri»,
  metin «Gadagan:…» / «📜 Global chatyň düzgünleri…») bot resim koymasa da pencerede resim görünür. Başka sabitlerde resim yok.
- «Kodlar täzelenýär, takmynan 3-5 minut…» yazısı kaldırıldı (kullanıcı: listede zaten sadece çalışan kodlar var). Sadece internet yoksa «Internetiňiz ýok».
- «7 gün yzly-yzyna» açarı nerede? Açar kendisi konur (Premium varsa durur). Artık ana menüde Premium düğmesinin sağında tegelek 🔑 düğme: basınca yarı saydam
  pencerede açarlar (şimdiki «🟢 Häzir işleýär», Premium sırasında duran «⏸ Premium gutaranda özi dowam eder», eski çalışanlar; süresi dolanlar gösterilmez);
  açar yoksa 7 gün sowgat açıklaması. Sadece ✕ kapatır. `keyInfo` duran açarı (`pz`) ve her açarın süresini de verir.
- «Premium açarla alınamasın, sadece profilden» — bulunan açık (koddan): kullanıcı Premium açarını «Açary aýyr» ile telefondan çözünce (`kunbind`) açar boşa düşüyordu;
  başkası o açarı yazıp Premium alabiliyordu. Düzeltme: Premium açar çözülmez (`kunbind` Premium'da hiçbir şey yapmaz); `ka` Premium açarı yeni telefona bağlamaz (`kbad`);
  önceden çözülmüş (telefonsuz) Premium açarlar `#tvk` listesine yazılmaz (eski uygulamalar da alamaz). Uygulama 1.48.7: başka telefonun Premium açarı yazılınca
  «👑 Premium açar bilen alynmaýar. Premium-y diňe satyjy profiliňizden açýar» (`checkKey` → `pprof`).
- Kullanıcı seçimi (soru): programdaki «Satyn al» Premium vermesin. Uygulamada o sayfa 1.33'ten beri kapalı; bot artık `buy` siparişini kabul etmiyor
  (`{"k":"buy","ok":false,"why":"off"}`). Dereje sowgady (seviye Premium günleri) kullanıcı seçimiyle olduğu gibi kaldı.
- APP_AI_RULES: Premium açarla alınmaz / sadece satıcı profilden, 🔑 düğmesi, «3-5 minut» yok.
- Kullanıcı (sonra): `/mergen ogren gor` cevap vermiyor. Sebep: cevap HTML'de çiğ `<kimlik>` — Telegram reddediyor (Komutlar'daki hatanın aynısı). `&lt;kimlik&gt;` yapıldı.
- Kullanıcı: «birinde Premium dowam eder, diğerinde key ile Premium açık — anlamadım». Premium içeride gizli bir açar olarak tutuluyor (satıcı profilden açınca bot
  telefona kendisi koyar; kullanıcı yazmaz). 🔑 penceresinde artık Premium açar gibi gösterilmez: «👑 Premium · satyjy açdy (açar däl) · N gün galdy», kod ve 📋 yok.
  Sowgat açarı ayrı satır: «⏸ Premium gutaranda özi dowam eder». Test 20/0.
- Testler: `tools/test_ui_1487.js` 19/0 (🔑 yeri — Premium'un sağında, ID ile çakışmıyor; pencere listesi; açarsız metin; kurallar resmi pi'siz; başka sabit resimsiz;
  pprof mesajı), `test_ui_1486.js` 18/0, bot senaryosu (Premium kunbind tutulur, hediye kunbind çözülür, eski Premium `ka` → kbad, `#tvk`'da yok, `buy` → off), Mergen 127/0.

**129. Premium varken açar yasak + açar «durur»; bağlanınca 3 sn yazı; kurallar penceresi — bot + uygulama 1.48.6 (14.12.2026).**
- İstek: «20 dk Premium ya da satın aldıktan sonra key kullanımını yasakla — Premium zamanını yükseltiyorlar; açık keyi varsa durur, Premium bitince devam eder».
- Bulunan açıklar (koddan): (1) `app_prem_give` telefondaki HERHANGİ bir açarı (sowgat / dost açarı dahil) Premium'a çevirip süresini topluyordu —
  7 günlük sowgat açarı + 1 gün Premium = 8 gün Premium. (2) `app_grant_days` (satın alma + dostuna gün hediyesi `kgift`) herhangi bir açarı uzatıyordu —
  dost hediyesi Premium'u uzatıyordu, satın alınan Premium günleri bazen sowgat açarına gidiyordu. (3) `kgift` gönderen Premium günlerini de verebiliyordu.
- Bot: Premium sadece Premium açarı uzatır; normal açar Premium süresi kadar uzatılır = «durur» (`app_key_pause`, synag 15/20 dk dahil).
  `app_grant_days`: «buy» → Premium açar, diğerleri → normal açar. Premium varken gelen yeni normal açar (sowgat / dost / kgift) Premium bitene kadar bekler
  (`app_prem_left` + `app_key_make`). `kgift` sadece normal açardan.
- Uygulama 1.48.6: Premium (açarla) varken «Açar ýaz» → «👑 Premium wagtynda açar ýazyp bolmaýar…» (`checkKey` → `prem`). Premium gelince eski normal açar
  `pkey`'de saklanır, Premium bitince kendisi geri konur (`Lic.resume`, abonelik listesi yüklenmeden / açar listede yokken dokunmaz).
- Bağlanınca kart: 15 sn → 3 sn; metin «Eger hiç zat açylmasa — VPN-i öçürip täzeden ýakyň, özi başga ýurda birikýär» (RU/TR de).
- Kurallar sabiti: basınca yarı saydam pencere (bulanık fon), tam metin (bot `#tvpin` içine `f` = tam kurallar; « · » maddeleri alt alta), resim varsa
  pencerede; sadece ✕ kapatır (fona basmak kapatmaz).
- APP_AI_RULES: Premium'da açar kuralı + 3 sn yazı + kurallar penceresi (sürüm numarasız).
- Testler: bot senaryoları (kgift / buy / trial / gift sırasında Premium) ✓; `tools/test_ui_1486.js` 18/0 (3 sn kart, pencere, ✕, resim, Premium mesajı).

**128. Mergen API cevaplarından öğreniyor + «Komutlar» düğmesinin 2. sebebi (14.12.2026).**
- İstek: «API'li AI'nın her cevabını kaydetsin, aynı cevaptan 2-3 tane üretsin; API yokken farklı yazılmış benzer sorulara bunlardan cevap versin» (sahibi 1 gün API'yi açıp test edecek).
- Kayıt: API açıkken Mergen'in Mergen'e yazılan / soru mesajlarına verdiği her yazılı cevap `gai_learn.json`'a (baza yanında, ana veritabanında değil;
  yedeğe girer) — soru, cevap, alıntı / devam / foto / sahip komutu / eski sürüm / isim geçiyor mu işaretleriyle.
- Varyant: arka planda (en sık 2 dakikada bir, 12'lik paket) AI her soruya 3 farklı yazılış + cevaba 2 farklı söyleyiş üretir (`glrn_vary_job`).
- Kullanım (API kapalı): elle yazılmış kurallar önce; onlar «bilemok» ya da sessizlik verirse ve mesaj Mergen'e yazıldıysa (alıntısız, devam değil)
  en benzer kayıtlı soru aranır (`glrn_sim`: 3-harf + kelime Jaccard, eşik `GLRN_MIN`=0.65). Sadece bağlamsız cevaplar: alıntı/devam/foto/sahip/eski sürüm yok,
  cevapta kişi adı, rakam, @ yok; aynı dil (TM/RU).
- Eşik ölçümü: fiji korpusunda 400 «öğrenilmiş» soru × 8000 test sorusu — 0.55–0.60 aralığında yanlış çiftler var («Name ucin aldylar» ↔ «Name ucin»), 0.65+ temiz.
- Sahip: `/mergen ogren` (sayılar), `gor` (son 15), `sil <kimlik>` (yanlışı kapat), `kapat` / `ac` (API'siz kullanım).
- Komutlar düğmesi: uzunluğa ek olarak `/mergen` açıklamasındaki ham `<ad>`, `<metin>`, `<alan>` Telegram HTML'de «unsupported tag» hatası veriyordu → `&lt;…&gt;`;
  ayrıca HTML hatası olursa parça etiketsiz gönderilir (düğme artık hiç sessiz kalmaz). Test: CMD_HELP'te HTML dışı etiket yok.
- Test: `tools/test_mergen_rules.py` 127/0 (sahte AI ile kayıt → varyant → API'siz cevap); `app_gai_run` uçtan uca (kayıt + arka plan varyant).

**127. Mergen / «Admine ýaz» AI: ulanyjynyň wersiýasy (14.12.2026).**
- İstek: «eski sürümü kullanıp benim VPN çalışmıyor diyenler var — AI profilinden sürümünü bilsin, önce onu kontrol etsin».
- `app_dev_old(a, dev)`: telefonun sürümü (`devs[dev].ver`) son sürümden (`upd_link.ver`) eskiyse True; biri bilinmiyorsa False (hiçbir şey demez).
- Global chat: `app_gai_run` her mesaja `_old` koyar. API'siz Mergen: şikâyet (`GAI_BAD_Q`) ve yavaşlıkta eskiyse «Programman kone, ilki tazele: da.gd/tmvpn2»
  (3 varyant + RU); güncelse eski cevaplar aynen. API'li Mergen: mesaj satırına «📱 KÖNE WERSIÝA … ilki täzelemegi aýt» notu.
- «Admine ýaz» AI: «ULANYJY HAKDA» satırına aynı not (zaten sürüm + son sürüm görüyordu, şimdi talimat da var).
- Sürüm numarası cevaba yazılmaz (eski kural). Test: `tools/test_mergen_rules.py` 114/0.
- VARSAYIM: «eski» = son yayınlanan sürümden küçük. Yeni sürüm yayınlandığı ilk saatlerde herkes «eski» sayılır — sorun olursa söyleyin, eşik koyarım.

**126. Bot: «📋 Komutlar» düğmesi açılmıyordu + sıralama + menü (14.12.2026).**
- Sebep: komut listesi tek mesajdı, uzunluğu Telegram sınırını (4096) aşıyordu → gönderim hata veriyordu, düğme «cevapsız» görünüyordu.
- Çözüm: `cmd_list_parts` / `send_cmd_list` — liste ≤3900 karakterlik parçalara bölünür, açıklama düğmeleri son parçada.
- Sıralama: `CMD_DATE` (her komutun depoya ilk girdiği tarih, `git log -S`) → eskiler üstte, yeniler altta; listede olmayan yeni komut en alta düşer. Düğmeler de aynı sırada.
- 3 çizgili menü: sadece `/start` (herkes + kurucular `FO_CMDS`). Diğer komutlar /vpn ve «📋 Komutlar»da.
- Test: sahte uygulama ile 47 komut → 2 parça (3752 + 653), ilk /start, son /apikapat.

**125. Mergen: «nähili täzelikler / VPN nähili üýtgedi» + «7 gün doldy, açar nirede» (14.12 öğlen, sadece bot)**
- Skrinşotlar: «Nahili täzelikker girizildi» → «Hudaya sukur, ozun nahili», «Vpn nahili uýtgedi» → «Sukur, sen nahili» (hal-hatır sanılıyordu);
  «7 gün girdim bermedi 2 günlük açary» + sowgat sayfası resmi (sayfada «7 gün doldy — 2 günlük açar berildi»). Kullanıcı: «ai: uýtgeşik zat ýok,
  VPN-ler gowy işläp başlady, Free-däki kodlar göni çatylýa gibi yazsın; 7 gün bitince açarı nereden alacağını öğret — bizim ai'de de xAI'de de».
- Koddan: 7. günde bot 2 günlük açarı KENDİ ekler (`k: key`, why=gift) — ya yeni açar ya mevcut açarın +2 günü; görmek: Menýu → «Açar ýaz»
  sayfasının altı «Häzirki açar: N gün galdy» (`keyCur`). Kullanıcının bir şey yazması gerekmez.
- `subbot.py`: API-siz niyetler `upd` (täzelik / üýtgedi + VPN/wersiýa/kod bağlamı + soru) ve `gift` (sowgat / 7 gün / 2 günlük açar + bermedi /
  nirede / nädip…) — Mergen'e yazılınca ve chatteki sorularda; «Name tazelik» (hal) ve «taze wersiýa nireden» (yükleme linki) eskisi gibi.
  `APP_AI_RULES` (xAI Mergen + «Admine ýaz» AI): açarın kendisi eklendiği ve nerede göründüğü; «nähili täzelikler» cevabı (sürüm numarası yok,
  güncellemelerin nasıl geldiğinden söz yok — TÄZELENME GIZLIN kuralı korunur).
- Test: `tools/test_mergen_rules.py` 110/0; sohbet ölçümü %1.5; fiji örneğinde (60 bin, tag True ve "q") yeni niyetler 0 kez tetiklendi.

**124. Mergen emojileri seyrek — 4 yazılı cevabın sadece birinde (14.12 akşam, sadece bot)**
- Kullanıcı: «Çoğu yerde lazım değil o emojiler, bazen kullan».
- `subbot.py`: `gai_emo_thin` — Mergen'in yazılı cevabından (API'li ve API'siz, chat sessizken yazdıkları, susturma mesajları) emojiler silinir,
  her `GAI_EMO_EVERY`=4 cevabın birinde kalır (sayaçla, rastgele değil). Cümle ortasındaki emoji virgüle döner («okap otyryn 😄 sen» → «okap otyryn, sen»).
  Sadece emoji olan cevap (👍 / 😂 tepkisi) değişmez. API modu için kurallara: «köp jogapda emoji ÝOK, käte bir emoji».
- Test: `tools/test_mergen_rules.py` 102/0 (+4 emoji testi); e2e `app_gai_run`, t_fix 12/0, t_pinloop 9/0, `/mergen bilgi` 8/0.

**123. Küfür susturma mesajının sonundaki 😤 kaldırıldı (14.12 akşam, sadece bot)**
- Kullanıcı: «Bezzim 93, 24 sagat dync al jigim, dilin hapalanypdyr 😤 — bu sondaki emoji lazım değil».
- `subbot.py`: `GM_SAY_HARD` 4 şablonun sonundaki 😤 silindi; AI kurallarındaki aynı örnekler (sögünç / GAHAR) de emojisiz — model kopyalamasın.
  Dosyada artık 😤 yok. Kontrol: `gm_say(…, "bad", 24)` çıktıları emojisiz; `tools/test_mergen_rules.py` 98/0.

**122. Mergen'e «Premium / VPN gowy işleýärmi», «Ms gowymy», «haýsy serwer gowy» (14.12 akşam, sadece bot)**
- Skrinşot (yazısız): «Premium gowy isleyami sende» → «Bas sahypada Premium bas, satyja yaz» (satın alma tarifi — soru «iyi çalışıyor mu» idi);
  «Gowy işleýâmi diyyan» → aynı «Mende isleya…» tekrar; alıntısız «Ms gowymy» → cevap yok.
- `subbot.py`: yeni niyet (`GAI_R_VOK` + bağlam `GAI_R_VCTX`): mesajda ya da Mergen'in önceki cevabında VPN sözü (vpn, serwer, Premium, ms, kod,
  Awtomatik…) + «işleýämi / gowumy / haýsy gowy» → `v_prem` («Hawa, Premium gowy isleya 👍»), `v_ms` («Mende ms gowy 👍»), `v_best` («Awtomatik sayla,
  ozi iň gowusyny tapya»), `v_ok` («Hawa, mende gowy isleya 👍»). Premium satın alma soruları («nädip almaly», «bahasy») eskisi gibi satıcıya.
  «sen işleýäňmi» iş sorusu olarak kalır. Hata da düzeldi: `GAI_R_VPNW` «vpn»i `gai_ph` sonrası («wpn») görmüyordu → «vpn gowmy» hal-hatır sanılıyordu.
- Fiji örneği (60 bin, tag True): ilk sürüm «Senem isleýäňmi», «Kellaň gič işleýämi» gibi 25 mesaja VPN cevabı veriyordu → VPN sözü şartı eklendi,
  kalan: sadece «Haýsy server» (3). Test: `tools/test_mergen_rules.py` 98/0; t_fix 12/0, t_pinloop 9/0, `/mergen bilgi` 8/0; sohbet ölçümü %1.5.

**121. Mergen kendini tanıyor (iş, okul, takım, yemek…) + alıntısız devam mesajına cevap (14.12 akşam, sadece bot)**
- Skrinşotlar: «Nirde işleýäň» → «Isleyan, bos wagt chatda», «…bir işde işleýäňmi» → «Okuwy gutardym, isleyan» (kullanıcı: «kendi hakkında hiç bir
  bilgisi yok gibi»); sonra sahibin alıntısız «Ok», «Vpn isleyami sende» mesajlarına hiç cevap yok («illa ismini yada alıntı ile yazınca mı»).
- Neden (2. sorun): sahibin telefonundan yazılanlar Mergen'e sadece adı / alıntı / «AI…» ile gidiyordu (`app_gai_pick`, 7.12 kuralı); 118'deki
  «alıntısız devam» sadece `gai_rule` içindeydi, sahibin mesajı oraya hiç ulaşmıyordu; ayrıca devamda VPN soruları hariçti.
- `subbot.py`: Mergen birine cevap verdiyse o kişinin (sahip dahil) 3 dk içindeki alıntısız mesajı Mergen'e yazılmış sayılır (`app_gai_pick` → tag True +
  `_fu` = Mergen'in o kişiye son cevabı, alıntı yerine; `GAI_R_FU` 120 → 180 sn; süre sadece yazılı cevapta yenilenir). Devamda sadece tanınan niyet /
  VPN cevabı / «ok» → 👍 — «Bilemok» ve rastgele 👍 YOK, «iýdiňmi / gitjekmi» soruları ve «Ahmet nirde» de yok (başkasına olabilir). Başkasına alıntılı
  mesaj sayılmaz. «Vpn isleyami sende» → «Mende isleya, Awtomatik sayla»; alıntısız «Nirde» (Mergen «…isleyan» dedikten sonra) → iş yeri.
  Not: devam sadece API-siz modda (`/apikapat`); API açıkken `gai_to` yazılmaz.
- `subbot.py`: `GAI_FACTS` — Mergen'in bilgileri (yaş, nereli, iş, iş yeri, okul, boş vakit, takım, yemek, şarkı, evli mi). Varsayılanları ben uydurdum
  (IT kompaniýasy, kompýuter ugry, Real Madrid, palow…); sahibi botta `/mergen bilgi <alan> <metin>` ile değiştirir (bazada `gai_facts`; `sifirla`).
  Yeni niyetler: iş yeri («nirde / haýsy işde işleýäň»), okul («nirde okaýaň», «okaýaňmy»), takım, yemek, şarkı, hobi, «özüň barada aýt / tanyşalyň»;
  Mergen'in «Isleyan…» mesajına «Nirde?» → iş yeri. Fiji örneğinde (60 bin satır, tag True) gevşek eşleşmeler daraltıldı: «gel tanyşaly» (kızlara),
  «işleýäni barmy / haýsy işleýär / nähili işleýär» (VPN) iş sayılmaz; «nahar etýän gyzlary halaýaňmy» yemek değil. Konum / yaş cevapları da bu bilgilerden. API modunda bilgiler kimliğe eklenir (`gai_rules`).
  `/mergen kimlik` ile başka kimlik yazılmışsa (ve `/mergen bilgi` yoksa) bu bilgiler kullanılmaz — kimlikle çelişmesin (`gai_facts_own`).
- Test: `tools/test_mergen_rules.py` 90/0 (skrinşot durumları + sahibin devam mesajı + devamda susma); `/mergen bilgi` 8/0; t_fix 12/0, t_pinloop 9/0; sohbet ölçümü %1.5
  (değişmedi). t_kimlik'teki 3 ❌ önceden de vardı (eski kimlik metni «Aşgabatly» — eski scratchpad testi).

**120. Mergen'e «…dyňmy / …jakmy» soruları — «Düşünmedim» yerine insan gibi cevap (14.12 akşam, sadece bot)**
- Skrinşot (yazısız): «Maryda bolup gördüňmi» → «Dusunmedim, anygrak yaz», «Mara gidip gördüňmi» → «Bilemok dos 🤷». Açık soruya «anlamadım» demek
  yazanı suçluyor gibi — insan böyle demez.
- `subbot.py`: Mergen'e yazılan 2. tekil şahıs soruları: geçmiş («…dyňmy»: iýdiňmi, gördüňmi) → «Yok heniz, sen?»; yer adıyla (Mary, Balkan, Türkiýe…)
  → «Heniz yok, gowymy ol yer?»; gelecek («…jakmy») → «Nesip bolsa»; şimdiki («…ýaňmy») → «Kawagt 😄»; «düşündiňmi» → «Howa, dusundim».
  «bilýäňmi / işleýärmi / bolýamy» bu kalıba girmez. «Düşünmedim, anygrak ýaz» cevabı tamamen kaldırıldı (yerine «Bilemok, sen nahili pikir edyan?»).
  Ayrıca: «nireden sen» → «Asgabat, Parahat 7» (önce sadece «nirden»); «Messi gowumy» → hal hatır değil, futbol cevabı; Mergen'e «serwer işleýärmi»
  → «Mende isleya, Awtomatik sayla». Bu sorular alıntısız devam mesajlarında (2 dk) kullanılmaz — sadece Mergen'e doğrudan yazılınca.
- Test: `tools/test_mergen_rules.py` 59/0; t_pinloop 9/0, t_fix 12/0; sohbet ölçümü değişmedi (%1.5). t_pin/t_mergen'deki 6 ❌ = 119'da
  değiştirilen eski rayting kuralının (öndekinin sayısı) eski scratchpad testleri — beklenen.

**119. Raytingde Mergen'in dost sayısı balına göre (14.12 akşam, sadece bot)**
- İstek (skrinşot «Iň köp dost çagyranlar»: Mergen 264, sahip 264): «neden aynı — bal kaçsa ona göre insan sayısı yazılsın, bot bile olsa admin bile olsa».
- Sebep: 117'de Mergen'in sayısı öndeki kişiden kopyalanıyordu. Şimdi `app_top`: sayı = derejesinin alt bal sınırı / 50 (her çağrılan dost +50 bal),
  ör. 12-nji dereje 10000 bal → 200 dost, 14 → 400, 20 → 2800; yeri bu sayıya göre (eşitse gerçek kişi önde). Gerçek kişilerin sayısı değişmedi
  (çağrılan + sahibin verdiği bal / 50). Kontrol: sahte veriyle lv 12/1/14/20 → 200/1/400/2800, liste azalan sırada.

**118. API-siz Mergen insan gibi konuşuyor — gündelik niyetler, «Yokarkyň näme» → kurallar, çağrılınca susmuyor (14.12, sadece bot)**
- İstek (2 skrinşot): «Mergen» → «How» dedi; «Yokarkyň näme» (Mergen'e alıntı, üstteki kurallar resmi) → cevap yok. Kullanıcı: «AI'sız olmayacak gibi,
  ama geliştirebiliyorsan bütün gücünle insan gibi yap». API kapalı kalıyor (`/apikapat ac` ile açılır).
- Fiji chat dışa aktarımından (527 bin mesaj, sadece scratchpad'de; depoya girmedi) 156 bin «mesaj → cevap» çifti çıkarıldı, küfür/isim/link/numara
  süzülünce 74 bin kaldı. Bulgu: çiftler bağlamsız ve gürültülü (ör. bir dert mesajına alakasız tek kelime; benzerlik araması alakasız
  cevap) — bu yüzden çiftler doğrudan KULLANILMADI, ayrı dosya da yapılmadı. Sadece en sık kalıplar (salam → waleykum / gowmy, gowmy → gowy sen gowmy,
  şükür → hemişe şeýle bol, gowy bol → senem…) okunup Mergen'in cevapları elle yazıldı.
- `subbot.py`: `gai_intent` + `GAI_R_ANS` (niyet → TM/RU cevaplar, son 2 cevap tekrar etmez `gai_rpick`): selam / salamaleýkum / waleýkum, hal hatır
  (soru + «gowy, sen?» cevabı), hemişe gowy bol → senem, gijäň rahat / ertiriň haýyrly, näme edýäň, işiň/okuwyň, nirde sen, adyň, öýlendiňmi,
  zerikdim, degiş (5 kısa fıkra), gülme → 😂 tepki, övgü / kaba söz, futbol / Messi–Ronaldo, PUBG oýnaýaňmy (şikayet değilse), näme täzelik,
  kömek et, imtihan gutlag, hoş / gidýän, howa / ýok → 👍. «ýokarky / düzgün / bu näme» → kurallar (sabit kurallar ya da ctx'te 📜 varsa).
  Şahsi sorular sadece Mergen'e yazılınca (chatta başkasına sorulmuş olabilir). Mergen'e yazıp anlaşılmazsa artık susmuyor: soruysa «Bilemok dos 🤷» /
  «Düşünmedim, anygrak ýaz», değilse 👍 tepki. Ortak «Salam hemmä» / «gijäň rahat» / «skuçno» (kimseye değil) — 3 dakikada en çok bir cevap.
  `app_gai_rules_answer` artık chat bağlamını (ctx) alıyor. Not: `gai_norm` çift harfi tekler («hello» → «helo», «hayyrly» → «hayrly», «Messi» → «mesi»)
  — eski `GAI_R_HI`'deki «hello» hiç eşleşmiyordu, düzeltildi. Cevaplarda «» yok (sahibin kuralı).
- Danışman incelemesinden sonra (aynı gün): Mergen'e yazılmamış sohbete az karışsın — chatta tek «gowmy» / «gowy sen gowmy» (iki kişinin selamlaşması)
  cevapsız; ortak selam / hal / täzelik / zerikdim 3 dakikada bir; «degişli», «prikol tutdunmy», «yatdym» artık fıkra / gijäň rahat sayılmaz.
  VPN / program sözü geçen mesaja kişisel cevap yok («gowy serwer haýsy», «satyjy nirde», «kod nirde»); «sen gowy däl» → övgü teşekkürü yok;
  kötü habere («telefonym döwüldi») 👍 yok. Mergen bir kişiye cevap verdiyse o kişinin 2 dk içindeki alıntısız sonraki mesajı da ona sayılır
  (sadece niyet varsa). Sahip `/mergen kimlik` ile başka kimlik koyarsa iş / evlilik / futbol / PUBG cevapları verilmez. Ölçüm: fiji'den rastgele
  60 bin gerçek sohbet mesajı (Mergen'e yazılmamış gibi) → kısıtlamasız %3.1 → %1.5 cevap (%70'i tek «Salam»; canlıda 3 dakikada bir).
- Test: yeni `tools/test_mergen_rules.py` 49/0 (skrinşot durumları + yukarıdakiler); eski t_pin 24/0, t_pinloop 9/0, t_fix 12/0, t_mergen 76/0; uçtan uca
  `app_gai_run` (sahte post/react): «Mergen» → yazı, «Yokarkyň näme» → kurallar, «howa» → 👍 tepki, «nm edyan» (chata) → sessiz.
- Kalan: küfür denetimi (`gmod_ai`) hâlâ API kullanıyor (API kapalıyken sadece regex); genel bilgi sorularına («paýtagt näme») Mergen «bilemok» der.

**117. APK 1.48.5 — Free göni birikme, n/a gizli, «Birikdi» kartı, kurallar sabiti resmi açar (14.12)**
- Free göni birikme (madde 1): `State.topFirst` (top kodlara ping + bağlanma öncesi 500 KB / 5 sn indirme testi) ve `freeOk`'taki Free indirme
  testi kaldırıldı. Yeni `State.freeFirst`: (1) son 2 dk'da kendi ölçümü ms veren kod → hemen (önce top kodlardan rastgele biri, yoksa en hızlısı);
  (2) yoksa canlı ping (`PAR`=12 paralel, 2 deneme — Termux `/kodtest`: 2 deneme yetti 20/20), ilk ms verende durur (en çok 8 sn); top kodlar önde,
  kalanlar karışık sırada. Bad / RU kod seçilmez; son kendi ölçümü n/a olan kod (kalabalık ms'i olsa bile) seçilmez. Hiçbiri cevap vermezse 1.47.91
  «sanawdaky ms» (`cacheOr`), yoksa «ping ýok / internet ýok». Elle seçilen Free kod (`freeOk`): bad → hayır; taze ms → evet; yoksa tek ping
  (2 deneme, 6 sn). PUBG oyun kodu eskisi gibi büyük testte. Güvenlik: bağlandıktan ~20 sn sonra `health()` 100 KB `dlOk` (geçmezse kod `bad`,
  `/olcum`'a `why dl`); yeniden bağlanınca `avoidRecent` + `bad` başka kod seçtirir. Free 3–5 sn bekleme (1.47.94, sahibin isteği) duruyor.
  Yeni: `State.pingTs` (kod başına son ms zamanı; `ping`, `cbOf`, `fullAll` yazar), `State.fresh`, `State.freeReady` (açılış ölçümü sürerken taze
  ms'li kod varsa «Birneme garaşyň» uyarısı çıkmaz — `Main.connect`). Bota giden `cs` `how`: `free` / `top` / `cache` → `/olcum` etiketleri eklendi.
- «Birikdi» kartı (madde 2): bağlanınca (Free + Premium) ana ekranda 15 sn yeşil kart: «✅ Birikdi — Eger hiç zat açylmasa — VPN-i öçürip,
  täzeden birikdiriň.» (ru / tr de var, ✕ ile kapanır; `app.js` `tipAt`, `main.dc.html`). Kullanıcının metni («Eger işläp hiç zat açmadyk bolsa
  öçürip täzeden işlediň!») kullanıcının izniyle düzeltildi.
- n/a gizli (madde 3): Serwerler listesinde (Free / Premium / PUBG) sadece ms veren satırlar; n/a ve henüz ölçülmeyenler gizli — ölçüm sürer (sayfa
  açıkken 30 sn'de bir), ms verince kendisi görünür. Kilitli (🔒, Premium'suz), seçili ve bağlı kod gizlenmez. Liste boşsa «⏳ Kodlar barlanýar…
  Işleýänleri (ms) şu ýerde özi peýda bolar». Sadece görüntü: ölçüm, bota rapor, «-1 yazma» kuralları değişmedi. Not: en alttaki n/a kodlar çoğunlukla
  onaylanmamış kod avı kodları (Termux'ta `aw-taze` TCP kapalıydı) — bot tarafı silme kuralları (günlük 111) aynı.
- Kurallar sabiti (madde 5, uygulama tarafı): `#tvpin` `pi` varsa sabite basınca kurallar resmi açılır (`GI` önbellekte yoksa `askImg` ile yükler,
  «Surat ýüklenýär…»); programdan sabitlerken `pinMsg` resim kimliğini (`pi`) de gönderir. `pi` yoksa eskisi gibi `rpJump`.
- Bot: `/olcum` etiketleri (`free`, `cache`); `APP_AI_RULES`: n/a gizli + fonda kontrol, Free göni birikme (eski «5 sekuntlyk ýükleme barlagy» satırı
  düzeltildi), «Birikdi» kartı, 📌 basınca kurallar resmi. Sürüm numarası yazılmadı (TÄZELENME GIZLIN). CLAUDE.md + docs/devir.md güncellendi.
- Gözden geçirme sonrası düzeltmeler (ilk 1.48.5 derlemesi `a0241488…` `apk` dalına konmuştu, yerine yenisi kondu): n/a süzgeci ms'i sayıyla
  kontrol eder (`parseInt(ms) > 0`, birim yazısına bağlı değil); «Kodlar barlanýar…» yazısı sadece süzgeç bütün satırları gizlediğinde çıkar (hiç kod
  yoksa eski yazı; PUBG'de kod yoksa yazı yok); kurallar resmi 15 sn'de gelmezse bekleme biter: mesaj ekrandaysa ona gider, yoksa «Surat ýüklenmedi —
  internet haýal, biraz soň täzeden basyň» (geç gelen resim kendiliğinden açılmaz). `APP_AI_RULES` satırları eski sürümlerde de doğru olacak şekilde
  yazıldı (n/a «fonda barlanýar, ms berse goşulýar»; «Birikdi» yazısı «çykyp biler»; 1.47.87 ve PUBG satırları). Mergen'in API'siz hazır cevapları
  (`gai_rule`: «Awtomatik saýla», «çykyp täzeden gir») yeni davranışla çelişmiyor — değişmedi. `avoidRecent` `best()`'te `bestIn`'den önce uygulanıyor
  (Free göni birikmede de son 3 kod atlanır) — kontrol edildi.
- Arayüz testi (yeni `tools/test_ui_1485.js`, headless Chromium, sahte `NB`): 38/0 — Premium / Free / PUBG sekmelerinde ms'li satır görünür, n/a ve
  ölçülmeyen gizli, seçili ve 🔒 satırlar kalır, ms gelince satır kendisi çıkar; hepsi n/a → «Kodlar barlanýar…»; «Birikdi» kartı wait→on'da çıkar,
  ✕ ile kapanır, 15 sn sonra kaybolur, uygulama açılırken zaten bağlıysa çıkmaz; 📌 resimli sabit resmi ister ve gelince açar, ikinci basış önbellekten,
  15 sn'de gelmezse açıklama; `pi`'siz sabit eskisi gibi. Sayfa hatası (pageerror) yok. Sunucu seçilince uygulama ana ekrana döner — kart orada görünür.
- Sürüm 1.48.5 (versionCode 208). Testler 118/0 (yeni `FreeFirstTest` 4: taze en hızlı / test yok, top önce + dağılım, bad / RU / n/a atlanır,
  ping zamanı; `PremFirstTest.freeNeedsBigCheck` → `freeDirectManual`). Bot: t_pin 24/0, t_pinloop 9/0, t_mergen 76/0. JS sözdizimi OK.
  İmza `38d53222…ae26` (öncekiyle aynı), SHA-256 `18d18f6e…4e65`. Telefonda deneme bekleniyor; yayın kararı kullanıcının (`/taze` önerilmedi).

**116. Bot: Mergen raytingde derejesine göre + kurallar sabitine her zaman ulaşılsın (14.12 sabah)**
- Rayting: `app_top` — Mergen kendinden düşük dereceli ilk kişinin önünde (hepsi yüksekse en sonda); sayısı öndekiyle aynı (ilk sıradaysa
  arkasındakiyle), liste azalan sırada kalır. Gerçek 10 kişi listeden çıkmaz. Not: bot 13.12'den beri Mergen'i gönderiyordu (4. sıra); telefonda
  görünmemesinin kesin nedeni bulunamadı. `lvlq`'da `app_lvl_check` hatası `top` gönderimini durdurabiliyordu → try içine alındı. VARSAYIM:
  telefon `lvlq`'yu sadece baza/köprü yoluyla gönderebiliyor (Google `gq` yolu sadece `gp`/`adm` kabul eder) — VPN kapalıyken liste eski kalabilir.
- Kurallar: neden — uygulama chatta son 300 mesajı çizer (`gl.slice(-300)`; Google yolunda açılışta sadece son 80 satır `gs/last`), dünkü kurallar
  mesajı bu pencereden çıktı → `rpJump` «köne». Ayrıca sabit programdan yeniden sabitlenmişti (n=«Mergen», t=resim yazısı) → bot onu kural sabiti
  saymıyordu (yeni yazınca eskisini silmezdi, bant da kendi başına okunmuyordu).
- Çözüm: `app_is_rules_pin` (rules / «Chat düzgünleri» / `rules_pin` id / «📜 Global chatyň düzgünleri» yazısı). `GCHAT_RULES_V=3` → yeni subbot.py
  açılınca kurallar yeniden yazılıp sabitlenir, eskisi silinir. Sonra her 250 yeni chat mesajında (en az 4 saatte bir, deneme arası 10 dk) yeniden
  yazılır — chatta hep tek kurallar mesajı, eski programlarda da 300'lük pencerede kalır. `#tvpin`'e `pi` (resim kimliği) eklendi: 1.48.5+ basınca
  resmi doğrudan açar (mesaj eski olsa da). Programdan aynı mesaj yeniden sabitlenirse bot kendi bant yazısını korur; programdan sabitlenen resimli
  mesajın `pi`'si saklanır. `/kurallar <metin>` ile yazılan özel metin yeniden yazılırken korunur (`rules_pin.x`). `/kurallar kaldir` → yeniden yazma durur.
- Testler: yeni t_pin 24/24 (rayting yerleşimi, kural sabiti tanıma, eski mesaj silme, özel metin, `#tvpin` pi), t_pinloop 9/9 (sürüm yükseltme,
  250 mesaj + 4 sa, erken/az mesajda yok, sabit kaldırılınca yok, sayaç), t_mergen 76/76 (eski «Mergen 4.» testleri yeni kurala çevrildi),
  test_gchat_bot 36/3 (aynı eski gq hataları), test_davet_bot eski `KeyError: 'keys'` (değişiklikten önce de var).

### 12 Aralık 2026 — oturum `claude/inceleme-aagn5q`

Kullanıcının büyük listesi (26 madde: S9+ «0 serwer», deneme süresi, donma, 7 günlük key, AI modeli, AI DM, AI karakteri, Yeni yıl modu,
VPN satışı, küfür, HTTP 521, /gonder, /indirim, müzik, kanal kodları, AI kalitesi, admin panelinden atma, yeni rütbeler, şapkalar,
free 3–5 sn, komut düğmeleri, Premium metni, Premium alanlar ≥1.47.92, Firebase). Bu oturumda bot tarafı (`subbot.py`) yapıldı;
APK 1.47.94 işleri (deneme kesme, S9+, donma, Yeni yıl modu, müzik, rütbeler…) ayrı kayıtta.

**115. Mergen API'siz: /apikapat (13.12 gece)**
- Kullanıcı: «botdan apikapat yapalım, API'den yemesin». Bot: `/apikapat` → `gai_api=False` (VARSAYILAN: yeni subbot.py ile Mergen hemen API'siz),
  `/apikapat ac` → API geri. API kapalıyken `app_gai_run` modeli çağırmaz; `app_gai_rules_answer` → `gai_rule`: sadece bilinen sorulara hazır kısa cevap
  (VPN işlänok / n/a / haýal, Premium, PUBG, täze wersiýa da.gd/tmvpn2, kim bar, nireli, ýaş, «botmy», salam, nähili, ad çağrısı, 👍); bilmediğine susar.
  Sıradan mesajlara (tag "wait") sadece şikâyette cevap verir. Yazı tarzı öğrenme (`app_gstyle`) ve `app_glearn` da API kapalıyken çalışmaz.
  Küfür kontrolü AI'si (`gmod_ai`) açık kaldı (kullanıcıya söylendi). `CMD_HELP` + handler eklendi.
- Testler: t_mergen 76/76 (API'siz koşu: model çağrılmadı, şikâyet → yardım, övgü → 👍, bilinmeyen → sessiz), pick API anahtarı olmadan çalışıyor.

**114. Mergen: şikâyete «Ha, dinleýärin», övgüye «Hawa, gowy işledi» (13.12 gece)**
- Kullanıcının skrinşotu: «name ucin islaaaannoook» / «Name islannoook» (VPN çalışmıyor şikâyeti) → Mergen «Ha, dinleýärin — näme gerek?» (iki kişiye aynı);
  «Gowy isledayin» (övgü) → «Hawa, gowy işledi». Neden: model «name» (= näme, neden) kelimesini ad çağrısı sandı (prompt'taki fiji listesinde «name» çağrı cevabı olarak geçiyordu).
- `gai_fix`: soru VPN şikâyetiyse (`GAI_BAD_Q`, uzatılmış harfler `gai_norm` ile tekleşir) ve cevap sadece «ha / dinleýärin / näme gerek» türü boş sözse
  → sırayla 3 kısa yardım cümlesinden biri (`GAI_BAD_ANS`, iki kişiye aynısı gitmez). Övgü («gowy», «işleýär», «super»…) `GAI_ACK_W`'ye eklendi → 👍 tepki;
  «işleýärmi / islermi» (soru) hariç. Prompt: «Name/nm = näme — çağrı DEĞİL» kuralı, fiji listesinden «name» çıkarıldı.
- Testler: yeni 12/12, t_mergen 71/71; test_gchat_bot 36/3 (3 hata değişiklikten önce de aynı — gq testleri, ayrı konu).

**113. Chat kuralları resim oldu (13.12 akşam)**
- Kullanıcı ekranı: kurallar mesajı tek uzun paragraf (Global chat balonunda satır sonu görünmüyor) — «daha düzgün yazılamaz mı».
- Çözüm (APK gerektirmez, bütün sürümlerde aynı görünür): kurallar resim (`tools/kural_resim.py`, 1080×1594 WebP 81 KB, Montserrat +
  Manrope + Noto emoji): başlık, 7 yasak satırı (simgeli kartlar), «Bozana — ses öçürilýär» (2 sa / sögünç 2–6 / ejä-maşgala 24 sa),
  Premium kutusu. Mesaj: resim + kısa yazı «📜 Global chatyň düzgünleri — suratda. Biri-biriňize hormat goýuň 🤝».
- `GCHAT_RULES_V = 2`: bot yeniden başlayınca eski uzun kurallar mesajını siler (relay `del` + Firestore), resimli mesajı gönderip
  sabitler (sabit başka bir mesajsa dokunmaz). Resim yazılamazsa eski metin kullanılır. `/kurallar` resmi Telegram'da da gösterir.
- Test: t_mergen 71/71.

**112. Kural: VPN sadece TM kullanıcıları için (13.12 akşam)**
- Kullanıcı: «Yurt dışındakiler ilgilendirmiyor, sadece Türkmenistan'daki kullanıcılar için bu VPN». Kontrol: zaten öyle — 1.48.4 telefonu
  Telegram + GitHub doğrudan açılıyorsa (`Reach.outside`) ölçmüyor ve raporu `nt` ile işaretliyor, bot bunu saymıyor; eski sürümlerde
  bot reach testinden yurt dışı telefonları ayıklıyor (`app_notm_devs`). Kod değişmedi; kural CLAUDE.md'ye kalıcı yazıldı.

**111. VPN kodları / n/a: kod avı hunisi, büyük kaynaklar, /kodtest, APK 1.48.4 + Mergen süzgeçleri + chat kuralları sabiti (13.12 akşam)**
- Kullanıcı: «VPN'leri düzeltmedin… daha geniş tarama, daha fazla kod bul, ms kontrolünü düzelt, en baştan kendi bildiğin gibi; Termux'tan
  da kontrol edelim» (1 aydan uzun süren sorun). Tasarım bana bırakıldı.
- /natest bulgusu: n/a TM dışı telefonlardan gelmiyor; listedeki her kodu TM telefonlarının sadece ~%16–49'u ms ile görüyor (ortalama ~%37),
  geniş ms veren hep aynı birkaç telefon → sorun kısmen telefon başına ölçüm sınırı. Telefonun kendi ms'i güvenilir, kendi n/a'sı değil.
- Bot kod avı hunisi (commit fdab94b):
  - Sızıntı: kuyruk yaşı / taşması ve havuz zaman aşımı kodları kalıcı `seen` yasağına atıyordu → artık 6 saatlik `_wait` (bellekte,
    en çok 40000). `seen` sadece VPS testinde ölenler.
  - Tek telefon hatasında silme yok: hiç çalışmamış kod ancak `pm>=2` (o telefonun kendi kontrol kodları çalıştı) ya da 48 saatte
    ≥2 farklı telefon başarısız olursa silinir (`v["nf"]`); `nf` kodların denemesi ×0.3 öncelik.
  - Deneme sırası: yeni kodlar + kanal kodları karışık, 23 parça × 60.
  - 10 büyük toplayıcı kaynak `HUNT_AGG` (barry-far, MatinGhanbari, mahdibland, SoliSpirit, MhdiTaheri, igareck ×2, zieng2, Kwinshadow,
    NiREvil — hepsi HTTP 200, vless/ss/hy2 sayıları kontrol edildi), 15 dakikada bir ETag / hash ile; ölü sayılmaz.
  - Huni sayaçları `S["fn"]` (bulunan / yeni / VPS test / VPS ok / telefon test / ok / listede) → «Kod avı» panelinde 1 sa ve 24 sa;
    /natest'e 1.48.4+ anlık kontrol (`nt`) satırı.
- `/kodtest` (sadece sahip): GitLab'a test paketi — k.txt (40 yeni + 10 çalışan + 15 kanal kodu; adlar gizli, Premium yok), tm.py
  (= tools/tm_ping_test.py), `/kodtest xray` ile Xray-android arm64 1 MB parçalar — ve Termux komutları. Xray indirmesi
  `releases/latest/download` (api.github.com 403 veriyordu).
- `tools/tm_ping_test.py`: `--kod` modu (TCP elek 12 paralel → ortak Xray 4 paralel, 3 deneme ayrı yazılır, 10 TCP-kapalı kontrol kodu),
  xray arama yerleri, sütun düzeltmesi.
- APK 1.48.4 (versionCode 207, `apk` dalında; SHA-256 dfe50bca…c0e5 indirilip karşılaştırıldı): `Probe.kt` yeniden — TCP elek
  (refused / RST hemen kapalı, zaman aşımında 1 tekrar), sonra Pinger HTTP ölçümü (PAR=4, TRIES=2) + telefonun en hızlı 2 kendi kodu
  kontrol olarak (`pm`: 2 = kontroller çalıştı → «açılmadı» raporu güvenilir; kontroller de çalışmadıysa rapor gönderilmez);
  ölçülemeyen kod raporlanmaz (-1 yazılmaz kuralı korunur). Pinger meşgulken ya da telefon TM dışında görünüyorsa (`Reach.outside`:
  telegram + github açık) ölçmez. VPN açıkken arka plan denemesi 12 kod / 10 dk. `Reach.maybe`: `reachAt` gönderimden SONRA yazılıyor.
  `Main.servers`: kendi ms varsa kalabalık ms'inin önünde (kendi n/a ise kalabalık ms görünür). Birim testleri (ProbeTest, CrowdTest,
  PingerTest, MeasureOrderTest, CfgTest) geçti; release derlendi (38.7 MB, imza doğrulandı). Yayın kararı kullanıcıda (/taze önerilmedi).
- Mergen (kullanıcının 3 ekranı: «Aloo» → «Men bar, dinleyän»; «nireli» → «Aşgabatly, Parahat 7 etrapça ýaşayaryn»; «Düşündim» →
  «Gowy, sag bol»; + «fiji chatini tekrar uzun analiz et»):
  - Fiji analizi (527 bin mesaj, 180 bin yanıt çifti): adıyla çağrılınca «how / hov / ha / he / men / name»; «düşündim / ok / bolya /
    sag bol» mesajlarının ~%70'ine yanıt yok, %11'ine tepki (❤ 🗿 👍); yanıtların medyanı 2 kelime, %90'ı ≤5; «nireli» → «ag / asgabat».
  - Kesin süzgeç `gai_fix` (prompt tek başına yetmedi): «Men bar» sadece «kim bar / adam barmy / … barmy» sorusuna, yoksa kalan kısım ya
    da «How dos» (cümle ortası / sonu da: «Ha dos, men bar» → «Ha dos»); konum «Asgabat, Parahat 7» (ýaşaýaryn / etrapça / doglup atılır,
    «sen nirde ýaşaýaň?» gibi karşı soru kalır); «düşündim / ok / bolya / sag bol / +» → metin yerine
    👍 TEPKİ (`app_gai_react`, uygulamanın `re` / `e` biçimi); sadece emoji cevaplar da tepki olur. `GAI_ID`, `GAI_STYLE_TG`,
    DIŇE EMOJI kuralı güncellendi, fiji sayıları prompt'a eklendi.
  - «Iň köp çagyranlar» sıralamasında Mergen 4. sırada (sayısı 3.'yle eşit). Sıralama ödül vermiyor (haftalık yarış 1.31'de kaldırılmıştı;
    ödüller her davet / seviye için ayrı) — gerçek 10 kişi listede kalır, madalyalar gerçek kişilerde.
- Global chat sabit mesajı: kurallar Mergen'in mesajı olarak yazılıp `gpin` ile sabitlenir (sabit yoksa bot yeniden başlayınca bir kez
  kendisi yapar; `/kurallar`, `/kurallar kaldir`, `/kurallar <metin>`). Bant: «📌 Chat düzgünleri — Gadagan: sögünç, ahlaksyz söz, TM-kod,
  VPN kod/link, telefon/ID, satuw, spam — ses öçürilýär». Bant kendi başına okunur: uygulama sadece son 400 mesajı tutuyor, kurallar mesajı
  gidince banda basmak işe yaramaz. «18+» / «31 / 69» yazılmadı (kullanıcı tekrar yazarsa susturuluyor). Chat balonlarında satır sonu
  görünmediği için kurallar tek paragraf « · » ile. Bant artık Premium ipucu yerine kuralları gösteriyor (Premium tam mesajda).
- `APP_AI_RULES`: chat kuralları sabiti + sunucu kontrolü (önce kendi ms) maddeleri (sürüm numarasız).
- Testler (scratchpad): t_mergen 66/66 (süzgeçler, tepki, rayting, sabit + #tvpin, gözetim AI mesajını silmiyor), t_hunt2 22/22,
  t_kodtest 6/6, t_natest 39 ✅. Süzgeçler sahte model cevaplarıyla denendi; telefonda Mergen tepkisi henüz görülmedi.

**110. 14–18.12 terbiýeçilik meýilnamaları (VPN dışı; isim/birlik bilgisi Drive gizli klasörde)**
- Kullanıcının ekran görüntüsündeki raspisanie (9 çäre): her çäre ayrı docx (9 dosya) + 2 ynsanperwerlik dersine proýektor PNG'leri,
  tek zip olarak sohbete gönderildi. Gündelik / agşam / hukuk mevcut Aralık paketinden ayrıldı; agşam saati 17:00–17:50'ye,
  hukuk 16.12 saati raspisanieye göre (17:30–18:50) çekildi. Ynsanperwerlik 15.12 ve 18.12 yeni yazıldı (kaynak: kullanıcının kendi
  hukuk resminamaları; ezberden bilgi eklenmedi). Sport (woleýbol) ayrı biçim örneği olmadığı için agşam çäre biçiminde.
- Yabancı ordu fotoğrafları (ABD, Sırbistan…) ve Ruhnama anıtı resimlerden çıkarıldı; sadece Türkmenistan bayrağı / Aşgabat.
- Kural Drive'daki düzgünler belgesine eklendi (her zaman PNG metin resimleri; sonraki raspisanie bu temaların devamından);
  araçlar Drive'a zip olarak kondu. Bildirilen tutarsızlıklar: ekranda ay «11» yazılı (12 olmalı), 17.12 Perşembe (Duşenbe değil).

**109. Mergen düzeltmeleri + susturulan VPN kullanamaz — APK 1.48.3 (13.12 akşam, kullanıcının 17 ekranı)**
- Şikâyetler: «Ai» deyince cevap veriyor, modelini söyledi («Qwen4 Max-da işleýärin»); «işlänok» diyenlere yardım etmiyor; «kim bar»a
  cevap yok; bazen geç cevap; adıyla çağrılınca resmî («Men bar, näme gerek?»); küfredene yumuşak («🙏 sogunmek bolanok»);
  «21 ýaşynda» (3. şahıs, soran da yoktu); «Aşgabadyň niresi» → «Aşgabat paýtagt» (yanlış anladı).
- `subbot.py`: `GAI_TAG` / `GAI_NAME_START`'tan «ai» çıkarıldı (sadece Mergen / admin / @TurkmenVPN). `GAI_ID` 1. şahıs + semt
  (Parahat 7). `GAI_STYLE_TG` sonuna «13.12.2026 agşam» bloğu: adla çağrılınca «How dos / Dinleyan», model/sistem asla, «sen AI-mi» →
  «Admin dos», kişisel soruya sadece sorulan, «işlänok» → «Mende isleya» + bir adım, «kim bar» → «Men bar», küfredene sert.
  Model adı için kesin süzgeç `GAI_LEAK` (qwen/gpt/grok/claude/gemini…) — cevapta geçerse «Admin dos 😄» gider (prompt tek başına yetmez).
  Sert susturma duyurusu `GM_SAY_HARD` (bad/18/3169). Gecikme ölçümü: `RUN["gai_lat"]` (mesaj→cevap), `RUN["gai_lat_ai"]` (model süresi)
  → `/chatai`'de «⏱». Neden henüz kanıtlı değil (model başına 60 sn + yedek modeller) — `/chatai` çıktısına göre karar.
- Susturma → VPN (kullanıcı seçimi: «sadece yeni APK»): bot zaten `{"k":"mute","until":<saniye>}` gönderiyor (açınca 0).
  1.48.3: `Lic.setMute/muted` (en çok 8 gün), `Msg` mute gelince VPN'i durdurur, `Svc` tick + `onStartCommand` ve `Main.connect`
  susturulmuşken bağlanmaz (toast: kaç dakika kaldı), chat yazısına «VPN hem ýapyk». Eski sürümler için botta yasak YOK.
- `APP_AI_RULES` SSS: «Ses öçürilen wagty VPN hem ýapyk bolup biler» (sürüm adı yok — TÄZELENME GIZLIN kuralı).
- Testler: scratchpad `t_mg2` 13/13, `t_kimlik` 4/4, `t_mergen` 14/14, `tools/test_gchat_bot.py` 36 ✅ / 3 ❌ (3'ü önceden de vardı).
  APK 1.48.3 (versionCode 206): unit testler geçti, imza 38:D5:…:AE:26, `apk` dalında, indirip SHA-256 karşılaştırıldı (934dc01a…).
  `/taze` YAPILMADI (kullanıcı «yayınla» demedi).

**108. Mergen kimliği (kullanıcı: «Mergen kimliği nerede», ekran 16:57 «Nireli dos sn» → «Men chatyn icindemen 😄 Sen nirden?»)**

- Neden: `GAI_RULES` KEŞP kişisel ayrıntıları uydurmayı / söylemeyi yasaklıyordu («şahsi soruya şakayla ya da soruyla cevap») → kaçamak, anlamsız cevap.
- Düzeltme: sabit kimlik `GAI_ID` (21 yaş, Aşgabatlı, okulu bitirmiş, çalışıyor, boş vakitte chat admini, spor salonu / futbol / PUBG, bekâr —
  önceki karakter tarifiyle uyumlu) → `gai_rules()` `{KIMLIK}` yerine koyar. Kişisel soruya bu kimlikten kısa ve düz cevap (örnekler: Nireli → Asgabatly,
  sen nireli); kimlikte olmayanı (soyadı, sokak, okul, iş yeri, telefon, foto, aile) uydurmaz; «chatyn icindemen» gibi kaçamak yok.
  «Ciddi olarak bot musun» sorusundaki dürüstlük kuralı aynı kaldı.
- `/mergen kimlik <metin>` (en çok 600 harf) / `/mergen kimlik` (göster) / `/mergen kimlik sifirla` — bazada `gai_id`. CMD_HELP güncellendi.
- Test: kimlik testi 4/4 (varsayılan kurallarda, değiştir, sıfırla, göster), Mergen testi 14/14. Canlı model denenmedi.

**107. Mergen cevapları «resmi ve anlamsız», «tor değil internet» (kullanıcı ekranı 16:55)**

- Örnek: «pubg server nm» sorusuna SSS metnini neredeyse aynen kopyaladı («PUBG serwerleri kâwagt barlagdan geçmän n/a galýar — …
  tora hem bagly»: uzun, ý/ä harfli resmi dil, «tor»); «Sagja bol»a «Hawa bolya, isleg bolsa yaz 🫡» (anlamsız dolgu).
- `GAI_STYLE_TG` sonuna kural: VPN/PUBG/Premium sorusunda SSS'yi kopyalama → anlamını chat diliyle 1 satır, en çok 10 söz, Türkmen harfsiz;
  «tor» asla, «internet»; 7 örnek soru → cevap; teşekküre «Bolya / 👍 / Sagbol» ya da hiç cevap, «isleg bolsa yaz» gibi dolgu yok;
  her cevap önceki mesajla doğrudan ilgili, bilmezse «Bilemok, admine yaz». Canlı modelle denenmedi (bot sunucusunda); Mergen testi 14/14.

**106. n/a kodlar (kullanıcı: «en büyük sorunumuz, kendin araştır») — iki kök neden, bot düzeltmesi + `/natest`**

- İnceleme: kullanıcının 15:39 ekran görüntüleri (Premium: sadece 2 Drive kodu ms, ~20 «tm» kanal kodu «⚠ TCP: serwere birikip bolmady» n/a;
  Free: çok «🔎 kod awy» n/a), uygulamanın ölçüm/rapor yolu (`State.measureAll` → `retry` `tcpOk` 2 sn, `State.report` 10 dk'da bir,
  `Probe`, `Reach`) ve botun rapor işleme yolu (`app_x_report`, `hp_ms`, `app_dead10`, `app_ch_ms_ok`, `app_free_ms`, `#tvboth`,
  `hunt_report`/`hunt_listed`, ortalama ms `app_cm`) satır satır okundu.
- **Neden 1 (koddan kanıtlı):** kanal kodları (happvpn / supervpntm, `/kanalkod`) Free'ye `ch_hp_` ile 10 dakika kuralına bakılmadan geri
  ekleniyordu; Free (`app_free_ms`) ve Premium (`#tvboth`) sadece «son 3 saatte bir telefonda ms verdi mi» (`app_ch_ms_ok`) bakıyordu.
  TM bir kodu engelleyince kod son ms'ten sonra **3 saat** listede n/a kalıyordu (bütün telefonlar n/a dese bile).
  Düzeltme: `app_ch_ms_ok` artık `app_dead10`'u da sayar (en az 2 telefon n/a + 10 dk hiçbir yerde çalışmadı + son rapor n/a) — diğer Free
  kodlarda 1.47.36'dan beri olan kural. Kod silinmez (xcodes'ta kalır), telefonlar denemeye devam eder (`hunt_probe_docs` acil listesi),
  çalışırsa listeye geri döner. Tek telefonun n/a'sı yetmez (günlük 99'daki sorun geri gelmesin).
- **Neden 2 (varsayım — kodla uyumlu ama veriyle henüz kanıtlanmadı; `/natest` gösterecek):** uygulama kendini sadece KENDİ VPN'inden hariç tutuyor; telefonda başka VPN (Happ…) açıkken veya kullanıcı yurt dışındayken
  ölçüm o yoldan gidiyor → TM'de engelli kod da «ms» görünüyor. Böyle tek bir rapor `hp_ms`'i sıfırlıyor (n/a listesi silinir, «son çalıştı»
  yenilenir), kod awy kodunu «TM'de onaylandı» sayıyor ve ortalama ms'e giriyordu → engelli kod listede kalıyordu. Düzeltme: telefonun günlük
  erişim testinde (reach, 1.37) TM'de kapalı 18 siteden (`APP_NOTM_KEYS`: telegram, github, jsdelivr, cloudflare, vk, drive/docs, web.app,
  appspot, firebaseio…) en az 5'i açılıyorsa o telefon «TM interneti dışında» sayılır ve ping raporu hiç sayılmaz (`app_notm_devs`,
  `app_x_report` başı; kod awy + ortalama ms de bu yoldan). Güvenlik: son 3 günde test gönderenlerin yarısından fazlası böyle çıkarsa
  (TM'de engeller değişmiş olabilir) koruma kendiliğinden kapanır; elle `/natest kapat` | `ac`.
- Yeni komut `/natest` (CMD_HELP'te): TM dışı telefonlar (TM-kod, sürüm, operatör, açılan kapalı site sayısı, sayılmayan ölçüm; 👑 = sahibin telefonu),
  koruma durumu, şu anki liste (Free / Premium'daki kanal kodu / gizlenen kanal kodu), listedeki kodların son 20 dk sonucu, operatöre göre ms / n/a
  ve **çoğunda n/a olan kodlara kimin ms dediği** (sayılan telefon: ✅TM / ❔ test kaydı yok; sayılmayan 🌍 telefonların ms'i ayrıca `RUN["cm_x"]`'te).
  Varsayımı bu ayırır: n/a kodlara ms diyenler 🌍 ise koruma doğru yerde; ✅TM / ❔ ise kod bazı TM telefonlarında gerçekten çalışıyor
  (o zaman sorun «tek ms bütün n/a'yı siliyor» kuralı — sonraki adım) ya da test kaydı olmayan telefonlar (APK bayrağı gerekir).
- `/olcum` satırlarına sınıf eklendi (🌍 TM dışı · ❔ test kaydı yok) — Premium/Free ms dağılımı hangi telefonlardan, görülsün.
- Erişim testi deposu (`reach`) sadece en yeni 600 telefonu tutuyor; günlük testle 3 günde daha fazlası gelirse çoğu telefon kayıtsız kalırdı →
  her telefonun kısa kaydı ayrıca `reach_n` = {telefon: [zaman, açılan kapalı site sayısı]} (en çok 5000, 3 günden eskisi silinir).
- `APP_AI_RULES` «Serwerleriň köpüsi n/a» sorusuna: başka VPN açıksa ms o VPN üzerinden ölçülür, kapatıp programı yeniden açın.
- Test (sahte veritabanı, `scratchpad/tm/t_natest.py`): 29/29 — TM / yurt dışı ayrımı, güvenlik eşiği (7/12 kapanır, 5/12 açık), eski test
  sayılmaz, dead10'lu kanal kodu Free+Premium'dan çıkar / tek telefon n/a'sı ve 5 dk yetmez, yurt dışı raporu hp_ms / ortalama / kod awy'yi
  değiştirmez, TM telefonu ms verince kod geri gelir, kanal kodu silinmez, `/natest` + kapat/ac; ek 6: reach_n kaydı, 600 dışı telefon yine
  sınıflanır, yeni temiz kayıt eskiyi ezer, 🌍 ms'i ayrı tutulur ve `/natest`'te «sadece 🌍 telefonlarda ms» görünür, `/olcum` işaretleri → 35/35.
  `tools/test_gchat_bot.py` 36/3 (öncekiyle aynı), Mergen testi 14/14.
- Beklenti (kullanıcıya söylendi): kanal kodu ancak ≥2 telefon n/a + 10 dk hiçbir sayılan telefonda ms yoksa gizlenir; Premium sekmesi kısalır,
  Premium aboneliğinin (Drive) kodları hiç filtrelenmez (n/a olan Drive kodu kalır). Bot yeniden başlayınca ortalama ms boş, `hp_ms` 10–30 dk'da
  oturur → ~30 dk sonra bakılmalı. Yüklemeden ÖNCE `/olcum` ve `/reach` (bellekteki veri yeniden başlatmada silinir).
- Açık: uygulamanın kendisi de başka VPN açıkken ölçüm göndermemeli (sonraki APK önerisi; eski sürümler için bot koruması yeterli).

**105. Kullanıcı bilinmeyen chat sözlerini açıkladı → filtre + Mergen sözlüğü**

- Fiji chatinde anlamını çözemediğim ~40 kelimeyi kullanıcıya sordum (kullanıcı: «anlamadığın kelimeleri bana sor»).
- Küfür (kullanıcı onayı / düzeltmesi): `cort` susturulur (hafif, 2 sa); `yalak` küfür DEĞİL. Tahminlerim kabul: hafif 2 sa — kazyol, curka, yopty;
  normal 6 sa — kunti, galboy, ganjyk, gandon; `bajyn` + sik… = aile küfrü 24 sa (tek başına «bajyn» dostça hitap, susturulmaz).
  Susturulmayanlar: mal, muha, kalhoz, erediji, osurak, porsy, kirli, arsyz, yalak. Test 31/31.
- `GAI_STYLE_TG`'ye SÖZLÜK: dw (dawai = görüşürüz), axa (yumuşak «tamam»), xai, euai (eý waý), beh (bäh), soda (şoda = aynen), sumat (şu wagt),
  reska (çabuk), opsy (herkes), allama (aldatma), mash (şakayla «hilekâr»), lak atmak (tavlamak), gom (polis karakolu), notot / napim (TikTok trendi),
  tost, kokam; Aylale ve Akpamyk isim. hgb / hsb / sxo hâlâ bilinmiyor (kullanıcı anlam yazmadı).

**104. Mergen dili (fiji chat), seviyeli susturma, /mergen (ad + foto Telegramdan)**

- Kullanıcı fiji chatinin Telegram dışa aktarımını gönderdi (527 bin mesaj, 1.395 yazar, 06–12.2026). Sadece burada çözümlendi; depoya HİÇBİR
  mesaj / isim / takma ad konmadı. İstatistik: mesajların %85'i ≤4 kelime, medyan 12 harf, %79 büyük harfle başlar, %1 noktayla biter, %6,8 emoji (😂🤣🗿😭).
- `GAI_STYLE_TG` (Mergen'in yazı tarzı) baştan yazıldı: chat imlası (ä/ý/ň çoğu zaman yok), kısaltmalar, sık sözler, selamlaşma, gülme, az Rusça,
  ~25 isimsiz örnek soru→cevap; kurallar: küfür yok, isim yok, «siz» yok, en çok 1 emoji, insan gibi kısa.
- Küfür filtresi: yeni `GCHAT_BAD2` (chatte gerçekten geçen biçimler: sikern, sikeyn, gotune, cukern, yeban, huynya, pohuy, pedik, haramzada, kotak, blya…);
  korpusta +3.007 yakalama. Yanlış pozitif düzeltildi: eski `amyňa|amyna` kelime içinde de yakalıyordu (adamyna, egzamina, bamynay — 227 mesaj) → kelime sınırı.
  Güvenli kalanlar (test): kot, pisik, sigma, klasik, skrin, sıkıldım, samsyk, esek, haywan, zaybal, blat.
- **Seviyeli susturma** (kullanıcı: «küfüre göre sessize alma saatini yükselt»): hafif (blya, pohuy) 2 sa, normal 6 sa, anneye / aileye küfür 24 sa
  (`gm_bad_level`, `GM_MUTE_LV`). Telefon sadece `until`'i kullandığı için APK değişmedi. Bot / AI cevap metinleri chat imlasıyla; `/aiban`, AI kuralları güncellendi.
- **`/mergen`** (kullanıcı: «AI'nın profil fotoğrafını ve ismini Telegramdan değiştirmemi sağla»): `/mergen ad <ad>` (2–24 harf), `/mergen foto` sonra fotoğraf
  (ya da fotoğraf + altına `/mergen`), `/mergen sifirla`. Foto 256×256 JPEG (~10–30 KB; relay «p» sınırı 96 KB). Değişince hemen: Firestore `p/<AI>`,
  relay «p», abonelik `#tvrole` (`gai_republish`). Ad, AI kurallarında (chat + destek) da değişir; eski mesajlarda eski ad kalır. APK değişmedi.
- Testler: `/mergen` sahte testi 14/14; `test_gchat_bot.py` 36/3 (3 gq hatası değişiklikten önce de vardı); `test_davet_bot.py` eski kodda da aynı yerde düşüyor (KeyError 'keys').
- Bekleyen: n/a kodlar (kullanıcıdan botta `/olcum` çıktısı istendi), APK sorun listesi, 1.48.2 yayını (kullanıcı «yayınla» demedi).

**103. Site linki GitLab — kullanıcı onayladı; ders resimleri yeniden**

- Kullanıcı: GitLab linki VPN'siz iniyor, sorunsuz kuruluyor → site «Ýükle» düğmesine kondu (sites.google.com/view/turkmen-vpn). GitLab'daki APK 1.47.93 (aapt ile okundu).
- Ders resimleri (16.12 T2, 19.12 T40): kullanıcı «her sayfada foto gerekmez, sadece ilgiliyse» dedi → yeni araç `surat3.py` (Drive gizli klasörde; depoya
  konmadı): foto sadece seçilen satırın düştüğü sayfada (Bitaraplyk anıtı, BMG anıtı, şehir, okul binası, bayrak, harby dabara), diğerleri tam genişlik metin;
  kısa sayfalar ortalanır; en sonda «Sapak ýolbaşçysy» sayfası. T2 12, T40 15 resim — zip sohbete gönderildi.

**102. GitLab yükleme çalıştı (gerçek)**

- Kullanıcı `api` token'ı (13.12.2027'ye kadar) verdi; burada sadece okuyarak kontrol edildi (scope api, proje Owner). Bot: «GitLab ayarlandı» →
  1.47.93 yüklendi, kontrol HTTP 206. Buradan tam indirme: 200, 36 039 378 bayt, zip sağlam (454 dosya). Bottaki «depo 0 MB» GitLab istatistiğinin gecikmesi.
- Dikkat: GitLab `Accept-Ranges: bytes` gönderiyor (eski Chrome paralel indirme bozulması — apk_srv'de çözülmüştü). Telefonda Chrome (VPN kapalı)
  ile gerçek indir + kur testi istendi; sağlamsa link siteye.

**101. GitLab token: yanlış belirteçler + «doğrudan link» kuralı**

- Kullanıcı Kişisel erişim belirteçleri sayfasındaki hazır «Besleme belirteci» (glft-) ve «Gelen e-posta belirteci» (glimt-) yazılarını gönderdi —
  bunlar API token değil (bot onlarla yükleyemez). Gerekli olan: «Belirteç oluştur» → `api` yetkili `glpat-…`. Değerler depoya yazılmadı.
- Kullanıcı kızdı: ayar sayfasına menü tarifi değil doğrudan link verilmeli → CLAUDE.md «Kullanıcıyla konuşma»ya kural eklendi;
  formu dolduran link: `https://gitlab.com/-/user_settings/personal_access_tokens?name=bot&scopes=api`.

**100. /indir: Drive APK'yı Google siliyor → GitLab (bot)**
- Yeni bot `/indir` yazınca Drive dosyasını yeniden açtı, APK yüklendi (hata yok), ama 2 dk sonra yine «404» — bot hesabı, kullanıcının Google hesabı (Drive bağlayıcısı)
  ve API anahtarı: üçü de «yok». Çöp kutusunda yok. Kasımda elle yüklenen 1.16.x APK'lar aynı link şekliyle iniyor (206 PK). Sonuç: Google botun yüklediği yeni APK'yı siliyor.
  Uygulamaların Drive'daki güncelleme dosyası (`#tvuall`) da aynı yolla gidiyor olabilir; `#tvul` GitHub (TM'de kapalı) → TM'deki telefonlar güncelleyemiyor olabilir.
- Kullanıcı: «her seferinde elle yükleyemem» → GitLab (TM testinde açık). Kullanıcı grup + proje açtı, Genel yaptı; Termux (VPN kapalı) `…/-/raw/main/README.md` → `200 0`.
- Bot: `gl_api`, `gl_put` (commits API, base64, sonra HEAD `X-Gitlab-Size` ile boyut kontrolü — forumda büyük dosya sessiz yazılmıyor denmişti),
  `gl_links` (site: `/-/raw/main/TurkmenVPN.apk`; uygulama: `/-/raw/<commit>/…` — yarım indirme başka sürümle karışmaz), `/indir gitlab <token> <link>`
  (token mesajı silinir, proje Genel değilse reddedilir), `indir_gitlab` (yayındaki sürüm yoksa koyar, linki VPS'ten Range 0-1 «PK» ile dener, depo boyutu MB / 10240).
  `/taze`: GitLab ayarlıysa Drive'a hiç koymaz. GitLab varken `#tvu<abi>` (Drive) yazılmaz — uygulama aynı sürümde Drive'ı seçiyordu.
- Test (scratchpad `t_gl.py`, sahte GitLab): 13/0; `t_gone` 11/0, `test_gchat_bot` 39/0, `t_indir` 10/0, `t_site` 8/0, `t_site403` 10/0, `t_tazegh` 6/0.
- Açık: gerçek 30 MB yüklemeyi kullanıcı token verince bot deneyecek (GitLab tek dosya sınırı ~300 MB). Depo her sürümde ~30 MB büyür (ücretsiz 10 GB ≈ 300 sürüm).
- Meýilnama fotoğrafları: kullanıcı «boş ver, durdur» dedi — indirici durduruldu (Wikimedia/Openverse çok sınırlıyordu).

**99. /indir 404, Mergen rugsat, Premium/Free kod kuralı, şapka, hikâye videosu 1 dk — APK 1.48.2 (yayın YOK, sadece `apk` dalı)**
- `/indir` ekranı: Drive «404» — site dosyası (`dl_site`) Drive'da artık yok (bot hesabı + Drive bağlayıcısı + anahtar: üçü de 404; çöp kutusunda / Gmail'de Google bildirimi yok, sebep bilinmiyor).
  Bot: `site_apk_gone` — dosya kesin 404 ise `dl_site` silinir, yeni dosya açılıp yayındaki APK tekrar konur (link DEĞİŞİR, kullanıcıya söylenir). VPS'ten kontrolde Google «Sorry» sayfası =
  VPS IP'si Google'da şüpheli (link bozuk demek değil) — mesaj artık bunu söyler. Test: `t_gone` (404/500/var), `t_site403` 10/0, `t_indir` 10/0, `t_site` 8/0.
- «Mergen'e chat admin verilemiyor — ulanyjy tapylmady»: Mergen = AI (`GAI_DEV`, telefon değil); zaten `#tvrole a` (🛡 ADMIN, kötü mesajı siler / susturur). Bot artık açıklayıcı mesaj verir.
- «Premium'da iyi ms veren sunucular kalktı»: sebep 13.12'de eklenen `app_ch_ms_ok` — SON rapora bakıyordu; bir telefonun n/a'sı iyi kodu gizliyordu. Artık son ÇALIŞTIĞI zaman (`hp_ms[2]`, 3 saat).
- Kullanıcı (14:13): «Free'de çok çalışmayan kod var, ms verdiğinden emin olup ekle»: `app_free_ms` — Free'de sadece son 3 saatte bir telefonda ms veren kodlar (kanal / kod avı / abuna);
  hiç ölçülmemiş yeni kod en çok 6 (`APP_FREE_NEW`); elle (VIP) hep kalır. Gizlenen kanal kodları telefon testine (`n/probe`) girer, çalışırsa geri gelir. Test: `t_gone` 11/0, `test_gchat_bot` 39/0.
  (`tools/test_davet_bot.py` KeyError 'keys' — değişiklikten önce de vardı.)
- Şapka: çerçeve örtüyordu → yuvarlağın sol-üst kenarında, çerçevenin ÜSTÜNDE (z-index 3). Playwright ile 6 çerçevede bakıldı.
- Hikâye videosu: 15 sn'de kesiliyordu (kayıt 15 sn + ekran 17 sn'de geçiyordu). Artık tamamı, en çok 1 dk (uzunsa «1 minutdan uzyn»); uzun videoda bitrate/boyut düşer
  (≤~1,8 MB), kareler `requestVideoFrameCallback` ile; Firestore parçası 14 → 32, 4'er paralel indirilir (+1 tekrar). Chromium testi: 70 sn reddedildi, 40 sn tam (950 KB).
- APK 1.48.2: 111 test / 0 hata, imza aynı, `apk` dalı + iki link SHA-256 tutuyor. `APP_AI_RULES`: hikâye videosu 1 dk, şapka yeri.

**98. Kullanıcı: «slaytlar olmamış» → ynsanperwerlik için meýilnama metninden resimler**
- Kullanıcı: esgerler ekrana bakıp deftere yazacak; meýilnamadaki yazılar olmalı; projektörde açılacak jpeg/png lazım, pptx lazım değil.
- 16.12 (11 resim) ve 19.12 (15 resim) PNG 1920×1080 yapıldı: Tema, Okuw soraglary, Esasy bölüm sözü sözüne, büyük yazı (44 px), kasam metinleri ayrı sayfada.
- Kontrol: hepsine tek tek bakıldı; madde numarası hatası ve tek satırlık sayfalar düzeltildi.
- Kural CLAUDE.md'ye ve Drive'daki kurallar belgesine yazıldı; araç (`surat.py`) Drive gizli klasörde.

**97. 14–19 Aralık meýilnamaları + 2 ynsanperwerlik slaydı (VPN dışı iş; ayrıntı Drive'daki gizli klasörde)**
- Kullanıcının bu haftaki raspisaniesine göre 23 meýilnama (docx) + 2 slayt (pptx) yapıldı ve gönderildi. Biri kaynakta yoktu, yeni yazıldı.
- Kaynaktaki 2 hata düzeltildi: bir ynsanperwerlik temasının numarası kaynakta yanlış (iki tane «Tema №1»), diğerinde 4 madde iki kez yazılmış.
- Kontroller: sayfa/yazı tipi/kutu (`check.py`) hepsi temiz, süreler slotlarla tutuyor, LibreOffice ile görsel kontrol, slaytlarda taşan yazı yok, `validate.py` geçti.
- Bu haftanın derleme betikleri Drive'daki gizli klasöre ayrı zip olarak kaydedildi (araçlar kaybolmasın diye).
- Drive indirme sınırı sorusu cevaplandı (ayrıntı 96. maddede); `/indir` 403 sebebi için kullanıcıdan yeni ekran görüntüsü bekleniyor.

**96. 403 devam — sebep görünmüyordu; kalıcı notlar; meýilnama kuralı**
- Yeni bot yine «HTTP 403» dedi ama sebep boş: cevap JSON değil (büyük ihtimalle Google'ın HTML «sorry» sayfası). Bot artık JSON değilse metnin başını yazar
  ve Drive'dan dosyanın adı/boyutu/izinlerini (`anyone:reader` var mı) gösterir. Test: `t_site403` 10/0.
- Kullanıcı «20 MB sınırı yüzünden mi?» diye sordu: 20 MB sınırı Telegram botunun dosya indirme sınırı; Drive'da yok (1.28.1 de 28 MB ve çalışıyor).
- Kullanıcı isteği: bağlam dolmadan her şeyi kaydet → CLAUDE.md'ye «Kullanıcıyla konuşma» bölümü (Türkçe, /taze önermeme, ön VPS'siz, site linki durumu),
  meýilnama kuralı (raspisanie ile birlikte her zaman meýilnamalar).

**95. Site dosyası (1.47.93) konuldu ama kontrol «HTTP 403»**
- Kullanıcı `/indir` yazdı: bot yayındaki 1.47.93'ü site dosyasına koydu, linki verdi, ama kontrol 403. Ekran görüntüsünden okunan dosya kimliğiyle buradan
  deneme 404 verdi (görüntüden okuma 1 harf yanlış olabilir) — sebep buradan görülemedi.
- Bot artık Google'ın 403 sebebini (ör. `downloadQuotaExceeded`, `cannotDownloadAbusiveFile`) mesajda yazar; yeni yüklenen dosya için 3 kez 15 sn arayla tekrar dener.
  Test: `t_site403` 9/0 (sebep görünür), `t_site` 8/0, `t_indir` 10/0.

**94. Site linki eski 1.28.1'i veriyordu → sitenin ayrı Drive dosyası (`dl_site`)**
- Kullanıcı ayrı anahtarı açtı (Drive API projede kapalıydı → etkinleştirildi; anahtar Drive API ile kısıtlı, sohbette — depoya yazılmadı), `/indir key` yazdı.
  Bot «Drive'daki APK: 1.28.1» dedi: `upd.all` 14 Kasım'dan kalma 1.28.1 dosyası (googleapis ile doğrulandı: `TurkmenVPN-1.28.1.apk`, 28 MB). Siteye konsaydı herkes 1.28.1 indirirdi.
- Çözüm: site için ayrı Drive dosyası `dl_site` (abonelikte yok, programlara dokunmaz; `used_fids`'e eklendi → koda verilmez). `/indir`: site dosyası yoksa / eskiyse
  şu an yayında olan sürümü (`upd_link`, yeni yayın DEĞİL) bot kendisi indirip oraya koyar, sonra linki verir. `/taze` (kullanıcı isterse) site dosyasını da yeniler — link hep aynı.
  93'teki «upd'dan en yeni» geri dönüşü kaldırıldı (1.28.1'i seçiyordu).
- Test: `t_site` 8/0, `t_indir` 10/0, `t_tazegh` 6/0, `tools/test_gchat_bot.py` 39/0.

**93. Yayın acelesi yok (kullanıcı: «daha ben yayınla demedim… bir sürü hata var»)**
- Kullanıcıya `/taze` yazdırmaya çalışmışım; kullanıcı daha yayın istemiyor. Kural: kullanıcı «yayınla» demeden `/taze` önerme.
- `/indir` linki yayın olmadan da çalışsın: `app_dl_link` `upd.all` yoksa şu an yayındaki en yeni Drive dosyasını verir (eski düğme gibi). Test: 3 durum + `t_indir` 10/0, `t_tazegh` 6/0.
- Google Cloud'da «Credentials» yeri soruldu (☰ → API'ler ve Hizmetler → Kimlik bilgileri).

**92. `/taze` ön VPS'siz (kullanıcı: «ön VPS olmadan yapmanın yolunu bul demiştim»)**
- Önceki cevapta yine «1.48.1'i ön VPS'e koy» demiştim — yanlış, kullanıcı ön VPS'siz istemişti.
- `/taze` artık APK'yı GitHub `apk` dalından alır: `SHA256.txt` → sürüm + dosya adı (`gh_apk`), APK'yı indirir, SHA-256 tutmazsa Drive'a koymaz,
  tutarsa `app_publish("all")` → uygulamalar googleapis'ten VPN'siz indirir. `apk` dalı okunamazsa eski yol (ön VPS) yedek.
- Test: `t_tazegh` 6/0 (GitHub'dan alma, SHA uyuşmazlığı, yedek yol), `t_indir` 10/0; gerçek GitHub'dan 1.48.1: 38 739 936 bayt, SHA tutuyor.

**91. Site düğmesine konan googleapis linki «Üzgünüz… otomatik sorgular» (Google sorry sayfası)**
- Kullanıcı botun eski «⬇️ VPN'siz indirme linki» düğmesindeki linki (programın kendi anahtarıyla) sitedeki düğmeye koydu; telefonda Chrome'da Google'ın
  «Üzgünüz… bilgisayarınız veya ağınız otomatik sorgular gönderiyor olabilir» sayfası çıktı.
- Buradan aynı link: `206 application/vnd.android.package-archive` (link ve dosya sağlam). Sorun linkte değil, telefonun çıkış IP'sinde (Google o IP'yi
  şüpheli saymış — TM'de çok kişi aynı IP'yi paylaşıyor ya da o anda açık olan VPN). VPN açık/kapalı ve Wi-Fi/mobil veri ile Termux testi istendi.
- Güvenlik: eski düğme programın abonelik anahtarını veriyordu → sitede herkese görünür. Düğme artık sadece `/indir key` ile girilen ayrı anahtarlı linki
  (`app_dl_link`) verir; anahtar yoksa `/indir key AIza…` ister. Kullanıcıya: siteden o linki kaldır, ayrı anahtarla değiştir.
- Test: `t_indir` 10/0, `t_kopri2` 21/0, `tools/test_gchat_bot.py` 39/0.

**90. da.gd/tmvpn2 VPN'siz açılsın + oradan VPN'siz indirme**
- Kullanıcı: «da.gd/tmvpn2'yi VPN'siz görsün ve oradan VPN'siz indirsin». Kontrol (buradan): `da.gd/tmvpn2` → 302 → `sites.google.com/view/turkmen-vpn/ana-sayfa`;
  sayfadaki tek düğme «⬇️ Saýta gir / Ýükle» → `http://46.226.167.208` (apk_srv indirme sayfası — depoda/devir.md'de yazılı değildi; buradan 200).
  da.gd ve sites.google.com TM'de açık (24.11 + 13.12 testleri) → sayfa VPN'siz görünür; sorun düğmenin hosting IP'sine gitmesi (TM'de hosting IP'leri RST).
- Çözüm: düğmeyi `/indir` linkine (googleapis Drive) çevirmek. Google Sites'ın API'si yok → düğmeyi kullanıcı kendisi düzenler (adımlar verildi).
  Kullanıcıya Termux testi verildi: da.gd, 46.226.167.208 ve googleapis linki (ilk 2 bayt «PK»).

**89. Şarkı sesi %50 + VPN'siz APK indirme Google Drive'dan (www.googleapis.com) — APK 1.48.1**
- Kullanıcı: «şarkı sesini %50 yapalım» → `Mus.kt` `setVolume(0.3f)` → `0.5f` (önce %30'du); APP_AI_RULES «pes sesde (30%)» → «orta sesde (50%)».
- Kullanıcı: «site ve indirmeyi de VPN'siz bir siteye bağlayabilir miyiz, yeni VPS almak istemiyorum, Google APIs'ten yapılabilir mi?»
  Bulgu: uygulama içi güncelleme `#tvul` = ön VPS http linki → TM'de kapalı (VPN kapalıyken güncelleme inmiyordu). `docs/tm_acik_siteler.md`:
  www.googleapis.com AÇIK; drive.google.com, docs.google.com, drive.usercontent KAPALI. Abonelik zaten googleapis'ten geliyor.
  Buradan kontrol (anahtar yazdırılmadan): googleapis `alt=media` → `206` + `content-range` (kaldığı yerden devam çalışır), `content-disposition: attachment`.
- Uygulama zaten Drive dosyasından indirmeyi biliyor (`#tvu<abi>: sürüm fid` → `Sub.fileUrl(fid)`, programın kendi anahtarıyla); bot'ta `app_publish` vardı
  ama APK 38 MB > Telegram 20 MB olduğu için kullanılmıyordu. **Bot**: `/taze` artık APK'yı ön VPS'ten (sürümlü dosya) indirir (`apk_bytes`: PK + ≥5 MB + tam boy),
  Drive havuz dosyasına yükler (`app_publish("all")` → `#tvuall`); hata olursa eskisi gibi sadece link. Uygulama aynı sürümde `all`'ı `l`'ye tercih eder
  (`UpdDriveTest` 2/0). Eski 1.47.92+ uygulamalar da bu yolu bilir → yeni APK gerekmez.
- **Site**: `/indir` — Drive linki `www.googleapis.com/drive/v3/files/<fid>?alt=media&key=<dl_key>`; `dl_key` = sadece Drive API'ye kısıtlı AYRI anahtar
  (`/indir key AIza…`, cfg'de; abonelikte/depoda yok), bot linki Range ile kontrol eder (PK). Her `/taze`'de aynı fid, içerik yenilenir → site linki sabit.
  Doğrulanmadı: TM'de Chrome'un dosyayı `.apk` adıyla kaydedip kurması (Content-Disposition'da dosya adı yok) — kullanıcı test edecek.
- Testler: bot sahte Drive testi 10/0 (yarım APK Drive'a konmaz, dl_key abonelikte yok), `test_gchat_bot` 39/0, köprü 21/0, Kotlin 111/0.

**88. Köprüler arası otomatik geçiş + kendi mesaj kutusu + VPN'siz fotoğraf — APK 1.48.0**
- Kullanıcı: «srv.us kapanırsa diğer VPN'siz sitelere otomatik geçsin, geçmeden önce kontrol etsin». Kullanıcı ayrıca (ekran görüntüsü, VPN kapalı):
  «fotoğraf gitmiyor» («Habar gitmedi — biraz soňra…») ve «benim yazı kutum fazla beyaz, neredeyse görünmüyor; diğerlerininki iyi».
- Advisor'a danışıldı (tasarım): bot dışarıdan sadece *ölü* tüneli görür, TM engelini göremez → engel kontrolünü telefon yapar.
- **Bot (`subbot.py`)**: `kopri_all` (esasy `/kopri` + `/kopri ekle` listesi + bazadaki `RELAY_DATA/kopri_*.url` otomatik tüneller; `/kopri off` hepsini kapatır),
  `kopri_check`/`kopri_loop` her 60 sn her köprünün `/health` SID'ini bazayla karşılaştırır (3 hata = listeden çıkar, yeni adres ilk hatada dışarıda).
  `app_relay_pub`: esas köprü dışarıdan ölürse eski uygulamalar için sıradaki sağlam köprü (baza değil — baza TM'de kapalı).
  Abonelikte yeni satır `#tvrels: <SID> url1 url2 …` (eski uygulamalar tanımaz: tam `#tvrel:` karşılaştırması, kontrol edildi). `/kopri` görünümü durumlu liste,
  `/kopri ekle|sil URL`, CMD_HELP güncellendi. Test (sahte health): 20/0; `tools/test_gchat_bot.py` 39/0.
- **Uygulama**: `Bridge.kt` (saf fonksiyonlar: `choose`, `next`, `healthOk`) + `Msg.bridgeProbe`: VPN kapalıyken relay 3 kez cevap vermezse (en çok dakikada 1,
  tek iş parçacığı) önce mevcut köprü, sonra listedekiler SIRAYLA `/health` (8 sn) + bazanın SID'i ile denenir; çalışana geçilir (`Sub.relay`/`fsBase`), seçim
  `relPick` olarak saklanır ve abonelik yenilenince de korunur (listede olduğu sürece). Hiçbiri cevap vermezse (internet yok) yerinde kalır.
  `relCur` artık bazanın SID'ine bakar → köprüler arası geçişte gelen kutusu imleci sıfırlanmaz.
  Admin paneli: köprü son 90 sn'de cevap verdiyse köprü üstünden (Firebase kotası harcanmaz), yoksa Firebase (`relOkAt`; sadece `relOn()` 20 sn sonra yine true olduğu için yetmezdi).
- Ölü köprü cevapları kontrol edildi: srv.us 503, lhr.life 502 (4xx değil → kuyruktaki mesaj atılmaz, `permFail` sadece 4xx).
- **Fotoğraf — neden henüz BULUNMADI**: köprü üstünden 150 KB gövde buradan sorunsuz (30 KB/s sınırla 4.9 sn, relay cevabı geldi) → köprü boyutu kesmiyor
  (veri merkezinden; TM hakkında bir şey söylemez). Önce `Fs.req1` zaman aşımı + `setFixedLengthStreamingMode` denendi, advisor: okuma süresi gövde gittikten sonra
  sayılır (muhtemelen etkisiz), sabit uzunluk modu Android'de bayat keep-alive bağlantıda sessiz tekrar denemeyi kapatır → GERİ ALINDI (1.48.0'da yok).
  Kullanıcıya Termux testi verildi (VPN kapalı, köprüye 150 KB POST: kod + süre); ayrıca fotoğraf gönderirken VPN açık mıydı kapalı mı soruldu.
- **Kendi mesaj kutusu**: `html .gb-me` beyaz cam (`rgba(255,255,255,.12)`) → koyu yeşil cam (`rgba(8,52,34,.62)`, yeşil kenar); karlı gündüz fonunda görünmüyordu.
- `tools/kopri_lhr.sh`: ikinci otomatik köprü localhost.run (hesapsız) systemd `tmkopri-lhr`; adres değişince dosyaya yazar, bot okur. Buradan ssh yok → bazada kullanıcı kurup test edecek.
- APP_AI_RULES: kendi kutusu görünür, yol engellenirse uygulama kendisi geçer (sürüm numarası yok, «täze wersiýa» denmez; fotoğraf cümlesi doğrulanmadığı için yok).
- Balon doğrulaması: Chromium'da gerçek Yeni yıl gündüz fonu (`ny_d_c.jpg`) üstünde eski/yeni stil render edildi — eski beyaz cam kullanıcının ekranındaki gibi
  kayboluyor, yeni koyu-yeşil cam net okunuyor (ad, alıntı, saat).
- Advisor 2. tur (bot): `#tvrels` artık tek köprüde de çıkar (SID telefonda sabit kalsın; yoksa `relCur` anahtarı SID↔URL gidip gelir); SID `cfg.kopri_sid`'de
  saklanır (bot yeniden başlayınca da); kurucuya bildirim sadece esas köprü değişince / hiçbiri çalışmayınca; `kopri_lhr.sh` dosyayı boşaltmaz (her yeniden
  bağlanmada liste titremesin). Test 21/0.
- Kabul testi (kullanıcıya): bazada `systemctl stop tmkopri`, VPN kapalı → ~1–2 dk içinde chat yeniden çalışmalı (lhr'ye geçiş); sonra `systemctl start tmkopri`.

**87. srv.us köprüsü TM'den çalıştı**
- Bazada `tmkopri` kuruldu → adres `https://yn7ufvrmaxpwen7jwzhkmqskby.srv.us` (SSH anahtarından, sabit). Buradan test: `/health` = bazanın kimliği,
  25 sn bekleme `200 25.9`. **Kullanıcı Termux (VPN kapalı, TM): `ok 1.42 fs d9103d18aca4` ve `200 26.86`** → çalışıyor.
- APP_AI_RULES: «Global chat, suratlar, profil, DM, admin paneli VPN-siz hem işleýär» maddesi (sürüm numarasız). Sıradaki: botta `/kopri <adres>`.

**86. srv.us tüneli kalıcı servis — `tools/kopri_tunel.sh`**
- Kullanıcı: «bazada nasıl açık tutacağım VPN'siz?» → pencere açık tutmaya gerek yok: systemd servisi `tmkopri` (ssh srv.us -R 1:localhost:8090,
  stdin `sleep infinity` ile açık tutulur, kopunca 10 sn'de yeniden, açılışta otomatik). Kurulum bir kez (Termius, VPN ile). Adres SSH anahtarından sabit.

**85. Geniş TM erişim testi (194 adres) — `tools/tm_host_test.sh`**
- Kullanıcı testi (VPN kapalı): vercel.com, *.vercel.app, *.netlify.app, *.hf.space, *.deno.dev, *.workers.dev, *.koyeb.app → hepsi 000 (kapalı).
  Ayrıca 45.92.160.234 (ön VPS) :80/:8091 artık KAPALI (24.11'de açıktı) → VPN'siz APK indirme (site / uygulama içi güncelleme ön VPS IP'si) etkilenebilir.
  fastly.com 24.11'de açıktı, bugün kapalı — engeller değişiyor.
- Kullanıcı isteği: «100–200 adres, az bilinen, başka tarz». `docs/tm_acik_siteler.md`'de zaten denenenler çıkarıldı; 9 grup:
  tüneller (baza dışarı bağlanır: ngrok, localhost.run, serveo, pinggy, zrok, devtunnels, tailscale, playit…), PaaS alt alan adları
  (x.onrender.com, railway, fly, zeabur, choreo, serv00/ct8 kullanıcı alanı…), serverless/backend, Google (appspot, run.app, Apps Script,
  RTDB…), CDN (Gcore, Akamai, Medianova, Tencent/Alibaba…), MQTT, Rus/Asya/Türk/İran bulutları, ücretsiz PHP/statik, dosya/paste.
  Sonuç (kullanıcı, VPN kapalı): 181'den 71 açık — ayrıntı `docs/tm_acik_siteler.md` 4. test. **x.onrender.com kapalı** (Render zaten olmazdı).
  Elek (kartsız + baza dışarı bağlanır + 25 sn bekleme + sabit adres): **srv.us** (SSH anahtarından sabit URL, hesap yok; docs: ağır kullanımda
  yavaşlatma olabilir) 1. aday; localhost.run (alan adı periyodik değişir), zrok, playit, devtunnels yedek. Sıradaki: bazada gerçek uçtan uca test.
  Çıktı tek ekranda: `AÇYK id:kod` + engel türüne göre id (e7 RST, e28 zaman aşımı, e6 DNS, e35 TLS). Script burada sözdizimi için denendi.

**84. VPN'siz köprü (Render + nginx) — VPS satın almadan chat / foto / DM / admin**
- Kullanıcının Termux testi (VPN kapalı, tek ağ): 23.95.197.251'in tüm portları (8090/80/443/8080/8443) ve 45.92.160.234 (80/8091) ~0,07 sn'de
  exit 7 → IP'nin tamamı engelli. Açık: onrender.com, serv00, ct8, zeabur, choreo, firebaseapp, surge, gitlab, alwaysdata, clever-cloud. Kapalı: render.com paneli.
- `relay/kopru/` (yeni): Dockerfile (`nginx:1.27-alpine`) + `default.conf.template` — sadece nginx ters vekil → `UPSTREAM` (varsayılan baza :8090).
  Tamponsuz (uzun bekleme ≤30 sn hemen geçer), gövde 4 MB'a kadar, 90 sn zaman aşımı. Python yönlendirici kullanılmadı (ön VPS'te tıkanmıştı).
- Yerel test (apt nginx 1.24 + yerel relay.py): `/health` aynı kimlik; 25 sn bekleme 3 sn'de post ile bırakıldı; boş bekleme 25 sn tutuldu;
  1 MB yazı aynen döndü; 1,9 MB `/v1/` nginx'te 413 almadı. Docker Hub 429 verdiği için Dockerfile'ın kendisi burada derlenmedi (Render derler).
- relay.py değişmedi: hız sınırı IP başına dakikada 300 000 — köprü arkasında herkes tek IP olsa da sorun yok.
- `subbot.py`: `relay_url_norm` https adresini portsuz kabul eder (önce `:8090` ekleyip bozuyordu); `app_relay_pub` `relay_pub` SADECE https ise
  (köprü) kullanır — eski http ön VPS adresi yine yok sayılır (13.12 kuralı); köprü 3 dk cevap vermezse (`relay_fo`) telefonlar bazaya.
  Yeni `/kopri https://ad.onrender.com` (köprü + baza aynı kimliği vermezse kabul etmez) / `/kopri off`; `CMD_HELP` + habar serweri görünümünde köprü satırı.
  Test: `test_gchat_bot.py` 39/0; `/kopri` mini testi 8/0 (köne http yok sayılır, yanlış baza reddedilir, doğru köprü, düşerse baza, off).
- Render free (docs okundu): 15 dk trafiksizse uyur (botun dakikalık sağlık kontrolü uyandırır), 750 saat/ay, bant aşılır ve kart yoksa
  ay sonuna kadar askıya alınır; kullanım politikası «ağ kısıtlarını aşma» ve «yüksek giden trafik» için askıya alabilir → risk; yedek: serv00/ct8.
- Render kayıtta kart istedi (kart bağlıysa trafik aşımı karttan çekilir) → kullanıcı vazgeçti, kartsız yer araştırıldı:
  Netlify (`_redirects` 200) vekil zaman aşımı 26 sn — uygulama chat/DM'de `wait=25` bekliyor → yetmez. alwaysdata free «proxy» yasağı yazıyor.
  serv00'da `devil www add … proxy` var ama sadece yerel porta, ToS doğrulanmadı. **Vercel Hobby**: kartsız, dış adrese rewrite (vekil) 120 sn,
  100 GB/ay aşılınca para değil DURDURMA. → `relay/vercel/vercel.json` (`/:path*` → `http://23.95.197.251:8090/:path*`) + `index.html`.
  Bilinmeyen: vercel.app TM'de açık mı, http IP hedefi kabul ediliyor mu (olmazsa `23-95-197-251.sslip.io`). Önce Termux testi.
- Açık: kullanıcı Render'da (VPN ile) kurup Termux'ta (VPN kapalı, mobil + Wi-Fi) `/health` test edecek; ancak o zaman `/kopri`. APP_AI_RULES köprü çalışınca.

**83. APK 1.47.99 — baza açılmayınca Global chat Google'dan okunur**
- Kullanıcının `/gfire` + `/chathiz` ekranı: kendi telefonu (👑a8a342, 1.47.97, VPN kapalı) mesajı Google ile 4,3 sn'de bota ulaştırmış;
  ama `/gfire` «telefonlarda okamak: topic-e ýazylmadyk 1». Diğer VPN'siz telefonlarda «⚠ ConnectException göni» (bazaya doğrudan bağlanılamıyor).
- Sebep (kod): Google okuma yolu (`gcLive`) sadece bu açılışta FCM'den en az bir chat satırı geldiyse açılıyor. Gelmediyse chat baza relay'den okunuyor;
  baza açılmayınca `global()` hiçbir yerden okumuyordu (Fs kapalı, `Sub.relay` dolu → çık). Sonuç: mesaj gidiyor ama ⏳ kalıyor, chat yenilenmiyor.
- Düzeltme (`Msg.kt`): `gcFallback()` — relay cevap vermezse (hem `global()`, hem `relGLoop`) chat `gs/last`'tan okunur, en çok 8 sn'de bir
  (çoğu zaman sadece `sq` — 1 okuma; yeni satır varsa tam belge). Firebase kotası dolunca (`Gc.quota`) çalışmaz.
- Profil fotoğrafları / resimler hâlâ bazadan gelir: baza TM'den açılmıyorsa onlar gelmez (Google'a taşınmadı). Teşhis için kullanıcıdan
  Termux'ta VPN kapalı `curl http://23.95.197.251:8090/health` istendi.
- Testler 103/0. APK 1.47.99 (versionCode 202), SHA-256 `f7a310eaed38050934b584fda44a4c9f85b20928843dd09cdb810c7604da928e`.

**82. Premium'da sadece ms veren kanal kodları (bot) + chat ⏳ şikâyeti (13 Aralık)**
- Kullanıcı ekran görüntüsü: Premium sekmesinde «tm · ⚠ TCP: serwere birikip bolmady · n/a» kanal kodları (Fransa, Polonya, İngiltere…).
  Sebep: 12.12'deki `/kanalkod` açıkken @happvpn / @supervpntm kodlarının HEPSİ `#tvboth` ile Premium'a da konuyordu.
- Düzeltme (`subbot.py`): `app_ch_ms_ok` — kanal kodu Premium'da sadece son telefon raporu ms > 0 ve 3 saatten yeniyse (`hp_ms`).
  n/a / ölçülmemiş kanal kodları Free'de kalır (orada ölçülür, ms verince Premium'a geri gelir). `/kanalkod` metni güncellendi (şu an kaç tane).
  Test: fonksiyon 5 durum (ms / n/a / eski / yok / boş) doğru; `test_gchat_bot.py` 39/0. `APP_AI_RULES` etkilenmez (kanal kodlarından söz etmiyor).
- Chat: kullanıcı «mesajlarım gitmiyor (⏳), yüklenmiyor, profil fotoğrafları yok» dedi. Konteynerden baza relay'e erişim yok (proxy kapalı) —
  teşhis için kullanıcıdan botta `/chathiz` ve `/gfire` çıktısı ve VPN açık mı kapalı mı bilgisi istendi.

**81. APK 1.47.98 — akıcılık («yağ gibi»; bağlan basınca / bağlanırken kasma)**
- Kullanıcı: «bağlan butonuna basınca, bağlanırken kasıyor — her yeri kontrol et». Ölçüm: Playwright + sahte `NB` (150 sunucu), CPU 6×/15× yavaş
  (`tools/perf_ui.js` fps/uzun görev — `PORT`, `NBD`=köprü gecikmesi ms, `settle`=küre durunca; `tools/perf_trace.js` Chrome izi;
  `tools/perf_prof.js` JS profili). Eski sürüm 8766'da, yeni 8765'te aynı anda ölçüldü (A/B).
- Bulgular (kanıt): JS az; asıl yük **boyama**. Sunucular sayfasında 5 sn'de 1047 ms Paint — animasyonsuz 84 ms. Sebep: Premium sekmesinde
  her satırdaki «PREMIUM» rozeti (`.svpr`, 50 adet) `background-position` ile parlıyordu → her karede bütün liste yeniden çiziliyordu.
  Ana sayfada tam ekran `.sweep` parıltısı (390×600) aynı şekilde. Bağlıyken dünya küresi her karede (30/sn) bütün pikselleri hesaplayıp
  `putImageData` yapıyordu. Bağlanırken her `srv` olayı (350 ms'de bir, ayrıca `poll()` her saniye) `NB.servers()` + 150 satır çizimi.
- Düzeltmeler (görünüm aynı — ekran görüntüleriyle eski/yeni karşılaştırıldı: Free/Premium/PUBG sekmeleri, seçili satır, «iň çalt», rozet yeri):
  1. `.svpr` ve `.sweep` parıltısı `::before` + `transform` (GPU, yeniden boyama yok). Rozette `overflow:clip` (hidden yedek) — `hidden`
     inline-block'un taban çizgisini kaydırıp rozeti ~5 px yukarı itiyordu; iç ince çerçeve `::after` ile üstte.
  2. Küre: piksel hesabı sadece döndürülünce (yaw/pitch) yapılır, sonra önbellek tuvalden `drawImage`; pitch 1° adımla (`prepare` dönüşte
     her karede trigonometri yapmasın). İlk denemede önbellek adı `this.gc` idi — kürenin pointercancel işleyicisiyle çakıştı; `this.gCv`.
  3. Sunucu satırlarına `content-visibility:auto` (+ `contain-intrinsic-size` yedek değeri eski WebView için).
  4. `app.js` `srvOk()`: arka plan ölçümünün `srv` olayları en çok 1,2 sn'de bir işlenir — hem take döngüsünde hem `poll()`'da (ilk sürümde
     `poll()` atlıyordu, test yakaladı). Test: 5 sn'de `NB.servers()` 14 → 4; geride kalan son güncelleme 1,2 sn içinde geliyor; elle yenileme hemen.
- Sonuç (aynı koşulda A/B, fps; makine yükü ölçümler arasında değiştiği için mutlak sayılar değil fark önemli):
  - CPU 15×, ana sayfa: bağlanırken 24–28 → 34–37; bağlanır bağlanmaz (küre dönüyor) 15–16 → 21–26; küre durunca 22–23 → 26–32 (uzun görev ~3× az).
  - CPU 15×, sunucular: boş 20 → 54–57, bağlanırken 6 → 25, bağlı 18 → 41–52.
  - CPU 6× + köprü 40 ms (telefondaki senkron `NB.*` çağrısı benzetimi): ana sayfa bağlanırken 43 → 53 (p95 50 → 17 ms), bağlı 48 → 55.
- Kalan: bağlanır bağlanmaz kürenin hedefe dönüşü (1–2 sn) hâlâ en ağır an. Kotlin tarafı ölçülmedi (kod okundu: servis işi thread'de,
  ana iş parçacığında prefs/dosya/bildirim işleri var) — gerçek telefonda donma olursa `/donma` (1.47.96 Stall) gösterir.
- APK 1.47.98 (versionCode 201), testler 103/0, imza `38d53222…ae26`,
  SHA-256 `1ac053538320fd3234ddaf2313f9ee2d1a76771c4892960eac7be1fb7e4abe00`.
  `APP_AI_RULES` değişmedi (kullanıcıya görünen yeni özellik / bilgi yok).

**80. AI: SHAREit — anlaşılmazsa sil (sıra netleşti)**
- Kullanıcı sordu: AI, SHAREit ayar yolunu anlatamazsa silmesini söylüyor mu? Önceki metinde «son çare: sil» vardı ama koşulsuzdu
  (AI hepsini tek mesajda söyleyebilirdi). Şimdi: ilk cevapta sadece ayar yolu; kullanıcı «tapmadym / bolmady / ýene SHAREit / düşünmedim»
  derse → SHAREit'i geçici sil (Sazlamalar → Programmalar → SHAREit → Pozmak), APK'yı kur, sonra SHAREit'i geri yükleyebilir; ya da Files → Download.

**79. Susturma notu adam yazmış gibi (bot şablonu kaldırıldı)**
- Kullanıcı: Mergen'in «🔇 CosmicHawk_979 — Global chatda 2 sagat ýazyp bilmez. Sebäbi: sögünç» notu bot şablonu gibi — «ele veriyor herşeyi».
- `app_gm_notice` artık `gm_say(nick, key)`: sebebe göre doğal cümle (`GM_SAY` + 4 rastgele kalıp `GM_SAY_T`; AI'nın kendi sebebi
  için sebepsiz 2 kalıp `GM_SAY_X`), 🔇 / «Sebäbi:» yok. Örnek: «CosmicHawk_979, sögünmek bolanok dos 🤐 2 sagat dynç al».
  Susturulan kişiye giden sebep (`k:"mute"`) ve `/aiban` kaydı değişmedi. `test_gchat_bot.py` 39/39.

**78. Admin paneli VPN'siz (Firebase) + «Täzele» SHAREit'e gitmesin — APK 1.47.97**
- İstek: admin paneli VPN'siz çalışsın (Global chat gibi Firebase ile); videoda (VID_20261212_224225) uygulama içi «Täzele» →
  APK sistem yükleyicisi yerine «Браузер файлов SHAREit»te açılıyor (dosya «SDOC-…SI», «?» ikonu), SHAREit silinmedikçe kurulmuyor.
  (İlk gönderilen video yanlıştı — 2 sn ana ekran.)
- Admin — uygulama (`Msg.adm`): VPN kapalıysa ya da relay (baza) çalışmıyorsa (`admGoogle()`), istek aynı şifreli zarfla Google
  `gq/<id>`'e yazılır (chat ile aynı kural, kural değişikliği gerekmez); yazılamazsa eski yol. Cevap: `gs/a<telefon>` 2 sn'de bir
  okunur (`Gc.doc`, `admWatch`) — bekleyen cevap kalmayınca ya da son istekten 45 sn sonra durur; ilk okuma eski cevabı göstermez.
- Admin — bot: `gc_take` artık `adm`'yi de kabul eder (`GC_ADM[dev]`); `app_adm_out` bu telefonlara cevabı `gs/a<dev>`'e de yazar
  (`gs/` herkese `get` açık; içerik uygulama anahtarı + admin şifresi ile şifreli). `/gfire`'da «admin jogaby» yazma sayısı.
- «Täzele»: `Upd.install` sistemin paket yükleyicisini (`MATCH_SYSTEM_ONLY`, adında «packageinstaller») doğrudan seçer;
  bulunamazsa / açılmazsa eski davranış. Manifest `<queries>`'e APK VIEW intent'i eklendi. Not: düzeltme 1.47.97'den SONRAKİ
  güncellemelerde etkili (eski sürümdeki «Täzele» hâlâ eski kodu çalıştırır) — o yüzden AI'a talimat eklendi.
- AI (`APP_AI_RULES` ÝYGY SORAGLAR): «SHAREit APK-ny açýar» maddesi — Sazlamalar → Programmalar → SHAREit → «Adaty boýunça açmak»
  → «Adaty sazlamalary arassala», sonra APK → «Paket gurnaýjy» → «Hemişe»; Xiaomi yolu; Files/Download; son çare SHAREit'i geçici sil.
- Danışman incelemesi sonrası düzeltmeler (aynı 1.47.97, yeniden derlendi): (1) Google admin istekleri TEK iş parçacığında sırayla
  (`gaEx`) — bot `ts <= son` isteği atıyor, paralel `Thread`ler (80 resim parçası) sırayı bozabiliyordu; (2) `gs/a` başlangıç durumu
  istekten ÖNCE okunur (bot hızlı cevap verirse ilk cevap kaybolmasın), «yok» (404) ile «okunamadı» ayrıldı (`Gc.lastCode` her istekte 0'lanır);
  (3) zarf 8800 karakteri geçerse eski yol — en büyük istek (resim parçası 4000) ölçüldü: 7831 < 9000 (kural sınırı).
- Kota (Google ücretsiz: günde 20 000 yazma, 50 000 okuma, chat ile ortak): panel açıkken `get` ~20 sn'de bir → admin-saat başına
  ~540 yazma (gq + silme + gs/a) ve ~540 telefon okuması (cevap gelince okuma durur).
- Testler: `testReleaseUnitTest` 103/0 (`GcTest.installer`, `Gc.doc`, `admGoogle`), `test_gchat_bot.py` 39/39 (adm gq → gs/a).
  Telefonda denenmedi (yükleyici seçimi ve admin gidiş-dönüşü sadece birim testli).
- APK 1.47.97 (versionCode 200), imza `38d53222…ae26`, SHA-256 `442b2aeb34c7cfe4edea21f3b42c41f1ba7f12e693ff1e9446515a6167d78665`.
  1.47.96 linki artık yok (`apk` dalında sadece son sürüm). `/taze` yapılmadı.

**77. Donma teşhisi — APK 1.47.96 + bot `/donma`**
- Kullanıcının videosu: VPN'e (uygulamaya) geri dönünce ~5 sn bağlan düğmesi / hız / durum donuk, CSS kar yağmaya devam ediyor;
  sonra bekleyen dokunuşlar birden çalışıyor (Premium→Auto, Çehiýa'ya yeniden bağlanma), «Surat iberilmedi» uyarısı. Kar CSS ile
  (compositor) döndüğü için donan JS ya da ana iş parçacığı. Kodu okuyarak kesin neden bulunamadı (köprü `state/info/take` ucuz,
  `Msg.take` kilidi kısa, `Mus.start` müzik kapalıyken boş, `N.s` 5 dk önbellekli, «srv» olayları 1.47.94'te toplu) → ölçüm eklendi.
- Uygulama: yeni `Stall.kt` — 500 ms'de bir ana iş parçacığına «nabız»; 1.5 sn gelmezse ana iş parçacığının stack'i, JavaBridge
  iş parçacığı bizim kodda 1.5 sn+ aynı yerde durursa onun stack'i bota gider (`k:"stall"`, en çok 6 rapor/işlem).
  `Main.jsProbe`: öne çıktıktan sonra 15 sn boyunca `evaluateJavascript` gidiş-dönüş süresi; >1.5 sn ise sayfa + son olay partisi
  (`window.__evs`, app.js take döngüsü) + kaçıncı ms'de olduğu gider. Sadece ekran açıkken sayılır.
- Bot: `k == "stall"` → `RUN["stall"]` (son 30); yeni `/donma` komutu (son 8, ana iş parçacığı / JS köprüsü / JS, süre, stack) + `CMD_HELP`.
- Testler: `testReleaseUnitTest` 102/0, `test_gchat_bot.py` 36/36, `/donma` elle denendi (sahte rapor, HTML kaçışı doğru).
- APK 1.47.96 (versionCode 199), imza `38d53222…ae26`, SHA-256 `5f18e06b8ca4743aeffc850a9fd4a9f0c9a6a52022fb1dea3c5887c4386e34b8`,
  `apk` dalı `fc05438`, iki link indirildi ve eşleşti. Herkese yayın (`/taze`) yapılmadı — sadece teşhis için kullanıcının telefonuna.
- Yeni ön VPS (sadece site + APK): kullanıcı yeni VPS alacak; adımlar `on_vps_kur.sh` + `/vpsip` (kayıt 74).

**76. Firebase Global chat çalışıyor — VPN'siz (kullanıcı onayladı, 1.47.95 tek telefon)**
- `/gfire` (22:30): gq/ okamak «⚠️ sorag bilen» (dinleyici yok — beklenen), Gelen 5 (ret 2 = 21:21'deki eski mesajlar, 10 dk'dan eski,
  konmadı), FCM ✅ 3 ❌ 0, gs/last ✅ 3 ❌ 0, bugün yazma ≈ 8 / 20 000, silme 5. Son 3 mesajın yolu: google 3.
  Telefon durumu: ilk 2 mesaj «topic-e ýazylmadyk» (ilk FCM satırı gelmeden), sonra «FCM bilen okaýar» → FCM topic TM'de VPN'siz geliyor,
  `tm.yol.vpn` için kayıtlı App ID `tm.yol.app`'ta da çalıştı (durum 3 görülmedi). Kullanıcı: «artık VPN'siz gidiyor».
- Açık: 1.47.95'i herkese yayın (ön VPS /root/apk → `/taze`); eski ön VPS 45.92'de yeni `on_vps_kur.sh` (DNAT kaldırma) — bir gün sonra.

**75. Bot gq/'yü hiç okumuyordu — «Listen queries are not supported for this database»** (`subbot.py`, `tools/test_gchat_bot.py`)
- Kullanıcının VPS günlüğü (baza): tek `subbot` süreci, `subbot.retired` yok; her 30 sn `FAILED_PRECONDITION: Listen queries are not
  supported for this database` (eski projedeki «default» adlı veritabanı canlı dinlemeyi desteklemiyor). Dinleyici açılıp hemen düşüyor,
  `gc_loop` her 30 sn yeniden açıyordu; mod «listen» kaldığı için yoklama (poll) hiç çalışmadı → telefonun gq/ mesajı işlenmedi (uygulamada ⏳ ✓✓).
- Düzeltme: dinleyici açıldıktan sonra 90 sn içinde 2 kez üst üste düşerse `nolisten` → kalıcı yoklama (`:runQuery`), 10 dk'da bir
  yeniden deneme yok. Yoklama aralığı boşta 8 → 10 sn (boş sorgu da 1 okuma; günde ≈ 8 600 / 50 000), son 2 dk'da mesaj varsa 3 sn.
- `faulthandler`: bot yine cevap vermezse VPS'te `kill -USR1 <pid>` tüm iş parçacıklarının yığınını günlüğe yazar.
- Açık: kullanıcı `/start`'ta kurucu düğmelerini görmedi, `/gfire` ve dosya yükleme cevapsız kaldı (sahip olarak tanınmıyor gibi).
  Günlükte ADMIN_IDS / Conflict / handoff izi yok. **Çözüldü: kullanıcı diğer Telegram hesabından yazıyormuş** (ipucu: sahip hesabındaki
  sabitlenmiş «/aiban» mesajı ekranlarda yoktu). Bot hatası değil.
- Test: `test_gchat_bot.py` 36/36 (yeni: «diňleýji derrew düşýär → 2 synanyşykdan soň sorag bilen, gq/ okaldy»; sahte saat).

**74. Ön VPS sadece APK/site — telefonlar doğrudan bazaya** (`subbot.py`, `tools/on_vps_kur.sh`, CLAUDE.md, devir.md)
- Kullanıcı: «Ön VPS artık sadece VPN'siz APK indirme (site / uygulama içi güncelleme) için; sunucular, kodlar, başka hiçbir şey geçmeyecek;
  Global chat ön VPS'ten çalışmayacak — sadece Firebase, o durursa baza VPS».
- `app_relay_pub` artık hep bazayı verir (`relay_pub` yok sayılır) → abonelik dosyasında `#tvrel:`/`#tvdb:` = `http://23.95.197.251:8090`
  (baza TM'den VPN'siz açılıyor; uygulamada SEEDS'te zaten var). APK gerekmez: telefonlar abonelik dosyasını yenileyince geçer.
- 📡 Habar serweri: «🌐 Öňdäki VPS-i çalyş» düğmesi ve metni kaldırıldı.
- `on_vps_kur.sh` yeniden yazıldı: 1) eski `tvfwd` DNAT / `tvrelay` geçiriciyi kaldırır (bot olan VPS'te — baza — hiçbir şey yapmadan durur),
  2) en yeni APK, 3) apk_srv 8091 + 80, 4) kontrol (APK 8091/80, site). Sonra botta `/vpsip IP`.
- Sıra: önce yeni `subbot.py` (telefonlar bazaya geçer), eski ön VPS 45.92'de betiği bir gün sonra çalıştır (eski adresi önbellekte tutan telefonlar için).
- Kontrol: `py_compile`, `sh -n`, `test_gchat_bot.py` 35/35, `app_relay_pub({relay: baza, relay_pub: ön})` → baza.
- Aynı mesajda: uygulamada Global chat mesajı «⏳ ✓✓» bekliyor (gq/'ye yazıldı, bot işlemedi) ve Telegram botu `/gfire`'a cevap vermiyor,
  düğmeler kayboldu → bot çalışmıyor / takılmış görünüyor. Kullanıcıdan `systemctl status` + günlük istendi (sebep henüz bilinmiyor).

**73. APK 1.47.95 (versionCode 198) — `apk` dalında, henüz yayınlanmadı (önce tek telefonda deneme)**
- İçinde: Firebase Global chat (`#tvgc`, Gc.kt), eski WebView `\p{}` düzeltmesi, diag'a WebView sürümü, şapka sadece Global chat
  avatarlarında, müzik düğmesi açma-kapama (switch), Premium PUBG listesinde sadece abonelik kodları.
- Kontrol: `testReleaseUnitTest` 102 test, 0 hata; imza sertifikası 38:D5:…:AE:26 ✅; paket tm.yol.app 198 / 1.47.95;
  SHA-256 `038cbbcc19079ed40e750d92f3abb7d3f1f3743b8b657866eb8092ff911c6a3c` — iki link (github.com/raw, raw.githubusercontent) indirildi, eşleşti.
- `APP_AI_RULES`: şapka satırı «Global chatda awatarlarda (profilde ýok)», aýdym düwmesi satırı switch görnüşine göre düzeltildi.
- Deneme: telefona kur, Global chat'e yaz → botta `/gfire`: «Gelen» artmalı, mesaj yolu «google», telefon durumu 1 (FCM ok).
  Durum 3 → Firebase'e `tm.yol.app` Android uygulaması ekle, `/gfire eski <App ID>`.

**72. `/gfire eski` sonucu — kurulum kontrolü 6/6 ✅** (kod değişmedi)
- Kullanıcının ekranı: proje true-oarlock-494218-n7, baza «default»; hizmet hesabı, Firestore + bot yetkisi, program gs/ okuma,
  program gq/ yazma, kuralların yanlış yazmayı reddetmesi, FCM topic — hepsi ✅. «gq/ okamak: —» normal: mesaj kurulumdan hemen sonra
  yazıldı, döngü dinleyiciyi birkaç saniye sonra başlatır (`gc_loop`). Kullanıcıya: 30 sn sonra `/gfire` → «✅ diňleýji» beklenir;
  «⚠️ sorag bilen» çıkarsa pip kurulumu olmamış demektir.
- Telefonlar ancak yeni APK ile Google yoluna geçer (1.47.94 `#tvgc`'yi tanımaz, eski yoldan devam eder). Açık: APK'yı derleyip
  tek telefonda denemek; FCM token'ı `tm.yol.app` paketinde alınamazsa (`/gfire` → telefon durumu 3) Firebase'e `tm.yol.app` uygulaması eklenir.

**71. Firebase: eski proje kullanılacak — `/gfire eski`** (`subbot.py`)
- Kullanıcı: «eskiden zaten yapmıştık» — Firebase konsolu ekranları: eski proje (Spark, veritabanı adı «default», kurallar m/g/gi/p/q/d/n/x/r,
  Android uygulaması kayıtlı paket `tm.yol.vpn`; günlük okuma ~152, yazma 3). Yeni proje gerekmiyor.
- `/gfire eski [app-id]`: botta kayıtlı eski `fs_proj` / `fs_key` / `fs_db` / `fcm_app` ile kurar ve 6 adımlı testi çalıştırır (proje «tv» = VPS işareti ise reddeder).
  Kurallar: eskiler silinmez, sadece `gq` + `gs` blokları eklenir (`GC_RULES_ADD`, `/gfire` gösterir).
- Açık nokta: kayıtlı Android uygulaması eski paket `tm.yol.vpn`; şimdiki paket `tm.yol.app`. FCM belgesi eski app-id ile de alınabilir ama emin değilim —
  güvenli yol aynı projeye `tm.yol.app` paketli Android uygulaması eklemek ve onun app-id'sini `/gfire eski 1:…:android:…` ile vermek.
- Test: `tools/test_gchat_bot.py` 35/35.

**70. Global chat Firebase'e taşıma — kod (bot + uygulama), kurulum bekliyor** (`subbot.py`, `Gc.kt`, `Msg.kt`, `Push.kt`, `Sub.kt`)
- İstek: «Global chat'te ön VPS kullanılmasın, sadece Firebase». 8 hesaplı kota rotasyonu yine yapılmadı (Google koşulları), tek proje.
- Firestore ücretsiz kota (firebase.google.com/docs/firestore/quotas, bugün okundu): günde 50 000 okuma / 20 000 yazma / 20 000 silme,
  gece yarısı (Pasifik) sıfırlanır; boş sorgu da 1 okuma. Bu yüzden telefonlar chat'i Firestore'dan sorgulamıyor — okuma FCM ile (ücretsiz).
- Tasarım: ayrı meta etiketi `#tvgc: proje anahtar appid` (sadece chat; `#tvfs`/`Fs.kt` değişmedi — DM, profil, foto, liste VPS'te kalır).
  - Yazma: telefon `send()` ile aynı şifreli zarfı (k=gp) Firestore `gq/<id>`'ye yazar (sadece oluşturma). Bot `gq/`'yu dinler
    (`google-cloud-firestore` `on_snapshot` — sadece yeni belge okunur; paket yoksa 3–8 sn'de bir sorgu, /gfire uyarır), zarfı açar,
    sadece «gp» kabul eder, mevcut kontrol (`app_gpost`: ban, mute, spam, küfür…) → relay'e koyar → `gq/` belgesini siler.
  - Dağıtım: `ntfy_pub` chat konusuna her başarılı yazışta `gc_fan`: satır `{id (relay id), time, message, sq}` FCM topic'e
    (normal öncelik, TTL 60 sn; >3.5 KB ise sadece sq) + bellekte son 200 satır (`/root/gc_rows.json`) + `gs/last` (son 80, en çok 10 sn'de bir yazma).
    Silme satırları da aynı yoldan gider.
  - Telefon: FCM topic'e sadece uygulama ekrandayken abone (60 sn sonra çıkar). `gr` satırı → `globalRel2` (relay imlecini değiştirmez).
    FCM satırları kaçırıyorsa (gs/last'ta 30 sn'den eski, gelmemiş satır, 2 kez üst üste) → eski yol (ön VPS relay), yeni FCM satırı gelince geri.
    Google yazma başarısız / 429 → aynı mesaj aynı kimlikle eski yoldan (bot iki kez koymaz). Etiket yoksa davranış birebir eskisi.
  - `/gfire`: kurulum adımları + Firestore kuralları (`gq` sadece create, `gs` sadece get), `/gfire proje AIza… 1:…:android:…` (mesaj silinir) → 6 adımlı test
    (servis hesabı, bot yazma, uygulama gs okuma, gq yazma, kural koruması, FCM izni) → hepsi ✅ ise telefonlara `#tvgc`. `/gfire kapat|ac|test`.
    Durum: dinleyici/yoklama, gelen, FCM ✅/❌, gs/last, son 60 mesajın yolu ve telefonların okuma durumu (`gcs`: 1 FCM ile, 2 FCM gelmedi, 3 FCM belgesi yok).
  - `fcm_push` (DM/bildirim) Google chat projesi varsa onu kullanır (telefonun FCM belgesi o projeden).
- Son kontrolden sonra düzeltmeler (aynı gün):
  - Komut adı `/gfire` (botta `/gchat` zaten vardı — chat kaydı dosyası; test yakaladı, ikinci tanım eskisini ezmiyordu).
  - Veritabanı adı: Firebase bazen «default» diye oluşturuyor → `/gfire` testi `(default)` / `default` dener, `#tvgc`'ye 4. alan olarak yazılır.
  - Telefon eski yolu (ön VPS relay) **ilk FCM chat satırı gelene kadar** bırakmaz (FCM'in TM'de gelip gelmediği bilinmiyor); gs/last 3 kez üst üste
    okunamazsa da eski yola döner. Boşluk gs/last'tan sonra kalırsa 3→6→…60 sn bekleyerek tekrar (her döngüde okuma yok).
  - Kota: gs/last en çok 10 sn'de bir (günde ≤ 8640 yazma; 20 000 sınırı telefon mesajlarıyla paylaşılıyor). gs/last'ta ayrı `sq` alanı:
    2 dk'lık kontrol sadece `sq`'yu okur (`mask.fieldPaths=sq`, aylık 10 GB trafik sınırı için), tam belge sadece chat açılınca / boşlukta / sq ilerleyince.
    `/gfire` bugünkü yazma / silme sayısını (Pasifik gün) sınırla gösterir; okuma sayısı Firebase konsolunda.
  - `gq/`'da 10 dk'dan eski mesaj chat'e konmaz (bot / dinleyici durmuşsa geç düşmesin), sadece silinir.
  - gs/last'a son 200 silinen kimlik (`d`) eklendi — uzun süre uzak kalan telefon silinen mesajları da siler.
  - FCM topic aboneliği 30 sn'de bir denenir (her döngüde değil).
  - FCM veri sınırı resmi sayfadan doğrulandı: 4096 bayt (setir >3500 ise sadece sq gider). Topic aboneliği sınırsız, fan-out sınırı bizim için önemsiz.
- Doğrulama: `py_compile` OK; `tools/test_gchat_bot.py` (sahte relay/Firestore/FCM + `/gfire` komutu, HTML kontrolü) 33/33;
  `:app:testDebugUnitTest` 102 test 0 hata (yeni `GcTest` 6).
  `google-cloud-firestore` 2.19 API'si (Client(database=), on_snapshot, Watch.is_active) paketten kontrol edildi.
  **Gerçek Firebase / TM'de denenmedi:** FCM topic mesajlarının TM'de VPN'siz gelip gelmediği bilinmiyor (bildirimlerin gelmesi relay ile de olabilir).
- Ön VPS chat yolundan tamamen çıkmadı: eski sürümler ve yedek (FCM gelmeyen / Play hizmeti olmayan telefon) için relay kalıyor.
- APK derlenmedi (kullanıcı henüz yayınlamıyor); sürüm numarası sonraki birleşik APK'da artırılacak.

**69. Şapka sadece Global chat'te + bugün söylenip yapılmayanlar listesi** (`main.dc.html`, `subbot.py`)
- Kullanıcı yeni şapkayı da beğenmedi: «sadece Global chatlerde olsun, profilde olmasın». Profil (kendi + başkasının) büyük avatarından
  `nyhat` kaldırıldı; şapka sadece Global chat mesaj avatarlarında (`.avw.nyh`, çerçevenin altında, 68'deki yerleşim). Rütbe sayfası örneğinde de yok.
  Bot `/yeniyil` açıklaması «Global chat avatarlarında şapka» olarak düzeltildi.
- Kullanıcıya bugün (12.12) söylenip henüz yapılmayanların listesi verildi: Firebase'e Global chat taşıma (FCM verisi geldi, karar bekleyen kısım),
  ön VPS'in «sadece site + APK indirme» düzeltmesi (ne bozuk olduğu sorulacak), fiji binlerce mesaj (yarın 14:24 dışa aktarma),
  kanal kodları ms (yeni APK + /olcum), «Ayaz baba» sorusu, S9+ kök neden (yeni APK diag), bugünkü uygulama değişikliklerinin APK'sı.

**68. Kullanıcı notları (12.12 öğleden sonra): AI adı, resmi dil, şapka, müzik düğmesi, Premium PUBG listesi** (`subbot.py`, `app.js`, `main.dc.html`, `Svc.kt`)
- Kullanıcıdan gelen bilgi: 16–20 rütbe hediyeleri olduğu gibi kalsın. En yüksek online ~150. Bildirimler VPN kapalıyken de geliyor (internet açıkken),
  yani FCM TM'de VPN'siz çalışıyor (Firebase planı için). AI şimdilik kapalı; yarın fiji dışa aktarması gelene ve bütün sorunlar bitene kadar yayın yok.
- AI adı «TurkmenVPN» görünüyordu: `GAI_NAME` sabitti. → `GAI_NAME = "Mergen"` (chat mesajlarının adı, `#tvrole`, profil `p/<AI>`).
  APP_AI_RULES'taki «TurkmenVPN» anışları Mergen'e çevrildi.
- AI fazla resmi / uzun konuşuyordu: GAI_RULES'ta çelişkili satırlar vardı («Sen TurkmenVPN … adminisiň ✨», «adyny ýa-da SIZ ulan», «1–2 sözlem iň köp 3»,
  sorulunca «Men admin kömekçisi, awtomatik» de). Düzeltildi: «siz» yok, herkese «sen»; çoğunlukla 2–8 söz, en çok 2 kısa cümle; kendinden «AI/bot/kömekçi»
  diye söz etmez (çok ciddi ve ısrarla sorulursa yalan söylemez, kısa «awtomatik jogap berýän admin hasaby» der — bu kısım bilerek korundu);
  FAKTLAR bölümünün resmi dili kopyalanmaz. Premium cevabı örneği de sen-diliyle yazıldı.
- «Eski AI'ın yazdıklarını yazıyor»: AI'a giden son 30 mesajlık bağlamda eski (resmi) AI mesajları vardı, model onları taklit ediyordu.
  → `GAI_SINCE`: bot açılmadan önceki AI mesajları bağlama girmez; AI'ın kendi mesajları bağlamda «Mergen» adıyla görünür.
- Şapka çerçevenin başını (aslan başı vb.) kapatıyordu: `ny_hat` artık çerçevenin ALTINDA (z-index 1 < `.avfr` 2) ve kişinin başında
  (büyük profil: 62×50, küçük: 22×18). Playwright ile f14 / f10 çerçeveleri ve çerçevesiz avatar kontrol edildi.
- Müzik düğmesi: açma-kapama (switch) gibi uzun (64 px); dönen plak düğmeciği kaldı — açık: sağda ve dönüyor, kapalı: solda. Ekran görüntüsüyle kontrol edildi.
- Premium PUBG: Premium sekmesinin PUBG bölümünde artık sadece Premium aboneliğinin kodları var; kanal kodları (`#tvboth`, PUBG olsa da) normal Premium
  listesinde (🎮 rozeti olmadan). Free sekmesi değişmedi. Premium'lu telefonda PUBG düğmesi de önce sadece abonelik kodlarını kullanır
  (`State.cands`; hiç yoksa eskisi gibi hepsi).
- Premium'daki kanal kodlarında ms yok: kod okundu, gösterimde hata bulunmadı. ms aynı anahtarla tutuluyor, iki sekmede de aynı değer görünür.
  Ekrandaki «TCP: serwere birikip bolmady» = sunucuya TM'den hiç bağlanılamadı (kod ölü). Hata yazısı olmayan «…» = ölçüm süresi içinde sonuç gelmedi.
  Kesin sebep için yeni sürümde botta `/olcum` çıktısı gerekiyor. Ölçüm gruplaması (`MeasureOrderTest.bothCodesWithPremium`) değiştirilmedi.
- Açık soru: «Ayaz baba ismi olmamış». 20. rütbenin adı zaten «Aýaz baba» (tk) / «Дед Мороз» / «Ayaz Baba»; ne kastedildiği kullanıcıya soruldu.
- Doğrulama: `py_compile` OK, `node --check app.js` OK, `:app:testDebugUnitTest` 96 test, 0 hata. APK derlenmedi (kullanıcı henüz yayınlamıyor).

**67. Global chat AI: Telegram grubundan (fiji) yazış tarzı — kalıcı** (`subbot.py`)
- Kullanıcı web.telegram.org sayfasını MHTML olarak kaydedip gönderdi; sayfada yüklü 78 mesaj çıkarıldı (isimler alınmadı).
- Tarz özeti kodda sabit: `GAI_STYLE_TG` (çok kısa 1–4 kelime, noktalama / büyük harf yok, Türkmen harfsiz Latin ý→y ň→n ş→s ç→c ä→a ö→o ü→u,
  az Rusça karışım, harf uzatma «nameeee», «howwa», gündelik cevaplar «Hawo / Yok / Bolyar / Gir / Cykyp tazeden gir», emoji seyrek).
  Global chat AI istemine `GAI_RULES + hafıza + GAI_STYLE_TG + günlük öğrenilen tarz` sırasıyla eklenir — bot yeniden başlasa da kaybolmaz.
  Küfür kelimeleri örneklere konmadı (sadece «sögünme» kuralı; «pizdes» = övgü kararı README 57'de aynen).
- Firebase işi için tespit: Firestore yolu (`Fs.kt`, 1.34–1.40) ve FCM bildirimi (`Push.kt`, 1.38: «g» bildirimi gelince chat okunur) zaten var;
  1.41'de (15.11) VPS'e geçildi. Bot «Google'a geç» düğmesi her şeyi (telemetri, admin, m/ kuyruğu) taşır → kota ilk gün biter.
  Plan (onay bekliyor): sadece Global chat (`g/`, `gi/`) yeni meta etiketle Google'a, gerisi VPS'te; FCM ile okuma azaltma; 429'da otomatik VPS'e dönüş.
  Önce kullanıcıdan: TM'de FCM bildirimi VPN'siz geliyor mu (mtalk.google.com), en yoğun anda chat açık telefon sayısı, günlük mesaj sayısı.

**66. Eski telefonlar, Mergen fotoğrafı, Firebase / Telegram grupları cevabı** (`app.js`, `subbot.py`)
- Eski telefon taraması: `app.js` acorn ile ES2017'ye göre ayrıştırıldı — tek engel 2 adet `/\p{L}…/u` regex'iydi (ES2018, Chrome 64+).
  Chrome 64'ten eski WebView'de (Android 7, güncellenmemiş WebView) bütün `app.js` SyntaxError ile çöküyor → arayüz boş kalırdı.
  Düzeltme: `RX_LN` / `RX_NICK` — `new RegExp(…, 'u')` try/catch, eski WebView'de Latin+Kiril yedek sınıf. Artık dosya ES2017'de temiz
  (`dc.js`, `main.dc.html` içi script de temiz). CSS flex `gap` Chrome 84 altında yok sayılır (boşluklar daralır, çalışır). Sonraki APK'ya girer.
- Diag (Sazlamalar → diag) bildirimine WebView ana sürümü ve Android sürümü eklendi (`WV 74 · A10`) — S9+ teşhisi için.
- Mergen fotoğrafı: kullanıcının gönderdiği gerçek kişi fotoğrafı KULLANILMADI; karakter tarifinden (21 yaş, atletik, kısa siyah saç, sarı camlı metal gözlük,
  beyaz tişört) ElevenLabs seedream-5-pro ile kurgusal kişi üretildi, 256×256 JPEG → `GAI_LOGO`. Bot yeniden başlayınca AI profiline yazılır.
- Firebase: uygulama + botta Google Firestore yolu zaten var (`Fs.kt`, `#tvfs`, bot Admin → Programma → 🔥 Firestore → «Google Firestore-a geç»;
  başka hesaptaki proje: «taslama-id AIza…» + botun hizmet hesabına o projede «Cloud Datastore User»). Ücretsiz plan günde 50 000 okuma —
  chat sorgusu yüzünden 1.41'de VPS'e geçilmişti. 8 hesap arasında kota dolunca geçiş (rotasyon) YAPILMADI: Google koşulları kotayı aşmak için çok proje
  kullanmayı açıkça yasaklıyor. Tek proje kurulumu anlatıldı; geçişten önce VPS'teki veriler (DM, foto, profil) Google'a taşınmıyor — ayrı iş.
- Telegram grupları (fiji vb.): web.telegram.org'dan okunamıyor (giriş gerekli); kullanıcıya bilgisayarda Telegram Desktop → Export chat history (JSON) yolu anlatıldı.

**65. APK 1.47.94 — deneme kesme, S9+ «0 serwer», donma, admin panelinden atma, Yeni yıl modu, müzik, 20 rütbe, free 3–5 sn**
- **Deneme süresi (madde 2):** `Lic.setTrial` deneme kodunu + bitişi hem `elapsedRealtime` hem duvar saatiyle kaydeder; `Lic.trialOver`
  yeniden başlatma yoksa elapsedRealtime'a bakar (telefon saatini geri almak işe yaramaz). `Svc` tick'i: bağlıyken deneme bittiyse kodu siler,
  VPN'i durdurur, «deneme bitti» bildirimi (3 dil). `Lic.exp()` bitmiş denemede null döner.
- **S9+ «0 serwer» (madde 1):** `Sub.refresh` yedeği: liste boşsa tohum kaynakları ön VPS modunda da denenir (önce sadece `!Fs.vps()`).
  Kök neden kesin değil → Sazlamalar → diag artık telefon tarihi/saati, sunucu sayısı, kaynak ve fsBase'i gösterir (kullanıcıdan ekran görüntüsü).
- **Donma / siyah ekran (madde 3):** bağlanırken parçacık efekti (`.gul` animasyon + drop-shadow) kaldırıldı; arka plandan dönünce VPN açıkken
  12 sn ölçüm yapılmaz (`Main.autoPing`); `take` kuyruğundaki aynı `srv` olayları tek çizime indirildi.
- **AI rütbesini profilden değiştirince admin panelinden atma (madde 18):** uygulama — panel sadece gerçek giriş hatasında kapanır
  (`Msg.admIn`, app.js adm `d.a !== 'get'`); bot — `xpgive` AI cihazında (`GAI_DEV`) `cfg.gai_lv`'yi değiştirir, hata dönmez.
- **7 günlük sowgat (madde 4):** `giftno` cevabı kullanıcıya açık mesaj (erken ise kalan saat).
- **Yeni yıl modu (madde 9, 20):** 3 fotoğraf (sabah / gün batımı / akşam ağaç) arka plan, beyaz yuvarlak kar (lite'ta tek katman),
  profillerde Noel şapkası; ana sayfada ❄️ düğmesi (varsayılan açık, `LS nyOff`). Bot `#tvny` (/yeniyil) kapatınca kar/foto/şapka/müzik gider, rütbeler kalır.
- **Müzik (madde 15):** `Mus.kt` (MediaPlayer, %30, döngü): uzun mp3 normal tema, kısa mp3 Yeni yıl; ana sayfada dönen plak simgesi — basınca durur/başlar
  (pref `mus`). Uygulama arka plana gidince durur.
- **20 rütbe (madde 19):** 16–20 Gar ýyldyzy, Buz kristaly, Aýaz, Gyş şasy, Aýaz baba (40000 / 55000 / 75000 / 100000 / 140000 bal), her biri +30 gün Premium,
  «Buz çarçuwasy». Rozetler ElevenLabs (seedream 5.5) ile üretildi, arka plan yerelde isnet modeli ile silindi (Higgsfield kredisi bitmişti), 384 px webp.
  Çerçeveler f16–f20 = f15'in buz renkli kopyası. CSS'te 15'e ait 17 kural 16–20'ye genişletildi. Bot `APP_LVL` / `APP_LVL_GIFT` 20'ye çıktı.
  Ayrıca rütbe sayfasındaki eski hata: «Iň ýokary dereje» yazısı 10. seviyeden itibaren çıkıyordu → artık sadece son seviyede.
- **Free 3–5 sn (madde 21, «premium gibi direkt değil ama 3-5 saniye»):** `Svc.start` Free'de abonelik yenilemesini 5 sn beklemez (liste 30 dk'dan yeni ise;
  önce 10 dk) ve en az 3+rand(0..2) sn bekler. İndirme kontrolü (`freeOk`, 3 dk'da bir) korunur — sunucu yakın zamanda kontrol edilmediyse süre birkaç sn uzar
  (kontrolü kaldırmak «ms var ama açılmıyor» sorununu geri getirir). AI kurallarındaki eski «10–15 sekunt» satırları düzeltildi. Premium özellik listesine «1–2 sekuntda birigýär».
- **Premium fiyatları:** `#tvpp` (bot /indirim) → eski fiyat üstü çizili + % indirim; yıllık indirim yoksa eski = 12×aylık.
- `APP_AI_RULES`: 20 rütbe, Yeni yıl modu / ❄️ / plak, deneme kesme, Free 3–5 sn, donma düzeltmesi, diag (sürüm numarası yazmadan).
- Kontroller: `node --check app.js`, Playwright (Yeni yıl açık/kapalı, Premium fiyatları, rütbe sayfası 18. seviye — JS hatası yok), `py_compile subbot.py`,
  `:app:testReleaseUnitTest` + `assembleRelease`.

**64. Global chat AI karakteri «Mergen» + kurucu komutları + sessizlikte kendisi yazar** (`subbot.py`)
- `GAI_RULES` başına KEŞP: adı Mergen, erkek, sakin, az ve öz konuşur, spor / futbol / spor salonu ilgisi; kişisel ayrıntıları kendisi
  uydurmaz / öne sürmez, şahsi soruya şakayla ya da soruyla cevap; hatasını kabul eder, kurucu düzeltirse uyar. «admin», «Mergen» diye çağrılınca cevap verir.
- Dürüstlük sınırı (bilerek): kendisini AI / bot diye tanıtmaz, 🤖 yok; ama biri CİDDİ «sen gerçek insan mısın?» diye sorarsa
  «admin kömekçisi, awtomatik jogap berýärin» der — insan olduğunu iddia etmez. Kullanıcının gönderdiği gerçek kişi fotoğrafı profil resmi yapılmadı.
- Cevaplardan «» “” „ " tırnakları otomatik silinir. Owner @'si kolay verilmez (ilk soruda geçiştirir, gerçekten gerekirse ve tekrar sorulursa verir);
  kendini «Men Mergen, chatyň admini» diye tanıtır (`app_owner_rule`).
- Kurucunun chat komutları (AI'ya hitap ederek): «sus / dym» → AI 1 saat sadece kurucuya cevap verir; «gürle / dowam et» → geri döner;
  birinin mesajını alıntılayıp «jogap ber» → AI o mesaja cevap verir (`GAI_FO_QUIET/TALK/ANS`, `app_gai_pick`, `app_gai_queue`);
  «ban» kelimesi kurucu susturma komutlarına eklendi (`OWN_MUTE_RE`).
- Chat 5 dk sessiz kalırsa (son mesaj insandan, son 2 saatte canlı, saat 9–23) AI kısa bir şey yazar («Bar adam nirde? 👀», «Chat öldümi…»);
  30 dk'da en çok 1 (`app_gai_idle`).
- Test: kurucu sus/gürle/jogap ber, kuyruk, sessizlik mesajı — script ile geçti.

**63. AI «gizli bilgi sızdırdı» — Final sonrası güncellemeler gizli** (`subbot.py`, `CLAUDE.md`)
- Global chatta AI «1.47.92 Final — indi täzelenme gelmez, arka fonda özi ýüklenýär» dedi. AI kurallarında Final'den sonra da sürümlerin
  arka planda sessiz indiği yazıyordu → «TÄZELENME GIZLIN» kuralı: bunu hiç söylemez, «täzelenme gelmez» diye söz de vermez; sadece «1.47.92 Final».
  «Täze wersiýa taýýar — Täzele» penceresini soran olursa «Täzele → Gurna». Yeni özellik maddelerinden sürüm numarası kaldırıldı (1.47.93).
- Not: 7 Aralık'taki «arka plan indirmesi anlatılabilir» kararı bununla değişti (CLAUDE.md güncellendi). Yanlış anladıysam geri alınabilir.
- 👍 her mesajda: `gai_emo_rep` — son 6 AI cevabında kullanılan emoji tekrar gelirse silinir.

**62. Deneme (20 dk) sonrası «ban» şikâyeti — yanlış «mod» işareti** (`subbot.py`)
- Neden: 1.47.93 ve öncesi deneme bitince VPN'i KAPATMIYOR; açık kalan oturum periyodik «use» raporu gönderiyor, bot bunu
  «süre bitince Premium sunucu kullanıyor (mod)» sayıp telefonu işaretliyordu (ödüller kapanıyor, kurucuya «⛔ Engelle» bildirimi).
- Düzeltme: 1.47.94'ten eski sürümlerde «use» raporu işaret sayılmaz (`APP_TRIAL_CUT_VER`); bir kerelik `app_pleak_use_fix` sadece «use» ile
  işaretlenmiş eski sürüm telefonların işaretini kaldırır; bunlardan engellenmiş olanlar `/synaglar` altında «Yanlış işaretlenip engellenenler»
  olarak listelenir (uygulamada Engelliler'den kaldırılabilir). Gerçek kesme 1.47.94'te uygulama tarafında.

**61. /vpn: her komut için açıklama düğmesi** (`subbot.py`)
- `/vpn` ve Admin «📋 Komutlar» altına her komut için mavi «ℹ️ /komut» düğmesi; basınca: CMD_HELP (kutu içinde), koddaki ayrıntı
  (açılır kutu) ve kullanım örnekleri. Kayıtlı 38 komutun hepsinin açıklaması var (test).

**60. Bot: yeni komutlar ve düzeltmeler** (`subbot.py`)
- **7 günlük sowgat key gelmedi** — 3 neden bulundu: (1) uygulama telefonda zaten süreli bir açar varsa yeni hediye açarını kaydetmiyor
  (`Msg.kt`: `Lic.exp == null` şartı) → bot artık mevcut açarı +2 gün uzatıyor (`app_key_extend`); (2) 6.5 gün sınırı takvim günüyle çakışıyordu
  (7. gün 23:59 → sonraki 7. gün 00:01 = 6 gün) → `GIFT_PER` 5.9 gün; (3) reddedilince telefona cevap gitmiyordu → `giftno` (1.47.94 gösterecek).
  Her deneme `gift_log`'da (açar + sonuç); **`/sowgatlar [ID]`** listeler (12.12 öncesi hediyeler açar tablosundan).
- **`/gonder`**: ön VPS'teki en yeni APK'yı Telegram kanala (ID 3652109682) «Türkmen VPN - 1.47.xx 🎉» yazısıyla gönderir; aynı sürüm ikinci kez
  `/gonder tekrar` ile (bot kanalda admin olmalı; 50 MB sınırı).
- **`/indirim`**: Yeni yıl indirimi — haftalık / aylık / yıllık yeni fiyat sırayla sorulur («0 — değiştirme» düğmesi), özet → «✅ Yayınla»:
  sipariş fiyatları (`app_plans`), «Habarlar» duyurusu, AI yeni fiyatı söyler, abonelikte `#tvpp: yeni… eski…` (1.47.94 eski fiyatı üstü çizili gösterecek);
  «❌ İndirimi bitir» hepsini geri alır.
- **`/kanalkod`** (varsayılan AÇIK): @happvpn ve @supervpntm kodları hem Premium'da hem Free'de (`#tvboth`), telefon «çalışmıyor» raporuyla silinmez
  (kanal yeni kod koyunca değişir; veri geçmeyen kod 2 saat gizlenme kuralı aynen).
- **`/yeniyil`** (varsayılan AÇIK): abonelikte `#tvny` — 1.47.94'ün Yeni yıl modu (arka plan, kar, şapka, müzik) Telegram'dan kapatılabilir.
- **`/aimodel <model>`**: programın AI ana modeli (istek: `qwen/qwen4-max`; artık varsayılan), deneme çağrısıyla doğrulanır; `/aimodel 0` eskisi.
  Kota dolarsa #59'daki ücretsiz Qwen'e geçiş aynen.
- **AI DM «✍️ Jogap ber» düğmesi**: «AI'ye yazdı» bildiriminin altında; basınca yazdığın cevap AI hesabından gider (önceden sadece alıntıyla).
  Bu mesajlar senin uygulamadaki kendi DM'lerinde görünmez — AI hesabı ayrı hesap.
- **Küfür**: «Ejem amy bomy» tipi (ejeň/ejem/eneň … + amy/amyny…) artık anında siliniyor + susturuluyor («ejem amyr gelipdir» etkilenmez).
- **VPN / kod satışı** (`GCHAT_SELL`, sebep «💸 VPN satışı»): VPN/kod/pubg/ping + lic/ls/satýan/продаю birlikteyse silinir + susturulur
  (örnek: «Kim pubg 60 70 pinkda oynasy gelse arkayn lic Vpn:open vpn»). 9 normal cümlede yanlış pozitif yok (test).
- **Premium metni** AI'ya: «Premium kodlar az kişi kullandığı için daha güçlü, internetinizin en yüksek gücünde, «Işlet»e basınca saniyede bağlanır, süre sınırı yok».
- **Premium alanlar** listesi sadece 1.47.92+ kullananlar (`APP_PBUY_MINVER`).

### 7 Aralık 2026 — oturum `claude/inceleme-aagn5q`

**59. AI: ücretli kota (7 gün / 5 saat) dolunca ücretsiz Qwen modellerine geçiş** (sadece `subbot.py`)
- Sorun (ekran): xkiro 7 günlük kota doldu → gpt-6.1-terra/sol, grok-4.7 hepsi HTTP 429; bilet AI'si, Global chat AI, moderasyon durdu.
  Ücretsiz modellerin ayrı kotası var (8M token / 5 sa, ekranda %0.7 kullanılmış).
- `ai_req`: ücretli model 429 / «usage limit» dönerse 1 saat boyunca bütün AI istekleri ücretsiz modellerle gider:
  yazı → `qwen/qwen3.8-max:free`, yedek `qwen3.7-max:free`, `qwen3.8-omni-flash:free`; fotoğraflı istek → `qwen3.8-omni-flash:free`.
  Saatte bir ücretli model tekrar denenir (kota açılınca kendiliğinden döner). Başka hatalar (500 vb.) eskisi gibi.
- Test (sahte istek): 429 → Qwen cevabı; sonraki istek ücretliye hiç gitmedi; fotoğraflı → omni-flash; 500 hatası geçişi tetiklemedi.

**58. AI hesabına («TurkmenVPN») özel mesaj → kurucuya Telegram'da, cevap AI hesabından** (`subbot.py` + APK 1.47.93)
- İstek: kullanıcılar AI'ye özel mesaj atabilsin, profilinde AI olduğu yazmasın, yazılanlar «AI'ye yazdı» diye kurucuya gelsin,
  kurucunun cevabı AI hesabından gitsin.
- Uygulama (`app.js`): AI profilinde «✉️ Ýaz» açık (`canDm`'den `!isAI` kaldırıldı), «🤖 AI kömekçisi…» yazısı silindi (ADMIN rozeti kalır).
  Engelle düğmesi / sürüm etiketi AI'de yine yok. Eski APK'larda düğme çıkmaz.
- Bot: DM'ler uçtan uca şifreli (P-256 ECDH, `Chat.kt`), bu yüzden bot AI hesabı için kendi anahtarını tutar:
  `aidm_k` (rastgele, sadece bot veritabanında; depoda yok), saf Python P-256 (yeni bağımlılık yok). `p/<AI>` profiline `k` (açar) yazılır
  (`create=False` — eski profil belgesi vardı; eski satır `create=True` olduğu için hiç güncellenmiyordu).
- Gelen: telefon `dmp` (to=AI) → hemen; `r/<AI>` (ilk yazanlar) dakikada bir; son 30 dk yazışanlar 15 sn'de bir okunur. Yazıyor / okundu /
  tepki / silme kayıtları iletilmez. İlk mesajda AI `{sys:"acc"}` gönderir (3 mesaj bekleme sınırı kalkar). Engellenenler (`ubans/gbans`) iletilmez.
- Telegram: `ORIG_ADMINS | OWN2`'ye «💬 AI'ye yazdı · nik · dev» + metin (fotoğraf ayrıca). Bu mesaja **yanıt (reply)** →
  `support_router` yakalar → `aidm_send` AI hesabından yazar + FCM + `dmn` bildirimi. Şimdilik sadece yazı cevap gider.
- Test: Java (`X509EncodedKeySpec` + `KeyAgreement`) ↔ Python ECDH 5/5 aynı sır, oda adı Kotlin formülüyle aynı; sahte Firestore + sahte
  bot ile uçtan uca 9/9 (profil anahtarı, iletme, hizmet kayıtlarının elenmesi, tekrar iletmeme, dmp'siz alım + fotoğraf, reply yakalama,
  telefonun çözebildiği cevap, bildirim). Playwright: AI profili tk/tr — Ýaz var, AI yazısı yok, DM sayfası açılıyor. Gerçek Firestore/Telegram'da denenmedi.
- `APP_AI_RULES`: 1.47.93 maddesi + «TurkmenVPN'e özel mesaj yazılabilir, admin cevap verir»; «iň täze wersiýa» 1.47.93.
- İndirme hızı (önceki soru): kullanıcı «VPN üzerinden indirme» düzeltmesini İSTEMEDİ — eklenmedi.

**57. Global chat: «pizdes» (öwgi) artık küfür sayılmıyor** (sadece `subbot.py`)
- Sorun (kullanıcı ekran görüntüsü, `/aiban`): «Pizdes pubg MS gowy berýä ýaman gowy vpn», «Agam pizdes gowow vpnin…» — iltifat eden 2 kişi
  bot filtresiyle (`GCHAT_BAD`, kelime «pizd») 1–2 saat susturulmuştu. Türkmen argosunda «pizdes» = «çok / müthiş».
- `GCHAT_BAD`: `пизд(?!ец)`, `\bp[iy][sz]d(?!e[cçszt])` — pizdes / pizdec / pizdets / pyzdes / пиздец geçer; pizda, пизда, pizdyuk vb. hâlâ küfür.
- AI moderatör: «pizdes» küfür örneklerinden çıkarıldı, «öwgi argosu, küfür değil» diye eklendi; `GM_AI_SAFE`'e de eklendi (AI işaretlese de susturulmaz).
- Varsayım: «pizdes» olumsuz anlamda da kullanılsa artık susturulmaz (öfke, küfürsüz şikâyet zaten serbest). Yanında başka küfür varsa yine susturulur.
- Test: iki ekran mesajı + 4 varyant geçti; pizda/пизда/pizdyuk/naxuy/blyat/ijn skeyin/«pizdes amyňa» hâlâ yakalanıyor.
- Şu an susturulmuş 2 kişi: `/aiban` → «🔊 Kaldır» (ya da süre bitince kendiliğinden açılır).

**56. Bot: kurucunun «/» menüsüne önemli komutlar** (sadece `subbot.py`)
- Kullanıcı (ekran görüntüsü: «/» yazınca sadece /start, /id çıkıyor): «önemli komutları hızlı yazmak için buraya ekle».
- `FO_CMDS` + `fo_cmds()`: bot açılınca her kurucuya (asıl + Owner 2) kendi sohbetine özel liste (`BotCommandScopeChat`):
  /taze, /vpn, /olcum, /aiban, /chathiz, /synaglar, /tazelenme, /start, /id. Diğer kullanıcılar eskisi gibi sadece /start, /id görür.
  `/owner2` ile eklenen / kaldırılan kişinin menüsü de hemen güncellenir.
- Kontrol: sahte bot ile çağrılar doğru (set / delete), bütün komutlar kayıtlı, adlar Telegram kuralına uygun.

**55. AI düzeltmesi: «Final» sadece 1.47.92 için** (sadece `subbot.py` + CLAUDE.md)
- Kullanıcı: «AI'ın sadece 1.47.92'ye final demesi yeterli, ondan sonra yine aynı şekilde yeni sürümler hakkında konuşabilir; final yazısı
  sadece kullanıcıları sinirlendirmemek için (günde 3 güncelleme gelince uygulamayı siliyorlar)».
- Geri alındı: «indi täze wersiýa gelmez» zorunlu cevabı, «DIŇE SENIŇ ÜÇIN» (otomatik indirmeyi gizle) maddesi, AI'daki «iň täze wersiýa = Final».
- Şimdi: 1.47.92 maddesi «FINAL wersiýa» + sonraki sürümlerin arka planda indiği (eski 1.47.92 açıklaması); SSS «täzelenme haçan / ýüklenenok» normal.
- Değişmeyen: `/taze` (ilk = Final duyurusu + zorunlu; sonrakiler sessiz, haber yok). Yerel test yine 12/12.

**54. Bot: `/taze` — Final sürüm yayını; sonraki sürümler sessiz; AI «final, yeni sürüm gelmez» der** (sadece `subbot.py` + belgeler)
- Kullanıcı: «yeni sürüm Final sürüm diye gelsin, yanında iň soňky täzelenme … AI otomatik indirmeyi saklasın, final desin, indi täze wersiýa
  gelmez desin … VPS'e yükledikten sonra /taze yazınca zorunlu güncelleme + Habarlar ile yayınlansın; sonraki sürümlerde /taze sadece arka
  planda sessiz indirsin».
- `/taze`: ön VPS'teki `turkmenvpn.apk`'nın sürümünü HEAD ile okur (dosya adından). 1.47.92'den eskiyse reddeder.
  - İlk kez → `upd_final = sürüm`, zorunlu güncelleme açık, uygulama içinden indirme, «Habarlar»: «🏁 Final wersiýa X — iň soňky täzelenme!»
    (düğmesiz — 1.47.92 «update» düğmeli haberi gizlediği için; eski sürümler zaten «Birik»te «Hawa» ile indirir).
  - Sonra (sürüm > Final) → sadece `#tvul` güncellenir: haber yok (`app_upd_news` Final'den yeni sürüme haber yazmaz, `/tazelenme ac` dahil),
    sunucu kilidi Final'de kalır (`app_force_ver` Final'i aşmaz → 1.47.92 kullanıcıları indirme bitene kadar normal bağlanır).
  - `upd_final` varken VPS izleyicisi (`app_upd_link_check`) yeni APK'yı kendiliğinden yaymaz.
- AI: 1.47.92 maddesi «FINAL WERSIÝA, indi täze wersiýa gelmez»; arka plan indirmesi «DIŇE SENIŇ ÜÇIN» (ulanyja aýtma; «Ýüklenýär %» /
  «Täzele» sorulursa «programmanyň öz düzedişi»); «ULANYJY HAKDA»'daki «iň täze wersiýa» artık Final (sessiz sürümler AI'ya görünmez).
- Test (yerel, sahte VPS + DB, 12/12): Final yayını + haber, ikinci /taze haber çoğaltmaz, izleyici durur, 1.47.93 sessiz (haber yok, kilit 1.47.92,
  `#tvul 1.47.93`), `/tazelenme ac` haber eklemez, eski APK reddedilir.
- Not: 1.47.92 uygulamasındaki hazır penceresi «Täze wersiýa 1.47.93 taýýar» yazar (APK'da sabit) — AI'nın «yeni sürüm gelmez» sözüyle çelişebilir.

**53. APK 1.47.92: yeni sürüm arka planda sessiz iner; Telegram kanal penceresi; başlıkta nişan–Telegram çakışması**
- Kullanıcı: «herkes sürekli güncelleme geliyor diye şikayet ediyor … arka planda telefon kendisi indirsin, bitince güncelle seçeneği gelsin,
  indirme sadece Sazlamalar'da görünsün, bildirim olmasın»; ekran görüntüsündeki Telegram düğmesi ile «Rowaýat 15» nişanının çakışması;
  «telegram butonuna basınca kanal ismi çıksın, ona basınca Telegram / iMe / AyuGram — ne kullanıyorsa — seçip girsin».
- Eski akış: «Birik»e basınca «VPN için yeni sürümü indirmelisiniz — indireyim mi?»; ~36 MB, TM'de ~30 KB/s → 15–20 dk ve bu sürede VPN AÇILMIYORDU
  (`Upd.busy` hem `Main.connect` hem `Svc.onStartCommand`'da engelliyordu); bitince / hata olunca bildirim + mesaj; UpdJob 3 saatte bir bildirim.
- Yeni (`Upd.auto`): yeni sürüm görülünce (açılışta, 2 dakikada bir, UpdJob 3 saatte bir) sormadan iner; bildirim yok (`notify` / `notifyNew` silindi),
  hata / yavaş internet mesajı yok — sonra kaldığı yerden devam eder (Range). İndirme sırasında VPN normal çalışır (engeller kaldırıldı, VPN durdurulmaz).
  Ping ölçümü / bağlanma sürerken indirme bekler (`Pinger.act` sayacı, en çok 3 dk) — CLAUDE.md'deki «TM hattı tıkanır» kuralı yüzünden.
  İlerleme sadece Sazlamalar → «Täze wersiýa» satırında («Ýüklenýär… 45%»). Ana sayfa bandı, profil uyarısı, «Habarlar»'daki otomatik
  «täze wersiýa» haberi indirme BİTİNCE görünür (`state().upd` artık sadece hazır sürüm).
- İnince bir kez «Täze wersiýa X taýýar. Täzeläýinmi?» (Täzele / Soňra). Zorunluluk korundu ama artık bekleme yok: dosya hazırsa «Birik»e basınca
  «Täzele» sorulur (eskisi gibi güncellemeden VPN yok); dosya henüz inmiyorsa normal bağlanır. `/tazelenme site` modu eskisi gibi (uygulama içinde inmez).
  Güvenlik: «Täzele»ye 3 kez basılıp hâlâ kurulmadıysa (dosya bozuk olabilir) dosya silinir, yeniden iner ve bu arada VPN'e izin verilir
  (`Upd.tries` / `Upd.drop`) — bozuk dosya kullanıcıyı VPN'siz bırakmasın.
- Telegram: düğme artık önce pencere açar (kanal adı `@TurkmenVPN_Channel`, botun `#tvtg` linkinden); basınca `NB.openTg` → `tg://resolve?domain=…`
  ile sistem seçicisi (birden fazla Telegram programı varsa seçim, bir taneyse direkt, hiç yoksa tarayıcı). `https://t.me` seçicide Android 12+'da
  sadece doğrulanmış programı gösterdiği için `tg://` kullanıldı; manifest `<queries>`'e `tg` şeması eklendi.
- Çakışma: Playwright ile ölçüldü — Telegram düğmesinin sağ kenarı gizleme modunda 240, nişan kutusu 239'dan başlıyordu (çakışıyor). Ana sayfa
  nişan kutusuna `max-width: calc(246px - dgW)` → her dilde/modda arada ≥ 6 px; uzun adlar («Beýik ussat», «Грандмастер») «…» ile kısalır.
- Küçük: Sazlamalar'daki «Häzirki wersiýa 1.14» sabit yazısı gerçek sürümü gösteriyor; SSS a5 (güncelleme nasıl) 3 dilde yeni akışa göre.
- Test: `UpdNotifyTest.autoSilent` (yerel HTTP sunucudan iner, bildirim 0, site modunda / ölçüm sırasında başlamaz, inen tekrar inmez).
- Bot `APP_AI_RULES`: 1.47.92 maddesi, «iň täze wersiýa 1.47.92», SSS'ye «täzelenme haçan / ýüklenenok» cevabı; otomatik haber metni yeni akışa uygun.
- Not: 1.47.92'nin kendisi eski yolla gelir (1.47.91 kullanıcıları «Hawa» ile indirir); sessiz indirme 1.47.93'ten itibaren işler.
  Sessiz indirme mobil veriyi de sormadan kullanır (~36 MB).

**52. Bot (7 Aralık): «Premium'u yok ama Premium sunucu kullanıyor» spamı — yanlış alarm** (sadece `subbot.py`)
- Kullanıcı: 19:25–19:31 arası ~15 uyarı, hepsi aynı sunucu `199.232.175.52:443 👑 Drive …`, farklı telefonlar ve sürümler (1.47.51 … 1.47.91),
  çoğu «ms ölçtü». Yeni çıkan 1.47.91 bile var → mod değil. Her birine otomatik olarak deneme / hediye / davet ödülü kapatılmıştı.
- Sebep: `app_pleak` telefonun ms bildirdiği `IP:port`'u `prem_hps − free_hps` ile karşılaştırıyordu. 199.232.x.x Fastly CDN — aynı IP:443'ü
  kod avı / kanal / Free kodları da kullanır (farklı SNI). Ayrıca liste değişince eski listeli telefonlar da «Premium» sanılıyordu.
- Çözüm: `app_pleak_only` → `RUN["prem_only_hps"]`: Premium'dan başka HİÇBİR kodda (subs, kanal, elle, kod avı) olmayan ve en az 3 saattir
  (`PLEAK_STABLE`) böyle olan adresler; `app_pleak` sadece bunlara bakar. Güvenlik ağı `app_pleak_mass`: bir adreste 1 saatte ≥5 telefon
  (`PLEAK_MASS`) işaretlenirse işaretler kaldırılır (`fl` silinir, `pleak_hw`'den donanım çıkarılır → deneme / hediye / davet tekrar açılır),
  adres `pleak_skip`'e girer, bildirim gitmez. Bot açılışında bir kez çalışır → bugünkü yanlış işaretler kendiliğinden düzelir.
  «⛔ Engelle»ye basılmışsa (uygulama içi ban) o ayrı — elle kaldırılmalı.
- Test (sahte DB, gerçek fonksiyonlar): CDN adresi sayılmaz; tek telefonun gerçek ihlali işaretlenir; 5. işarette hepsi kaldırılır; açılışta 12 eski işaret temizlenir.

**51. APK 1.47.91 (7 Aralık): «Internetiňiz ýok» ms varken çıkmaz; süre tarih geri alınarak uzatılamaz** (`Svc.kt`, `Lic.kt`, `subbot.py`)
- Kullanıcı (ekran görüntüsü, 1.47.90): sunucular ms gösteriyor (Awtomatik 188 ms) ama bağlanınca «Internetiňiz ýok» → «ms verene bağlansın».
  Sebep: `State.online()` Google'a (googleapis generate_204) gidiyor; TM'de takılınca false. İki yerde: seçili sunucu (`Svc` bağlanma)
  ve Awtomatik'te 8 sn ölçüm cevapsızsa (`bestIn`, `got.isEmpty()`).
- Çözüm: `State.shownMs(s)` = kendi ölçümü ya da bütün telefonların ortalaması (`crowdOf`). Seçili sunucuda ms varsa internet kontrolü yok;
  Awtomatik'te ölçüm cevapsızsa listede ms görünen en hızlı uygun sunucuya (bad / RU / PUBG-UDP filtresi aynı) bağlanır (`how = "cache"`).
- Kullanıcı: bağlandıktan sonra tarih 1 gün geri alınınca süre uzuyor. Sebep: `Lic.left` = `start + süre − currentTimeMillis`.
  Çözüm: `setStart` `SystemClock.elapsedRealtime()`'ı da saklar (`startEr`); `Lic.used` aynı açılışta iç saati, yeniden açılışta duvar saatini kullanır.
  Test: yeni `ClockTest` (3), `PremTest.sessionTime` iç saati ilerletecek şekilde güncellendi (eskisi duvar saatini geriye kaydırıyordu).
  `testReleaseUnitTest` 96/96. Açık kalan: Premium / süreli anahtar bitişi (`Lic.exp`) hâlâ telefon saatine bakıyor — sunucu zamanı gerekir.
- APK `apk` dalında (SHA-256 707bd5ce…, linkten indirilip doğrulandı). `APP_AI_RULES`'a 1.47.91 maddesi; «iň täze wersiýa» 1.47.91.

**50. Bot (7 Aralık): Global chat'te yanlış susturma — «bolya» ve «—»** (sadece `subbot.py`)
- Kullanıcı (/aiban ekranı): «AY BOLYA» → «Küfür · kelime BOLYA · AI kontrolü», 2 saat susturuldu. «Bolya» = «tamam» (bolýar), küfür değil.
  Ayrıca «Telegram_kanal_32»nin mesajı «—» görünüyor, «VPN kody / linki · AI (chat'i okurken)» ile susturulmuş.
- Önce `claude/naber-zhgbq5` dalı (canlı bot, 44 commit önde) bu dala birleştirildi — düzeltme onun üzerine.
- `GM_AI_SAFE`'e `bol[yý]a(r|my|mi)` ve «боля» eklendi → `gmod_ai` bu kelimeyi saymaz, chat AI'ı «sögünç» diye susturamaz.
  `gmod_ai` (İngilizce) ve `GAI_RULES` (Türkmence) talimatlarına «bolya / bolýa / bolýar = tamam, küfür değil» eklendi. «blyat» / «blya» hâlâ yakalanır.
- /aiban'da «—» = mesaj metni BOŞ (`x` yoksa yer tutucu) ya da gerçekten «—». Hangisi olduğu bilinmiyor. İkisi için de:
  `app_gai_run`: harf / rakam içermeyen ve fotoğrafsız mesajı AI susturamaz (log «harpsyz habar»). `app_gai_mute`: fotoğraflı mesaj
  kayda «📷 [surat] …» diye yazılır — bundan sonra /aiban'da fotoğraf mı boş mu ayırt edilir.
- Test (sahte AI cevabıyla gerçek fonksiyonlar): BOLYA atlanır, blyat sayılır; «—», «--», «AY BOLYA» susturulmaz; fotoğraf ve vless:// susturulur.
  `tools/test_davet_bot.py` değişiklikten önce de `KeyError: 'keys'` veriyor (ilgisiz, dokunulmadı).

### 6 Aralık 2026 — oturum `claude/naber-zhgbq5`

**49. Bot (7 Aralık): Global chat AI'ı kurucuya, kurucu ona yüzlenmedikçe cevap vermez** (sadece `subbot.py`)
- Kullanıcı: «AI bana cevap vermesin, ben ona yüzlenmedikçe».
- `app_gai_pick`: kurucunun telefonlarından (`app_founder_devs`) gelen mesaj AI'a SADECE şu durumda gider: `@AI` / `@TurkmenVPN` (`GAI_TAG`), AI'ın mesajına
  reply, ya da mesaj «AI …» / «TurkmenVPN …» ile başlıyorsa (`GAI_NAME_START`; «aý» = ay/aylık olduğu için yok). Soru («?», «kim…») ve bekleme kuyruğu
  kurucuya uygulanmaz. Diğer kullanıcılar eskisi gibi. Kurucunun chatte reply + «küfür etti / sustur» emri ayrı yoldan (`app_gmod_core`) — etkilenmez.
- Test `t_gp.py` 11/11. Eski: t_own2 14/14, t_own 24/24, t_ow 8/8, t_sk4 19/19, t_ban 15/15.

**48. Bot (7 Aralık): Telegram proxy listesi artık her testte değişmiyor — sadece ms vermeyen çıkıyor, yerine yenisi** (sadece `subbot.py`)
- Kullanıcı: «Bot bulduğu proxyleri sürekli değiştiriyor; sadece ms vermeyi durduranları çıkarıp yerine başkasını bulsa yeterli».
- Sebep: `px_tick` telefonun her test sonucunda (5 dk'da bir) listeyi baştan kuruyordu — o turun ms'ine göre sıralayıp ilk 30.
- Çözüm `px_keep(prev, okk, r, ipl, cands)`: gösterilenler yerinde kalır (ms güncellenir); son testte ms vermeyen (`r[k] <= 0`) çıkar ve AYNI yere
  yeni (üst üste 3 test geçmiş, en hızlıdan) proxy girer; bu turda test edilmeyen kalır; aynı sunucu:port iki kez olmaz. `px["okk"]` — gösterilen link →
  test anahtarı (IP değişse de izlenir); eski kayıt (okk yok) da çalışır (bu turun sonuçlarından eşleştirilir). Admin proxy ekranına bir satır not.
- Test: `t_px.py` 7/7 (yerinde kalma, tek değişiklik, ms güncelleme, test edilmeyen kalır, aday yoksa kısalır), `t_px2.py` 3/3 (gerçek `px_tick`, eski kayıt).

**47. Bot (7 Aralık): AI — «VPN çalışıyor ama hiçbir şey açılmıyor» → önce «kapatıp açın, Awtomatik modda»** (sadece `subbot.py`, `APP_AI_RULES`)
- Kullanıcı: «AI'a ekle: biri VPN'in çalışıp hiçbir şey açmadığını söylerse kapatıp açsın, awto modda».
- `APP_AI_RULES` (destek AI'ı + Global chat AI'ı): «Birikmeýär / hiç zat açylmaýar / haýal» maddesinde 2. adım «VPN-i öçürip täzeden açyň — Awtomatik
  režimde (baş sahypada «⚡ Auto» ýa-da Serwerler → «Awtomatik»; elle saýlanan serwer bolsa — ilki Awtomatik)» (diğer adımlar 3–5'e kaydı);
  «ms görünýär, birikdi, ýöne hiç zat açylmaýar» maddesinde bu İLK söylenecek şey; sebebi + 1.47.90'da aynı sunucuya tekrar bağlanmaması.
- Kontrol `t_ac.py` (kural `app_ai_rules_base`'te var). t_ow 8/8, t_own 24/24, t_own2 14/14.

**46. Bot (7 Aralık): «Men @turkmenvpn_owneriň admini» — ek bitişikti, boşluk eklendi** (sadece `subbot.py`)
- Kullanıcı (ekran: AI «Men @turkmenvpn_owneriň admini» yazdı): «Boşluk bırakmadı».
- Not: AI kurucunun gerçek @belgisini kullandı (`turkmenvpn_owner` — `app_owner_tag` belgiyi veritabanından alıyor; «founder» sadece belgi yoksa yedek).
- `app_owner_rule`: `gen = "@belge ek"` (boşluklu: «Men @turkmenvpn_owner iň admini»); kurala «@belgiye eki hiç bitişik yazma — arasına boşluk» eklendi.
- Test `t_ow.py` 8/8.

**45. Bot (7 Aralık): AI «sahibin kim / bu VPN'i kim yaptı» → @founder; kendini «Men @founderiň admini» diye tanıtır, «AI» / 🤖 yok** (sadece `subbot.py`)
- Kullanıcı: «Biri beni sorarsa ya da AI'a sahibin kim, bu VPN'i kim yaptı derse @founder olarak nickimi versin; kendisini "men @founderiň admini" diye
  belirtsin; AI ya da robot emojisi lazım değil».
- `app_owner_tag(a)`: kurucunun programdaki @belgisi (`devs[..]["tg"]`, «founder» `OWNER_TAGS`'ta kurucuya ayrılmış); yoksa «founder». Belgi değişirse kurala
  kendiliğinden yansır. `app_owner_rule(a)` → `app_ai_rules_base`'in sonuna (destek AI'ı + Global chat AI'ı ikisi de): sahibi/kurucu = @belgi
  (TM / RU / TR örnekleri); kendini «Men @founderiň admini» (Türkmence -iň/-yň ekini ünlü uyumuna göre koyar) diye tanıtır; «AI / bot / robot / emeli aň»
  demez, 🤖 kullanmaz. Dürüstlük sınırı: biri ciddi «sen bot musun / insan mı?» diye sorarsa yalan söylemez — «Men @founderiň admin kömekçisi, awtomatik jogap berýärin».
- `GAI_RULES` girişi «akylly AI dostusyň 🤖✨» → «akylly adminisiň ✨»; `APP_AI_RULES` «TurkmenVPN (AI kömekçi)» → «(eýesiniň admin kömekçisi)».
- Kalan (APK, yapılmadı): programda AI'ın profil kartı «🤖 Türkmen VPN-iň AI kömekçisi» yazıyor (`app.js` ~817) — 1.47.91 yapılırsa orası da değişir.
- Test `t_ow.py` 7/7. Eski: t_fo 4/4, t_sk4 19/19, t_sk2 4/4, t_ban 15/15, t_own 24/24, t_own2 14/14, t_pl 20/20, t_fast 13/13.

**44. Bot (7 Aralık): kurucuyu (eýesi) kimse susturamaz / engelleyemez — kontrol + 3 boşluk kapatıldı** (sadece `subbot.py`)
- Kullanıcı: «AI beni de banlamaz değil mi; kimse banlayamamalı; satıcıda VPN'den doly gadagan et butonu bende yoktur umarım».
- Kontrol (zaten korunuyordu): AI / filtre / kurucu chat emri → `app_gm_mute` kurucu ve personeli atlıyor; satıcı «VPN-den doly gadagan et»
  (`act == "ban"`) → kurucuya «admini gadagan edip bolmaýar»; `/synaglar` «⛔ Engelle» (`plban_cb`), deneme sızıntısı (`app_pleak`),
  mod listesi (`app_mod_devs`) kurucuyu atlıyor.
- Kapatılan boşluklar: (1) programdaki chat susturma (`gmute`) sadece kurucunun şu anki telefonuna bakıyordu — eski telefon kimlikleri de
  (`app_founder_devs`); (2) Telegram panelindeki chat engeli (`agb:`) kurucunun kendi telefonuna basılırsa «👑 Eýesini gadagan edip bolmaýar»;
  (3) son güvence `app_meta`: kurucunun telefonu `#tvuban` / `#tvban` listelerine HİÇ yazılmaz (bir şekilde listeye girse bile program engellemez).
- Test `t_fo.py` 4/4. Eski: t_sk4 19/19, t_sk2 4/4, t_ban 15/15, t_own 24/24, t_own2 14/14, t_pl 20/20, t_fast 13/13.

**43. Bot (7 Aralık): «bamy», «Bla» yanlışlıkla susturulmuştu; «ijn» tek başına küfür** (sadece `subbot.py`)
- Kullanıcı (2 ekran `/aiban`): «Peremium bamy» (kelime «bamy», AI) ve «Bla 🤣🤣🤣🤣» (kelime «Bla», AI) küfür sayılıp susturulmuş — «ikisi de küfür değil;
  ijn sözü görürsen o küfürdür, ejeň anlamına geliyor».
- Kontrol: filtre ikisini de yakalamıyor → AI. «ijn» tek başına filtreye takılmıyordu (sadece başka küfürle birlikte).
- Çözüm: `GCHAT_BAD`'e `\bij[nň]\b` ve `\bsik\b` (tek başına); `GM_AI_SAFE`'e «bamy / barmy», «bla / bla-bla» (`bla(?:[\s-]*bla)*\b` — «blyat» değil);
  `gmod_ai`: AI'ın bulduğu kelime 4 harften kısaysa ve filtre de küfür demiyorsa sayılmaz (kısa gerçek küfürler — amk, хуй, sik, ijn — filtrede);
  AI istemi ve `GAI_RULES`: «bamy/barmy = bar mı?», «bla ≠ blyat», «ijn/ijň = ejeň — küfür».
- Test `t_sk4.py` 19/19 (filtre: ijn/Ijn/IJN/sik → küfür; bijn, ijnä, sikl, bamy, Bla, skacat, sekunt → temiz; AI: bamy/Bla/barmy/bla-bla/Got sayılmaz,
  sikeýin/skeyin/amk sayılır; GAI yolu). Eski: t_sk2 4/4, t_ban 15/15, t_own 24/24, t_own2 14/14, t_pl 20/20, t_fast 13/13.
- İki kişinin susturması zaten bitmiş (ekranda «süresi bitti / açıldı»).

**42. Bot: «skacat» (indirmek) küfür sayılıp susturulmuştu — düzeltildi** (sadece `subbot.py`)
- Kullanıcı: «Bot skacat kelimesini küfür saymış ve sessize almış, indirmek anlamına geliyor».
- Kontrol: bot filtresi (`GCHAT_BAD` / `gm_hard`) «skacat»ı yakalamıyor (test) → yakalayan AI. 39'da AI'a eklenen Latin harfli küfür örnekleri
  («ijn skeyin», «sikeýin») AI'ı «skacat»a karıştırmış.
- Çözüm (iki katman): `gmod_ai` istemine «skacat / skaçat / skachat / скачать / skacaý = indir, küfür değil; emin değilsen işaretleme»;
  kod koruması `GM_AI_SAFE` — AI'ın bulduğu kelime bu listeye uyuyorsa susturma yok. Global chat AI'ı (GAI) için: `GAI_RULES`'a aynı not;
  `app_gai_run`'da sebep «sögünç / 18+» ise, filtre bir şey bulmamışsa ve mesajda bu zararsız kelime varsa susturulmaz (log'a yazılır).
  Kod / link susturması etkilenmez.
- Test `t_sk2.py` 4/4 (skacat, Skaçat, скачать, skachat, skacaý → susturma yok; «skeyin» → susturulur; GAI yolu: skacat yok, küfür + kod linki var).
  Eski testler: t_ban 15/15, t_own 24/24, t_own2 14/14, t_pl 20/20, t_fast 13/13.
- Susturulan kişi: botta `/aiban` → o kişinin düğmesi ile susturma kaldırılır.

**41. İnceleme (kod değişmedi, kullanıcı yarıda kesti): Premium'dan elle sunucu seçince «Birikdirilýär… Iň çalt serwer gözlenýär» sürekli dönüyor** (1.47.89)
- Bulgu (`Svc.start`): bağlanma `synchronized(lock)` içinde. «Auto» arama (`bestFb` → `best` → `bestIn`: `topFirst` en çok 3 koda,
  sonra en çok 6 koda 500 KB kontrol — her biri `fullAll` 16 sn bekleme + `runFull` 60 sn) TM internetinde dakikalar sürebilir; 1.47.90'da
  `best()` son 3 sunucu yüzünden `bestIn`'i iki kez çalıştırabilir. Bu sırada elle sunucu seçilirse (`select` → `startVpn` → yeni `gen`)
  yeni bağlantı eski aramanın bitmesini bekliyor; eski arama `gen` değiştiğini ancak arama bittikten sonra görüyor. Elle seçilen Premium
  sunucu tek başına hemen bağlanıyor (`quick`, `freeOk` Premium'da hemen true) — yani sorun büyük ihtimalle bekleyen arama.
- Önerilen düzeltme (APK, yapılmadı): arama `gen` değişince hemen dursun (`bestIn`/`topFirst` döngülerinde ve `Pinger.runFull` bekleme
  döngüsünde iptal kontrolü). Kullanıcıya sorulacak: yeni APK (1.47.91) yapılsın mı.

**40. Bot: Premium verme hızlandı — «🎁 Synap gör» artık «⏳ …»da beklemiyor** (sadece `subbot.py`, APK gerekmez)
- Kullanıcı (ekran: Premium penceresinde deneme düğmesi «⏳ …»): «Bu premium verme çok fazla bekletiyor».
- Sebep: `trialme` telefona Premium'u göndermeden önce `app_sync_now()` ile abonelik dosyasını BAŞTAN kuruyordu — `APP_LOCK` altında
  abonelik indirme (`fetch_codes`), Telegram kanal tarama (`app_tg_refresh`), kota kontrolü (`app_quota_check`), Drive'a yazma. Arka plandaki
  düzenli senkron o an kilidi tutuyorsa deneme onun bitmesini de bekliyordu (testte tek senkron 18 sn; gerçekte ağ yavaşsa dakikalar).
- Uygulama tarafı kontrol edildi: `Lic.exp` anahtarı abonelik dosyasında (`Sub.keys`) görmeden Premium açmıyor, dosyayı önce VPS'teki
  `n/sub`'dan okuyor (`Sub.kt`). Yani anahtarı önce göndermek işe yaramaz; doğru çözüm dosyayı hızlı yazmak.
- Çözüm: `app_sync(force, fast=True)` — internetten hiçbir şey okumaz (son kodlar önbellekten), sadece `n/sub` yazılır, `APP_LOCK`'u beklemez
  (kendi `APP_FAST_LOCK`'u var). Drive / veritabanı / deneme listesi `app_dirty` ile ≤ 1 dk içinde normal senkronda. VPS (`fs_ok`) yoksa eski yol.
  Yarış koruması: `RUN["sub_gen"]` — hızlı yazmadan önce başlamış eski senkron `n/sub`'ın üstüne eski listeyi yazmaz, arkasından yenisi gelir.
- `trialme`: önce hızlı yol (hata olursa eski `app_sync_now`), sonra telefona `prem`. Süre `RUN["trial_sync_s"]`'de.
  Satıcı / kurucu Premium'u (`act == "prem"`, `ptrial`) da aynı hızlı yazmayı (`app_key_fast`) yapıp sonra gönderiyor — önceden anahtar
  telefona gidiyor ama dosyaya 1–2 dk sonra giriyordu.
- `APP_AI_RULES`: «Premium indi derrew açylýar; ⏳ uzak dursa — internet haýal, garaşyň / programmany ýapyp açyň».
- Test (`t_fast.py`, 13/13): yavaş normal senkron kilidi tutarken hızlı yol 0 sn; ağ çağrısı yok; eski senkron `n/sub`'ı ezmez; arkadaki tam senkron
  hızlı listeyle aynı içeriği yazar + Drive; VPS yoksa eski yol. Eski testler: t_own 24/24, t_own2 14/14, t_pl 20/20, t_ban 15/15, t_ver 13/13,
  t_site 5/5, t_taz 4/4.

**39. Bot: Global chat — argo küfür, cümle içindeki kod, kurucunun chat emri; susturma 2 saat** (sadece `subbot.py`)
- Kullanıcı (2 ekran): «İjn skeyin vpn gou isledayin» (küfür) ve «HUUSC sy kody kim yaza…» (kod) susturulmadı; kurucu chatte «küfür etti» deyince AI
  yardım etmeye çalıştı. «Susturma 2 saat olsun; anlamını anlayabilmeli, ona göre kısıtlama vermeli.»
- Sebepler: (1) `GCHAT_BAD` Latin harfli fonetik yazımı bilmiyordu; `gmod_ai` istemi «anlamadığın kelimeyi işaretleme» diyordu; (2) kod sadece «TM-XXXXX»
  ya da mesajın tamamı kodsa yakalanıyordu; (3) AI bağlam mesajlarını kimliksiz görüyor, kurucunun sözü emir değil soru gibi gidiyordu.
- Düzeltme:
  1. `GM_MUTE` 4 → 2 saat (`GAI_RULES`, `APP_AI_RULES` metinleri de).
  2. `GCHAT_BAD` + `s[iy]?k[eéý][yý]?[iı]n` («skeyin/sikeýin»), `sik[eé]r[iı][mn]`, `naxuy`, `pizd/pyzd`, `blyat/blyad`, `suka`, `gandon`, `jalap`, `mudak`, `pidor`,
     `eblan`, `ejeni sik…` — «siksen», «ejeni söýýärin», «pizza», «sekiz» dokunulmuyor (test edildi).
  3. `gmod_ai` istemi: Latin harfli fonetik Türkmence/Rusça küfür örnekleri, cümle içindeki küfür de küfür; «anlamadığın kelime» istisnası kaldırıldı
     (kelime mesajda geçmeli kuralı duruyor).
  4. `gm_refin`: mesajdaki 5 karakterlik kelime gerçek bir kullanıcının davet kodu (`app_ref_code`, 10 dk önbellek `gm_refcodes`) ise ve büyük harf / rakam
     ya da mesajda «kod» geçiyorsa → «code».
  5. Kurucu emri (`OWN_MUTE_RE`: küfür / sögdi / sustur / sesini öçür / mute / kod paylaştı / 18+ / ahlaksyz / ругал…): kurucu bir mesaja yanıt verirse
     ya da mesajda kişinin nick'i geçerse (son 30 dk, `RUN["g_recent"]`) → o kişi hemen 2 saat susturulur, mesajı silinir; sebep hedef mesajda bulunan
     (`gm_hard`), yoksa kurucunun sözünden (kod / 18+ / küfür). AI o emre ayrıca cevap vermez (`gai_skip`). Kurucu/admin hedef olamaz.
     `GAI_RULES`: kurucunun sözü emirdir; kim olduğu belli değilse «Kim? Habaryna reply edip ýaz» der. `/aiban`'da «👑 Senin emrin (chat'te)».
- Test: 14/14 (argo küfür, cümle içi kod, küçük harf + «kod», normal cümle değil, yanıtla/nick ile emir, AI cevap vermez, kod sebebi, adi mesaj emir değil,
  kurucu susturulmaz, AI anlamdan buluyor); önceki testler 20/20, 4/4, 13/13, 5/5, 15/15, 24/24.

**38. APK 1.47.90 — VPN kapatıp açınca aynı sunucuya bağlanmıyor (son 3 sunucu atlanır)**
- Kullanıcı: «VPN'i kapatıp açınca aynı sunucuya tekrar bağlanmasın; 3 kez başka sunucuya bağlansın, ondan sonra yine aynı sunucuya bağlanabilir.»
- Varsayım (söylendi): kural sadece otomatik seçimde (Awtomatik / Free / Premium / PUBG otomatik); elle seçilen sunucuya doğrudan bağlanır.
  Her başarılı bağlantı (elle de) «son bağlanılanlar»a yazılır.
- `Svc.kt` `State`: `RECENT_N = 3`, `recent()` / `recentAdd()` (SharedPreferences «recent», en yenisi önde, tekrarsız); `avoidRecent(all, rec)`:
  son 3'ü çıkarır; kalan yoksa son 2'yi, sonra son 1'i (az sunuculu bölümde de bir öncekine hemen dönmesin); hepsi çıkarsa liste aynen.
  `best()` → `bestIn()` (eski gövde): önce son bağlanılanlar hariç; hiçbiri çalışmazsa (internet varsa) bütün listeyle tekrar — bağlantısız kalmaz.
  Bağlanınca (`State.set(ON)`) `recentAdd(s.hp)`.
- Test: `RecentTest` (son 3, sıra, tekrarsız; 6/3/2/1 sunucuda doğru çıkarma); toplam 93/93. APK universal 1.47.90 (versionCode 193),
  imza sertifikası 38d53222…; SHA-256 `9f967cc520a232786ad9ac5f3c1bfceea6a2330d00c8dc41676729d0c6f1f031` (github.com/raw ve raw.githubusercontent.com aynı).
- `APP_AI_RULES`: 1.47.90 satırı; «en yeni sürüm» 1.47.89 → 1.47.90. `docs/devir.md`: 1.47.90.

**37. Bot: `/synaglar` — 20 dk deneme Premium alanlar + süre bitince modla devam edenlere önlem** (sadece `subbot.py`, APK yok)
- Kullanıcı: «20 dk alan kişileri listeleyen komut ekle; zamanı dolsa bile mod bir şey yaparak devam ettirmelerinden korkuyorum, güzel bir önlem al.»
- İnceleme: asıl uygulama anahtar süresini kendisi kontrol ediyor (`Lic.exp`); Premium kodları zarfta (`#tvpk/#tvpb`), sadece canlı Premium anahtarı
  açabiliyor (`app_prem_creds` → `app_keys_live`). Açıklar: (1) zarf sadece bir sonraki `app_sync`'te yenileniyordu (≤10 dk) — o ana kadar süresi biten
  anahtar zarfı hâlâ açabiliyordu; (2) mod uygulama süre kontrolünü atlayıp açılmış kodları saklayabilir. Premium kodları sağlayıcı aboneliğinden —
  sunucu tarafında kişiye özel kapatma yok; bu yüzden önlem = hızlı kapatma + tespit + kilit.
- Önlemler:
  1. `app_key_just_expired` (her dakika, `app_tg_loop`): Premium/deneme anahtarı bittiği dakika abonelik yeniden yazılır → eski anahtar zarfı açamaz.
  2. `app_pleak`: Premium'u olmayan telefon Premium-only sunucunun (`prem_hps` − `free_hps`) ms'ini gönderirse (`pr`) ya da ona bağlanırsa (`cs`, `fr`=false)
     — asıl uygulama kilitli Premium'u 10.255.255.255 ile gösterir, gerçek adresi bilemez — süre bitiminden 30 dk sonra, ≥1 dk arayla 2 kez → 🚨 işaret.
     Kurucu / admin / satıcı / Premium'lu telefonlar sayılmaz.
  3. İşaretlenince otomatik: o telefona ve cihazına (`hw` → `pleak_hw`) deneme (`app_self_trial`), hediye / davet ödülü (`app_reward_block`) kapanır;
     kuruculara bildirim + «⛔ Engelle» (uygulama içi tam engel: `ubans`/`gbans`, `uban` mesajı) ve «📋 Denemeler».
  4. `/synaglar`: son 7 gün deneme alanlar (`st_hist`, eskiler `st_log`'dan): nick, ID, ne zaman, kalan süre / bitti, sürüm, 🧩 mod/klon, ⚠️ 1× şüpheli,
     🚨 süre bitince Premium kullandı (kaç kez, son ne zaman), ⛔ engelli; üstte sayılar; işaretlilere «⛔ Engelle» düğmeleri. `CMD_HELP` + `APP_AI_RULES` güncellendi.
- Sınır (dürüst not): mod, daha önce açtığı Premium kodlarını raporlamadan kullanırsa bot göremez; o kodlar sağlayıcıda değişene kadar çalışır.
- Test (sahte saat): 20/20 — ücretsiz/Premium'lu/kurucu sayılmaz, 30 dk hoşgörü, aynı toplum tek, 2× işaret + tek bildirim, aynı cihazdaki 2. hesap da kilitli,
  temiz telefon deneme alır, bitişte senkron (bir kez), liste < 4096, Engelle çalışır, kurucu engellenmez; önceki testler geçiyor.

**36. Bot: `/tazelenme ac|dur` hemen cevap veriyor** (sadece `subbot.py`)
- Kullanıcı: «/tazelenme dur, /tazelenme ac çok bekletiyor» (komutları bu sohbete yazdı; bunlar bot komutu, burada bir şey çalıştırılmadı).
- Sebep: `cmd_tazelenme` cevaptan önce `app_sync(True)`'yu bekliyordu (tüm abonelik kodlarını toplar, `APP_LOCK` bekler) → dakikalarca cevap yok.
- Düzeltme: ayar hemen kaydedilir ve durum mesajı hemen gelir («⏳ Kaydedildi — uygulamalara gönderiliyor»); `app_sync` arka planda,
  bitince ayrı mesaj «✅ Uygulamalara gönderildi (N sn)» ya da «⚠️ Gönderilemedi».
- Test: sahte 3 sn'lik sync ile cevap 0.00 sn, ikinci mesaj arkadan geliyor, argümansız `/tazelenme` tek mesaj (4/4); önceki testler 13/13, 5/5, 15/15, 24/24.

**35. 45.92.160 sebebi kesinleşti + yolsuz yayın linki düzeltildi** (sadece `subbot.py`)
- Kullanıcı ön VPS'te (45.92.160.234) kontrol komutunu çalıştırdı: `/root/apk`'ta sadece `TurkmenVPN-1.47.51…1.47.89.apk` var, `/root` ve `/home`'da apk yok;
  `apk_srv` `Content-Disposition: filename="TurkmenVPN-1.47.89.apk"` veriyor → (b) yolu (IP adlı dosya) değil. Sebep (a): yayın linki yolsuz
  («http://45.92.160.234») gönderilmiş, `app_publish_link` dosya adı olarak «45.92.160.234»ten sürüm okumuş.
- Düzeltme: `app_publish_link` yolsuz linke (`http://IP` / `http://IP:port`) kendisi `/turkmenvpn.apk` ekler → sürüm VPS'ten (`Content-Disposition`) okunur.
- Test: `http://45.92.160.234` → `http://45.92.160.234/turkmenvpn.apk`, sürüm 1.47.89 (13/13).

**34. ACİL: «Täze wersiýa 45.92.160» — VPS IP'si sürüm sanıldı, zorunlu güncelleme herkesi kilitliyordu** (`subbot.py` + `relay/apk_srv.py`, APK yok)
- Kullanıcı (ekran görüntüsü, 20:34): uygulamada «TÄZE WERSIÝA Türkmen VPN 45.92.160 — Tazele», botta `/tazelenme`: «Sunucu listesi sadece v45.92.160 ve üstünde
  açılır», «Sunucudaki sürüm: 45.92.160». «Neden VPS'in IP'sini yazdı?»
- Sebep: sürüm okuyan düzenli ifadeler gevşekti — `(\d+\.\d+(?:\.\d+)?)` IP adresinin ilk üç parçasını («45.92.160.234» → «45.92.160») sürüm sayıyor.
  Olası iki yol (ikisi de kapatıldı): (a) yayın linki yolsuz gönderildi («http://45.92.160.234») → `app_publish_link` dosya adı yerine IP'den sürüm aldı;
  (b) VPS'te adı IP içeren bir .apk → `apk_srv` onu «en yeni» seçip `Content-Disposition`'da verdi → `apk_head_ver` IP'yi sürüm okudu.
  Zorunlu güncelleme açık olduğu için `app_force_ver` = 45.92.160 → 1.47.89 dahil herkes sunucu listesini göremiyordu.
- Düzeltme: `VER_OK` / `VER_FIND` / `ver_ok()` — sürüm sadece «1.47.90» biçimi (tek haneli ana sürüm, önünde rakam/nokta yok, arkasında «.rakam» yok);
  `apk_head_ver`, `app_publish_link`, Drive yayını bunu kullanıyor. `app_min_ver` geçersiz sürümü saymıyor (kilit hemen kalkar). `app_upd_news` geçersiz sürüm yazmaz.
  Bot açılırken (`post_init`): `upd_link`/`upd`'den geçersiz sürüm, «Habarlar»dan o sürümün haberi silinir, uygulamalara hemen gönderilir, kurucuya bildirim.
  VPS kontrolü: yolsuz link («http://IP») artık «http://IP/turkmenvpn.apk» soruyor (önce «http://turkmenvpn.apk» oluyordu).
  `relay/apk_srv.py` `vkey`: IP'li dosya adı sürüm sayılmaz (VPS'e ayrıca kurulmalı). `APP_AI_RULES`: «45.92.160 bildirimi yanlıştı, en yeni 1.47.89».
- Acil önlem (yeni subbot yüklenene kadar): botta `/tazelenme dur`.
- Test: 13/13 (IP'ler sürüm değil, açılış onarımı, VPS kontrolü, publish_link, apk_srv); önceki testler 5/5, 15/15, 24/24.

**33. Bot: yeni sürüm bildirimindeki link her zaman da.gd/tmvpn2** (sadece `subbot.py`, APK yok)
- Kullanıcı: «Yeni sürüm geldiğinde herkese uygulama üzerinden bildirim girdiğinde link olarak her zaman da.gd/tmvpn2 sitesini kullansın, mutlaka.»
- Bulgu: uygulama bildirimdeki linki `#tvsite`'tan (`app_site` → `site_url`) alıyor; `/vpsip` `site_url`'yi `http://<VPS IP>` yapıyordu,
  `/sayt` ile de değişebiliyordu → bildirimde ve «Habarlar»daki yeni sürüm haberinde IP linki çıkıyordu.
- Düzeltme: `APP_SITE = "https://da.gd/tmvpn2"`; `app_site()` hep bunu döndürür (`site_url` yok sayılır). `/vpsip` artık `site_url` yazmıyor
  (eskisini siler); uygulama içi indirme («Hawa») yine VPS IP'sinden (`upd_link`). `/sayt` artık değiştirmiyor, sabit linki gösteriyor (`CMD_HELP` güncellendi).
  `app_upd_news`: aynı sürümün haberi da.gd içermiyorsa yeniden yazılır; bot açılırken (`post_init`) eski IP linkli haber bir kez düzeltilir.
  `APP_AI_RULES`'a not eklendi. Uygulama tarafı değişmedi (zaten `#tvsite`'ı kullanıyor; varsayılan da.gd/tmvpn2).
- Test: `site_url` IP iken `app_site` → da.gd; eski IP'li haber yeniden yazılıyor ve tekrarlanmıyor; `post_init` eski haberi düzeltiyor (5/5); önceki testler 15/15, 24/24.

**32. Bot: Global chat yanlış susturma düzeltildi, sebep tek ve belli, `/aiban` yenilendi** (sadece `subbot.py`, APK yok)
- Kullanıcı: «AI iyi çalışmıyor. VPN gibi yazı yazanları da susturuyor ve "18+ ya da küfür" diyor — ikisi de değil; biri olsa bile sadece küfür demeli.
  `/aiban` içeriğini de iyileştir: sebebi ve yazdığı şey olsun.»
- Bulgu: susturma sebebi «sögünç ýa-da 18+ (AI barlagy)» sabit metni `app_gmod_core`'daki AI kontrolünden (`gmod_ai`) geliyordu. `gmod_ai` modelden
  sadece mesaj numaraları alıyordu (tür yok, kelime yok) → ucuz model VPN konuşmalarını da işaretleyince kontrol edilmeden susturuluyordu.
  Kelime listeleri (`GCHAT_BAD`, `GCHAT_VPN`) VPN konuşmasını yakalamıyor (test edildi); `GCHAT_18` «1.47.18+», «18 + 5» gibi metinleri 18+ sayıyordu.
- Düzeltme:
  1. `gmod_ai`: model artık her işaret için tür (`bad` = küfür / `18` = 18+) ve mesajdaki kelimeyi vermek zorunda; kelime mesajda yoksa ya da
     sadece numara döndüyse sayılmaz. İstem: VPN / uygulama adları, kod, sunucu, ping, Premium, şikâyet, küfürsüz kızgınlık, anlamadığı kelime — işaretleme.
  2. Sebep tek: küfür → «sögünç», 18+ → «18+ (ahlaksyz söz)»; «ýa-da» yok. Bulunan kelime sadece `/aiban`'da görünür (chat notuna / kişiye yazılmaz).
  3. `GCHAT_18`: «18+» sadece önünde sayı/nokta, arkasında sayı yoksa (sürüm numarası, hesap değil).
  4. Global chat AI kuralları (`GAI_RULES`): VPN maddesi sadece gerçek kod/link ya da açık reklam; VPN konuşması/sorusu susturulmaz;
     «why» tek belli sebep, mesajda o şey yoksa susturma.
  5. `gmlog`: mesaj 80 → 400 karakter, `k` (sebep anahtarı), `m` (bulunan kelime) saklanır.
  6. `/aiban`: her kayıt — numara, nick, kısa ID, ne zaman; «Sebep» (🤬 Küfür / 🔞 18+ / 🔗 VPN kodu / 🆔 ID / 🎟 TM kod / 📝 AI'nın sebebi) + kelime;
     «Karar» (⚙️ Bot filtresi / 🤖 AI kontrolü / 🤖 AI chat'i okurken); «Yazdığı» — mesajın tamamı (300 karaktere kadar) alıntı kutusunda; kalan süre.
     4096 sınırına sığdığı kadar kayıt, «🔊 Kaldır: N. nick».
  7. `APP_AI_RULES`: VPN konuşmak yasak değil, sebep tek yazılır, yanlış susturmada «Admine ýaz».
- Test (yerel düzenek, sahte AI cevabı): 15/15 — VPN konuşması silinmiyor, numara-only / uydurma kelime sayılmıyor, küfür ve 18+ ayrı,
  chat notunda kelime yok, uzun mesaj saklanıyor, `/aiban` < 4096; eski testler 24/24.

**31. APK 1.47.89 — «Ekrany CPU bilen çyz» kaldırıldı, Hususy habarlar eski tarz opak kutulu**
- Kullanıcı: «CPU modu hâlâ aşırı kasıyor; onu kaldırıp sadece hususy habarlar kısmını eski tarzda kutulu yapalım, geri kalan yerler aynı kalsın,
  CPU butonunu da kaldır».
- Varsayım (söylendi): «eski tarz kutulu» = 1.47.59 öncesi opak balonlar (`.gb-o` koyu yeşil + altın kenar, `.gb-me` yeşil degrade; CSS'te
  duruyordu, 1.47.59 `html .tgc .gb-*` yarı saydamla eziyordu) + mesajların bir kutu içinde olması. Gerekçe: 1.47.85 incelemesinde telefonda
  yarı saydam dolgular (karşı balonlar, yazma satırı, Premium satırları) çizilmiyor, opaklar çiziliyordu.
- CPU kaldırma: `Main.kt` (açılışta `LAYER_TYPE_SOFTWARE` satırı, `INFO.swr`, `NB.swr`, kullanılmayan `View` import'u), `app.js` (`swrCls`,
  `GPUI`, Sazlamalar satırı), `index.html` (`html.swr` kuralları). Önceden açmış olanlarda pref artık okunmaz → GPU ile çizer.
- DM (sadece bu sayfa, `.tgc.dmpg`): düz `#06100B` zemin, fon fotoğrafı (`.tgbg`) gizli, mesaj listesi `.dmbox` kutusunda (opak `#0B1F16`, altın
  kenar), balonlar opak (karşı `#14301F` + opak kenar, benim yeşil degrade + koyu saat / ✓), yanıt alıntısı, tepki, `rxbar`, `rpbar`, yazma satırı,
  gönder düğmesi, üst profil kutusu opak; gölge yok. Global chat ve diğer sayfalar değişmedi.
- Doğrulama: Playwright (412×915, sahte köprü): DM'de görünen hiçbir öğede yarı saydam arka plan / gölge / opacity<1 yok (önce 3: `.bt`, `.rpq`,
  gönder gölgesi — düzeltildi); Sazlamalar'da «CPU» satırı yok; JS hatası yok. Ekran görüntüsü kontrol edildi. Telefonda onay bekleniyor.
- 91 Kotlin testi, 0 hata. APK 1.47.89 (versionCode 192) SHA-256 `79fc9798db6cff8e4a87994ad9fd59ab9d1c09ed502b4680271ffe27facb8c29`
  (github.com/raw ve raw.githubusercontent.com'dan indirilip doğrulandı, imza 38d53222… aynı). `APP_AI_RULES` 1.47.89 satırı (CPU önerme).

**30. Bot AI — sahibin chat mesajları, günlük «yazış tarzı», insansı davranış, TM HACK şakası (sadece `subbot.py`)**
- Kullanıcı (iki mesaj): (a) «AI TM HACK kanalı / kullanıcıları / fake fotoğraflar hakkında hiçbir şey yapamadıklarıyla dalga geçsin; VPN /
  telefon donuyor, hususy habar hatası, hatalı fotoğraf atanlara CPU önersin»; (b) «AI benim chatte yazdıklarımı kaydetsin, kullanıcılara
  (düzenleyip) anlatsın; eski yazışmalardan ve t.me/fiji_chat1, t.me/turkmen_community'den derinlemesine araştırıp daha insansı yazsın —
  gerektiğinde sinirlensin, gerektiğinde sadece emoji ile geçiştirsin, soru sorup chati aktif tutsun».
- Araştırma (dürüst sonuç): iki adres de Telegram GRUBU (10 600 ve 30 359 üye) — `t.me/s/…` 302 → herkese açık önizleme yok; tek mesaj gömme
  (`?embed=1`) her denenen kimlikte «Post not found» (kanalda aynı betik çalışıyor). tgstat / telemetr dizinleri 403; web aramasında Türkmence
  sohbet derlemi / argo sözlüğü bulunamadı (sonuçlar Türkiye Türkçesi); ok.ru «Degişme» grubu Rusça; t.me/s/gulki_tm (birkaç gönderi) — işe
  yarar veri yok. O grupları okumak için gruba üye bir Telegram hesabı ya da sohbet dışa aktarımı (Telegram Desktop → Export chat) gerekir.
- Bunun yerine «eski yazışmalar» botun kendi verisinden: relay Global chat'te 14 gün / 2000 mesaj tutuyor (`KIND["g"]`). Yeni `app_gstyle`:
  günde bir (bot açılınca hemen) bütün mesajları okur, isimleri U1/U2… yapar, AI'nın kendi, silinen ve `gm_hard` yasaklı mesajları çıkarır,
  ≤110 KB'ı `GSTYLE_SYS` ile AI'ya verir: yazım (ä→a, nm, «)))»), sık sözler, selam / gülme, konular, chati canlandıran sorular, ne zaman
  sinirlenilir, ne zaman sadece emoji, 8–12 öneri. Sonuç `ai_gstyle` → Global chat AI istemine «CHATYŇ ÝAZUW USULY»; sahibe Telegram'da
  bildirilir; panel «🗣 Yazış tarzı» (🔄 yeniden öğren, 🗑).
- Sahibin mesajları: `app_gai_own_track` (`app_gmod_after` içinde) — founder cihazının Global chat mesajları (emoji hariç ≥12 harf; yanıt
  verdiği soru da) `ai_own`'a (son 60); chatta silerse (`dl`) silinir, düzenlerse (`ed`) güncellenir, başkasının `dl`'i etkilemez.
  `app_gai_own_txt` hem Global chat AI'sına hem «Admine ýaz» AI'sına (tarih + «geçmiş geçici bilgiyi söyleme» kuralıyla). Panel «👑 Chatte yazdıklarım».
- `GAI_RULES` yeni bölümler: ADAM ÝALY ÝAZ (kısa, resmi/robot cümle yok, her cevaba «Salam» yok, kullanıcının yazışına uy, adı / önceki
  konuşmayı hatırla, duygu), GAHAR (bilerek kabalık / tekrar hakaret / spam / yalan / mod övme → kısa sert cevap, küfürsüz; normal şikâyete asla),
  DIŇE EMOJI (ok, sağ ol, haha… → tek emoji; soruya emoji yok), CHATY JANLY SAKLA (sohbet sönerse kişinin konusundan soru, 3–4 cevapta bir,
  kişisel bilgi sorma), TM HACK / MOD (106751970374 gün ≈ 292 milyon yıl, «Häzirki açar: ýok», Premium gerçek anahtarsız açılmaz; mod linki /
  yapımı asla), DOŇÝAR / HUSUSY HABAR / BOZUK SURAT → da.gd/tmvpn2'den 1.47.89 (CPU önerisi CPU kaldırıldığı için yeni sürüm önerisine çevrildi).
  Eski «emojiden duran jogap ýazma» kaldırıldı; «en çok 1 emoji» ve «agam/aga/jigim yok» kuralları aynı. Zorunlu cevap etiketi:
  «💬 JOGAP BER (gysga; jogap gerek däl bolsa — diňe bir emoji)». `APP_AI_RULES`: TM HACK maddesi, CPU satırları güncellendi.
- Test (sahte veri, `importlib`): 24/24 — sahip kaydı / tekrar / düzenleme / silme / başkasının silmesi / 60 sınırı, gstyle (since=all,
  AI'nın kendi + silinen + vless mesajı yok, isimler gizli, «→ AI»), istemde yeni bölümler, sadece-emoji cevap geçer, 1 emoji sınırı,
  panel düğmeleri + FOUNDER_ONLY; `cb` ile 5 panel düğmesi sahte güncellemeyle çalıştırıldı (HTML kaçışlı).

**29. APK 1.47.88 — «Ekrany CPU bilen çyz» hafif görünüm (kasma) + html sınıfı silinme hatası**
- Kullanıcı: «CPU ile çiz'de o hata olmuyor ama aşırı kasıyordu» → teşhis kesinleşti: DM / kutu kaybolması telefonun GPU çizim hatası.
- Kasma nedeni: CPU (LAYER_TYPE_SOFTWARE) çiziminde her sürekli animasyon (arka plan `kb` 40 sn yakınlaşma, `sweep`, `ring` dönüşü, menü nabzı,
  `ahot`, parıltılar…) ve bulanıklık (`backdrop-filter` blur 6–18px, `.tgbg.bgl::after` blur 7px) her karede ekranı yeniden çizdiriyor.
- Değişiklik: `index.html` `html.swr` (yüksek özgüllük `:not(.x-a):not(.x-b)` — `!important` animasyonları da ezer): animasyon / geçiş /
  backdrop-filter yok, `.glass` opak, arka plan bulanıklığı yerine sadece karartma, `.spin` (yükleniyor) kalır. `app.js` `swrCls`: açılışta
  `INFO.swr`'a göre, anahtar değişince hemen.
- Bulunan ek hata: `app.js` tema değişiminde `documentElement.className = 'ph-…'` diğer sınıfları siliyordu (swr ve 1.47.31 `lite` de) →
  artık sadece `ph-*` değişir.
- Doğrulama (headless Chromium, mock köprü): ana sayfa GPU 5 çalışan animasyon → CPU açıkken 0, kapatınca 5; hata yok; smoke t.js temiz.
  Telefonda akıcılık onayı bekleniyor. Anahtar metni: «Açyk — GPU-syz, animasiýalar öçük (çalt)». AI kuralı: 1.47.88 satırı.
- 91 test, 0 hata. APK SHA-256 `db3a5732f87006ea09874e4f731520273da1a158fc0b97a1b37fde9f8178a6dd` (iki linkten doğrulandı, imza aynı).

**28. Çoklu hesap (klon / mod) — bot ödül kapıları kapatıldı (sadece bot, APK yok)**
- Kullanıcı (`/koruma` ekranı: Modlanan 58, Köne 455, Katı mod AÇIK; liste çoğu v1.47.51 gol a40da80a): «Nasıl çoklu uygulama yapıyor,
  biz engellemedik mi? Kendin farklı yollarla dene, hepsini blokla».
- Ortam: emülatör / KVM yok → klon uygulamalar burada çalıştırılamadı; her yol koddan izlendi:
  1. Veri silme / yeniden kurma: `Msg.dev` = sha(ANDROID_ID) → aynı kimlik. Kapalı.
  2. Telefonun Dual apps / İkinci alan / İş profili: Android kullanıcısı ≠ 0 → `Dev.multi()` uygulama çalışmaz + bot `mu`. Kapalı.
  3. Parallel Space vb. sanal ortam: `Dev.virt()` → `cl` sadece işaretti (yanlış pozitif korkusuyla engellenmiyordu).
  4. App Cloner / mod (yeniden imzalı): imza farklı → `sg` mod, ANDROID_ID de farklı → her kurulum YENİ kimlik. Katı modda liste açılmaz
     (`N.d` imzaya bağlı), Premium kodlar gerçek anahtarsız açılmaz, Global chat yok, «Synap gör» `app_self_trial` engelliyor.
  5. Aynı telefonda klon (aynı açılış zamanı) → `app_clone_of` (hw + bt ±10 sn, ana hesap son 3 günde görüldüyse).
- AÇIK KAPI (bulundu): haftalık hediye (`gift`, 2 gün anahtar) ve dost kodu (`ref`, davet edene +1 gün) hiçbir mod / klon / sanal / aynı
  telefon kontrolü yapmıyordu → her mod kurulumu / klon yeni hediye + davet günü toplayabiliyordu (sonra `kgift` ile ana hesaba aktarılabilir).
- Düzeltme (subbot.py): `app_reward_block` (sg yok / <1.47.57 / mod / klon / taşınmış / ban / `cl` / `mu` → red; davette davet edenle aynı hw →
  «own», aynı davet edene aynı hw'den ikinci davet → «used») + `app_hw_twin` (aynı hw'de 6.5 gün içinde hediye alan hesap: aynı açılış ya da
  eski hesap kaybolup yenisi çıktı = kimlik değiştirme). `ref` → refbad, `gift` → sessiz; vlog «🧬». `/koruma`: modların kaç FARKLI telefon
  (hw) olduğu ve imza dağılımı. Python fixture testi: 16/16. AI kuralı: «Dostuňy çagyr» satırına ek.
- Kalan sınır (dürüst): tamamen yamalanmış bir istemci sg / hw / cl alanlarını sahte gönderebilir — istemci tarafı her işaret taklit edilebilir.
  Gerekirse sonraki adım: davet edene günlük davet sınırı.

**27. Mod uygulama ekranları (TM HACK kanalı) — inceleme, kod değişikliği yok**
- Kullanıcı: kanalda «MOD» rozetli uygulamada uydurma anahtarlar (BBDJ-DJSJ-EIEI, 1010-2838-DU38, TMHA-CKKI-NGOF…) «Açar kabul edildi ·
  106751970374 gün galdy» gösteriyor; gerçek mi, sadece görüntü mü?
- Bulgu: 106751970374 gün ≈ Long.MAX_VALUE ms − şimdi → mod bitiş süresini sabit en büyük sayıya yamamış. Bizim metin «… · N gün galdy» gerçek
  bitişten hesaplanır; aynı ekranda «Häzirki açar: ýok» yazıyor (uygulama anahtarı tanımıyor). «MOD» rozeti bizim değil (bizde sadece «HIZLI MOD»).
  Premium kodlar `#tvpb` içinde şifreli, sadece gerçek anahtarın HMAC'i ile açılıyor (`Sub.openPrem`) → uydurma anahtarla Premium sunucu
  açılmaz (kilitli yer tutucu 10.255.255.255). Liste de imza sertifikasına bağlı (`N.d`, native). Mod en fazla ekranda Premium gösterebilir /
  zaman sınırını kaldırabilir (liste açılabiliyorsa). Takip: botta `/koruma` (modlu telefon sayısı, kodu, nik, imza); gerekirse `/koruma kati`.
- Hususy habarlar «hala aynı»: 1.47.85 «Ekrany CPU bilen çyz» denendi mi bilinmiyor — kullanıcıdan anahtar satırının (GPU adı / WebView) ve
  açıkken DM ekranının görüntüsü istendi.

**26. APK 1.47.87 — Free Awtomatik: testsiz bağlanma deliği kapatıldı + /olcum'da bağlanma kaydı**
- Kullanıcı: «En çok kullanılan sunuculara bağlanmıyor mu? Free'de bağlandığı awto sunucu hiçbir şey açmadı».
- Kök neden (kod okuması): program açılınca ilk ölçümden sonra `Main.autoPing` 23 sunucunun tam kontrolünü (`State.fullAll` → `Pinger.runFull`,
  `busy`, ~1 dk) başlatıyor. Bu sırada bağlan'a basılınca `topFirst`'teki 500 KB/5 sn testi `runFull` → null («meşgul») → top kodların HEPSİ
  atlanıyordu; `best()` 2. adımda `f == null` geçiliyor, eski arka plan sonucu ya da hiç sonuç yokken (-1) ping'i hızlı sunucuya TESTSİZ
  bağlanılıyordu. Ayrıca bağlanma testinde cevap hiç gelmezse -1 («belli değil») sayılıp geçiyordu.
- Değişiklikler (versionCode 190):
  1. `Pinger.urgentOn/Off` (`Svc.start` seçim sırasında): arka plandaki `runFull` 100 ms içinde bırakır, yeni başlamaz; kesilen kontrolün
     sonuçları yazılmaz (`over`) — sunucular haksız n/a olmasın.
  2. `State.fullAll(big)`: başka ölçüm (Avrupa pingi ≤15 sn) sürüyorsa 16 sn'ye kadar bekler (önce hemen null).
  3. `best()` 2. adım ve `freeOk`: test yapılamazsa (null) o sunucu atlanır / eski arka plan sonucuna güvenilmez.
  4. `dlKbps(winMs)`: bağlanma testinde cevap hiç gelmez / bağlantı kapanırsa 0 (geçmez); site 404 → -1 aynı. `DL_HEAD` 5 → 6 sn.
  5. `State.how` + telefon → bot `cs` olayı (sunucu, nasıl seçildi: top / ping / slow / sel / prem, seçim süresi, test KB/s, top listesi);
     bot `RUN["cs"]` (son 40), `/olcum` altında «🔌 Birikmeler» (CMD_HELP güncellendi).
- Top listesi bot `app_use_top`: son 3 saatte en çok farklı telefonun gerçekten kullandığı en çok 3 Free kod (`APP_USE_TOP`=3).
- Testler: `winNoAnswerBad`, `winClosedBad`, `win404Unknown`; 91 test, 0 hata. AI kuralı: 1.47.87 satırı.
- APK SHA-256 `141d12fe339dc86d89068664cff37f060dae194d31a5870aadf5d5bf915a011a` (iki linkten doğrulandı, imza aynı).

**25. APK 1.47.86 — Free bağlanma ~10–15 sn (test kalıyor, 500 KB beklenmiyor)**
- Kullanıcı: «Free kodların bağlanması fazla uzun sürüyor… direkt değil ama 10-15 saniye falan bekletsin test etsin».
- İnceleme (eski akış, Awtomatik Free): `Svc.start` abonelik için ≤5 sn bekliyordu (Premium beklemiyordu) → `State.topFirst` top kodlara
  ping: 8 sn + cevapsızlara `retry` (30 sn'ye kadar) → seçilen koda `fullAll(big)`: Xray + ping + DNS + ülke SIRAYLA + 500 KB indirme
  (`deadlineMs` 20 sn; TM'de ~17–20 sn). Tipik 30 sn, kod geçemezse her yeni aday +20 sn (6 adaya kadar) → dakikalar.
- Değişiklikler (1.47.86, versionCode 189):
  1. `Pinger.dlKbps(winMs)`: bağlanma testi 500 KB'ı beklemiyor — cevap başlığı en çok `DL_HEAD`=5 sn, sonra `DL_WIN`=5 sn okunur, hız bu
     pencereden (başlık geldikten sonra) hesaplanır; pencere içinde `DL_STALL`=3 sn veri gelmezse donma → 0 (geçmez). Hızlı sunucuda 500 KB
     pencereden önce biter → hemen. `GOOD_KBPS`=20 / `MIN_KBPS`=3 aynı. Arka plandaki 100 KB testi (winMs=0) değişmedi.
  2. `Pinger.fullCheck(big)`: UDP / DNS / ülke kontrolü indirme ile AYNI ANDA (ayrı thread + join); arka plan kontrolü eskisi gibi sırayla.
  3. `State.topFirst`: 3 kod ms verince (en çok 5 sn) ping durur, `retry` yok (rastgele seçim bu 3'ün arasından).
  4. `Svc.start`: liste son 10 dk'da yenilendiyse Free de abonelik için beklemez (açılışta yenileniyor; bot 30 dk'da bir yazıyor). Premium kuralı aynı (30 dk).
- Kural korunuyor (1.47.60): testten geçmeyen Free koda bağlanılmaz; geçmezse sıradaki aday denenir (o zaman ~+8 sn).
- Bilinen ödünleşim: 5 sn pencere TM'de ~100–250 KB okur; 300 KB'tan sonra donan sunucuyu bağlanmadan önce göremeyebilir —
  bağlandıktan ~20 sn sonra çalışan DNS / indirme sağlık kontrolü (`dnsAt` / `dlAt`) yakalar.
- Dokunulmadı: açılıştaki ilk ölçüm sürerken (≤30 sn, `State.warming()`) Premium'suz kullanıcıya «Birneme garaşyň» uyarısı (`Main.connect`) —
  istenmedi; bant genişliği çakışmasını önlüyor. Kullanıcı isterse ayrı ele alınır.
- Tahmini süre: liste taze + ilk aday geçerse ≈ ping ~2 sn + Xray/ping ~1.5 sn + indirme ~6 sn + bağlanma ~1 sn ≈ 10–11 sn; liste eskiyse +≤5 sn.
- Testler: yeni `PingerDlTest` win* (6: pencerede hız, donma 0.7 sn'de, yavaş=yavaş, hızlı=hemen, cevap yok=-1, pencere başlıktan sonra) +
  `connectTestBudget`, `FullTest.bigCheckParallel` (1.5 + 1.5 sn'lik ülke + indirme 1.8 sn'de); toplam 89 test, 0 hata.
- `subbot.py` `APP_AI_RULES`: 1.47.86 satırı + «hiç zat açylmaýar» maddesindeki «10–30 sekunt (500 KB)» → «1.47.86-dan 10–15 sekunt».
- APK: `apk` dalı (tek commit), SHA-256 `9411a28ecef194d823090838715a88a7819a920ee1c50418c2cb6bad89c0ca3c`; github.com/raw ve
  raw.githubusercontent.com'dan indirilip doğrulandı; imza sertifikası 1.47.85 ile aynı.

**24. APK 1.47.85 — «Ekrany CPU bilen çyz» (GPU çizim hatası) + Premium ortalama ms yedeği**
- Kullanıcı (16:36–16:38 ekranları): DM'de profilden girince başlık / karşı balonlar / yazma satırı yok; «ms neden yok, çok sonra geliyor»;
  Free'deki PUBG satırlarının bazısında kutu var bazısında yok; Premium sekmesinde hiçbir satırda kutu yok, hepsi «···».
- Ölçümler / bulgular:
  - Kutusuz PUBG satırları tam 3 satırda bir (≈669 cihaz px ≈ GPU raster karo yüksekliği 672 = 2688/4) — karo sınırını kesen kutu iki karoda da
    çizilmiyor, metni (tek karoda) çiziliyor. DM ekranında da kesik çizgiler karo sınırlarında (ör. «Naçe wagtlyk gerek» balonu ortadan kesik).
  - Premium sekmesinde tüm kutular yok (yarı saydam altın gradyan). DM'de karşı balonlar (rgba .97) ve yazma satırı yok, benim balonlarım (opak) var.
  - Telefon taklidi (405×896, DPR 3): DM sayfası tek katman, 1.47.84'le hiç animasyon / Paint yok; masaüstü Chromium'da GPU raster zorlanınca
    (SwiftShader, `--force-gpu-rasterization`) Free/Premium listesi kusursuz → hata Chromium mantığında değil, telefonun GPU sürücüsü / WebView'inde.
    (Önceki «kutular zolak-zolak ýitýär» 1.47.68, 1.47.79 ve DM 1.47.82/84 CSS düzeltmeleri de bu yüzden tutmadı.)
- Düzeltme (uygulama): Sazlamalar → «Ekrany CPU bilen çyz» (tk/ru/tr). Açıkken WebView `LAYER_TYPE_SOFTWARE` (GPU'suz; açılışta da uygulanır,
  pref `swr`). Alt yazıda GPU adı (WebGL `UNMASKED_RENDERER`) + WebView sürümü — teşhis için. Açıkken hikâye videoları görünmeyebilir, biraz daha yavaş.
  Varsayılan kapalı. Tarayıcı testi: anahtar `NB.swr(true)` çağırıyor, yazı «Açyk» oluyor.
- Düzeltme (bot): Premium ortalama ms sadece 1.47.82'den sonraki ölçümlerden (`cm`, `cm_keep`) geliyordu → ölçen yoksa boş, telefon kendi ölçümünü
  bekliyordu. Artık yedek: `hp_ms`'teki son başarılı ölçüm (son sonucu n/a değilse, 3 gün). Test: yeni 200 / kayıtlı 210 / hp_ms 180 geliyor; n/a ve 5 günlük gelmiyor.
- `APP_AI_RULES` 1.47.85 satırı. 81 Kotlin testi geçti; arayüz testleri hatasız. APK 1.47.85 (versionCode 188) SHA-256
  `946558948abd103dbf7f84c90fdd92ad91c98d3a0349e71dce7f3c13ec0d33c9` (iki link doğrulandı).

**23. Global chat otomatik susturma 1 saat → 4 saat (sadece bot)**
- Kullanıcı: «AI 1 saat susturmasını 4 saat yap».
- `subbot.py`: `GM_MUTE = 4 * 3600`. Bu süre bot kuralının (VPN kodu/link, ID/telefon, TM-kod, küfür, 18+) ve AI'nın susturmalarının ikisinde de kullanılıyor
  (tek değişken; kullanıcı ikisini de «AI susturması» olarak görüyor). Elle admin susturması (kendi süresi) değişmedi.
- Metinler: chat duyurusu «… Global chatda 4 sagat ýazyp bilmez», `/aiban` başlığı/notu «4 saat», `GAI_RULES` «4 sagat», `APP_AI_RULES` 1.47.81 satırına not.
  Önceden susturulanların bitiş zamanı değişmez (yeni susturmalar 4 saat).
- Uygulama değişmedi: kalan süreyi `until`'dan dakika olarak hesaplıyor → «240 minut ýazyp bilmersiňiz». `ast` kontrolü ve f-string çıktıları denendi.

**22. APK 1.47.84 — DM sayfası çizimi, profil sürümü önbelleği, AI beklemesiz**
- Kullanıcı (16:19 ekran kaydı, 19 sn): «Hâlâ hususy habarlarda sorun var; profillerde sürümler yazılı değil; AI daha hızlı cevap versin, 3 dakika beklemeyi kaldır».
- Video (1 kare/sn + 10 kare/sn): DM listesinden sohbete geçince başlıkta isim ve geri düğmesi, profil satırı, ilk «Salam» balonu (saati görünüyor),
  yazma satırı birkaç saniye çizilmiyor; arada keskin Derweze fotoğrafı (alttaki ana sayfa fonu) görünüyor; ~8 sn sonra düzeliyor, çekip yenileyince yine bozuluyor.
  1.47.82'deki fon değişikliği (filter blur kaldırma) yetmedi.
- Bulgu: DM sayfasında çalışan tek sürekli animasyon ana sayfanın `.sweep` ışık geçişi (390×600, `background-position`, 9 sn, sonsuz).
  Ölçüm (Chromium, CDP Tracing): DM açıkken 2 sn'de **184 Paint**. Sayfa ayrı GPU katmanı olmadığı için (1.47.68/79/82'de katmanlar kaldırıldı)
  DM içeriği her karede yeniden boyanıyordu → zayıf telefonda boyama yetişmiyor, parçalar çizilmeden kalıyor (hipotez; telefonda onay bekliyor).
- Düzeltme: `.sweep` sadece ana sayfada (`sweepCls`; diğer sayfalarda `.sweep.sw-off{animation:none;display:none}`). Sonra DM'de 2 sn'de **0 Paint**,
  `getAnimations()` boş; ana sayfaya dönünce sweep yine çalışıyor. Görünür fark: diğer sayfalarda arka plandaki hafif ışık geçişi yok.
- Profil sürümü: bot eski sürümdeyken `lvs` cevabında `v` yoktu → uygulama `VERB[d] = ['']` yazıp 15 dk tekrar sormuyordu (bot güncellense de).
  Artık boş sürüm kaydedilmez ve sürümü olmayan kişi için profil açılınca yine sorulur (kişi başı 20 sn). Görünmesi için botta 1.47.83+ `subbot.py` gerekli.
- AI: `GAI_WAIT` 180 → 0. Soru/etiket olmayan mesajlar da hemen AI'ya «💬 HÖKMAN JOGAP BER» ile gider (bot 10 sn'de bir okur). Aynı okumada başka biri
  yazdıysa öncekine cevap verilmez (eski «insanlar birbiriyle yazışsın» kuralı). `GAI_RULES` ve `APP_AI_RULES` metinleri güncellendi (3 dakika yazısı yok).
  Simülasyon: tek «salam» → hemen `wait` (zorunlu); 3 kişilik toplu okumada sadece son kişinin (soru) mesajı.
- Testler: 81 Kotlin testi geçti; arayüz testi (`t.js`, `ver.js`) hatasız. APK 1.47.84 (versionCode 187) SHA-256
  `9ec771048c19ba944609cfccfa76d8617b01f6225828d483b13096834d61f51c` (iki link doğrulandı).

**21. Kanal yazısı: 1.47.51 → 1.47.83 kullanıcıya görünen yenilikler**
- Kullanıcı: 1.47.51'den bu sürüme geçenler için sadece onları ilgilendiren yenilikler (kanal metni).
- Kaynak: `git log` (1.47.52–1.47.83 commit başlıkları) + `subbot.py` `APP_AI_RULES` sürüm satırları. Admin/bot içi işler, ara sürümlerde
  çıkıp sonra düzelen hatalar (1.47.63–71 kutu/fon denemeleri, 1.47.72–76 ölçüm denemeleri) yazılmadı; sadece 1.47.51'e göre net fark.
- Kod değişikliği yok.

**20. APK 1.47.83 — her kullanıcının profilinde sürümü (herkes görür)**
- Kullanıcı: «Bütün kullanıcıların profilinde kullandığı sürüm yazılı olmalıydı ve herkes birbirininkini görebilmeliydi».
- Bulgu: profil satırı «Türkmen VPN v…» 1.47.55'ten beri var, ama sürüm sadece o kişinin Global chat'te yüklü son mesajından (`q.v`) okunuyordu →
  chat'e yazmamış / mesajı listede olmayan kişide boş. Profil kaydı (`p/<dev>`) sadece profil değişince yazılıyor, sürüm için uygun değil.
- Düzeltme: bot her mesajda `devs[dev].ver`'i zaten güncelliyor; seviye sorgusunun (`lvof`) cevabı `lvs` artık `v: {telefon: sürüm}` da taşıyor
  (eski sürümler `v`'yi görmezden gelir). Uygulama `VERB`'e kaydeder (localStorage), profilde önce bunu, yoksa chat mesajındakini gösterir.
  Profil açılınca sorgu hemen gider (Global chat'in 60 sn sınırı yok; aynı kişi için 20 sn'de bir). Kendi profilinde kendi sürümü (eskisi gibi).
- Test (Playwright, sahte bot cevabı): chat'e yazmamış kişinin profili açıldı → `{"k":"lvof","d":["bbbbbbbbbbbb"]}` gönderildi; cevaptan önce
  satır yok, sonra «Türkmen VPN v1.47.80»; kendi profili «v1.47.83». 81 Kotlin testi geçti, arayüz testi hatasız.
- APK 1.47.83 (versionCode 186) SHA-256 `18b3a26b5997a3516dd6ffef699e1007b7e6b7a2b2e91af18bb0153e75d24adc` (iki link doğrulandı). `APP_AI_RULES` 1.47.83 satırı.

**19. APK 1.47.82 — Premium ortalama ms, DM sayfası çizim hatası, AI gündelik soruları tanıyor**
- Kullanıcı (1.47.81 sonrası): «Free güzel olmuş, Premium'da ortalama ms yok; 20 dk deneme alanların verileri de kaydedilip kalsın»; «Hususy habarlarda
  hâlâ sorun var» (3 ekran: başlıkta isim / geri düğmesi yok, gelen mesajın sadece saati, kişi kartı ve yazma satırı yok, fon ~500 px bantlar halinde
  siyah); «AI kimseye cevap vermiyor ama birini susturmuş» (Global chat ekranları: «Pubg işleyami şul vpnda», «Nazara nm boly», «Seyidow senmi» — cevapsız;
  TurkmenVPN notu «Nazar_15 — 60 minut ýazyp bilmez. Sebäbi: çagyryş kody» görünüyor → susturma çalışıyor).
- Premium neden yoktu: Premium kodları sadece Premium'lu telefonlar ölçüyor (az, TM'de çoğu n/a) → «telefonların yarısı ms vermeli» kuralı eliyordu;
  ayrıca pakette az telefonun ölçtüğü en sona kalıp kesilebiliyordu. Düzeltme: `RUN["prem_hps"]`; Premium'da tek ms yeter; son ortalama bazada
  `cm_keep` (bot yeniden başlasa da, 3 gün) — yeni ölçüm yoksa o gösterilir (deneme Premium alanların raporları da buraya düşer); pakette önce Premium,
  sonra güncel Free. Test (sahte veri): sahip 250 ms + 2 n/a → 250; 1 saat sonra yeni veri yok → 250 kaldı; 400 sunucu arasında Premium kesilmedi.
- AI neden cevap vermiyordu: soru tanıma (`GAI_Q`) sadece «?» ve resmi yazım («nädip», «işlänok») — kullanıcılar «?»'siz, gündelik yazıyor.
  Eklendi: nm, name, nadip, nace, nire, hany, kim, hacan, islanok…, -my/-mi/-mı/-mu/-mü ile biten kelime (kimi, jemi hariç) ve ayrı «mi/mu».
  Test: ekrandaki 3 soru + «Bu çalışıyor mu», «vpn islanok» → soru; Salam, Howa, Bolya, Ok, «ol kimi gowy», «jemi 5» → değil.
- DM: Chromium'da (Playwright, sahte DM verisi) sayfa tam çiziliyor → yapı doğru, telefonda WebView GPU kareleri çizilmiyor (1.47.68 / 1.47.79'daki
  kutu sorunu gibi). Sayfadaki en ağır katman: tam ekran fonun üstünde canlı `filter: blur(7px) brightness(.42) saturate(1.2)` (`.tgbg.bgl::after`,
  ekrandan 24 px büyük). Değiştirildi: aynı işlem önceden uygulanmış küçük resimler `img/bg3_{d,s,n}_c.jpg` (540 px, 9–12 KB), `filter:none`.
  Global chat de aynı fonu kullanıyor (o da hafifledi). Görünüm aynı (ekran görüntüsü karşılaştırıldı). Telefonda onay bekleniyor.
- 81 Kotlin testi geçti, arayüz testi hatasız. APK 1.47.82 (versionCode 185) SHA-256
  `e713b2b02a2a662c1ea20d36d91e843d8fca38f9a3e85e209bdce28422a4fccc` (iki link doğrulandı). `APP_AI_RULES` 1.47.82 satırı.

**18. APK 1.47.81 — ortalama ms (herkesin ölçümü), Premium'a hemen bağlanma, Global chat AI + susturma (`/aiban`)**
- Kullanıcı: `/olcum` ekranı (7e52aeac5684 v1.47.79, sadece Free: 123 → 48 ms / 70 n/a / 5 cevapsız, ilk ms 8 sn, bitiş 151 sn; hatalar gstatic EOF 18×,
  TCP 12×, TLS 10×, closed pipe 10×) + «Premium'daki free kodlar gitti ama aynı ms sorunu — başka türlü çözelim»: VPN'e girmeden, online olan ve VPN'i
  açmamış herkesin ölçtüğü ortalama ms yazsın, sürekli güncellensin; Premium'a direkt bağlanmıyor, bekletiyor; AI eskisi gibi sık cevap versin;
  happ / vless kodu, chat'e ID, küfür, 18+ gönderenleri sebebini yazarak sustursun ve mesajı silsin, `/aiban` ile görüp kaldırayım.
- Ortalama ms: telefonlar zaten 10 dk'da bir ms raporu (`pr`) gönderiyor (VPN açık/kapalı, ölçüm tünel dışından). Bot (`app_cm_add` / `app_cm`) her
  sunucu için son 20 dk'da her telefonun SON sonucunu tutar; ms verenlerin ortalaması (telefonların en az yarısı ms verdiyse). `app_online_loop`
  her dakika (değiştiyse; 5 dk'da bir mutlaka) relay `…cm` konusuna yayınlar: `{"m": {hp: ms}}`, en çok telefonun ölçtükleri önce, JSON ≤ 5800 B
  (relay bu konuda 8192 B sınırı; 231 sunucu sığıyor — test). Uygulama (`Msg.crowdNow`, açılır açılmaz ve her dakika, sadece yeni mesaj) →
  `State.crowd`; `Main.servers()` ortalama varsa onu gösterir (yoksa kendi ölçümü; 500 KB kontrolünden geçmeyen yine n/a). Kendi ölçümü sürüyor (raporlar için).
- Premium bekletme — bulunan 3 neden: (a) açılıştaki ölçüm sürerken (30 sn) «Birneme garaşyň» kilidi → Premium'a uygulanmıyor; (b) elle seçilen
  Premium sunucuda abonelik yenilemesi 5 sn bekleniyordu (sadece Auto Premium hızlıydı) → elle Premium da hemen; (c) `premFirst` kendi ms yoksa
  8 sn ping bekliyordu → ortalama ms'i en iyi Premium'a hemen. Test `CrowdTest` (freshOnly, premiumWithoutOwnPing).
- Global chat AI: soru içeren mesajlar (`GAI_Q`: ?, nädip, näme üçin, işlänok, как, nasıl…) `tag="q"` ile hemen AI'ya (3 dk bekleme yok);
  AI kuralı «❓ SORAG — HÖKMAN JOGAP BER». Diğer mesajlar eskisi gibi (`@AI` hemen, 3 dk kimse yazmazsa).
- Susturma (`gm_hard`): VPN kodu / linki (`vless://`, `happ://`, `ss://`…), ID / telefon (ID+4 rakam, 8+ rakam, +numara, TM mobil 6x xx xx xx,
  12 haneli telefon ID'si), TM-kod, 31/69, 18+ kelimeler, küfür (`GCHAT_BAD`) + AI moderasyonu (küfür / 18+) → mesaj silinir (bot yolu: hiç
  konmaz), 1 saat (`GM_MUTE`) yazamaz, sebep kişiye (`{"k":"mute","why"}` — uygulama «sebep — N dakika yazamazsınız» gösterir) ve chat'e
  TurkmenVPN notu («🔇 Ad — 60 minut ýazyp bilmez. Sebäbi: …», 10 sn'de en çok 1). Önce küfür 3 seferde 10 dk idi. AI'nın kendi susturması da 1 saat.
  Kayıt `gmlog` (son 100) → botta `/aiban`: kim, sebep, mesaj, kalan süre, «🔊 Kaldır» düğmesi (`aiun:`). Sahip / admin / satıcı susturulmaz.
  Linkler (http, t.me, alan adı) eskisi gibi sadece silinir (google.com sorusu yüzünden susturmamak için).
- Kontrol: regex testi 15/15 (sürüm 1.47.80, 31 ms, 69 TMT, 15:31, 2026-12-06, 100 200 300 → susturma yok); sahte DB ile `app_gmod_core`: vless yazan
  silindi + susturuldu + not + `/aiban` satırı, aynı kişinin sonraki mesajı silindi, sahibin vless'i kaldı. 81 Kotlin testi geçti, arayüz testi hatasız.
- `APP_AI_RULES` 1.47.81 satırı, `CMD_HELP` `aiban`, `/chatai` metni. APK 1.47.81 (versionCode 184) SHA-256
  `bed732ab2fc91e3092889d95bb1c2b7a2641187a47a3c8f900722732db483edb` (iki link de doğrulandı).

**17. Global chat AI («TurkmenVPN») cevap vermiyor — teşhis (değişiklik yok, karar kullanıcıda)**
- Kullanıcı `/chatai` ekranı: AÇIK, anahtar ✅, okunan mesaj 95, «AI'ya soruldu: 0», hata yok. «Admine ýaz düğmesi yok» — sorun Global chat AI'sı.
- Kod (`app_gai_pick` / `app_gai_queue`, 1.47.60 + 1.47.71 eyesinin isteği «adamlar biri-biri bilen ýazyşsyn»): AI hemen cevaplar SADECE
  `@AI` / `@TurkmenVPN` etiketine ya da AI'nın mesajına alıntıyla cevaba. Diğer mesajlar 3 dk (`GAI_WAIT=180`) bekler; bu sürede başka biri
  yazarsa bekleyenler silinir (cevap verilmiş sayılır). Kalabalık chatta 3 dk sessizlik olmadığı için etiketsiz soru hiç AI'ya gitmez → 95/0.
- Doğrulama: yerel simülasyon — `@AI` etiketli → hemen; etiketsiz + 3 dk kimse yazmadı → «wait» ile AI'ya; başka biri yazdıysa → ilk mesaj düşer.
  Mesaj saati sorunu yok: 1.47.31+ telefon `ts` koymuyor, bot ntfy `time` kullanıyor. `GAI_Q` / `GAI_TOPIC` (VPN sorusu tanıma) tanımlı ama 1.47.60'tan beri kullanılmıyor.
- Açık soru (kullanıcıya): VPN hakkındaki soruları (soru + VPN/Premium/serwer/kod… kelimesi) etiketsiz de hemen cevaplasın mı, yoksa böyle mi kalsın.

**16. «AI de çalışmıyor» bildirimi — inceleme (değişiklik yok)**
- Bu oturumdaki bot değişiklikleri (`use`, `mt`, `/olcum`, `#tvtop`, `hsrc` sırası, `APP_AI_RULES` satırları) AI çağrı yoluna (`ai_call`, `APP_AI_MODELS`, Global chat AI) dokunmuyor.
- Kontrol: `subbot.py` yükleniyor, `app_ai_rules_base({})` hatasız (20 126 karakter, 1.47.80 satırı içinde). Sunucu kaydı / anahtar buradan görülemiyor.
- Kullanıcıdan istenen: hangi AI (Admine ýaz / Global chat / bot 🤖 Yardımcı) + botta `/chatai` çıktısı ve Admin → 🤖 AI Yardımcı panelindeki «⚠️ Son hata».

**15. `/olcum` verisi (14:20–14:42, 10 ölçüm) ve APK 1.47.80**
- Kullanıcı `/olcum` çıktısı + Premium ekranı gönderdi (kırmızı kutu: «Türkmen VPN · 12, 13, 14, 15, 19, 20, 21, 22 · VLESS» etiketsiz — «abonelikten değil» diyor).
- Veri: eyesinin telefonu (👑, 1.47.79): Premium+PUBG 40 kod → ortak Xray'de 4 ms / 25 n/a / 11 cevapsız, ilk ms 16 sn, Pinger 51 sn, tekrar +3, bitiş 81 sn.
  Free 137 → 90 ms. Premium'suz telefonlarda grup 0 = sadece PUBG (12): 0–6 ms. Hatalar (tekrar denemede): «TCP: serwere birikip bolmady» 3–30×,
  «Get gstatic: EOF», «net/http: TLS handshake timeout», «io: read/write on closed pipe» (10–22× her biri). Termux'ta aynı Premium kodlar TEK BAŞINA:
  her turda 12–14/33 (README 11). → Free (~140) ve Premium aynı anda ölçülünce (~24 eşzamanlı) hat tıkanıyor; Free'nin çoğu hafif Shadowsocks,
  Premium TLS'li VLESS / Hysteria — kaybeden Premium.
- Düzeltme (1.47.80): gruplar ayrı ama SIRAYLA (`State.order`): Premium'lu telefonda önce Premium+PUBG, diğerlerinde önce Free; aynı anda en çok PAR=12, TRIES=3.
  Test `MeasureOrderTest.sequentialUserFirst`. Bot `/olcum` satırında «yzly-yzyna, ilki Premium/Free» (1.47.80+) ya da «bir wagtda».
- Kırmızı kutudaki kodlar: Drive Premium aboneliği indirilip (38 kod; link depoya yazılmadı) karşılaştırıldı — abonelikteki ilk 8 VLESS
  (sıra ve ülkeler aynı: FI, ES, CZ, CH, FI, PL, CZ, DE). Yani abonelikten. 38 kodda bot (`code_hostport`) ve uygulama (`Cfg.link`) host:port'u aynı hesaplıyor (0 fark).
  38 kodda sadece 21 farklı host:port var (CDN IP'leri: 4 kod bir IP'de, 6 kod bir IP'de …). Kod adı: «her 30minut obnovit edin» — IP'ler sık değişiyor.
  Etiket uygulamada son admin paneli verisinden (`admA`, localStorage) geliyor → panel yeniden açılmadıkça yeni IP'lerin etiketi yok. Kod değişikliği yapılmadı.
- APK 1.47.80 (versionCode 183), 79 test 0 hata, imza 38:D5:32…AE:26, SHA-256 `c11500dbe43085b34d5104eb1de4046a19aa379c29d07973a66ca9f226a18e54`;
  iki linkten indirilip SHA aynı. `APP_AI_RULES` 1.47.80 satırı. `subbot.py` gönderildi.

**14. Kullanıcı bildirimi (13:12–13:52 ekranları) ve APK 1.47.79**
- Bildirim: «Bazılarında kutu var bazılarında yok; Premium'a abonelikten olmayan sunucular karışmış («sadece abonelikteki kodlar» modunda);
  Premium kodlar hâlâ ms göstermiyor.» Ekranlar: PUBG'de 2 kod 175 ms, gerisi «…», sonra hepsi n/a «TCP: serwere birikip bolmady»;
  Premium'da bütün satırlar «…»; bazı Premium satırlarında «👑 Drive …» etiketi var, bazılarında (Türkmen VPN · 1, 2, 6, 7, 97–104) yok.
- Bulgu (karışma): botta `app_list_keep` zaten listeyi «Free + Premium abonelik (php)» ile sınırlıyor; Premium zarfı (`pcodes`) = php.
  İlk denediğim `pcodes` değişikliği bu yüzden etkisizdi — geri alındı. Etiketsiz satırların asıl sebebi: admin paneline giden kaynak etiketleri
  (`out["hsrc"]`) 600'e (snap_fit'te 250'ye) kırpılıyor; «👑» etiketleri sözlüğe sonradan eklendiği için kırpılan onlardı.
  Düzeltme: `hsrc` sıralı — önce «👑» (Premium abonelik), sonra Free listesindekiler, sonra gerisi. Artık Premium satırı etiketsiz kalırsa gerçekten aboneliğe ait değildir.
- Bulgu (Premium ms): `Pinger.run` Xray açılamayınca (bir kod bozuk) listeyi ikiye bölüp iki yarıyı AYNI parallel ile çalıştırıyordu; her bölünmede
  aynı anda ölçüm iki katına çıkıyordu (Termux: 165 birden → 0/33). Düzeltme: her yarı `parallel / 2` (toplam ≤ PAR). Kesin sebep olduğu cihazda doğrulanmadı.
- Teşhis: ölçümden sonra sonuç gelmeyen sunucuya `why = "ölçeg: netije gelmedi (wagt ýetmedi)"` (pings'e -1 YAZILMAZ); admin satırda «⚠ sebep»
  artık «…» / «—» iken de görünür (önce sadece n/a iken). Xray / kod hatası («Xray: …», «kod: …») de böyle görünecek.
- Bulgu (kutular): sayfalardaki kutular opak (`--pnlO`) ama her satırda `backdrop-filter: blur(18px) saturate(1.5)` kalmıştı; ~150 satırda her biri
  ayrı GPU katmanı → WebView bazılarını çizmiyor (tahmin; başsız Chromium'da sorun çıkmıyor, cihazda doğrulanmadı). Düzeltme: `.pg .glass` için `backdrop-filter: none` (görünüm aynı).
- Doğrulama: 78 birim test 0 hata; Playwright (gerçek `assets/ui`, sahte NB, ph-m tema): Premium sekmesi 20 satır, hepsinde kutu, `backdrop-filter` none,
  ms'siz 10 satırda «⚠ ölçeg: netije gelmedi»; gerçek `app.js` ile geri: dms→dm→profil→Ýaz→dm→geri→dms→main (döngü yok); JS hatası yok.
- APK 1.47.79 (versionCode 182), imza 38:D5:32…AE:26, SHA-256 `349b733589c6773155c7872829ba73b779ee5c75e0e3e0abe9d9dc337615d39f`; `apk` dalı tek commit,
  iki linkten indirilip SHA karşılaştırıldı — aynı. `APP_AI_RULES`'a 1.47.79 satırı. `subbot.py` gönderildi.
- Açık: kullanıcı `/olcum` çıktısını henüz göndermedi (1.47.78+ telefon + yeni bot gerekli).

**13. APK 1.47.78 yayını**
- versionCode 181. Bütün birim testleri: 78 test, 0 hata (yeni `TopTest`: `#tvtop` okuma, sadece Free kodlar, sıra rastgele).
- İmza sertifikası 38:D5:32…AE:26 (aynı anahtar). Universal APK SHA-256 `0541a0de15be7ce215687b9ef2feacf21ac0aa7cd93ad7856d657de8e401a33d`.
- `apk` dalı tek commit'e indirildi; iki link (github.com/raw ve raw.githubusercontent.com) indirilip SHA karşılaştırıldı — aynı.
- `APP_AI_RULES`'a 1.47.78 satırı eklendi (Awtomatik en çok kullanılan Free kodlar, «Yza» döngüsü düzeltildi). `subbot.py` kullanıcıya gönderildi.

**12. Kullanıcı bildirimi (12:32 ekranları) ve 1.47.78 değişiklikleri**
- İstek: «Free'de kullanıcıların en çok aktif çalıştırdığı kodları kaydet, Awtomatik onlara bağlansın; 1'den fazla kaydet, hepsi bir koda yüklenmesin.»
  - Uygulama (`Svc.useReport`): bağlı Free kodda (Sub.free) 5 dakikada ≥ 2 MB (`USE_MB`) veri geçerse bota `{"k":"use","hp","mb"}`
    (uygulamanın kendi trafiği `TrafficStats.getUidRxBytes`; kod değişince sayaç sıfırlanır).
  - Bot (`app_use_report`, `app_use_top`): `db.app.fuse = {hp: {telefon: [zaman, MB]}}` (6 saatten eski silinir), son 3 saatte (`APP_USE_WIN`)
    en çok FARKLI telefonun kullandığı (eşitlikte MB) ve hâlâ Free listesinde olan en çok 3 kod (`APP_USE_TOP`) → abonelikte `#tvtop:` (hem dışta hem `#tvy` içinde).
    Liste değişince `RUN["app_dirty"]` (abonelik yeniden). Yazma `app_mut_later` ile (2 sn toplu).
  - Uygulama (`Sub.top`, `State.topFirst`): Awtomatik (PUBG değil) önce bu kodları RASTGELE sırayla dener: ms veriyor (2 deneme) ve 500 KB kontrolünden
    geçiyorsa bağlanır; hiçbiri olmazsa eski yol (en hızlı kod). Premium Awtomatik değişmedi (`premFirst` önce).
  - Varsayılanlar (değiştirilebilir): en çok 3 kod, 3 saat penceresi, 5 dk'da ≥ 2 MB = aktif kullanım.
- Bildirim: «Hususy chat'te profilde geri → yazışma, yazışmada geri → profil, döngü; VPN'den çıkmadan çıkılamıyor.»
  - Sebep (`assets/ui/app.js`): yazışmadan ada basınca profil «geri = dm» (`C._back`), profilden «Ýaz» → yazışma «geri = uprof» (`C._dmBack`); birbirini gösteriyordu.
  - Düzeltme: profil yazışmadan açıldıysa «Ýaz» `_dmBack`'i ezmez (ve tersi). Node ile 4 senaryo simüle edildi: dms→dm→profil→dm→geri→dms→main; global→profil→dm→profil→geri→global — döngü yok.
  - Not: ekranlardaki yazışma sayfasında başlık boş / siyah alan görünüyor — ayrı çizim sorunu, bu sürümde dokunulmadı (açık iş).
- Bildirim: «Premium ms hâlâ geç; önce PUBG, sonra Free, sonra Premium; Free'nin hepsi ms verse bile Premium başlamıyor.» (Hangi sürümde olduğu sorulmadı — 1.47.77 varsayıldı.)
  - Kodda kesin sebep bulunamadı (konteynerden TM interneti test edilemiyor). Tahmin: Premium kodlar ölçüm başladığında listede yoktu ya da Premium grubunun ortak Xray'i
    sonuç vermedi; yeni ölçüm önceki ölçümün (Free grubu ~150 kod, 2 dk'ya kadar) bitmesini bekliyor.
  - 1.47.78: (a) ölçüm başladığında listede olmayan (sonradan gelen, ör. Premium açılan) kodlar ölçüm bitince hemen ölçülür;
    (b) ölçüm zaman çizelgesi bota gider (`k: "mt"`, 10 dk'da bir): her grup için sayı, Pinger ms / n/a / cevapsız, ilk ms zamanı, Pinger bitiş, tekrar denemede +ms, bitiş,
    sonradan gelen sayısı, Xray hataları. Botta `/olcum` (CMD_HELP'e eklendi). Kör değişiklik yerine gerçek telefondan veri.

**11. `--par` sonucu (telefon, VPN kapalı) ve APK 1.47.77**
- Ortak Xray, gstatic: aynı anda 33 → 7 sn, 12/33 ms; aynı anda 8 → 19 sn, 14/33; aynı anda 4 → 32 sn, 14/33.
  Hangi kodun ms aldığı turdan tura değişiyor («x400» / «x» olan kod başka turda ms); üç tur birleşince 16 kod = `--tek`'teki 16 kodun aynısı.
- Sonuç: tek deneme yetmiyor + hepsi birden ölçüm tıkıyor. 1.47.76'nın «Premium önce / hepsi birden» yaklaşımı yanlıştı.
- 1.47.77 (versionCode 180):
  - `Pinger.run(..., tries)`: her kod `tries` kereye kadar (yeni bağlantı), ilk ms alınır.
  - `State.measureAll`: [Premium + PUBG] ve [Free] AYRI iş parçacıklarında aynı anda; her biri `pingAll(par = min(12, n), tries = 3)`
    + kendi eski yöntem `retry`'ı. `State.PAR = 12`, `State.TRIES = 3`, `waitFor` deneme sayısını hesaba katıyor.
  - 1.47.76'daki «Xray açılmazsa ikiye böl» korunuyor (zararsız).
  - `MeasureOrderTest.premiumNeverQueued` → `limitedParallel` (aynı anda en çok PAR, TRIES ≥ 2).
  - Testler 76/76, imza `38:D5:32:…:AE:26`. APK SHA-256 `95be4deeb75495b3a18a1e71748e980f8b0c336870f86802bd465b9261b1c248`, iki link doğrulandı.
  - `APP_AI_RULES`: 1.47.76 satırı → 1.47.77 (ayrı ve aynı anda ölçüm, 3 deneme). CLAUDE.md ping kuralı güncellendi.
- `tools/tm_ping_test.py --app`: 1.47.77 yöntemini Termux'ta taklit eder (aynı anda 12, 3 deneme).
- Bekleyen: kullanıcı 1.47.77'yi cihazda dener; isterse önce `--app` ile Termux'ta doğrular.


**10. Termux test sonucu (telefon, VPN kapalı, Xray 26.11.9 android/arm64, 33 Premium kod)** — ASIL BULGU
- 1) Ortak Xray, kod × 5 adres = 165 bağlantı aynı anda: neredeyse hepsi «zaman» (7 sn'de cevap yok), hiçbir adreste ms yok.
- 2) Her kod ayrı Xray (tek tek, gstatic): 8 VLESS'in 8'i ms (156–423), hysteria2 8/10/12/14/16 ms (159–299), ss 22/24 ms (192, 212);
  diğer hysteria2 / ss «x» (TM'den çalışmıyor olabilir, Happ ekranında da sadece VLESS görünüyordu).
- Sonuç: kodlar ve test adresi (gstatic) sorun değil. Sorun AYNI ANDA ÇOK ölçüm: TM interneti ~30 KB/s, 1.47.74'ten beri Premium
  «hepsi birden» (`State.par(0, n) = n`) ölçülüyor → hat tıkanıyor, hepsi zaman aşımı. Happ birkaç tane birden ölçüyor.
- Sonraki ölçüm: `--par` modu eklendi (ortak Xray, gstatic, aynı anda 33 / 8 / 4) → programdaki paralellik sayısı buna göre seçilecek.


**9. Termux testi için dosya taşıma denemeleri**
- Termux'ta github.com / raw.githubusercontent.com açılmadı (VPN kapalı da, Happ açık da: «Could not resolve / connect»).
- Ön VPS 45.92.160.234'te geçici `python3 -m http.server 8099` (`/root/tmt`): Termux'tan erişiliyor ama hız ~33 KB/s,
  15 MB x.zip `curl -m 120` ile kesildi. Çözüm: xray gzip + 1 MB parçalar (`split`), Termux'ta parça parça `curl --retry`.
- Ön VPS'te `unzip` yok → `python3 -c "import zipfile..."`.
- Kullanıcı isteği: VPS komutlarında hangi IP'ye yazılacağı mutlaka yazılsın (CLAUDE.md'ye eklendi).


**8. Kullanıcı: 1.47.76'da Premium artık hemen «n/a» veriyor; Happ aynı kodlarda ms gösteriyor** (Happ ayarı: via Proxy GET,
KeepAlive, timeout ~7 sn, URL `http://api.browser.yandex.ru/generate_204`). Yani 1.47.76 düzeltmesi işe yaramadı.
- Kontrol: botun Premium işleme zinciri (`hunt_parse` → `app_brand_names`) gerçek Premium dosyasıyla çalıştırıldı:
  33 kodun 33'ü orijinaliyle birebir aynı (sadece ad değişiyor). Bot kodları bozmuyor → sorun telefondaki ölçümde.
- Körlemesine değişiklik yerine ölçüm: `tools/tm_ping_test.py` yazıldı (Termux, VPN kapalı). Programın yöntemini birebir
  taklit eder (tek Xray, kod × adres başına dokodemo-door portu, aynı bağlantıda 2 GET) ve 5 test adresini yan yana
  dener (gstatic, yandex, cloudflare, connectivitycheck, google); `--tek` her kodu ayrı Xray ile de dener.
  Çıktı `tm_ping_sonuc.txt`. Burada mekanik olarak denendi (ayar OK, tablo çıkıyor; dış ağ kapalı olduğu için hepsi x).
- Bekleyen: kullanıcının Termux sonucu → hangi adres / yöntem çalışıyorsa program ona göre değiştirilecek
  (Free ve Premium ayrı ölçüm, test adresi seçimi).


**1. Soru: Free kodlar Drive'dan mı geliyor, ön VPS'ten mi?** (kod incelendi, değişiklik yok)
- Telefon listeyi (Free + Premium birlikte, tek dosya) önce ön VPS'ten alır: `http://45.92.160.234:8090` → `n/sub`
  (`Sub.kt` → `refresh` → `fromVps`). VPS cevap vermezse ya da oradaki liste 3 saatten eskiyse Google Drive'dan alır.
  İkisi de olmazsa telefondaki şifreli önbellek, o da yoksa `SEEDS` (baza 23.95.197.251, 81.26.177.63).
- Bot aynı içeriği iki yere yazar: ön VPS / relay `n/sub` (`subbot.py` ~2990, her değişiklikte ya da 30 dk'da bir) ve Drive (`sync_file`).
- Premium kodlar `#tvpk`/`#tvpb` şifreli zarfının içinde, aynı dosyada. Premium için ayrı bir Drive isteği YOK.
- Admin ekranındaki «🔎 kod awy», «👑 Drive …1QzrBNF1IA» yazıları telefonun listeyi nereden indirdiğini değil,
  botun o kodu nereden bulduğunu gösterir (`subbot.py` `RUN["hp_src"]` → `hsrc`, sadece sahibine gider; `app.js` 947).
  - «👑 Drive …»: botta eklenen «👑 Premium aboneliği» linki bir Google Drive dosyası (bot `fetch_codes` ile indirir).
  - «🔎 kod awy»: bot kod avında bulup test ettiği kodlar (Telegram kanalları + GitHub).

**2. Kanal kodlarının etiketi «tm» oldu** (commit `70dcc80`)
- `subbot.py`: kanal kodlarının kaynak etiketi «📡 @grand_servers» gibi kanal adı yerine sadece «tm».
- «🔎 kod awy», «✍️ elle», «👑 …», «🔗 …» etiketleri değişmedi. Sadece admin panelinde görünür; APK gerekmez, bot dosyası yeter.
- Kontrol: `python3 -m py_compile subbot.py` geçti. Bot testi çalıştırılmadı.

**3. Kullanıcının gönderdiği `subbot_30.py`**
- Depodaki `subbot.py` (değişiklik öncesi) ile satır satır aynı (14850 satır). Yani sunucudaki bot = depodaki sürüm.

**4. Premium abonelik dosyası incelendi** (kullanıcının verdiği Drive linki, sadece okundu)
- İçerik: base64, üçüncü taraf bir aboneliğin kopyası (profil «frost – Slmdr7vip», `#fallback-url` togrulbeg.online).
- 35 kod: 8 VLESS (172.67.222.21, 82.119.199.39), 17 hysteria2 (159.173.150.81, 159.173.147.214, 2.56.174.162, 136.234.178.133),
  10 Shadowsocks. Ekranda ms çıkmayan Premium sunucular (Şwesiýa, Britaniýa, Latwiýa, Polşa…) hysteria2 olanlar.
- Program hysteria2'yi destekliyor (`Cfg.kt` 39); Premium'da «…» görünmesinin sebebi henüz bulunmadı — kullanıcıya soruldu.

**5. Kullanıcı: «Free kodlar ön VPS'e yazılıp oradan abonelik olarak veriliyor; Premium da Drive'dan alınıp ön VPS'e taşınsın»** (kod incelendi, değişiklik yok)
- Kontrol: Premium kodlar zaten aynı yoldan gidiyor. `subbot.py` ~2955–2990: `pcodes` (Premium) → `app_prem_env` (#tvpv/#tvpk/#tvpb)
  → `inner` → `app_y_line` (#tvy) → `meta` → `fs_write(..., "n/sub", ...)` = ön VPS / relay. Free kodlar (`fcodes`) aynı #tvy satırında.
- Ön VPS'te ayrı bir «abonelik URL'si» yok (`relay.py`, `apk_srv.py` içinde `/sub` yok); telefon relay'den `n/sub` belgesini okur.
- Drive'ın Premium'daki tek rolü: botun Premium kodlarını okuduğu kaynak (Free için kaynak Telegram kanalları / kod avı ne ise o).
- Kullanıcıya kanıtla açıklandı; APK 1.47.75 linki verildi (kullanıcı «son sürüm 1.47.45» yazdı — muhtemelen 1.47.75, soruldu).

**6. Kullanıcının asıl sorunu netleşti: Premium'da ms geç geliyor** (Free 10–15 sn'de ms veriyor, Premium «…» kalıp sonra geliyor)
- «…» = `pings` içinde değer YOK (n/a bile değil; `main.dc.html` 2484: `m == null ? (testing ? '…' : '—')`).
- 1.47.75 akışı (`State.measureAll`): grup 0 (Premium + PUBG) ortak tek Xray ile (`Pinger.run`), sonra grup 1 (Free),
  EN SONDA ms alamayanlar eski yöntemle (`retry`: her sunucu ayrı Xray, 8 iş parçacığı). Premium ilk turda sonuç
  yazmazsa ms'i Free'den sonra geliyordu.
- Premium'un hiç sonuç yazmaması en çok ortak Xray'in o grupta açılamamasıyla açıklanıyor (`Pinger.run` catch →
  boş sonuç → `pingAll` bütün grubu yavaş eski yönteme atıyor; kodda 1.47.72 notu: «bir kod ýaramaz bolsa hemmesi»).
- Test denemesi: Linux'ta programdakiyle aynı xray-core (`v1.260327.1-0.20261109052709-676eaf66f8f0`) derlendi,
  Premium dosyasındaki 33 kodla `Pinger.config` benzeri ayar `xray run -test` → «Configuration OK». Gerçek ölçüm
  bu container'dan yapılamadı (dış TLS araya giriliyor: «certificate signed by unknown authority»). Yani kesin kök neden
  telefonda doğrulanmadı; PUBG kodları (grup 0'da) elde yoktu.

**7. Düzeltme — APK 1.47.76** (versionCode 179)
- `Svc.kt` `measureAll`: grup 0'ın (Premium + PUBG) yeniden ölçümü (`retry`) hemen kendi turundan sonra, Free'den ÖNCE;
  16 iş parçacığıyla (`retry(..., threads = 16)`). Free'nin yeniden ölçümü eskisi gibi en sonda.
- `Pinger.kt` `run`: Xray açılamazsa (`startLoop` hatası, `started == false`) liste ikiye bölünüp iki parça paralel tekrar
  denenir (özyinelemeli). Böylece tek bozuk kod bütün grubu yavaş yönteme atmaz; sadece bozuk kod `retry`'a kalır.
  `LinkageError` (native kütüphane yok — birim testleri) bölünmez.
- Testler: `testReleaseUnitTest` 76 test, 0 hata. İmza sertifikası SHA-256 `38:D5:32:…:AE:26` (doğru).
- APK: `apk` dalı `cb42a4f`, `TurkmenVPN-1.47.76.apk`, SHA-256 `f7e10a9b2e9a20072cc171d5e8304d7321f581fe3c16f86a67f97d15e4ea7532`;
  iki link (github.com/raw ve raw.githubusercontent.com) indirilip aynı hash doğrulandı.
- `subbot.py` `APP_AI_RULES`: 1.47.76 satırı eklendi (Premium ms önce ve hızlı ölçülür).
- Derleme notu: `tools/android_ortam.sh` ~5 dk sürdü; gradle ilk derlemede CMake 3.22.1'i kendisi kurdu.
- Bekleyen: kullanıcı cihazda doğrulamadı. Hâlâ geç gelirse: admin ekranında «…» durumunda sebep (`why`) görünmüyor —
  sonraki adım sebebin «…» iken de gösterilmesi olabilir.

