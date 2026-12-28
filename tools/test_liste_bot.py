# Bot synagy (22.12.2026): sanaw boş ýere «täze» bolmasyn, zaýyf telefon baly, boş telefonyň n/a-sy, #tvtop, /kirmizi, /zayif.
# Ulanylyşy: python3 tools/test_liste_bot.py /tmp/w_li   (bukja pozulyp täzeden döredilýär; internet gerek däl)
import os, sys, time, importlib.util, shutil, random, base64, asyncio, re
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k")
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk", HUNT_FILE="hunt.json", HUNT_BAD_FILE="hb.txt").items(): setattr(sb, k, W + "/" + v)
random.seed(5); res = [0, 0]
def check(n, c, x=""): res[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n + (f"  [{x}]" if x != "" else ""))
sb.geo_lookup = lambda hs: {}; sb.exit_country = lambda c, geo: (random.Random(sb.code_host(c)).choice(["de", "nl", "fi", "us", "fr", "gb"]), 0)
hp = lambda i: f"5.9.{i // 250}.{i % 250 + 1}:{19999 if i % 3 else 443}"
def code(i):
    if i % 3: return "ss://" + base64.urlsafe_b64encode(f"chacha20-ietf-poly1305:{i:032x}".encode()).decode().rstrip("=") + "@" + hp(i) + "#x"
    return f"vless://11111111-1111-4111-8111-{i:012d}@{hp(i)}?type=tcp&security=reality&sni=www.example.com&fp=chrome&pbk={'A' * 43}&sid=0123abcd&flow=xtls-rprx-vision#x"
now = time.time(); S = sb.hunt_st(); N = 145; FID = "F" * 33
S["pool"] = {hp(i): {"c": code(i), "g": 3, "d": ["a", "b"], "ta": int(now), "tl": int(now), "tm": 50 + i, "ts": int(now), "ok": int(now)} for i in range(N)}
out = {}; nw = [0]
def fsw(proj, path, enc, *a, **k): out[path] = enc; nw[0] += path == "n/sub"
sb.fs_write = fsw; sb.new_service = lambda: object(); sb.sync_file = lambda *a, **k: True; sb.app_tg_refresh = lambda *a, **k: None; sb.app_quota_check = lambda: None; sb.app_news_fs = lambda *a: None; sb.hunt_probe_write = lambda a: None
sb.mutate(lambda d: d.setdefault("app", {}).update({"fid": FID, "fs_ok": True, "fs_proj": "x", "upd_link": {"ver": "1.48.9", "url": "http://x/y.apk"}, "hp_ms": {hp(i): [50 + i, int(now), int(now), 0, []] for i in range(N)}, "psubs": ["http://prem.example/s"]}))
sb.fetch_codes = lambda u: [code(i).replace("#x", "#%F0%9F%87%A9%F0%9F%87%AA%20Prem" + str(i)) for i in range(1000, 1020)]   # 20 Premium kody
sync = lambda **k: (sb.app_sync(True, **k), sb.RUN["sub_dig"])[1]
A = lambda f: sb.app_mut(f)

print("— sanaw boş ýere üýtgemesin —")
d0 = sync(); t0 = sb.app_dec(FID, out["n/sub"])
check("n/sub — açyk tekst (goşmaça base64 ýok), «#» bilen başlaýar", t0.startswith("#profile-title"))
print("   göwrüm:", len(out["n/sub"]), "baýt (öň 191 721)")
e0 = out["n/sub"]; d1 = sync(); check("hiç zat üýtgemedi — belgi şol bir", d0 == d1)
check("hiç zat üýtgemedi — mazmun hem şol bir (#tvx durnukly)", sb.app_dec(FID, out["n/sub"]) == t0)
ch, prev = 0, d1
for m in range(20):
    def f(a):
        for i in range(N): a["hp_ms"][hp(i)] = [max(20, int(50 + i + random.gauss(0, 40))), int(time.time()), int(time.time()), 0, []]
        a.setdefault("keys", {})[f"SYNAG-{m}"] = {"exp": int(now) + 9999, "n": 1, "p": 1, "dev": f"dev{m:08d}"}
        a.setdefault("st_log", {})[f"dev{m:08d}"] = int(now)
    A(f); sb.RUN["app_on"] = 100 + m; sb.RUN["cm_last"] = {hp(i): random.randint(50, 500) for i in range(N)}
    d = sync(fast=m % 5 == 4); ch += d != prev; prev = d
check("20 minut: ms, onlaýn sany, açarlar, synag üýtgedi — belgi üýtgemedi (öň 20/20)", ch == 0, ch)
S["pool"].pop(hp(3)); check("kod awynyň bir kody gitdi — belgi üýtgemedi", sync() == prev)
def chg(n, f, un=None):
    global prev
    A(f); d = sync(); check(n + " — belgi üýtgedi", d != prev); prev = d
