# 1.49.0: elde aýlanýan Dünýä (assets/ui/globe.js) üçin ekwidistant doku — baş ekrandaky bd.webp (disc.py, kamera B) bilen şol reňk, bulut we arassalanan ýerler;
# ýagtylyk, hawa we gyra şeýderde hasaplanýar. Ulanylyşy (disc.py-niň iş bukjasynda, ../tex we ../r bar ýerde): python3 globe_tex.py <çykyş.webp> [hil]
import sys, numpy as np
from PIL import Image, ImageFilter
from disc import Tex, samp, lin, srgb
W, H = 2048, 1024; CL = [(39.5, 59, 12, .10), (50, 14, 13, .35), (41, 36, 10, .45)]
T = Tex(['cloud']); d = Image.open('../tex/day.png').convert('RGB').resize((W*2, H*2), Image.LANCZOS); day = np.asarray(d, dtype=np.float32)
n = int(H*2*.095); s = np.asarray(d.crop((0, 0, W*2, n)).resize((48, n//6), Image.BOX).resize((W*2, n), Image.BICUBIC), dtype=np.float32); a = np.clip((n-np.arange(n))/(n*.35), 0, 1)[:, None, None]; day = day.copy(); day[:n] = day[:n]*(1-a)+s*a   # demirgazyk polýus: çeşmäniň kwadratlary görünmesin
lon, lat = np.meshgrid(((np.arange(W*2)+.5)/(W*2)-.5)*2*np.pi, (.5-(np.arange(H*2)+.5)/(H*2))*np.pi); lon = lon.astype(np.float32); lat = lat.astype(np.float32)
C = lin(day/255); w = np.clip((samp(T.water, lat, lon)[..., 0]-.35)/.3, 0, 1)[..., None]; g = C.mean(-1, keepdims=True)
land = np.clip(g+(C-g)*1.02, 0, 1)*np.array([1.10, 1.08, 1.05]); sea = C*np.array([.42, .80, 1.10])+np.array([.0005, .006, .022]); col = land*(1-w)+sea*w
# bulut suratynda boş ýerler bar (günorta we demirgazyk çeti, 180° töweregi) — göni kesik görünmez ýaly: iki tarapdan aýna bilen doldurylýar, polýuslara tarap söndürilýär
c = np.asarray(Image.open('../r/cl_2024-05-29.png').resize((2048, 1024), Image.BILINEAR), dtype=np.float32)/255
B = lambda a, s: np.asarray(Image.fromarray((np.clip(np.pad(a, ((0, 0), (300, 300)), 'edge'), 0, 1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), dtype=np.float32)[:, 300:-300]/255
bad = np.asarray(Image.fromarray(((c < .012)*255).astype(np.uint8)).filter(ImageFilter.BoxBlur(9)), dtype=np.float32)/255 > .97
bad = np.asarray(Image.fromarray((bad*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(23)), dtype=np.float32)/255
cc = T.cloud[..., 0]; H0, W0 = cc.shape; up = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).resize((W0, H0), Image.BICUBIC), dtype=np.float32)/255
Lm = np.zeros_like(bad); Lm[:, :230] = 1; mL = up(np.clip(B(bad*Lm, 16)*2, 0, 1)); F = np.roll(cc, int(W0*.42), 1); sR = np.clip((np.arange(W0)/W0-.955)/.045, 0, 1); sR = (sR*sR*(3-2*sR))[None]; mm = np.maximum(mL, sR); cc = cc*(1-mm)+F*mm   # çep boşluk — şol giňligiň başga uzaklygy; sag gyra hem oňa ýuwaş geçýär (180°-de tikin görünmesin)
yy = np.arange(H0); lo = int(H0*.765); g0 = np.clip((yy/H0-.755)/.03, 0, 1)[:, None]; alt = np.roll(cc[np.clip(np.where(yy > lo, 2*lo-yy, yy), 0, H0-1)], int(W0*.37), 1)   # günorta: aýna + süýşürme
cc = cc*(1-g0)+alt*g0; pole = np.clip((1-np.abs(yy/H0-.5)*2-.10)/.16, 0, 1); pole = np.where(yy < H0/2, 1, pole)[:, None]; T.cloud = (cc*pole)[..., None]
k = samp(T.cloud, lat, lon)[..., 0]; ks = samp(T.cloud, np.clip(lat-.010, -1.55, 1.55), lon+.010)[..., 0]; f = np.ones_like(k)
for la, lo, rad, mn in CL:
    a = np.arccos(np.clip(np.sin(lat)*np.sin(np.radians(la))+np.cos(lat)*np.cos(np.radians(la))*np.cos(lon-np.radians(lo)), -1, 1)); t = np.clip((np.degrees(a)-rad*.55)/(rad*.9), 0, 1); f = np.minimum(f, mn+(1-mn)*t*t*(3-2*t))
k = np.clip(k*f, 0, 1); ks = ks*f; col = col*(1-.42*np.clip(ks-k, 0, 1))[..., None]
col = col*(1-k*.94)[..., None]+np.array([1, 1, 1.02])*(k*.94*.98/2.15)[..., None]   # bulut: şeýder hemme zady lit*2.15-e köpeldýär
# demirgazyk polýusda çeşmede buz ýok (gök, çyzyk-çyzyk tegmil bolýardy) — buz örtügi: tekizlikde alnan bulut nagşy bilen
r = (90-np.degrees(lat))/16; X = r*np.cos(lon); Y = r*np.sin(lon); cw = T.cloud[..., 0]; Hc, Wc = cw.shape
nz = lambda s, ox, oy: cw[np.clip(((oy+Y*s)*Hc).astype(np.int32), 0, Hc-1), np.clip(((ox+X*s)*Wc).astype(np.int32), 0, Wc-1)]
n1 = nz(.055, .20, .70); n2 = nz(.12, .56, .66); t = np.clip((1.18-r-(.5-n1)*.55)/.42, 0, 1); a = (t*t*(3-2*t))[..., None]; ice = np.array([.40, .455, .50])*(.80+.16*n1+.10*n2)[..., None]
col = np.where((r < 1.6)[..., None], col*(1-a)+ice*a, col)
o = Image.fromarray((np.clip(srgb(np.clip(col, 0, 1)), 0, 1)*255+.5).astype(np.uint8)).resize((W, H), Image.LANCZOS)
o.save(sys.argv[1], quality=int(sys.argv[2]) if len(sys.argv) > 2 else 72, method=6)
