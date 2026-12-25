# Hysteria öňkülikli kod awy (25.12.2026, 182-nji ýazgy): görnüşleri okamak (link / Clash / sing-box / Xray / öz sazlamasy), nobat, VPS ýetip bilmedik kod, telefon düzgüni, #tvtop.
# Ulanylyşy: python3 tools/test_hy_av_bot.py <boş iş papkasy>
import os, sys, json, time, shutil, importlib.util
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W); os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY")
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk", HUNT_FILE="hunt.json", HUNT_BAD_FILE="hb.txt").items(): setattr(sb, k, W + "/" + v)
res = [0, 0]
def check(n, c, d=""): res[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n + ("" if c else f"   → {d!r}"[:900]))
q = sb.hunt_q; hp = sb.hunt_hp; PIN = "ab" * 32
# 1) link görnüşleri
N = sb.hy_norm
check("port aralygy → bir port", [hp(N(f"hy2://p@8.8.8.1{x}?sni=a#n")) for x in (":443,20000-30000", ":50000-53000", "", ":8443", ":443/")] == ["8.8.8.1:443", "8.8.8.1:50000", "8.8.8.1:443", "8.8.8.1:8443", "8.8.8.1:443"])
check("beýleki kodlar we bozuk link üýtgemeýär", all(N(x) == x for x in ("vless://u@1.1.1.1:443?type=tcp#a", "hy2://nopass:443", "hy2://p@", "hy2://p@8.8.8.8:443?x=1#a:b@c")))
check("obfs parolasynda «@» — salgy dogry", hp("hysteria2://p@8.8.8.2:443?obfs=salamander&obfs-password=Telegram@kanal") == "8.8.8.2:443" and hp("hy2://p@8.8.8.2:443/?obfs-password=a@b") == "8.8.8.2:443")
check("«allow_insecure» hem barmak yzyny gerekleýär, düzelende aýrylýar", sb.hy_need("hy2://p@8.8.8.3:443?allow_insecure=1&sni=a") and not sb.hy_need("hy2://p@8.8.8.3:443?allow_insecure=0"))
sb.hy_cache()[sb.hy_k("hy2://p@8.8.8.3:443?allow_insecure=1&sni=a")] = [PIN, int(time.time())]; g = sb.hy_get("hy2://p@8.8.8.3:443?allow_insecure=1&sni=a#x"); check("… düzedilen kod", "allow" not in g and "pinSHA256=" + PIN in g and g.endswith("#x"), g)
check("belliksiz kod → «insecure» görnüşi (barmak yzy soramak üçin)", sb.hy_ins("hy2://p@8.8.8.4:443?sni=a#n") == "hy2://p@8.8.8.4:443?sni=a&insecure=1#n" and sb.hy_ins("hy2://p@8.8.8.4:443#n") == "hy2://p@8.8.8.4:443?insecure=1#n" and not sb.hy_ins(f"hy2://p@8.8.8.4:443?pinSHA256={PIN}") and not sb.hy_ins("vless://u@1.1.1.1:443"))
m = sb.hunt_hps(["vless://u1@8.8.8.5:443?type=tcp&security=reality&sni=a.com&pbk=K&sid=1", "vless://u2@8.8.8.5:443?type=tcp&security=reality&sni=a.com&pbk=K&sid=1", "vless://u3@8.8.8.5:443?type=tcp&security=reality&sni=a.com&pbk=K&sid=1", "hy2://p@8.8.8.5:443?sni=a"])
check("bir portda VLESS we Hysteria — Hysteria öňde, 3 koddan köp däl", len(m["8.8.8.5:443"]) == 3 and sb.is_hy2(m["8.8.8.5:443"][0]), m)
# 2) taýýar sazlama faýllary
def P(b): return {hp(c): c for c in sb.hunt_parse(b) if sb.is_hy2(c)}
CL = """port: 7890
proxies:
  - {name: "🇩🇪 DE 1", type: hysteria2, server: 9.1.0.1, port: 443, password: "a:b{1}#x", sni: www.bing.com, skip-cert-verify: true, up: "30 Mbps"}
  - {"name":"JP","type":"hysteria2","server":"9.1.0.2","port":"8443","ports":"20000-30000","password":"pw2","sni":"b.com","skip-cert-verify":false,"alpn":["h3"]}
  - {name: SS, type: ss, server: 9.1.0.3, port: 443, cipher: aes-256-gcm, password: zz}
  - {name: H1, type: hysteria, server: 9.1.0.4, port: 443, auth-str: zz}
  - name: Blok
    type: hysteria2
    server: 9.1.0.5
    port: 36712   # düşündiriş
    password: 'pw5'
    obfs: salamander
    obfs-password: ob5
    sni: c.com
    skip-cert-verify: true
    alpn:
      - h3
  - name: VL
    type: vless
    server: 9.1.0.6
    port: 443
    uuid: 11111111-1111-4111-8111-111111111111
  -
    name: Boş setirden
    type: hysteria2
    server: hy.example.com
    port: 443
    password: pw7
proxy-groups:
  - name: hysteria2
    type: select
    proxies: [Blok, JP]
"""
r = P(CL); check("Clash: setirde we bölekleýin", {"9.1.0.1:443", "9.1.0.2:8443", "9.1.0.5:36712"} <= set(r) and not {"9.1.0.3:443", "9.1.0.4:443", "9.1.0.6:443"} & set(r), sorted(r))
c5, c1, c2 = q(r["9.1.0.5:36712"]), q(r["9.1.0.1:443"]), q(r["9.1.0.2:8443"])
check("Clash: obfs / sni / insecure / parola dogry", c5 == {"sni": "c.com", "insecure": "1", "obfs": "salamander", "obfs-password": "ob5"} and c1 == {"sni": "www.bing.com", "insecure": "1"} and c2 == {"sni": "b.com"} and "://a%3Ab%7B1%7D%23x@" in r["9.1.0.1:443"], (c5, c1, c2, r["9.1.0.1:443"]))
SBX = {"log": {}, "outbounds": [{"type": "selector", "tag": "s", "outbounds": ["h"]}, {"type": "hysteria2", "tag": "h", "server": "9.2.0.1", "server_port": 443, "password": "p1", "obfs": {"type": "salamander", "password": "o1"}, "tls": {"enabled": True, "server_name": "d.com", "insecure": True}},
                               {"type": "vless", "server": "9.2.0.2", "server_port": 443, "uuid": "x"}, {"type": "hysteria2", "tag": "h2", "server": "9.2.0.3", "server_port": 8443, "password": "p3", "tls": {"enabled": True, "server_name": "e.com"}}]}