chg("täze habar", lambda a: a.__setitem__("news", [{"id": "n1", "ts": int(now), "t": "Salam", "x": "tekst", "poll": {"q": "?", "o": ["a", "b"], "c": [0, 0]}}]))
A(lambda a: a["news"][0]["poll"].__setitem__("c", [5, 7])); check("anketa ses berildi — belgi üýtgemedi", sync() == prev)
chg("kanal kody", lambda a: a.setdefault("xcodes", {}).__setitem__("k1", {"c": code(400), "src": "tg", "ch": "happvpn", "ts": int(now), "seen": int(now), "ok": int(now), "bad": 0, "ms": 90}))
chg("elle goşulan kod", lambda a: a["xcodes"].__setitem__("k2", {"c": code(401), "src": "m", "ts": int(now), "seen": int(now), "ok": int(now), "bad": 0, "ms": 90}))
chg("möhletsiz gadaganlyk", lambda a: a.__setitem__("ubans", ["dev99999999"]))
chg("täze wersiýa yglan edildi", lambda a: a.__setitem__("upd_hold", False))
A(lambda a: a.__setitem__("upd_hold", True)); prev = sync()
sv = sb.RUN["sub_dig"]; A(lambda a: a["news"].insert(0, {"id": "n2", "ts": int(now), "t": "Iki", "x": "x"}))
def bad(*a, **k): raise RuntimeError("ýazylmady")
sb.fs_write = bad; sync(); check("n/sub ýazylmasa — belgi hem üýtgemeýär (telefon köne sanawy almasyn)", sb.RUN["sub_dig"] == sv)
sb.fs_write = fsw; check("indiki ýazgyda üýtgeýär", sync() != sv)

print("— açar berlen telefon derrew bilýär (belgi üýtgemese hem) —")
ev = []; sb.fs_write = lambda proj, path, enc, *a, **k: (fsw(proj, path, enc), ev.append(("sub", None, enc)) if path == "n/sub" else None)
sb.app_send = lambda d_, o: ev.append((d_, o.get("k"), dict(o)))
SG = {"ver": "1.48.9", "sg": sb.APP_CERT[:8] + ".0.0"}; G, G2, PR, TG = "a10000000001", "a10000000002", "a10000000003", "a10000000004"
A(lambda a: a.update({"devs": {d_: {"nick": d_, "f": int(now) - 9 * 86400, "l": int(now), "ad": 6, **SG} for d_ in (G, G2, PR, TG)}, "codes": {sb.app_ref_code(d_): d_ for d_ in (G, G2, PR, TG)}}))
def has_key(enc, k_): return any(l.startswith("#tvk: " + sb.app_key_hash(k_)) for l in sb.app_dec(FID, enc).split("\n"))
def last_key(d_): return next((o["key"] for x_, k_, o in reversed(ev) if x_ == d_ and k_ == "lvl" and o.get("key")), None)
async def fl(o): await sb.app_on_msg(None, FID, {**SG, **o})
prev = sync(); ev.clear(); asyncio.run(fl({"dev": G, "k": "gift"})); k_ = last_key(G)
i_l = next((i for i, x in enumerate(ev) if x[0] == G and x[1] == "lvl" and x[2].get("key")), -1); subs_ = [x for x in ev[:i_l] if x[0] == "sub"]
check("7 günlük sowgat: açar ilki sanawda, soň «lvl + key» (telefon sanawy derrew çekýär)", bool(k_) and any(x[1] == "key" for x in ev) and bool(subs_) and has_key(subs_[-1][2], k_))
check("dereje penjiresi çykmaýar (up ýok)", i_l >= 0 and not ev[i_l][2].get("up"))
ev.clear(); asyncio.run(fl({"dev": G2, "k": "ref", "c": sb.app_ref_code(TG)})); k_ = last_key(TG)
check("dost kody: çagyran telefona hem", bool(k_) and has_key([x for x in ev if x[0] == "sub"][-1][2], k_))
sb.app_prem_give(PR, 30, "t"); ev.clear(); asyncio.run(fl({"dev": PR, "k": "gift"}))
check("Premium-ly telefon: adaty açar «lvl» bilen iberilmeýär (Premium açaryň üstüne ýazylmasyn)", last_key(PR) is None and any(x[0] == PR and x[1] == "key" for x in ev))
check("hiç birinde ähli telefonlara «täzele» diýilmedi", sync() == prev)
sb.fs_write = fsw

