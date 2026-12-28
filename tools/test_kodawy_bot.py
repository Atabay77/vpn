# Kod awy (23.12.2026): bir salgydan 3 kod, ikinji synanyşyk, 3 günlük gadagan, köp gaýtalanýan CDN hasaplary, vmess / trojan sanawy.
# Ulanylyşy: python3 tools/test_kodawy_bot.py <boş iş papkasy> [xray ýoly]   (xray berilse — hakyky Xray bilen hem)
import os, sys, json, time, shutil, base64, importlib.util, threading, subprocess, http.server
W = sys.argv[1]; XR = sys.argv[2] if len(sys.argv) > 2 else ""; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY")
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk", HUNT_FILE="hunt.json", HUNT_BAD_FILE="hb.txt").items(): setattr(sb, k, W + "/" + v)
res = [0, 0]
def check(n, c): res[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n)
vl = lambda ip, uid="u1", q="type=tcp&security=reality&sni=a.com&pbk=K&sid=1", nm="x", p=443: f"vless://{uid}@{ip}:{p}?{q}#{nm}"
A, B, C_, D, E = "8.8.8.1", "8.8.8.2", "8.8.8.3", "8.8.8.4", "8.8.8.5"
# 1) hunt_hps
h = sb.hunt_hps([vl(A), vl(A, nm="başga ady"), vl(A, "u2"), vl(A, "u3"), vl(A, "u4"), vl(B), "vmess://zzz", "trojan://p@8.8.8.9:443", vl("127.0.0.1")])
check("bir salgy: dürli 3 koda çenli, ady başga bolsa — şol bir kod", [len(x) for x in h.values()] == [3, 1] and list(h) == [A + ":443", B + ":443"])
ws = "type=ws&security=tls&sni=h.com&host=h.com&path=/p"
t = sb.hunt_thin([vl(f"104.16.0.{i}", q=ws) for i in range(1, 9)] + [vl(f"9.9.9.{i}") for i in range(1, 9)])
check("hunt_thin: CDN hasaby 3 salgy, Reality serwerleri hemmesi", sum("104.16" in c for c in t) == 3 and sum("9.9.9" in c for c in t) == 8)
# 2) aýlaw: bütin hunt_run (tor ýok)
sb.xray_bin = lambda: "x"; FILES, NET, CALLS = {}, set(), []
def ftest(codes, **k): CALLS.append(list(codes)); return {c: 100 for c in codes if c in NET}
_ht = sb.hunt_test; sb.hunt_test = ftest
sb.hunt_tg = lambda *a, **k: {"ok": False}; sb.hunt_gh_discover = lambda *a, **k: ([], [], []); sb.hunt_names = lambda: []; sb.hunt_tg_hy = lambda *a, **k: []
def ffetch(url, etag="", ua=""):
    b = FILES.get(url)
    if b is None: raise OSError("ýok")
    return 200, b, ""
sb.hunt_fetch = ffetch; U = sb.HUNT_AGG[0]; UL = "https://raw.githubusercontent.com/Leon406/SubCrawler/main/sub/share/vless"
check("16 çeşme, gaýtalanýan ýok", len(sb.HUNT_AGG) == 16 == len(set(sb.HUNT_AGG)) and UL in sb.HUNT_AGG and sb.HUNT_THIN <= set(sb.HUNT_AGG))
CLK = [time.time()]
class FT:
    def __getattr__(s, n): return getattr(time, n)
    def time(s): return CLK[0]
