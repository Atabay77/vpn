# Programmanyň baş ekrany üçin ýurt nokatlary we serhetleri (kamera B: 30° d.g., 41° g.u., R=499.2, 1000×1000) → assets/ui/geo.js
# Ulanylyşy: pip install pycountry; python3 geo_app.py <countries-50m.json (world-atlas 2)> <assets/ui>
import json, math, re, sys, numpy as np, pycountry
T = json.load(open(sys.argv[1])); UI = sys.argv[2]; sc, tr = T['transform']['scale'], T['transform']['translate']; arcs = []
for a in T['arcs']:
    x = y = 0; o = []
    for d in a: x += d[0]; y += d[1]; o.append((x*sc[0]+tr[0], y*sc[1]+tr[1]))
    arcs.append(o)
def ring(r):
    o = []
    for i in r: a = arcs[i] if i >= 0 else arcs[~i][::-1]; o += a if not o else a[1:]
    return o
def simp(P, eps):
    if len(P) < 3: return P
    a, b = np.array(P[0]), np.array(P[-1]); Q = np.array(P); ab = b-a; L = np.hypot(*ab)
    d = np.abs(ab[0]*(Q-a)[:, 1]-ab[1]*(Q-a)[:, 0])/L if L > 1e-6 else np.hypot(*(Q-a).T); i = int(d.argmax())
    return simp(P[:i+1], eps)[:-1]+simp(P[i:], eps) if d[i] > eps else [P[0], P[-1]]
A0, O0, R = math.radians(30), math.radians(41), 499.2
def pj(lon, lat):
    l, p = math.radians(lon)-O0, math.radians(lat)
    return 500+R*math.cos(p)*math.sin(l), 500-R*(math.cos(A0)*math.sin(p)-math.sin(A0)*math.cos(p)*math.cos(l)), math.sin(A0)*math.sin(p)+math.cos(A0)*math.cos(p)*math.cos(l)
# onaylanan tasarymdaky nokatlar; galanlary app.js CO (paýtagtlar), onda-da ýok bolsa — iň uly bölegiň ortasy
LL = {'DE': (51.1, 10.4), 'NL': (52.2, 5.3), 'FI': (62.5, 26.0), 'FR': (46.7, 2.4), 'TR': (39.2, 34.0), 'PL': (52.1, 19.3), 'SE': (60.0, 15.6), 'TM': (39.2, 59.2)}
CO = {m[0]: (float(m[1]), float(m[2])) for m in re.findall(r"\b([A-Z]{2}): \[(-?[\d.]+), (-?[\d.]+), '", open(UI+'/app.js').read())}
out = {}; big = {}
for g in T['objects']['countries']['geometries']:
    try: k = pycountry.countries.get(numeric=str(g.get('id')).zfill(3)).alpha_2
    except Exception: continue
    ps = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]; rs = [ring(p[0]) for p in ps]
    rs.sort(key=lambda q: -abs(sum(q[i][0]*q[i+1][1]-q[i+1][0]*q[i][1] for i in range(len(q)-1)))*math.cos(math.radians(q[0][1])))
    la, lo = LL.get(k) or CO.get(k) or (float(np.mean([q[1] for q in rs[0]])), float(np.mean([q[0] for q in rs[0]])))
    x, y, z = pj(lo, la)
    if z < 0: n = math.hypot(x-500, y-500); x, y = 500+(x-500)/n*R*.985, 500+(y-500)/n*R*.985      # arka tarapda — gyrada
    d = ''
    if k not in ('US', 'CA', 'AQ'):
        for q in rs:
            q3 = [pj(*c) for c in q]
            if min(c[2] for c in q3) < .03: continue
            q = [c[:2] for c in q3]; xs, ys = zip(*q)
            if (max(xs)-min(xs))*(max(ys)-min(ys)) < (400 if k == 'RU' else 50): continue
            eps = 1.8 if k == 'RU' else .7; h = len(q)//2; s = simp(q[:h+1], eps)[:-1]+simp(q[h:], eps)
            if len(s) > 4: d += 'M'+'L'.join(f'{a:.0f} {b:.0f}' if k == 'RU' else f'{a:.1f} {b:.1f}' for a, b in s[:-1])+'Z'
    out[k] = [round(x, 1), round(y, 1)] + ([d] if d and (k in CO or k in LL or k in ('UZ', 'TJ', 'KG', 'PK', 'SA', 'IQ', 'IL', 'BY', 'PT', 'GR', 'HR', 'SK', 'CN', 'KR', 'TH', 'VN', 'MY')) else [])
js = '/* tools/ana_ekran/py/geo_app.py döredýär (Natural Earth 50m) — eliň bilen üýtgetme. ýurt: [x, y, serhet] */\nwindow.GEO=' + json.dumps(out, separators=(',', ':'), ensure_ascii=False) + ';\n'
open(UI+'/geo.js', 'w').write(js); print(len(js)//1024, 'KB', len(out), 'ýurt', {k: len(v[2]) for k, v in sorted(out.items(), key=lambda q: -len(q[1][2] if len(q[1]) > 2 else '')) if len(v) > 2})
print('TM', out['TM'][:2], 'DE', out['DE'][:2], 'TR', out['TR'][:2], 'CO-da bar, geo-da ýok:', [k for k in CO if k not in out])