print("— günlük sowgat: telefonyň senesi öňe süýşürilse (25.12.2026) —")
from datetime import timedelta
D = lambda n: (sb.tm_now() - timedelta(days=n)).strftime("%Y-%m-%d"); m_ = lambda *L: sum(1 << n for n in L); t9 = time.time()
def G1(f, ld, dm, ad, dm_at=30, last=0): return sb.app_gift_early({"devs": {"x": {"f": t9 - f * 86400, "ld": D(ld), "dm": dm, "ad": ad}}, "gift": {"x": t9 - last * 86400} if last else {}, "gift_dm": t9 - dm_at * 86400}, "x", t9)
check("täze telefon, 7 gün 1 sagatda — berilmeýär", G1(0.05, 0, 1, 1) == "clock")
check("köne telefon, köpden girmän 7 gün 1 sagatda — berilmeýär", G1(60, 0, 1, 30) == "clock")
check("7 gün hakykatdan giren — berilýär", G1(7, 0, m_(*range(7)), 7) is None and G1(6, 1, m_(*range(6)), 6) is None)
check("täze dürs ulanyjy: agşam gurnady, 7-nji gün irden aldy (5.1 gün geçdi) — berilýär", G1(5.1, 0, m_(*range(7)), 7) is None)
check("2 gün internetsiz galan — berilýär, 3 gün — ýok", G1(20, 0, m_(0, 1, 3, 5, 6), 15) is None and G1(20, 0, m_(0, 1, 5, 6), 15) == "clock")
check("ilkinji hepde (gün ýazgysy täze): köne ulanyjy pida bolmaýar, täze telefon almaýar", G1(20, 0, 1, 12, 1) is None and G1(1, 0, 1, 1, 1) == "clock")
check("öňki sowgatdan 3 gün geçdi — early", G1(60, 0, 0x7F, 40, 30, 3) == "early")
u_ = {}
for n in (9, 8, 7, 3, 1, 0): u_["dm"] = sb.app_day_mask(u_, D(n)); u_["ld"] = D(n)
check("gün belgisi dogry süýşýär", u_["dm"] == m_(0, 1, 3, 7, 8, 9), bin(u_["dm"]))
NW = "a10000000009"; ev.clear(); sb.app_send = lambda d_, o: ev.append((d_, o.get("k"), dict(o))); n_k = len(sb.app_cfg(sb.load_db())["keys"])
for _ in range(3): asyncio.run(fl({"dev": NW, "k": "gift", "ts": int(now) + 86400 * 7}))
no_ = [x[2] for x in ev if x[0] == NW and x[1] == "giftno"]
check("hakyky ýol: açar döremedi, köne programma düşünýän jogap, /sowgatlar sebäbi", len(no_) == 3 and no_[0]["why"] == "early" and no_[0]["left"] == 86400 and len(sb.app_cfg(sb.load_db())["keys"]) == n_k and sb.app_cfg(sb.load_db())["gift_log"][-1]["r"] == "clock" and "clock" in sb.GIFT_WHY, no_[:1])
sb.app_mut_flush(); check("bazada gün ýazgysy açyldy", sb.app_cfg(sb.load_db())["devs"][NW].get("dm") == 1 and sb.app_cfg(sb.load_db()).get("gift_dm"))

print("— programma okap bilýärmi (Sub.decode ýaly) —")
t = sb.app_dec(FID, out["n/sub"]); y = next(l for l in t.split("\n") if l.startswith("#tvy:")).split(" "); cfg = sb.app_cfg(sb.load_db())
pl = sb.app_dec(sb.app_y_key(FID, y[2], int(y[3])), y[4]); cs = [l for l in pl.split("\n") if "://" in l]
check("#tvy açylýar, mugt kodlaryň hemmesi bar", len(cs) >= N - 1, len(cs)); check("Premium kodlar açykda däl", not any("5.9.4." in c for c in cs))
x = next(l for l in t.split("\n") if l.startswith("#tvx:")).split(" "); xs = sb.app_dec(FID, x[2])
check("#tvx (köne wersiýalar) açylýar, mugt + 20 Premium", len(xs.split("\n")) == len(cs) + 20, len(xs.split("\n")))

print("— zaýyf telefon baly —")
def cmset(rows, t=None):   # {telefon: (işleýän kodlar, işlemeýän kodlar)}
    C = {}
    for d_, (ok, no) in rows.items():
        for i in ok: C.setdefault(hp(i), {})[d_] = (90, t or time.time())
        for i in no: C.setdefault(hp(i), {})[d_] = (-1, t or time.time())
    sb.RUN["cm"] = C; [sb.RUN.pop(k_, None) for k_ in ("weak", "cm_bad", "red_bad")]
rows = {f"g{k}": (set(range(100)) - {120}, set(range(100, 140))) for k in range(20)}              # güýçli telefonlar: 0–99 işleýär
rows.update({f"z{k}": ({100, 101, 102}, set(range(140)) - {100, 101, 102}) for k in range(8)})   # zaýyf: diňe 100, 101, 102
cmset(rows); w = sb.app_weak()
check("zaýyf telefonda işleýän kod güýçli telefonda işleýäninden öňde", w["sc"][hp(100)] > w["sc"][hp(5)] > w["sc"][hp(130)], f"{w['sc'][hp(100)]:.2f} > {w['sc'][hp(5)]:.2f} > {w['sc'][hp(130)]:.2f}")
rows2 = {f"g{k}": (set(range(100)), set(range(100, 140))) for k in range(60)}; rows2.update({f"z{k}": ({100, 101}, set(range(140)) - {100, 101}) for k in range(5)})
cmset(rows2); b = sb.app_cm_bad()
check("5 zaýyf telefonda işleýän kod (umumy 8%) gizlenmeýär, hiç ýerde işlemeýän — gizlenýär", hp(100) not in b and hp(130) in b, len(b))
cmset(rows); L = [sb.app_x_hp(c) for c in sb.hunt_codes({})]
S["pool"].update({hp(i): {"c": code(i), "g": 3, "d": ["a", "b"], "ta": int(now), "tl": int(now), "tm": 50 + i, "ts": int(now), "ok": int(now)} for i in range(200)})
L = [sb.app_x_hp(c) for c in sb.hunt_codes({})]
check("150-lik sanawda zaýyf telefonlaryň kodlary öňde", set(L[:3]) == {hp(100), hp(101), hp(102)}, L[:3] and len(L))