sb.time = FT()
vm = "vmess://" + base64.b64encode(json.dumps({"add": "8.8.4.4", "port": "443", "id": "i", "net": "ws", "tls": "tls"}).encode()).decode()
FILES[U] = "\n".join([vl(A), vl(A, "u2"), vl(A, "u3"), vl(B), vl(C_), vl(C_, "u9"), vm, "trojan://pp@8.8.4.5:443?sni=q.com#t"]); NET |= {vl(A, "u3"), vl(B), vm}
st = sb.hunt_run(); S = sb.hunt_st(); hp = lambda ip: ip + ":443"
check("birinji ädim: her salgydan bir kod", sorted(CALLS[0]) == sorted([vl(A), vl(B), vl(C_)]))
check("ikinji ädim: diňe işlemedikler — şol kod ýene + beýleki kodlary", sorted(CALLS[1]) == sorted([vl(A), vl(A, "u2"), vl(A, "u3"), vl(C_), vl(C_, "u9")]))
check("howuza işlän kody düşdi, bir salga bir kod", S["pool"][hp(A)]["c"] == vl(A, "u3") and S["pool"][hp(B)]["c"] == vl(B) and hp(C_) not in S["pool"] and st["ok"] == 2)
check("işlemedik — 3 günlük gadagan, hemişelik däl", hp(C_) in S["_dead"] and hp(C_) not in sb.hunt_seen() and hp(A) not in S["_dead"])
check("vmess / trojan diňe sanaldy, howuza düşmedi", S["vt"]["vmess"] == [1, 1] and S["vt"]["trojan"] == [1, 0] and not any("8.8.4" in k for k in list(S["pool"]) + list(S["q"])))
check("faýllar: _dead.json ýazyldy, hunt.json-da _dead ýok", hp(C_) in json.load(open(W + "/hunt_dead.json")) and "_dead" not in json.load(open(W + "/hunt.json")))
# 2 günden soň — synalmaýar; bot täzeden açylsa hem ýatda; 3 günden soň — ýene synalýar
def again(days):
    CLK[0] += days * 86400; FILES[U] += f"\n# {CLK[0]}"; CALLS.clear(); sb.hunt_run(); return [c for cs in CALLS for c in cs]