r = P(json.dumps(SBX)); check("sing-box JSON", set(r) == {"9.2.0.1:443", "9.2.0.3:8443"} and q(r["9.2.0.1:443"]) == {"sni": "d.com", "insecure": "1", "obfs": "salamander", "obfs-password": "o1"}, r)
OWN = {"server": "9.3.0.1:443,20000-50000", "auth": "z/yI+1", "tls": {"sni": "f.com", "insecure": True, "pinSHA256": ":".join(["AB"] * 32)}, "bandwidth": {"up": "10"}, "socks5": {"listen": "127.0.0.1:1080"}}
r = P(json.dumps(OWN)); check("Hysteria-nyň öz JSON sazlamasy", list(r) == ["9.3.0.1:443"] and q(r["9.3.0.1:443"])["pinSHA256"] == PIN and "z%2FyI%2B1@" in r["9.3.0.1:443"], r)
r = P("server: 9.3.0.2:8443\nauth: pw9\nbandwidth:\n  up: 20 mbps\ntls:\n  sni: g.com\n  insecure: true\nobfs:\n  type: salamander\n  salamander:\n    password: ob9\nsocks5:\n  listen: 127.0.0.1:1080\n")
check("Hysteria-nyň öz YAML sazlamasy", list(r) == ["9.3.0.2:8443"] and q(r["9.3.0.2:8443"]) == {"sni": "g.com", "insecure": "1", "obfs": "salamander", "obfs-password": "ob9"}, r)
XJ = [{"remarks": "X", "outbounds": [{"protocol": "hysteria", "settings": {"version": 2, "address": "9.4.0.1", "port": 443}, "streamSettings": {"network": "hysteria", "security": "tls", "hysteriaSettings": {"auth": "a1"}, "tlsSettings": {"serverName": "h.com", "pinnedPeerCertSha256": PIN}, "finalmask": {"udp": [{"type": "salamander", "settings": {"password": "o4"}}]}}}]},
      {"remarks": "Y", "outbounds": [{"protocol": "hysteria2", "settings": {"servers": [{"address": "9.4.0.2", "port": 8443, "password": "a2"}]}, "streamSettings": {"security": "tls", "tlsSettings": {"serverName": "i.com", "allowInsecure": True}}}]}]