print("— boş telefon —")
sb.RUN["blank"] = {}; [sb.RUN.pop(k_, None) for k_ in ("cm", "weak", "cm_bad")]
A(lambda a: a.__setitem__("hp_ms", {hp(i): [80, int(time.time()) - 900, int(time.time()) - 900, 0, []] for i in range(N)}))
pr = {hp(i): -1 for i in range(132)}; pr[hp(7)] = 300
sb.app_x_report("bosdev000001", dict(pr), "1.48.9"); sb.app_x_report("bosdev000002", dict(pr), "1.48.9"); sb.app_mut_flush(); hm = sb.app_cfg(sb.load_db())["hp_ms"]
check("1/132 ms beren telefon: n/a-lary ýazylmady, ms-i ýazyldy", hm[hp(3)][0] == 80 and hm[hp(7)][0] == 300)
check("ortaça ms-e hem n/a goşulmady", hp(3) not in sb.RUN["cm"] and hp(7) in sb.RUN["cm"])
check("şol ýeke-täk kod zaýyf telefon balyny alýar", sb.app_weak()["sc"].get(hp(7), 0) > 0.9 or sb.app_weak()["avg"] == 1.0)
pr2 = {hp(i): (90 if i < 60 else -1) for i in range(132)}; sb.app_x_report("gowdev000001", pr2, "1.48.9"); sb.app_mut_flush()
check("adaty telefonyň n/a-sy hasaba alynýar", sb.app_cfg(sb.load_db())["hp_ms"][hp(100)][0] == -1)
for k in range(12): sb.app_blank(f"kop{k:09d}", pr)
check("telefonlaryň ýarysyndan köpi boş (kodlar hakykatdan bloklandy) — n/a ýene hasaba alynýar", sb.app_blank("kop999999999", pr) is False)
check("az kodly hasabat (birikip durka 1 kod) — düzgün degmeýär", sb.app_blank("d1", {hp(1): -1}) is False)

print("— #tvtop —")
[sb.RUN.pop(k_, None) for k_ in ("cm", "weak", "red", "red_h", "red_c", "red_bad", "blank")]
fu = {hp(i): {f"u{i}_{k}": [int(time.time()), 10] for k in range(3 + i)} for i in range(14)}; fu[hp(50)] = {"ýeke": [int(time.time()), 900]}
A(lambda a: a.__setitem__("fuse", fu)); a_ = sb.app_cfg(sb.load_db()); sb.APP_USE_TOP = 10; T = sb.app_use_top(a_)
check("10 kod, ýeke telefonyň kody ýok, tertip durnukly", len(T) == 10 and hp(50) not in T and T == sorted(T), len(T))
sb.RUN["cm"] = {hp(13): {f"d{k}": (-1 if k < 9 else 80, time.time()) for k in range(12)}}; sb.RUN.pop("weak", None)
check("telefonlaryň ýarysyndan azynda ms berýän kod — ýok", hp(13) not in sb.app_use_top(a_))
A(lambda a: a.__setitem__("fuse", {hp(50): {"ýeke": [int(time.time()), 9]}})); check("başga hiç kim ulanmasa — ýeke telefonyňky hem bolýar", sb.app_use_top(sb.app_cfg(sb.load_db())) == [hp(50)])
A(lambda a: a.__setitem__("fuse", fu))

