# Ana ekran örnekleri (22.12.2026)

Üç örneğin (1 Kadran, 2 Gülýaka, 3 Dünýä) kaynağı. Çalışan sayfa ve bütün hazır resimler (`i/`, `f/`, `c/`) özel artifact'ta: «Üç yeni ana ekran».

- `src/scr.js` + `src/scr.css`: ekranların kendisi (390 px genişlik, yükseklik `--H`; `fit()` boya göre yerleştirir). `src/run.js`: durumlar. `src/page.*`: örnek sayfası.
- `build.py` → `page/index.html` ve deneme sayfaları. `shot.js` kontak kopya çeker, `geo.js` 162 hâlde taşma / çakışma arar.
- `3d/`: resimlerin çizimi. `bpy` 5.3.1 (Blender, CPU) ve numpy + Pillow ister; çıktı `r/` klasörüne gider.
  Kadran: `dialA.py {n|d|s|on} 720 96` → `polish.py n d s on` (altın çerçeve + cam parlaması). Halka `ring.py`, takı `brooch.py` + `lit.py`, küçük düğme `mini.py`,
  dünya `globe.py` + `geo.py` + `horizon.py` (NASA Blue / Black Marble, Natural Earth), sayfa için webp `export.py`.
- Arka plan fotoğrafları uygulamanınkiler (`bg3_*`), değiştirilmedi.
