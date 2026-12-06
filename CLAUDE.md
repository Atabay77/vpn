# Çalışma notları (kullanıcının kalıcı istekleri)

## Dosya teslimi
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
- APK: bütün telefonlar için tek dosya (universal) ver, arm64'e ayırma.
- 5 MB'tan küçük dosyalar (subbot.py vb.) sohbete doğrudan dosya olarak gönderilir (bot «subbot» adlı dosyayı tanır).
- `subbot.py` her değişiklikte AYRICA GitHub linkiyle de verilir (kullanıcı isteği): commit + push'tan sonra
  `https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q/subbot.py` linkini curl ile indirip SHA-256'yı yerel dosyayla karşılaştır, sonra ver:
  1. Link (yukarıdaki)  2. Baza VPS'e (bot orada, `/root/subbot.py`, servis `subbot`) Termius komutu:
     `curl -fL -o /root/subbot.py.new https://raw.githubusercontent.com/Atabay77/vpn/claude/inceleme-aagn5q/subbot.py && python3 -m py_compile /root/subbot.py.new && cp /root/subbot.py /root/subbot.py.bak && mv /root/subbot.py.new /root/subbot.py && systemctl restart subbot`
- Programın abonelik linkindeki API anahtarı koda / depoya yazılmaz.

## AI goldaw (programmanyň «Admine ýaz» AI-sy) — kullanıcının kalıcı isteği
- Programda / botda / kampaniýada (sowgat, töleg tertibi, ýükleme salgysy, täze düwme…) her üýtgeşmede `subbot.py`-daky `APP_AI_RULES`-y
  hem şol bada täzele (ÝYGY SORAGLAR + FAKTLAR) we `subbot.py`-ny gönder — kullanıcı her gezek skrinşot bilen aýtmaly bolmasyn.
- Ýükleme salgysy: da.gd/tmvpn2 (turkmenvpn.ru ýapyldy — AI-da ýazylmaly däl). Goldawda töleg kabul edilmeýär (diňe Premium → satyjy).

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

## Türkmenistan'da VPN'siz açılan siteler
- Liste ve test yöntemi: `docs/tm_acik_siteler.md` (kullanıcının telefonundan test). Dosya / site / sunucu seçerken önce ona bak.
- Önemli: github.com ve raw.githubusercontent.com TM'de VPN'siz AÇILMIYOR; turkmenvpn.ru alan adı engelli. İndirme: VPS IP'si (http) ya da `da.gd/tmvpn2` → sites.google.com.