r = P(json.dumps(XJ)); check("Xray JSON: obfs, barmak yzy, insecure, servers[]", set(r) == {"9.4.0.1:443", "9.4.0.2:8443"} and q(r["9.4.0.1:443"]) == {"sni": "h.com", "obfs": "salamander", "obfs-password": "o4", "pinSHA256": PIN} and q(r["9.4.0.2:8443"]) == {"sni": "i.com", "insecure": "1"}, r)
check("adaty sahypa / bozuk mazmun — hiç zat, ýalňyşlyk ýok", all(not sb.hunt_parse(b) for b in ("<html>hysteria2 server: auth: x</html>", "{broken hysteria2", "proxies:\n  - {type: hysteria2, server: , port: x}\n", "hysteria2: " + "{" * 3000)))
big = "proxies:\n" + "".join(f"  - {{name: n{i}, type: {'hysteria2' if i % 20 == 0 else 'vmess'}, server: 9.{i >> 16 & 255}.{i >> 8 & 255}.{i & 255}, port: 443, password: p{i}, sni: a.com}}\n" for i in range(40000)); t0 = time.time(); n = len(P(big)); dt = time.time() - t0
check("4 MB Clash faýly: 2000 Hysteria, 10 sn-dan az", n == 2000 and dt < 10, (n, dt, len(big)))
blk = "proxies:\n" + "".join(f"- name: n{i}\n  type: {'hysteria2' if i % 20 == 0 else 'vmess'}\n  server: 9.{i >> 16 & 255}.{i >> 8 & 255}.{i & 255}\n  port: 443\n  password: p{i}\n" for i in range(40000)); t0 = time.time(); n = len(P(blk)); dt = time.time() - t0
check("bölekleýin 4 MB: 2000 Hysteria, 10 sn-dan az", n == 2000 and dt < 10, (n, dt, len(blk)))
# 3) GitHub faýl saýlawy
g = (lambda *p: [x[0] for x in sb.hunt_gh_pick([(x, 5000) for x in p])])(*("package.json", "sub/a.txt", "all.txt", "Splitted/hysteria2.txt", "clash.yaml", "rules/geo.yaml", ".github/workflows/a.yml", "out/sing-box.json", "config/schema.json", "readme.md", "local.json"))
check("GitHub: Hysteria faýly birinji; Clash / sing-box hem; sazlama faýllary ýok", g[0] == "Splitted/hysteria2.txt" and {"clash.yaml", "out/sing-box.json", "all.txt"} <= set(g) and not {"package.json", "rules/geo.yaml", "config/schema.json", "local.json", ".github/workflows/a.yml"} & set(g), g)
API = []
def fapi(p):
    API.append(p)
    if p.startswith("/search"): return {"items": [{"full_name": "a/clash", "default_branch": "master"}, {"full_name": sb.HUNT_HY_REPO[0], "default_branch": "main"}]}
    return {"tree": [{"type": "blob", "path": x, "size": 5000} for x in ("sub/hysteria2", "hysteria2.txt", "clash.yaml", "a.py")]}