print("— gyzyl depderi —")
sb.APP_NEW_OK = True; t = time.time() - 4000
def conn(d_, h_, at, fr=True, ver="1.48.9"): sb.app_red_conn(d_, {"hp": h_, "fr": fr, "ver": ver, "w": "top", "ts": int(at)}, at)
# 1.50.3: «rv» — telefon asylan birikmäni şol serwere özi täzeledi
_rv = sb.RUN.get("rv"); sb.RUN["rv"] = []; assert sb.rv_txt() == ""; [sb.app_rv("d%d" % i, {"hp": "1.1.1.1:443", "w": w_, "ok": o_}) for i, (w_, o_) in enumerate([("net", 1), ("net", 0), ("miss", 1), ("hack", 1)])]
assert len(sb.RUN["rv"]) == 3 and "<b>1</b>/2" in sb.rv_txt() and "<b>1</b>/1" in sb.rv_txt(), sb.rv_txt(); [sb.app_rv("d", {"w": "net"}) for _ in range(1100)]; assert len(sb.RUN["rv"]) == sb.DIAG_CAP["rv"]
_se = sb.RUN.get("seen"); sb.RUN["rv"], sb.RUN["seen"] = [], {}; asyncio.run(fl({"dev": "00000000a007", "k": "rv", "hp": "1.1.1.1:443", "w": "miss", "ok": 1, "ver": "1.50.3"}))   # hakyky ýol bilen
check("«rv» hakyky ýoldan geçýär, hasabat hatarynda, adamy «programmada» diýip sanamaýar", len(sb.RUN["rv"]) == 1 and "rv" in sb.LANE_TELE and "00000000a007" not in sb.RUN["seen"], sb.RUN["rv"]); sb.RUN["seen"] = _se or {}; sb.RUN["rv"] = _rv or []
def red(d_, h_, at, why=None): return sb.app_red_pr(d_, {"p": {h_: -1}, "ts": int(at), **({"why": why} if why else {})}, at)
for k in range(10): conn(f"r{k}", hp(12), t)
R = [red(f"r{k}", hp(12), t + 200 + k, "dns" if k % 2 else None) for k in range(6)]
check("birikenden soň gyzyl ýazyldy", all(R) and len(sb.RUN["red"]) == 6)
check("şol birikmede ikinji gyzyl — hasap däl", red("r0", hp(12), t + 600) is False)
check("başga koduň hasabaty / köp kodly hasabat — hasap däl", red("r7", hp(11), t + 100) is False and sb.app_red_pr("r7", {"p": {hp(12): -1, hp(11): -1}}, t) is False)
conn("r0", hp(12), t + 700); check("täze birikmede — ýene", red("r0", hp(12), t + 1000) is True)
check("sebäp we wagt", sb.RUN["red"][1]["why"] == "dns" and sb.RUN["red"][0]["s"] == 200)
sb.app_red_mt("r1", 60000, t + 210); sb.app_red_mt("r2", 60000, t + 900)
check("5 minutdan irki «use» hasap däl, soňkusy — ýalňyş gyzyl", sb.app_red_use("r3", hp(12), t + 300) is False and sb.app_red_use("r3", hp(12), t + 203 + 400) is True)
sb.RUN.pop("red_bad", None); check("köp gyzyl bolýan serwer #tvtop-dan çykýar", hp(12) in sb.app_red_bad(t + 1500) and hp(12) not in sb.app_use_top(sb.app_cfg(sb.load_db()), None, t + 1500))
sb.RUN.pop("red_bad", None); check("3 sagatdan soň ýene synanyşylýar", hp(12) not in sb.app_red_bad(t + 5 * 3600)); sb.RUN.pop("red_bad", None)
# 26.12.2026: IP bloky (/24 + port) boýunça — bir serwerde birikme az, bilelikde görünýär
_sv = {k_: sb.RUN.get(k_) for k_ in ("red", "red_h", "hp_ty", "free_hps")}; [sb.RUN.pop(k_, None) for k_ in ("red_g", "red_bad")]
def grp(*g_, now=t + 2000):
    """(IP başy, port, birikme, gyzyl, telefon)."""
    sb.RUN["red_h"] = [(now - 600, f"{p_}.{i % 9 + 1}:{q_}", True) for p_, q_, n_, r_, d_ in g_ for i in range(n_)]
    sb.RUN["red"] = [{"t": now - 500, "hp": f"{p_}.{i % 9 + 1}:{q_}", "dev": f"g{i % d_}", "fr": True, "ver": "1", "w": "free", "s": 80, "why": "", "use": 0} for p_, q_, n_, r_, d_ in g_ for i in range(r_)]
    sb.RUN.pop("red_bad", None); e_ = sb.RUN.get("red_g"); sb.RUN["red_g"] = (0, e_[1]) if e_ else None; return sb.app_red_grp(now)
