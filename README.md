# Türkmen VPN

Android VPN programı (`android/`), Telegram botu (`subbot.py`), habar serweri ve APK sitesi (`relay/`), VPS betikleri (`tools/`).
Ayrıntılı devir notu: `docs/devir.md`. Kalıcı kurallar: `CLAUDE.md`.

**Depo herkese açık:** şifre, imza anahtarı, abonelik linki / API anahtarı, tam Drive dosya kimliği buraya yazılmaz.

---

## Çalışma günlüğü

Kullanıcının isteği: her oturumda yapılan her şey (küçük / gereksiz görünse bile) buraya ayrıntılı yazılır.
En yeni kayıt en üstte.

### 6 Aralık 2026 — oturum `claude/naber-zhgbq5`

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

**Açık soru (kullanıcıya soruldu):** «Premium kodları ön VPS'ten çekilsin» isteği tam olarak ne:
botun Premium kaynağını Drive dosyası yerine başka bir yerden mi alması, yoksa Premium'da ms çıkmaması mı?
