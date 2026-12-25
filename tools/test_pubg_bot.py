# Bot synagy (23.12.2026): PUBG serwerleri — oýun UDP barlagy (hakyky Xray, ýerli STUN / HTTP), saýlaw, atlar, app_sync uçdan-uja, /pubgms.
# Ulanylyşy: python3 tools/test_pubg_bot.py <iş bukjasy> [xray faýly]   (bukja pozulyp täzeden döredilýär; internet gerek däl; xray ýok bolsa birinji bölüm geçilýär)
import os, sys, time, importlib.util, shutil, base64, asyncio, re, json, socket, threading, subprocess, http.server
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W); XR = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else ""
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k", **({"XRAY_BIN": XR} if XR else {}))
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk", HUNT_FILE="hunt.json", HUNT_BAD_FILE="hb.txt", GEO_FILE="geo.json").items(): setattr(sb, k, W + "/" + v)
res = [0, 0]; now = time.time()
def check(n, c, x=""): res[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n + (f"  [{x}]" if x != "" else ""))
def ss(host, port, pw="p" * 16, name="x"): return "ss://" + base64.urlsafe_b64encode(f"chacha20-ietf-poly1305:{pw}".encode()).decode().rstrip("=") + f"@{host}:{port}#{name}"

if XR:
    print("— oýun UDP barlagy (hakyky Xray) —")
    LOSS = [0]; STOP = [False]
    def udp_srv(port, fn):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("127.0.0.1", port))
        def run():
            k = 0
            while True:
                d, a = s.recvfrom(2048); k += 1; r = fn(d, k)
                if r: s.sendto(r, a)
        threading.Thread(target=run, daemon=True).start()
    st = lambda d, k: None if STOP[0] or LOSS[0] and k % LOSS[0] == 0 else b"\x01\x01\x00\x00" + d[4:20]
    udp_srv(41001, st); udp_srv(41002, st); udp_srv(41053, lambda d, k: d[:2] + b"\x81\x80" + d[4:6] + b"\x00\x00" * 3 + d[12:])
    class H(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"; delay = 0
        def do_GET(self): time.sleep(self.delay); self.send_response(200); self.send_header("Content-Length", "2"); self.end_headers(); self.wfile.write(b"ok")
        def log_message(self, *a): pass
    for p, d in ((41080, 0.0), (41081, 0.06)):
        threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", p), type("H2", (H,), {"delay": d})).serve_forever, daemon=True).start()
    sb.PG_STUN = (("127.0.0.1", 41001), ("127.0.0.1", 41002)); sb.PG_NEAR, sb.PG_EU = "http://127.0.0.1:41080/g", "http://127.0.0.1:41081/ping"; sb.PG_WAIT = 1.0
    ssin = lambda port, tag: {"tag": tag, "listen": "127.0.0.1", "port": port, "protocol": "shadowsocks", "settings": {"method": "chacha20-ietf-poly1305", "password": "p" * 16, "network": "tcp,udp"}}
    json.dump({"log": {"loglevel": "none"}, "inbounds": [ssin(42001, "good"), ssin(42002, "cf")],
               "outbounds": [{"tag": "d", "protocol": "freedom", "settings": {"finalRules": [{"action": "allow"}]}}, {"tag": "dns", "protocol": "freedom", "settings": {"redirect": "127.0.0.1:41053", "finalRules": [{"action": "allow"}]}}, {"tag": "b", "protocol": "blackhole"}],
               "routing": {"rules": [{"type": "field", "inboundTag": ["cf"], "network": "udp", "port": "53", "outboundTag": "dns"}, {"type": "field", "inboundTag": ["cf"], "network": "udp", "outboundTag": "b"}]}}, open(W + "/srv.json", "w"))
    pr = subprocess.Popen([XR, "run", "-c", W + "/srv.json"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5)
    try:
        g, cf, dead = ss("127.0.0.1", 42001), ss("127.0.0.1", 42002), ss("127.0.0.1", 42009)
        T = lambda: (lambda r: [r.get(c) for c in (g, cf, dead)])(sb.hunt_test([g, cf, dead], threads=5, batch=10, port0=24500, timeout=3, udp="game"))
        r = T(); print("  ", r)
        check("oýun UDP-sini geçirýän serwer — 1, ýitgi ýok", r[0] and r[0][0] == 1 and r[0][1] == 0, r[0])
        check("serwer → Frankfurt goşmaçasy ölçelýär (~60 ms)", r[0] and r[0][3] is not None and 45 <= r[0][3] <= 95, r[0] and r[0][3])
        check("diňe DNS geçirýän serwer (Cloudflare Worker ýaly) — 0, DNS barlagy bolsa «bolýar» diýýär", r[1] and r[1][0] == 0 and r[1][4] == 1, r[1])
        check("ýetip bolmaýan serwer — «belli däl» (-1), «geçmeýär» däl", r[2] and r[2][0] == -1, r[2])
        LOSS[0] = 4; r = T(); check("paket ýitgisi görünýär, ýöne az ýitgi serweri aýyrmaýar", r[0] and r[0][0] == 1 and 10 <= r[0][1] <= 45, r[0]); LOSS[0] = 0
        check("STUN diri — göni barlag", sb.stun_direct()); sb.RUN["pg_cand"] = {"127.0.0.1:42001": g, "127.0.0.1:42002": cf, "127.0.0.1:42009": dead}
        n = sb.app_pg_check(); a = sb.app_cfg(sb.load_db()); check("app_pg_check: netijeler bazada", n == (3, 1) and [a["pg"][h][0] for h in sb.RUN["pg_cand"]] == [1, 0, -1], n)
        check("6 sagat geçmese täzeden barlanmaýar", sb.app_pg_check()[0] == 0)
        STOP[0] = True; sb.app_mut(lambda x: [v.__setitem__(4, int(now) - 7 * 3600) for v in x["pg"].values()]); sb.RUN.pop("pg_tell", None); sb.app_pg_check(); a2 = sb.app_cfg(sb.load_db())
        check("STUN ýerleri öçse — hiç bir kod «geçmeýär» bolmaýar, eýesine habar", a2["pg"]["127.0.0.1:42001"][0] == 1 and sb.RUN.get("pg_tell") and sb.RUN["pg_run"]["broken"], a2["pg"]["127.0.0.1:42001"])
    finally: pr.terminate(); pr.wait(5)
    for k in ("pg_cand", "pg_run", "pg_tell", "pg_told"): sb.RUN.pop(k, None)
    sb.app_mut(lambda x: x.pop("pg", None))

print("— saýlaw we atlar (app_sync uçdan-uja) —")
FID = "F" * 33; out = {}
sb.fs_write = lambda proj, path, enc, *a, **k: out.__setitem__(path, enc); sb.new_service = lambda: object(); sb.sync_file = lambda *a, **k: True; sb.app_tg_refresh = lambda *a, **k: None
sb.app_quota_check = lambda: None; sb.app_news_fs = lambda *a: None; sb.geo_lookup = lambda hs: {h: ("ru" if h.startswith("5.8.") else "de" if h.startswith("5.9.") else "nl") for h in hs}; sb.vlog = lambda *a: None
VL = lambda hp, q, name="x", i=1: f"vless://11111111-1111-4111-8111-{i:012d}@{hp}?{q}#{name}"
REAL = f"type=tcp&security=reality&sni=www.example.com&fp=chrome&pbk={'A' * 43}&sid=0123abcd&flow=xtls-rprx-vision"; WS = "type=ws&security=tls&sni=a.workers.dev&host=a.workers.dev&path=%2F"
q = lambda t: sb.urllib.parse.quote(t)
hunt = {}   # kod awy: 30 reality (de), 20 worker, 10 ss, 2 Russiýa
for i in range(30): hunt[f"5.9.0.{i + 1}:443"] = VL(f"5.9.0.{i + 1}:443", REAL, i=i)
for i in range(20): hunt[f"6.1.0.{i + 1}:443"] = VL(f"6.1.0.{i + 1}:443", WS, i=100 + i)
for i in range(10): hunt[f"5.9.1.{i + 1}:8388"] = ss(f"5.9.1.{i + 1}", 8388)
for i in range(2): hunt[f"5.8.0.{i + 1}:443"] = VL(f"5.8.0.{i + 1}:443", REAL, i=200 + i)
S = sb.hunt_st(); S["pool"] = {h: {"c": c, "g": 3, "d": ["a", "b"], "ta": int(now), "tl": int(now), "tm": 100 + k, "ts": int(now), "ok": int(now)} for k, (h, c) in enumerate(hunt.items())}
prem = [VL(f"7.7.0.{i}:443", REAL, q("🇩🇪 Germany " + str(i)), 300 + i) for i in range(1, 19)] + [ss("7.7.1.1", 443, name=q("🇹🇷 Turkey PUBG gaming")), ss("7.7.1.2", 443, name=q("🇫🇷 France PUBG")), VL("7.7.1.3:443", REAL, q("🇷🇺 Russia"), 330)]
sb.fetch_codes = lambda u: list(prem); PH = {sb.app_x_hp(c) for c in prem}; allh = list(hunt) + sorted(PH)
chan = VL("8.8.4.4:443", REAL, q("🇳🇱 ch"), 400)
def pgs(x):
    x["pg"] = {h: [0 if h.startswith("6.1.") else 1, 0, 5, 20, int(now)] for h in allh + ["8.8.4.4:443"]}; x["pg"]["7.7.1.2:443"][0] = 0
sb.app_mut(lambda x: (x.update({"fid": FID, "fs_ok": True, "fs_proj": "x", "upd_link": {"ver": "1.49.0", "url": "http://x/y.apk"}, "psubs": ["http://prem"], "subs": [],
    "hp_ms": {h: [100 + k % 60, int(now), int(now), 0, []] for k, h in enumerate(allh + ["8.8.4.4:443"])}, "xcodes": {"k1": {"c": chan, "src": "tg", "ch": "happvpn", "ts": int(now), "seen": int(now), "ok": int(now), "bad": 0, "ms": 90}},
    "ru_cc": {"5.8.0.1:443": ["RU", int(now)], "5.8.0.2:443": ["NL", int(now)]}}), pgs(x)))
A = lambda f: sb.app_mut(f); FIN = {}; bn = sb.app_brand_names
def bn2(cs): r = bn(cs); FIN["c"] = r; return r
sb.app_brand_names = bn2
def sync(): sb.app_sync(True); return {sb.app_x_hp(c): sb.orig_name(c) for c in FIN["c"]}
game = lambda nm: "🎮" in nm or "🇺🇿" in nm or "🇰🇿" in nm or bool(re.search("pubg|gaming|game", nm, re.I))   # telefon hut şeýle tanaýar (Sub.kt)
A(lambda x: x.__setitem__("pubg_old", True)); L0 = sync(); f0 = set(sb.RUN["free_hps"]); g0 = [h for h, n in L0.items() if game(n)]
old_f, old_p = [h for h in g0 if h in f0], [h for h in g0 if h in PH]
A(lambda x: x.pop("pubg_old")); L = sync(); fr = set(sb.RUN["free_hps"]); sv0 = sb.RUN["sub_dig"]; gf = [h for h in L if h in fr and game(L[h])]; gp = [h for h in L if h in PH and game(L[h])]
print(f"   öňki düzgün: mugt {len(old_f)} · Premium {len(old_p)}   →   täze: mugt {len(gf)} · Premium {len(gp)}")
check("Free-de PUBG köpeldi", len(gf) == sb.PG_FREE and len(gf) > len(old_f), len(gf)); check("Premium-da hem köpeldi", len(gp) >= 6 and len(gp) > len(old_p), len(gp))
check("Worker (UDP geçirmeýän) kod PUBG-da ýok, ýöne adaty mugt sanawda galdy", not any(h.startswith("6.1.") for h in gf) and sum(h.startswith("6.1.") for h in fr) == 20)
check("Premium kody mugta düşmedi, mugt kod Premium-a", not fr & PH and all(h in fr or h in PH for h in L))
check("atlarda hakyky baýdak (🇷🇺 diňe hakyky Russiýa) — «Awtomatik» ulanyp bilýär", all("🇷🇺" not in L[h] for h in gf if not h.startswith("5.8.")) and L["5.8.0.1:443"].startswith("🇷🇺") and all(re.match("[\U0001F1E6-\U0001F1FF]{2}", L[h]) for h in gf + gp), L[gf[0]])
check("Russiýa: çykyşy subut edilen — PUBG-da; subut edilmedik — ýok", "5.8.0.1:443" in gf and "5.8.0.2:443" not in gf)
check("Premium: Russiýa vless hem PUBG-da, UDP-siz «PUBG» atly kod — adaty serwer boldy", "7.7.1.3:443" in gp and "7.7.1.2:443" in L and "7.7.1.2:443" not in gp, L.get("7.7.1.2:443"))
check("adaty Premium serwerleriň köpüsi ýerinde", sum(1 for h in L if h in PH and not game(L[h])) >= 12)
check("«tm» diňe mugtda", not any("· tm" in L[h] for h in PH) and all("· tm ·" in L[h] for h in gf))
check("sanaw belgisi (sv) ulgamy bozulmady", sync() is not None and sb.RUN["sub_dig"] == sv0)
sel0 = dict(sb.RUN["pg_sel"]); check("saýlaw bazada saklanýar", sb.app_cfg(sb.load_db()).get("pg_sel") == sel0)
A(lambda x: [x["hp_ms"].__setitem__(h, [130 + (k * 37) % 60, int(now), int(now), 0, []]) for k, h in enumerate(allh)]); sync(); check("ms owunjak üýtgese saýlaw üýtgemeýär (oýnuň ortasynda serwer çalyşmasyn)", set(sb.RUN["pg_sel"]) == set(sel0))
b = next(h for h in gf if h.startswith("5.9.0.")); A(lambda x: x.setdefault("pu", {}).__setitem__(b, {"ok": 0, "bf": {"a1": int(now), "a2": int(now)}, "t": int(now)})); L2 = sync()
check("2 telefonda UDP geçmedi — PUBG-dan aýryldy, mugt sanawda galdy, ýerine başgasy", b in L2 and not game(L2[b]) and sum(1 for h in L2 if h in fr and game(L2[h])) >= len(gf))
w = "6.1.0.1:443"; A(lambda x: x["pu"].__setitem__(w, {"ok": int(now), "ms": 80, "bf": {}, "pl": 0, "t": int(now)})); check("Worker: telefonyň DNS barlagy geçse-de PUBG däl", not game(sync()[w]))
A(lambda x: x["pu"][w].__setitem__("pl", int(now))); check("Worker: hakyky oýunda UDP geçen bolsa — bolýar", sb.app_pg_state(sb.app_cfg(sb.load_db()), w, hunt[w]) == 1)
A(lambda x: x["pu"].pop(w)); A(lambda x: x.__setitem__("eu_raw", 100)); sb.RUN["pg_sel"] = {}; L3 = sync(); check("/pubgms 100: çäk aşanlar ýok (Russiýadan başga)", not [h for h in L3 if h in fr and game(L3[h]) and not h.startswith("5.8.")]); A(lambda x: x.pop("eu_raw")); sb.RUN["pg_sel"] = {}
A(lambda x: x.__setitem__("pubg_free_off", True)); L4 = sync(); check("/pubgfree kapat: mugtda PUBG ýok, Premium-da bar, kodlar ýitmedi", not [h for h in L4 if h in fr and game(L4[h])] and [h for h in L4 if h in PH and game(L4[h])] and sum(h.startswith("5.9.") for h in L4) == 40)
A(lambda x: x.pop("pubg_free_off")); A(lambda x: x.pop("pg")); sb.RUN["pg_sel"] = {}; A(lambda x: x.pop("pg_sel", None)); L5 = sync()
check("ilkinji gezek (entek barlag ýok): ýalňyş PUBG ýok, sanaw boş däl, Premium-yň öz PUBG kodlary ýerinde", len(L5) == len(L) and "7.7.1.1:443" in L5 and game(L5["7.7.1.1:443"]) and not [h for h in L5 if h.startswith("6.1.") and game(L5[h])], len(L5))
A(pgs); L = sync()
old = sb.app_pg_pick; sb.app_pg_pick = lambda *a, **k: 1 / 0; check("saýlaw ýalňyş berse — sanaw öňki düzgün bilen çykýar", len(sync()) >= 60); sb.app_pg_pick = old; sync()
A(lambda x: x["hp_eu"].update({"5.9.0.3:443": [[300, int(now), d] for d in "abc"]}) if x.get("hp_eu") else x.__setitem__("hp_eu", {"5.9.0.3:443": [[300, int(now), d] for d in "abc"]})); sb.RUN["pg_sel"] = {}
check("3 telefonyň Frankfurt ölçegi çaklamadan öňde (300 ms — PUBG däl)", not game(sync()["5.9.0.3:443"]) and sb.app_pg_ms(sb.app_cfg(sb.load_db()))["5.9.0.3:443"] == (300, True))

print("— telefonlaryň ms-i ýokary bolsa (Türkmen interneti haýal) —")
base = {h: v[0] for h, v in sb.app_cfg(sb.load_db())["hp_ms"].items()}; A(lambda x: (x.pop("hp_eu", None), x["pg"].__setitem__("7.7.1.2:443", [0, 100, 0, 20, int(now)])))
def scale(m, raw=None):
    A(lambda x: (x["hp_ms"].update({h: [int(b * m), int(now), int(now), 0, []] for h, b in base.items()}), x.__setitem__("eu_raw", raw) if raw else x.pop("eu_raw", None)))
    with sb.HUNT_SL: [v.__setitem__("tm", int(base[h] * m)) for h, v in S["pool"].items() if h in base]
    sb.RUN["pg_sel"] = {}; A(lambda x: x.pop("pg_sel", None)); L = sync(); return [h for h in L if h in fr and game(L[h])], [h for h in L if h in PH and game(L[h])]
for m in (1, 1.5, 2, 3, 5): f_, p_ = scale(m); print(f"   telefon ms ×{m} (ortanja {sorted(int(b * m) for b in base.values())[len(base) // 2]}): mugt {len(f_)} · Premium {len(p_)}")
f_, p_ = scale(2); check("çägiň aşagynda kod az bolsa hem PUBG boş däl (iň gowy, UDP-si subut edilen)", len(f_) == sb.PG_MIN and len(p_) >= 5, (len(f_), len(p_))); mx = max(sb.app_pg_ms(sb.app_cfg(sb.load_db()))[h][0] for h in f_); check("doldurylanlar 500 ms-den çalt", mx < sb.PG_SLOW, mx)
f_, p_ = scale(2, 240); check("eýesi çäk goýsa (/pubgms 240) — berk, doldurylmaýar", len(f_) <= 1, len(f_)); scale(1)

print("— oýun wagty: adamlaryň uzak oýnaýan serweri öňe (25.12.2026) —")
A(lambda x: (x.pop("plt", None), x.__setitem__("pu", {}), x.pop("pg_sel", None), pgs(x), [x["hp_ms"].__setitem__(h, [100 + k, int(now), int(now), 0, []]) for k, h in enumerate(sorted(hunt))])); sb.RUN["pg_sel"] = {}
cfg = lambda: sb.app_cfg(sb.load_db()); cs_ = [sb.set_name(c, "🇩🇪 Germany") for c in hunt.values()]; pick = lambda: sb.app_pg_pick(cfg(), cs_, set(), now); g1 = pick()["free"]; no = [h for h in hunt if h.startswith("5.9.0.") and h not in g1]
slow, quick = no[-1], next(h for h in g1 if h.startswith("5.9.0."))
P = lambda d, hp, s, c, **k: sb.app_play_report(d, dict({"hp": hp, "s": s, "c": c, "g": 1, "ms": 90, "i": 1798000000}, **k), now)
check("bozuk / daşary ýurt / oýnalmadyk uzak birikme sanalmaýar", not any([P("d1", "x", 60, 60), P("d1", slow, 600, 700, nt=1), P("d1", slow, 0, 4000, e=1, a=0), P("d1", slow, 0, 100), P("d1", slow, 0, 100, e=1, a=900)]) and not cfg().get("plt"))
P("aaaa1111", slow, 600, 650); P("aaaa1111", slow, 600, 1250); P("aaaa1111", slow, 300, 1560, e=1, a=1500); L_ = cfg()["plt"][slow]; check("bir birikme — bir setir (10 minutdan bir gelýän habarlar goşulýar)", len(L_) == 1 and L_[0][2] == 1500, L_)
check("ýalan san: birikme wagtyndan köp oýun bolmaýar", P("zz", no[0], 99999, 60) and cfg()["plt"][no[0]][0][2] == 60)
m1 = sb.app_play(cfg(), now)[slow]; check("bir oýunçy — entek «gowy» däl", m1[1] == 1 and not sb.app_play_good(m1) and sb.app_play_line(cfg(), [slow], now) == [], m1)
for d in ("bbbb2222", "cccc3333"): P(d, slow, 1700, 1800, e=1, a=1700)
check("3 oýunçy ~28 minut — gowy; hakyky oýun UDP-ni hem subut etdi", sb.app_play_good(sb.app_play(cfg(), now)[slow]) and sb.app_pg_state(cfg(), slow, hunt[slow], now) == 1, sb.app_play(cfg(), now)[slow])
g2 = pick()["free"]; check("uzak oýnalýan serwer PUBG sanawyna girdi (ms-i has uly bolsa-da)", slow not in g1 and slow in g2)
sb.RUN["pg_sel"] = {h: int(now) for h in g2}
for d in ("e1", "e2", "e3", "e4", "e5", "e6"): P(d + "xxxxxx", quick, 0, 60, e=1, a=0)
k_ = sb.app_play_k(sb.app_play(cfg(), now)[quick]); g3 = pick()["free"]; check("6 adam derrew taşlan serwer çykdy (2 sagat durmak düzgüni goramady)", quick in g2 and quick not in g3 and k_ > 1.25, (round(k_, 2), quick in g3))
P("ff", g3[1], 0, 60, e=1, a=0); check("bir adamyň taşlamagy bilen çykmaýar", g3[1] in pick()["free"])
L6 = sync(); inn = {}; pe = sb.app_prem_env
def pe2(cfg_, pc, y, extra=None, lock=None): inn["x"] = list(extra or []); return pe(cfg_, pc, y, extra, lock)
yl = sb.app_y_line
def yl2(cfg_, fv, fc, inner, y): inn["f"] = list(inner); return yl(cfg_, fv, fc, inner, y)
sb.app_prem_env, sb.app_y_line = pe2, yl2; hp_p = "7.7.1.3:443"
for d in ("p1", "p2", "p3"): P(d + "yyyyyy", hp_p, 1700, 1800, e=1, a=1700)
A(lambda x: x.__setitem__("min_ver", "1.47.92")); sync(); pf, px = [l for l in inn.get("f", []) if l.startswith("#tvpl")], [l for l in inn.get("x", []) if l.startswith("#tvpl")]
check("telefona: mugt #tvpl — şifrli böleginde, Premium-yňky diňe Premium zarpynda", pf == [f"#tvpl: {slow}"] and px == [f"#tvpl: {hp_p}"], (pf, px))
sb.app_prem_env, sb.app_y_line = pe, yl
A(lambda x: x["plt"].__setitem__("old:1", [[int(now) - 8 * 86400, "q", 1500, "1"]])); check("7 günden köne depder — ýok", "old:1" not in sb.app_play(cfg(), now)); A(lambda x: x["pg"].__setitem__("7.7.1.2:443", [0, 100, 0, 20, int(now)]))

print("— 1.50.4: ölçeg nokady jogap bermese gowy serwer düşmesin —")
hr = "7.9.9.1:443"; ps = lambda: sb.app_pu_state((cfg().get("pu") or {}).get(hr) or {}, now)
for d in ("aa11aa11", "bb22bb22", "cc33cc33"): sb.app_pu_report(d, {hr: -1}, "chk", "1.50.3")
check("1.50.0–1.50.3-iň «geçmeýär» habary sanalmaýar", ps() == 0)
for d in ("aa11aa11", "bb22bb22"): sb.app_pu_report(d, {hr: -1}, "chk", "1.49.6")
check("öňki DNS-UDP barlagy öňki ýaly sanalýar", ps() == -1)
sb.app_pu_report("dd44dd44", {hr: 90}, "play", "1.50.3")
for d in ("aa11aa11", "bb22bb22", "ee55ee55"): sb.app_pu_report(d, {hr: -1}, "chk", "1.49.6")
check("oýunda işlän serweri barlag düşürmeýär", ps() == 1)
time.sleep(1.1)
for d in ("aa11aa11", "bb22bb22"): sb.app_pu_report(d, {hr: -1}, "play", "1.50.4")
check("oýun wagtynda 2 telefonda geçmese — düşýär", sb.app_pu_state(cfg()["pu"][hr], time.time()) == -1)
T_ = lambda **k: sb.app_pgt("aa11aa11", dict({"hp": hr, "f": "🇷🇺", "g": 1, "q": "0011", "ms": 95, "s": 0}, **k), now)
check("pgt: dogry habar alynýar, bozuk — ýok", T_() and T_(f="<b>") and not T_(q="1") and not T_(hp="x") and not T_(ms="abc") and len(sb.RUN["pgt"]) == 2 and sb.RUN["pgt"][1][3] == "🌐")
print("— /pubgms —")
sent = []; C = type("C", (), {}); c = C(); c.args = []; c.bot = C()
async def sm(uid, t, **k): sent.append(t)
c.bot.send_message = sm; u = C(); u.effective_user = C(); u.effective_user.id = 111; sb.is_fo = lambda i: i == 111; sb.xray_bin = lambda: "/x"
sb.RUN["pg_run"] = {"at": now - 300, "n": 80, "ok": 40, "reach": 60, "broken": False}
def cmd(*a): c.args = list(a); asyncio.run(sb.cmd_pubgms(u, c)); return sent[-1]
t = cmd(); print(re.sub(r"<[^>]+>", "", t)[:1500]); check("tekst 4096-dan gysga, teg deň", len(t) < 4096 and t.count("<b>") == t.count("</b>") and t.count("<blockquote") == t.count("</blockquote>"), len(t))
check("/pubgms: haýsy nokat jogap berdi", "🇷🇺 Rusya: 1 ölçüm, ms çıkan 1" in t and "Nextcloud 1" in t)
check("/pubgms: oýun wagty görünýär", " dk (3 oyuncu)" in t); check("PUBG-dan çykarylan Premium kod görkezilýär", "çıkarılan: 1" in t and "7.7.1.2:443" in t); cmd("180"); check("/pubgms 180 — çäk ýazyldy", sb.app_pg_lim(sb.app_cfg(sb.load_db())) == 180)
t = cmd("eski"); check("/pubgms eski — öňki düzgün", sb.app_cfg(sb.load_db()).get("pubg_old") and "/pubgms yeni" in t); cmd("yeni"); check("/pubgms yeni — täze düzgün", not sb.app_cfg(sb.load_db()).get("pubg_old"))
print(f"\nJemi: {res[0]} ✅ / {res[1]} ❌"); os._exit(1 if res[1] else 0)