sb.RUN["hp_ty"] = {f"192.0.2.{i}:19999": "ss:19999" for i in range(1, 30)}
ok_ = ("198.51.100", 443, 1000, 80, 50); g_ = grp(("192.0.2", 19999, 300, 90, 40), ok_)
check("köp kesilýän blok tapyldy, sagdyny — ýok", g_ == {"192.0.2.*:19999": (90, 300)}, g_)
check("blokdaky hemme kod #tvtop-a girmeýär (öz birikmesi bolmasa hem)", {f"192.0.2.{i}:19999" for i in range(1, 30)} == sb.app_red_bad(t + 2000))
check("/kirmizi blogy görkezýär", "192.0.2.*:19999" in sb.kirmizi_txt(t + 2000) and "🚧" in sb.kirmizi_txt(t + 2000))
check("%14–20 — öňden bellikli bolsa galýar", "192.0.2.*:19999" in grp(("192.0.2", 19999, 300, 50, 40), ok_)); check("%14-den az — çykdy", not grp(("192.0.2", 19999, 300, 36, 40), ok_))
check("%14–20 — täze girmeýär", not grp(("192.0.2", 19999, 300, 50, 40), ok_)); check("az birikme / az telefon — netije ýok", not grp(("192.0.2", 19999, 50, 30, 30), ok_) and not grp(("192.0.2", 19999, 300, 90, 5), ok_))
check("hat umumy erbet (hemmesi %30) — hiç kim günäli däl", not grp(("192.0.2", 19999, 300, 90, 40), ("198.51.100", 443, 1000, 300, 50)))
check("birnäçe erbet blok biri-birini gizlemeýär", len(grp(*[(f"192.0.{k_}", 19999, 300, 84, 40) for k_ in range(2, 7)], ok_)) == 5)
sb.RUN["hp_ty"] = {f"192.0.2.{i}:19999": "hy2:19999" for i in range(1, 30)}; sb.RUN.pop("red_g", None); check("Hysteria — düzgün oňa hem degişli (öňkülik aýryldy)", "192.0.2.*:19999" in grp(("192.0.2", 19999, 300, 90, 40), ok_))
[sb.RUN.__setitem__(k_, v_) if v_ is not None else sb.RUN.pop(k_, None) for k_, v_ in _sv.items()]; [sb.RUN.pop(k_, None) for k_ in ("red_g", "red_bad")]
sb.RUN["notm"] = (time.time(), {"das1"}); conn("das1", hp(1), time.time()); check("Türkmen internetinde däl telefon — hasap däl", "das1" not in sb.RUN["red_c"])

print("— ortaça ms sanawyň içinde (#tvms, 1.48.12) —")
def yopen():
    """Telefonyň görýän içi: (#tvy-niň içi, Premium zarpynyň içi)."""
    c_ = sb.app_cfg(sb.load_db()); tx = sb.app_dec(FID, out["n/sub"]); yl = next(l for l in tx.splitlines() if l.startswith("#tvy:")).split()
    y = sb.app_dec(sb.app_y_key(FID, yl[2], yl[3]), yl[4]); pk = next(l for l in y.splitlines() if l.startswith("#tvpk:")).split(); pb = next(l for l in y.splitlines() if l.startswith("#tvpb:")).split()[1]
    ck = sb.hmac.new(sb.app_ysec(c_), ("ck|" + pk[1]).encode(), sb.hashlib.sha256).digest().hex(); return tx, y, sb.app_dec(ck, pb)
msof = lambda x: {kv.rsplit("=", 1)[0]: int(kv.rsplit("=", 1)[1]) for l in x.splitlines() if l.startswith("#tvms:") for kv in l.split()[1].split(",")}
sb.fs_write = fsw; sb.RUN.pop("weak", None); sb.RUN["cm"] = {}; sb.RUN["cm_last"] = {hp(i): 100 + i for i in range(20, 60)}; prhp = sb.app_x_hp(sb.fetch_codes("x")[2]); sb.RUN["cm_last"][prhp] = 234
A(lambda a: a.__setitem__("psubs", ["http://prem.example/x"])); sync(); tx, y, pr = yopen(); fm, pm = msof(y), msof(pr)
_rb, _f = sb.app_red_bad, next(l for l in y.splitlines() if l.startswith("#tvfree:")).split(" ", 1)[1].split(","); _s1 = sb.RUN.get("sub_dig"); sb.app_red_bad = lambda n=None: {_f[0], "192.0.2.77:1"}
sync(); tx_, y_, pr_ = yopen(); sb.app_red_bad = _rb
check("#tvred — diňe şifrli bölekde, diňe Free kodlar; sanaw işareti (sv) üýtgemeýär", f"#tvred: {_f[0]}" in y_.splitlines() and "#tvred" not in tx_ and f"#tvred: {_f[0]}" not in y.splitlines() and "#tvred:" in sb.SV_SOFT and sb.RUN.get("sub_dig") == _s1, (sb.RUN.get("sub_dig"), _s1)); sync()
inl = set(l.split(" ", 1)[1] for l in y.splitlines() if l.startswith("#tvfree:")).pop().split(",")
check("mugt serwerleriň ortaça ms-i #tvy içinde, diňe sanawdakylar", 12 <= len(fm) <= 40 and set(fm) <= set(inl), len(fm))
check("Premium ms-i diňe Premium zarpynda", prhp in pm and pm[prhp] == 230 and prhp not in y and prhp not in tx, pm.get(prhp))
check("ms 10-a tegelenen", all(v % 10 == 0 for v in fm.values()))
b0, s0 = sb.RUN["sub_dig"], out["n/sub"]; sb.RUN["cm_last"][hp(30)] += 90; sb.RUN["cm_last"][prhp] = 480; sync(); assert msof(yopen()[2])[prhp] == 480
check("ms üýtgedi — «täzele» belgisi üýtgemedi (telefonlar boş ýere ýüklemesin)", sb.RUN["sub_dig"] == b0)
fr_ = [h for h in inl if h.startswith("5.9.0.")][:30]
sb.RUN["cm_last"] = {fr_[0]: 80}; tn = time.time(); sb.RUN["cm"] = {fr_[1]: {f"d{i}": (400 + i if i < 5 else -1, tn) for i in range(40)}, fr_[2]: {"d1": (90, tn), "d2": (-1, tn), "d3": (-1, tn)}}; sb.RUN.pop("weak", None)
l_ = msof("\n".join(sb.app_ms_line(fr_, [fr_[3]], {fr_[3]: [150, int(tn), int(tn), 0, []], fr_[4]: [60, int(tn), int(tn), 0, []]})))
check("ulanylýan (top) hem, ≥3 telefonda işlän hem girýär; 1 telefonlyk — ýok", set(l_) == {fr_[0], fr_[1], fr_[3]} and l_[fr_[1]] == 400, l_)
sb.RUN["cm"] = {}; sb.RUN["cm_last"] = None; sb.RUN.pop("weak", None)
check("bot ýaňy açyldy — soňky 3 sagatdaky ms-ler", msof("\n".join(sb.app_ms_line(fr_, [], {fr_[4]: [60, int(tn), int(tn), 0, []], fr_[5]: [60, int(tn) - 5 * 3600, int(tn) - 5 * 3600, 0, []]}))) == {fr_[4]: 60})
check("maglumat ýok — setir ýok", sb.app_ms_line(fr_, [], {}) == [])