gapi = sb.hunt_gh_api; sb.hunt_gh_api = fapi; st_ = {}; fl, _, dn = sb.hunt_gh_discover(st_, {"a/clash": {"a": int(time.time()), "n": 3}}, time.time())
check("GitHub: her aýlawda Hysteria gözlegi, belli depolar, öň görlen depo täze düzgün bilen bir gezek", "hysteria2" in API[0] and len([x for x in API if "/search" in x]) == 4 and {d[0] for d in dn} == {"a/clash", *sb.HUNT_HY_REPO[:2]} and any(u.endswith("/a/clash/master/clash.yaml") for u, _ in fl) and any(u.endswith("/HEAD/hysteria2.txt") for u, _ in fl), (API, fl[:5]))
API.clear(); sb.hunt_gh_discover(st_, {d[0]: {"a": int(time.time()), "n": 1, "v": 2} for d in dn}, time.time()); check("ikinji aýlaw: indiki iki depo", [x.split("/repos/")[1].split("/git")[0] for x in API if "/repos/" in x] == sb.HUNT_HY_REPO[2:4], API); sb.hunt_gh_api = gapi
hn = sb.hy_names(); check("Hysteria kanal atlary: gaýtalanmaýar, hemmesi ýaraýar", len(hn) == len(set(hn)) > 200 and all(sb.hunt_ch_ok(n) for n in hn) and "hysteria2" in hn, len(hn))
# 4) aýlaw: nobat, VPS ýetip bilmedik kod, _dead
VL = lambda ip, n=1: f"vless://u{n}@{ip}:443?type=tcp&security=reality&sni=a.com&pbk=K&sid=1#x"; HY = lambda ip, x="sni=a.com": f"hy2://pw@{ip}:443?{x}#x"
sb.xray_bin = lambda: "x"; BINH = ["x"]; sb.xray_hy_bin = lambda get=False: BINH[0]; FILES, NET, CALLS, PINS = {}, set(), [], {}
def ftest(codes, **k): CALLS.append(list(codes)); return {c: 100 for c in codes if c in NET and (BINH[0] or not sb.is_hy2(c))}
sb.hunt_test = ftest; sb.hy_pin_fetch = lambda T_: {k: PINS.get(k.split("|")[0], "") for k in T_}
sb.hunt_tg = lambda *a, **k: {"ok": False}; sb.hunt_gh_discover = lambda *a, **k: ([], [], []); sb.hunt_names = lambda: []; sb.hy_names = lambda: []
def ffetch(url, etag="", ua=""):
    if url not in FILES: raise OSError("ýok")
    return 200, FILES[url], ""
sb.hunt_fetch = ffetch; U = sb.HUNT_AGG[0]; CLK = [time.time()]
class FT:
    def __getattr__(s, n): return getattr(time, n)
    def time(s): return CLK[0]
