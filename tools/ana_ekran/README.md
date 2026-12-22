# Dünyalı ana ekran örnekleri (22.12.2026)

Beş örneğin kaynağı: 1 Gün doğumu, 2 Ateşten doğan, 3 Uzaydan, 4 Kıvılcım, 5 Cam küre. Çalışan sayfa ve hazır resimler (`i/`, `f/`) özel artifact'ta: «Dünyalı ana ekran».
**Seçilen ve onaylanan: 2 Ateşten doğan** (günlük 159; kullanıcı 22.12.2026: «şimdi güzel, bunu kaydet, testte de kullanacağız») — test APK'sı bununla yapılır, tasarım değiştirilmez. Resimleri `i2/` (gece / gündüz / akşam fotoğrafları uygulamadaki `img/bg3_*.jpg` ile aynı). Dünya'nın yarıçapı sabit 150 birim (yüksekliğe bağlı değil), segment + PUBG bağlanma düğmesinin üstünde (`.d2 .rowx`).
Örnek sayfası artık sadece bunu gösterir; beşli sayfa commit `ede68a3`'te. Deneme: `test/w6.js` (genişlikler, tam ekranda Dünya oranı), `test/off.js` (kapanma).

Önceki üç örnek (Kadran, Gülýaka, Dünýä) commit `ef4df7d`'de.

- `src/scr.js` + `src/scr.css`: ekranlar. `D[n]()` işaretleme, `INIT[n](s)` hareket; genişlik 390, yükseklik `--H`; `fit()` ufku (`_hz`) ve yılbaşı kaymasını (`--ns`) hesaplar.
  `src/run.js`: durumlar (`G`: st, pl, ph, lang, pg, g, ny, tip), `set()`, `power()`, bağlanınca 15 sn'lik kart. `src/data.js`: küre yolları, şehirler, noktalar. `src/mask.css`: gömülü maskeler
  (`file://`'da dosyadan maske ve WebGL dokusu açılmıyor → data: adresi şart; APK'da da böyle yapılacak). `src/page.*`: örnek sayfası.
- `build.py` → `page/index.html` (yayın) ve `page/_lab.html` (`?d=1&st=on&pl=f&ph=n&l=ru&h=693&ny=1&still=1`).
- `test/`: `geo.js` 1200 hâlde taşma / çakışma, `w5.js` sayfa genişlikleri + tam ekran, `perf5.js` işlemci (kapalı / bağlanırken / bağlı), `rest.js` durunca işlemci,
  `film.js` gerçek basışla kareler, `shot.js` kontak kopya, `q3.js` Uzaydan yakınlaştırması, `gk.js` Cam küre yedek resmi.
- `py/`: resimlerin hesabı (numpy + Pillow): `disc.py` + `comp.py` küre ve bölge resimleri, `geo5.py` + `data5.py` sınırlar ve nokta küre, `nyext.py` yılbaşı göğünün uzatılması, `misc.py` maskeler.
  Ufuk profili `hz_*.npy`: commit `ef4df7d` → `3d/horizon.py`. Ham veri depoda yok: NASA GIBS (Blue Marble, Black Marble, VIIRS bulut), Natural Earth 50m.
- Eklenen boyut (KB): 1 → 418, 2 → 430, 3 → 853, 4 → 95, 5 → 125.