print("— ýaşyl Hysteria Premium-da hem, gulply (26.12.2026) —")
import json
hh = lambda i: f"5.8.0.{i}:443"; hc = lambda i: f"hy2://pw{i}@{hh(i)}?sni=a.com#x"; tn = int(time.time())
S["pool"].update({hh(i): {"c": hc(i), "g": 3, "d": ["a", "b"], "ta": tn, "tl": tn, "tm": 150, "ts": tn, "ok": tn} for i in (1, 2, 3)}); A(lambda a: a.setdefault("hp_ms", {}).update({hh(i): [150, tn, tn, 0, []] for i in (1, 2, 3)}))
def hcm(*ms): sb.RUN["cm"] = {hh(i + 1): {f"d{k}": (m_, time.time()) for k in range(3)} for i, m_ in enumerate(ms)}; [sb.RUN.pop(k_, None) for k_ in ("weak", "cm_bad", "red_bad")]
def seen_by():   # (Premium-syz telefonyň gören zatlary, Premium-ly telefonyň #tvboth-y)
    tx, y, pr = yopen(); pv = next(l for l in y.splitlines() if l.startswith("#tvpv:")).split(" ", 1)[1]; nm = json.loads(base64.urlsafe_b64decode(pv + "=" * (-len(pv) % 4)))
    bl = [l.split(" ", 1)[1].split(",") for l in pr.splitlines() if l.startswith("#tvboth:")]; return tx, y, pr, nm, (bl[0] if bl else [])