sb.time = FT(); S = sb.hunt_st(); S["rate"] = {"t:hy2": [0, 400, int(CLK[0])]}   # öwrenilen pes bal — nobatdan yza süýşürmeli däl
A, B_, C_, D, E_ = (f"8.8.7.{i}" for i in range(1, 6)); pq = lambda ip: ip + ":443"
SELF = HY(D, "sni=self.com"); PINS[pq(D)] = PIN; sD = sb.hy_get   # D — belliksiz, öz-özüne gol çekilen
NET |= {VL("8.8.9.1"), HY(A)}; fixD = f"hy2://pw@{D}:443?sni=self.com&pinSHA256={PIN}#x"; NET.add(fixD)
FILES[U] = "\n".join([VL(f"8.8.9.{i}") for i in range(1, 40)] + [HY(A), HY(B_), HY(C_, "insecure=1&sni=b.com"), SELF, HY(E_, f"sni=c.com&pinSHA256={PIN}")])
sb.hunt_run(); S = sb.hunt_st(); f_ = [hp(c) for c in CALLS[0]]
check("nobat: 5 Hysteria VLESS-den öň (öwrenilen bal pes bolsa hem)", set(f_[:5]) == {pq(x) for x in (A, B_, C_, D, E_)}, f_[:7])
check("VPS-de işleýän — howuzda", S["pool"].get(pq(A), {}).get("ms") == 100 and not S["pool"][pq(A)].get("vx"))
check("belliksiz, öz-özüne gol çekilen — barmak yzy bilen işledi", S["pool"].get(pq(D), {}).get("c") == fixD, S["pool"].get(pq(D)))
check("VPS-den başga Hysteria açylýar — jogap bermedik ölen (telefonlara iberilmeýär)", not {pq(B_), pq(E_)} & set(S["pool"]) and {pq(B_), pq(E_)} <= set(S["_dead"]))
check("insecure, serwer jogap bermedi — howuzda ýok, garaşýar", pq(C_) not in S["pool"] and pq(C_) in S["_dead"])
CLK[0] += 13 * 3600; FILES[U] += "\n#1"; CALLS.clear(); sb.hunt_run(); al = {hp(c) for cs in CALLS for c in cs}
check("12 sagatdan soň Hysteria ýene synalýar, VLESS — ýok (3 gün)", pq(C_) in al and "8.8.9.5:443" not in al, sorted(al)[:5])
N0 = set(NET); NET -= {HY(A), fixD}; CLK[0] += 1000; FILES[U] += "\n" + HY("8.8.7.39"); sb.hunt_run(); S = sb.hunt_st()
check("bu aýlawda Hysteria açylmady, ýöne soňky 1 günde açylypdy — telefonlara iberilmeýär", pq("8.8.7.39") not in S["pool"] and pq("8.8.7.39") in S["_dead"]); CLK[0] += 26 * 3600; FILES[U] += "\n" + HY("8.8.7.40") + "\n" + HY("8.8.7.41", "insecure=1&sni=q.com"); sb.hunt_run(); S = sb.hunt_st()
check("VPS-den hiç bir Hysteria açylmaýar (UDP ýapyk) — göni telefon synagyna (vx); barmak yzy gerek bolany — ýok", S["pool"].get(pq("8.8.7.40"), {}).get("vx") == 1 and pq("8.8.7.41") not in S["pool"], S["pool"].get(pq("8.8.7.40")))
X = "8.8.7.50"; BINH[0] = ""; CLK[0] += 1000; FILES[U] += "\n" + HY(X, "insecure=1&sni=z.com"); sb.hunt_run(); S = sb.hunt_st()
check("Xray Hysteria bilmeýän wagty — «ölen» däl, nobatda galýar", pq(X) in S["q"] and pq(X) not in S["_dead"] and pq(X) not in S["pool"]); BINH[0] = "x"
CLK[0] += 1000; FILES[U] += "\n" + HY("8.8.7.60"); sb.HY_VX = sum(1 for v in S["pool"].values() if v.get("vx")); sb.hunt_run(); S = sb.hunt_st(); check("vx çägi dolan — howuza girmeýär", pq("8.8.7.60") not in S["pool"]); sb.HY_VX = 100
# GitHub faýly: diňe Clash YAML (link ýok) — bütin aýlaw
GF = "https://raw.githubusercontent.com/a/clash/master/sub/clash.yaml"; GV = "https://raw.githubusercontent.com/a/clash/master/v.txt"; GN = "https://raw.githubusercontent.com/a/clash/HEAD/sub/clash.yaml"; CLK[0] += 1000
cy = lambda ip: f"  - {{name: x, type: hysteria2, server: {ip}, port: 443, password: pw, sni: a.com}}\n"; NET.add("hysteria2://pw@8.8.7.71:443?sni=a.com#x")
S["gh"] = {GF: {"f": "a/clash", "t": int(CLK[0])}, GV: {"f": "a/clash", "t": int(CLK[0])}}; FILES[GF] = "proxies:\n" + cy("8.8.7.71"); FILES[GV] = VL("8.8.9.1"); sb.hunt_gh_discover = lambda *a, **k: ([(GN, "a/clash")], [], []); sb.hunt_run(); S = sb.hunt_st(); gh = S["gh"]
check("Clash faýlyndan Hysteria howuza düşdi; faýl belgilendi; HEAD nusgasy goşulmady", S["pool"].get(pq("8.8.7.71"), {}).get("src", "").startswith("gh:") and gh[GF].get("hy") == 1 and GN not in gh, (S["pool"].get(pq("8.8.7.71")), gh))
sb.hunt_gh_discover = lambda *a, **k: ([], [], [])
for _ in range(4): CLK[0] += 1300; FILES[GF] += "#\n"; FILES[GV] += "\n#"; sb.hunt_run()
gh = sb.hunt_st()["gh"]; check("täze kod bermese-de Hysteria faýly ýapylmaýar, adaty faýl — «no-new»", not gh[GF].get("dead") and gh[GV].get("dead") == "no-new", gh); S = sb.hunt_st()
# 5) telefon hasabaty
now = CLK[0]; pool = S["pool"]; mk = lambda ip, c, **k: pool.__setitem__(pq(ip), {"c": c, "src": "agg:x", "ts": int(now), "ok": int(now), "ms": 1, **k})
mk("8.8.6.1", HY("8.8.6.1")); mk("8.8.6.2", VL("8.8.6.2")); mk("8.8.6.3", HY("8.8.6.3"), vx=1)
sb.hunt_report("a00000000001", [(pq(f"8.8.6.{i}"), -1) for i in (1, 2, 3)], pm=2)
check("bir telefon n/a: Hysteria galýar (barlag kody TCP), VLESS we vx aýrylýar", pq("8.8.6.1") in pool and pq("8.8.6.2") not in pool and pq("8.8.6.3") not in pool)
check("hemişelik gadagan diňe VLESS-de; Hysteria — 3 gün", pq("8.8.6.2") in sb.hunt_seen() and pq("8.8.6.3") not in sb.hunt_seen() and pq("8.8.6.3") in S["_dead"])
sb.hunt_report("a00000000002", [(pq("8.8.6.1"), -1)], pm=2); check("ikinji telefon hem n/a — Hysteria aýryldy, hemişelik däl", pq("8.8.6.1") not in pool and pq("8.8.6.1") not in sb.hunt_seen())
for i in range(1, 9): mk(f"8.8.5.{i}", VL(f"8.8.5.{i}"))
mk("8.8.5.20", HY("8.8.5.20")); mk("8.8.5.21", HY("8.8.5.21"), vx=1); pr = sb.hunt_probe_list(now); L_ = [hp(c) for p_ in (pr if isinstance(pr, tuple) else (pr,)) for c in p_]; fh = [L_.index(pq(x)) for x in ("8.8.5.20", "8.8.5.21", "8.8.5.1")]
check("telefon synagy: Hysteria → vx Hysteria → VLESS", fh == sorted(fh), L_[:14])
# 6) sanawa girmek
pool.clear(); lst = dict(g=3, ta=int(now), sf=0); lv = lambda ip, c, tm: mk(ip, c, g=3, ta=int(now), tm=tm, nf=[])
for i in range(1, 30): lv(f"8.8.4.{i}", VL(f"8.8.4.{i}"), 60 + i)
lv("8.8.4.100", HY("8.8.4.100"), 900); lv("8.8.4.101", HY("8.8.4.101"), 3500); lv("8.8.4.102", VL("8.8.4.102"), 3500)
check("Hysteria üçin ms çägi 4000, beýlekiler 2500", sb.hunt_listed(pool[pq("8.8.4.101")], now) and not sb.hunt_listed(pool[pq("8.8.4.102")], now))
sb.HUNT_KEEP = 5; o = [hp(c) for c in sb.hunt_codes({})]; check("sanawda ýer az: Hysteria hemişe girýär, birinji", o[:2] == [pq("8.8.4.100"), pq("8.8.4.101")] and len(o) == 5, o); sb.HUNT_KEEP = 150
# 7) #tvtop
free = [f"8.8.3.{i}:443" for i in range(1, 30)]; sb.RUN["hp_ty"] = {h_: "hy2" if i < 12 else "vless-tcp-reality" for i, h_ in enumerate(free)}
SH = {h_: [30, 40] for h_ in free}; SH[free[0]] = [2, 4]; SH[free[1]] = [5, 40]; SH[free[2]] = [0, 0]; sb.app_weak = lambda n=None: {"sh": SH, "wk": {}, "avg": {}, "dev": {}, "sc": {}}; sb.app_red_bad = lambda n=None: {free[3]}; sb.app_cut = lambda n=None: {free[4]: 1}; sb.app_wk_key = lambda h_, n=None: -SH.get(h_, [0, 1])[0]
sb.RUN.pop("hy_top", None); t = sb.app_hy_top(free, now)
check("«Awtomatik» öňi: ≥3 telefon we ≥25%, gyzyl / kesilen ýok, iň köp 8", set(t) <= set(free[5:12]) and len(t) == 7, t)
SH[free[5]] = [6, 40]; SH[free[6]] = [1, 40]; t = sb.app_hy_top(free, now); check("öňden bar bolan ≥12% bolsa galýar (sanaw titremeýär)", free[5] in t and free[6] not in t, t)
al = {"fuse": {h_: {f"d{k}": [int(now), 50, 0] for k in range(4)} for h_ in free}}
try: u = sb.app_use_top(al, free, now)
except Exception as e: u = repr(e)
check("#tvtop: Hysteria + başgalary, jemi 10, tertip durnukly", isinstance(u, list) and set(t) <= set(u) and len(u) == len(t) + max(2, sb.APP_USE_TOP - len(t)) and u == sorted(u), u)
sb.RUN["hp_ty"] = {h_: "hy2:443" if i == 7 else "vless-tcp-reality:443" for i, h_ in enumerate(free)}; sb.RUN.pop("hy_top", None); u = sb.app_use_top(al, free, now); check("bir Hysteria — ýanynda ýene 9 kod (hemmeler bir serwere dykylmasyn)", len(u) == 10 and free[7] in u, u)
sb.RUN["hp_ty"] = {}; sb.RUN.pop("hy_top", None); check("Hysteria ýok — öňki düzgün", sb.app_hy_top(free, now) == [])
x = sb.hy_stat(); print(x); check("/hysteria hasaby", all(k in x for k in ("Hysteria avı", "VPS'te çalışan", "telefonlarda onaylı", "Programdaki listede")))
print(res); sys.exit(1 if res[1] else 0)