check("2 gün: gaýtadan synalmaýar", not any(C_ in c for c in again(2)))
sb.HUNT_S.clear(); S = sb.hunt_st(); check("bot täzeden açyldy — 3 günlük sanaw ýatda", hp(C_) in S["_dead"])
NET.add(vl(C_)); check("3 günden soň ýene synaldy we howuza düşdi", vl(C_) in again(1.1) and hp(C_) in sb.hunt_st()["pool"] and hp(C_) not in {k for k, t_ in sb.hunt_st()["_dead"].items() if CLK[0] - t_ < sb.HUNT_DEAD})
check("vmess / trojan bir gezekden köp sanalmaýar", sb.hunt_st()["vt"]["vmess"] == [1, 1])
# howuzdaky kod soň VPS-de öldi → howuzdan aýrylýar, 3 gün
NET.discard(vl(B)); again(0.5); check("howuzda ölen (iki synanyşykda hem) — aýryldy, 3 gün", hp(B) not in sb.hunt_st()["pool"] and hp(B) in sb.hunt_st()["_dead"])
# telefonda işlemedik — öňküsi ýaly hemişelik
sb.hunt_st()["pool"][hp(D)] = {"c": vl(D), "src": "agg:x", "ts": int(CLK[0]), "ok": int(CLK[0]), "ms": 1}
sb.hunt_report("a00000000001", [(hp(D), -1)], pm=2); check("telefonda işlemedik — hemişelik (üýtgemedi)", hp(D) in sb.hunt_seen())
v = sb.hunt_view(); check("panel maglumatlary", v["dead"] >= 1 and v["vt"]["vmess"] == [1, 1])
# köp kod: ikinji synanyşyk çäkli
CALLS.clear(); r = sb.hunt_test2([(f"h{i}", f"c{i}") for i in range(4000)]); check("ikinji synanyşyk iň köp HUNT_RETRY", len(CALLS[0]) == 4000 and len(CALLS[1]) == sb.HUNT_RETRY and r == {})
# 28.12.2026: köp kod birden gelende (sil) — bir aýlaw iň köp HUNT_MAX_TEST, öň ölenler täzelerden soň we iň köp HUNT_RETEST
VL = []; sb.vlog = VL.append; mx, sb.HUNT_MAX_TEST, sb.HUNT_RETEST = (sb.HUNT_MAX_TEST, sb.HUNT_RETEST), 60, 20
S = sb.hunt_st(); od = [f"20.1.{i // 200}.{i % 200 + 1}" for i in range(300)]; nw = [f"20.2.0.{i + 1}" for i in range(30)]; HY = "hysteria2://pw@20.3.0.1:443?sni=a.com#h"
CLK[0] += 4 * 86400; S["_dead"].update({hp(x): int(CLK[0] - 4 * 86400) for x in od + ["20.3.0.1"]}); FILES[U] = "\n".join([vl(x) for x in od + nw] + [HY]); CALLS.clear(); P0 = {v['c'] for v in S['pool'].values()}; sb.hunt_run(); c1 = [c for c in CALLS[0] if c not in P0]; S = sb.hunt_st()   # P0 — howuzdaky kodlaryň gaýtadan barlagy (hasaba girmeýär)
ip = lambda c: c.split("@")[1].split(":")[0]; vs = [ip(c) for c in c1 if c.startswith("vless")]
check("sil: täze 30 kodyň hemmesi, öň ölenlerden diňe HUNT_RETEST, täzeler öňde", set(vs[:30]) == set(nw) and len([x for x in vs if x in od]) == 20 and len(vs) == 50)
check("sil: ölen Hysteria yzda goýulmaýar (iň öňde)", ip(c1[0]) == "20.3.0.1")
check("sil: galanlary nobatda garaşýar, gadagan edilmeýär", sum(hp(x) in S["q"] for x in od) == 280)
check("sil: loglarda nobaty dolduran çeşme görünýär", "uly nobat: " in VL[-1] and "agg:" in VL[-1] and "öň ölen 300" in VL[-1])
nw2 = [f"20.4.{i // 200}.{i % 200 + 1}" for i in range(200)]; FILES[U] = "\n".join(vl(x) for x in nw2); CALLS.clear(); NET.add(vl(nw2[0])); CLK[0] += 43200; P0 = {v['c'] for v in S['pool'].values()}; sb.hunt_run(); vs = [ip(c) for c in CALLS[0] if c not in P0]
check("sil: hemmesi täze bolsa-da bir aýlaw HUNT_MAX_TEST-den köp däl", len(vs) == 60 and set(vs) <= set(nw2))
D0 = sb.hunt_st()["_dead"]; D0[hp(od[0])] = int(CLK[0] - 7 * 86400); S["_ddirty"] = True; sb.hunt_save(True); check("öň ölen ýazgysy 6 günden soň ýatdan çykarylýar", hp(od[0]) not in sb.hunt_st()["_dead"])
sb.HUNT_MAX_TEST, sb.HUNT_RETEST = mx; NET.discard(vl(nw2[0])); FILES[U] = ""; S["q"].clear()
# ömür (/omur)
sb.time = FT(); T0 = CLK[0]; sb.HUNT_S.pop("life", None); sb.RUN["life_up"] = T0; N = lambda i: f"7.7.{i // 200}.{i % 200 + 1}:443"
def cmset(rows): sb.RUN["cm"] = {hp_: {f"d{k}": ((100 if k < a_ else -1), CLK[0]) for k in range(a_ + b_)} for hp_, (a_, b_) in rows.items()}
check("ömür: maglumat ýok", "yeni başladı" in sb.omur_txt(CLK[0]))
cmset({"1.2.3.4:443": (5, 1)}); sb.life_tick(CLK[0])   # hasap başlanda eýýäm işleýärdi — ömri belli däl
CLK[0] += 3600; al = {N(i): (5, 1) for i in range(40)}; cmset(al); sb.life_tick(CLK[0], [vl(N(0)[:-4])]); L = sb.hunt_st()["life"]
check("ömür: ≥2 telefon ms — diri; görnüşi koddan", len(L["a"]) == 41 and L["a"][N(0)][5] == "vless-tcp-reality")
for i in range(40): sb.app_use_report("dv", N(i), 10 if i < 20 else 3000, 500 + i)
check("ömür: MB we iň ýokary KB/s ýazylýar", L["a"][N(39)][2] == 3000 and L["a"][N(39)][6] == 539)
CLK[0] += 3600; cmset({**{N(i): (5, 1) for i in range(20)}, **{N(i): (0, 9) for i in range(20, 40)}}); sb.life_tick(CLK[0])
CLK[0] += 3600; cmset({N(i): (1, 9) for i in range(20)}); sb.life_tick(CLK[0]); check("ömür: 3 sagat dolmanka ölen hasaplanmaýar", not [z for z in L["z"] if z[0] > T0])
CLK[0] += 3 * 3600; cmset({}); sb.life_tick(CLK[0]); z = [z for z in L["z"] if z[0] > T0]
check("ömür: 40 serwer öldi, ölen wagty — soňky diri wagty", len(z) == 40 and sorted({z_[1] - z_[0] for z_ in z}) == [0, 3600] and all(z_[4] >= 3 for z_ in z))
x = sb.omur_txt(CLK[0]); print(x); check("ömür teksti: ortanja, traffik, port, sagat", all(k in x for k in ("Ortanca ömür", "Trafik", "ölme ihtimali, saate göre", "yaşına göre", "Ölen: <b>41</b> (doğumunu gördüğümüz 40")))
sb.RUN["life_up"] = CLK[0]; L["a"]["6.6.6.6:443"] = [int(T0), int(T0), 0.0, 3, 0, "?", 0]; sb.life_tick(CLK[0] + 60); check("ömür: bot öçük duran wagty — «öldi» däl", "6.6.6.6:443" in L["a"])
# ms ortanja
sb.RUN["cm"] = {"5.5.5.5:443": {f"d{i}": (v_, CLK[0]) for i, v_ in enumerate([100, 110, 120, 130, 5000])}}; check("ms — ortanja (bir telefonyň 5 000-i bozmaýar)", sb.app_cm(CLK[0])["5.5.5.5:443"][0] == 120)
# 3) hakyky Xray
if XR:
    sb.time = time; sb.hunt_test = _ht; sb.xray_bin = lambda: XR
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(s): s.send_response(204); s.end_headers()
        def log_message(s, *a): pass
    hs = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=hs.serve_forever, daemon=True).start(); sb.HUNT_URL = f"http://127.0.0.1:{hs.server_port}/generate_204"
    ID = "11111111-2222-4333-8444-555555555555"; subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", W + "/k.pem", "-out", W + "/c.pem", "-days", "2", "-subj", "/CN=t.test", "-addext", "subjectAltName=DNS:t.test"], check=True, capture_output=True)
    ib = lambda p, proto, se, ss=None: {"listen": "127.0.0.1", "port": p, "protocol": proto, "settings": se, "streamSettings": ss or {"network": "tcp"}}
    cfg = {"log": {"loglevel": "none"}, "inbounds": [ib(31001, "vless", {"clients": [{"id": ID}], "decryption": "none"}), ib(31002, "vmess", {"clients": [{"id": ID}]}, {"network": "ws", "wsSettings": {"path": "/w"}}),
           ib(31003, "trojan", {"clients": [{"password": "pw"}]}), ib(31004, "shadowsocks", {"method": "aes-256-gcm", "password": "pw", "network": "tcp"}), ib(31005, "vmess", {"clients": [{"id": ID}]})], "outbounds": [{"protocol": "freedom"}]}
    json.dump(cfg, open(W + "/s.json", "w")); pr = subprocess.Popen([XR, "run", "-c", W + "/s.json"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5)
    try:
        vmj = lambda p, **k: "vmess://" + base64.b64encode(json.dumps({"v": "2", "ps": "a", "add": "127.0.0.1", "port": str(p), "id": ID, "aid": "0", "scy": "auto", "net": "tcp", "type": "none", "host": "", "path": "", "tls": "", **k}).encode()).decode()
        g = {"vless": f"vless://{ID}@127.0.0.1:31001?type=tcp&security=none&encryption=none#a", "vmess-ws": vmj(31002, net="ws", path="/w"), "trojan": "trojan://pw@127.0.0.1:31003?type=tcp&security=none#t",
             "ss": "ss://" + base64.b64encode(b"aes-256-gcm:pw").decode() + "@127.0.0.1:31004#s", "vmess-tcp": vmj(31005)}
        bad = {"b-vless": f"vless://{ID[:-1]}6@127.0.0.1:31001?type=tcp&security=none&encryption=none#a", "b-trojan": "trojan://no@127.0.0.1:31003?type=tcp&security=none#t"}
        ok = sb.hunt_test(list(g.values()) + list(bad.values()), timeout=3)
        for k, c in g.items(): check("Xray: " + k + " işleýär", c in ok)
        check("Xray: nädogry açar — işlemeýär", not any(c in ok for c in bad.values()))
        r = sb.hunt_test2([("x", bad["b-vless"])], {"x": [bad["b-trojan"], g["vless"]]}); check("Xray: birinji kod ölüp, şol salgynyň başga kody işledi", r.get("x", ("",))[0] == g["vless"])
    finally: pr.terminate()
print(res); sys.exit(1 if res[1] else 0)