free_l = lambda y: next(l for l in y.splitlines() if l.startswith("#tvfree:")).split(" ", 1)[1].split(",")
hcm(150, 600, 1200); sync(); tx, y, pr, nm, bl = seen_by(); hyc = [l for l in y.splitlines() if l.startswith("hy2://")]
check("üç Hysteria hem Free-de açyk", {sb.app_x_hp(c) for c in hyc} == {hh(1), hh(2), hh(3)} and {hh(1), hh(2), hh(3)} <= set(free_l(y)), len(hyc))
check("Premium açary bar telefon: Premium-da hem diňe ýaşyly görünýär", bl == [hh(1)], bl)
check("Premium-syz telefon: Premium-da diňe ady (gulply), salgysy / «hem Premium-da» belligi hiç ýerde ýok", sum(n[0] == "hy2" for n in nm) == 1 and not any("5.8.0." in json.dumps(n) for n in nm) and "#tvboth" not in y and "#tvboth" not in tx, [n for n in nm if n[0] == "hy2"])
gm = [c for c in hyc if "%F0%9F%8E%AE" in c]; check("gulply at: baýdak bar, PUBG belligi ýok (Premium-ly telefonda-da adaty sanawda), Free-däki öz ady üýtgemedi", bool(gm) and all("%F0%9F%8E%AE" not in n[1] and "PUBG" not in n[1] and re.match("[\U0001F1E6-\U0001F1FF]{2} ", sb.urllib.parse.unquote(n[1])) for n in nm if n[0] == "hy2"), (len(gm), [sb.urllib.parse.unquote(n[1]) for n in nm if n[0] == "hy2"]))
check("Premium-yň öz kodlary Free-de ýok (öňki ýaly)", not {sb.app_x_hp(c) for c in pr.splitlines() if "://" in c} & set(free_l(y)))
check("kanal hasaby (/natest) üýtgemedi: üçlük, Hysteria goşulmady", len(sb.RUN["fin_lists"]) == 3 and hh(1) not in sb.RUN["fin_lists"][1] and sb.RUN["hy_prem"] == [hh(1)])
sv = sb.RUN["sub_dig"]; hcm(600, 600, 1200); sync(); check("ýaşyllygy gitdi — Premium-dan çykýar, Free-de galýar, telefonlara «täzele» diýilmeýär", seen_by()[4] == [] and hh(1) in free_l(seen_by()[1]) and sb.RUN["sub_dig"] == sv, sb.RUN.get("hy_prem"))
hcm(150, 150, 1200); sync(); check("ikisi ýaşyl — ikisi hem", set(seen_by()[4]) == {hh(1), hh(2)} and sb.RUN["sub_dig"] == sv)
sb.RUN.pop("hy_prem", None); sb.RUN["cm"] = {}; sb.RUN.pop("weak", None); sync(); a1 = seen_by(); hcm(150, 150, 1200); sync(); check("bot täzeden açyldy: ölçeg gelýänçä diňe Free-de, soň ýene ikisinde", a1[4] == [] and hh(1) in free_l(a1[1]) and set(seen_by()[4]) == {hh(1), hh(2)})
A(lambda a: a.__setitem__("prem_own", True)); sync(); a2 = seen_by(); x = sb.hy_stat(); check("«Premium: diňe abuna» açyk — goşulmaýar, /hysteria sebäbini aýdýar", a2[4] == [] and not any(n[0] == "hy2" for n in a2[3]) and sb.RUN["hy_prem"] == [] and "KONMUYOR" in x)
A(lambda a: a.pop("prem_own", None)); sync(); check("öçürilende ýene goşulýar", set(seen_by()[4]) == {hh(1), hh(2)} and "Hysteria: 2 " in sb.hy_stat(), sb.hy_stat())
[S["pool"].pop(hh(i), None) for i in (1, 2, 3)]; [sb.RUN.pop(k_, None) for k_ in ("cm", "weak", "hy_prem")]; sync()

print("— buýruklar —")
class B:
    def __init__(s): s.o = []
    async def send_message(s, uid, t, **k): s.o.append(t)
class O: pass
def run(fn, uid=111):
    u, c = O(), O(); u.effective_user = O(); u.effective_user.id = uid; c.bot = B(); c.args = []; asyncio.run(fn(u, c)); return "\n".join(c.bot.o)
def html_ok(x):
    st = []
    for m in re.finditer(r"<(/?)([a-z]+)[^>]*>", x):
        if m[1]:
            if not st or st.pop() != m[2]: return False
        else: st.append(m[2])
    return not st
x = run(sb.cmd_kirmizi); print(x); check("/kirmizi", html_ok(x) and "Bağlanma" in x and len(x) < 4096)
cmset(rows); sb.RUN["blank"] = {"bos1": (time.time(), True)}; sync(); x = run(sb.cmd_zayif); print(x); check("/zayif", html_ok(x) and "Zayıf telefonlar" in x and "Tür" in x and len(x) < 4096)
for k_ in ("red", "red_h", "red_c", "cm", "weak", "blank"): sb.RUN.pop(k_, None)
check("maglumat ýok wagty hem jogap berýär", "gelmedi" in run(sb.cmd_kirmizi) and "yok" in run(sb.cmd_zayif))
check("başga adama jogap ýok", run(sb.cmd_kirmizi, 5) == "" and run(sb.cmd_zayif, 5) == "")
check("CMD_HELP", "kirmizi" in sb.CMD_HELP and "zayif" in sb.CMD_HELP)
# 1.48.10: täze baş ekranyň ýerleşişi AI-a diňe şol wersiýa çap edilenden soň ýa-da soraýanda şol wersiýa bolsa berilýär (test wersiýasyny ile aýtmasyn)
hr = lambda v, ver="": "BAŞ SAHYPADA DÜWMELERIŇ ÝERI" in sb.app_ai_rules_base({"upd_link": {"ver": v}}, ver)
check("AI: çap edilmedik wersiýa aýdylmaýar", not hr("1.48.9") and not hr("1.48.9", "1.48.9") and not hr("", None) and "1.48.10" not in sb.app_ai_rules_base({"upd_link": {"ver": "1.48.9"}}))
check("AI: täze ekranly ulanyja täze ýerler", hr("1.48.9", "1.48.10") and hr("1.48.9", "1.49.0"))
check("AI: çap edilenden soň hemmelere", hr("1.48.10") and hr("1.48.11", "1.47.92"))
wk = lambda v, ver="": "INTERNETI GOWŞAK" in sb.app_ai_rules_base({"upd_link": {"ver": v}}, ver)
check("AI: zaýyf internet düzgüni diňe 1.48.12-den", not wk("1.48.11", "1.48.11") and wk("1.48.11", "1.48.12") and wk("1.48.12"))
print(res); sys.exit(1 if res[1] else 0)
