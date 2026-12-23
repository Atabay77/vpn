# Global chat Google-da (Firebase) — bot synagy (sahte relay / Firestore / FCM). Ulanylyşy: python3 tools/test_gchat_bot.py /tmp/w_gc
import os, sys, json, time, asyncio, importlib.util, shutil, io, urllib.request
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k")
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk").items(): setattr(sb, k, W + "/" + v)
sb.GC_ROWS_FILE = W + "/gc_rows.json"
ok = [0, 0]
def check(n, c): ok[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n)
FID = "1AbCdEfGhIjKlMnOpQrStUvWxYz012345"
sb.mutate(lambda d: d.setdefault("app", {}).update({"fid": FID, "relay": "http://relay.test", "fs_mode": "vps"}))
sb.fs_token = lambda: "SA"; sb.fcm_token = lambda: "FCM"
REQ = []; DOCS = {}; SEQ = [0]; SQF = {}; DBN = [""]
class R:
    def __init__(s, code, body): s.status = code; s._b = body.encode() if isinstance(body, str) else body
    def read(s, n=-1): b = s._b; s._b = b""; return b
    def __enter__(s): return s
    def __exit__(s, *a): return False
def fake(req, timeout=0, **k):
    url = req.full_url if hasattr(req, "full_url") else req; body = req.data.decode() if getattr(req, "data", None) else ""
    REQ.append((req.get_method(), url, body, dict(req.header_items())))
    if url.startswith("http://relay.test/"):
        SEQ[0] += 1; return R(200, json.dumps({"id": "r%d" % SEQ[0], "time": 1700000000 + SEQ[0], "message": body}))
    if url.startswith("https://fcm.googleapis.com/"): return R(200, "{}")
    if "firestore.googleapis.com" in url:
        if DBN[0] and f"/databases/{DBN[0]}/" not in url: raise urllib.error.HTTPError(url, 404, "nf", {}, io.BytesIO(b'{"error":{"message":"The database (default) does not exist for project"}}'))
        if url.split("?")[0].endswith(":commit"):
            j = json.loads(body); key = "key=" in url
            for w in j["writes"]:
                if "delete" in w: DOCS.pop(w["delete"].split("/documents/")[1], None); continue
                p = w["update"]["name"].split("/documents/")[1]; b = w["update"]["fields"]["b"]["stringValue"]
                if key and (not p.startswith("gq/") or not b.startswith("v1.")): raise urllib.error.HTTPError(url, 403, "denied", {}, io.BytesIO(b'{"error":{"message":"PERMISSION_DENIED"}}'))
                DOCS[p] = b
                if "sq" in w["update"]["fields"]: SQF[p] = int(w["update"]["fields"]["sq"]["integerValue"])
            return R(200, "{}")
        if url.split("?")[0].endswith(":runQuery"):
            return R(200, json.dumps([{"document": {"name": "projects/p/databases/(default)/documents/" + p, "fields": {"b": {"stringValue": b}, "t": {"timestampValue": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}}}} for p, b in sorted(DOCS.items()) if p.startswith("gq/")]))
        if req.get_method() == "GET":
            p = url.split("/documents/")[1].split("?")[0]
            if p not in DOCS: raise urllib.error.HTTPError(url, 404, "nf", {}, io.BytesIO(b"{}"))
            return R(200, json.dumps({"fields": {"b": {"stringValue": DOCS[p]}}}))
    raise RuntimeError("unexpected " + url)
import urllib.error
sb.urllib.request.urlopen = fake
def fcm_msgs(): return [json.loads(b)["message"] for m, u, b, h in REQ if u.startswith("https://fcm.googleapis.com/") and "validate_only" not in b]
def wait_pool(): sb.GC_POOL.submit(lambda: None).result(); time.sleep(0.05)
GT = sb.app_topic(FID) + "g"

# 1) Google sazlanmadyk — öňki ýaly, FCM ýok
sb.ntfy_pub(GT, sb.app_enc(FID, json.dumps({"i": "a00000000001", "t": "salam", "id": "x1"}))); wait_pool()
check("sazlanmadyk: relay-a goýuldy, FCM ýok", any(u.startswith("http://relay.test/") for _, u, _, _ in REQ) and not fcm_msgs())
check("sazlanmadyk: #tvgc ýok", not any(l.startswith("#tvgc") for l in sb.app_meta(sb.app_cfg(sb.load_db_ro()))))
# 2) sazlandy, barlag
G = {"proj": "tvchat-1", "key": "AIza" + "x" * 35, "app": "1:123456789:android:abcdef12", "db": "(default)", "on": True, "ok": False}
sb.app_mut(lambda x: x.__setitem__("gc", dict(G)))
res = sb.gc_check(sb.app_cfg(sb.load_db_ro())["gc"])
for r in res: print("   ", r)
check("gc_check: 6 ädim, hemmesi ✅", len(res) == 6 and all(r[1] for r in res))
check("gc_check: barlag resminamalary galmady (gs/test)", "gs/test" not in DOCS)
check("barlagdan öň #tvgc ýok", not any(l.startswith("#tvgc") for l in sb.app_meta(sb.app_cfg(sb.load_db_ro()))))
sb.app_mut(lambda x: x["gc"].__setitem__("ok", True))
meta = sb.app_meta(sb.app_cfg(sb.load_db_ro()))
check("#tvgc meta: taslama açar app", f"#tvgc: tvchat-1 {G['key']} {G['app']}" in meta)
DOCS.clear()
for p in [p for p in DOCS]: DOCS.pop(p)
# 3) chat setiri → FCM topic (relay kimligi bilen)
REQ.clear(); body = sb.app_enc(FID, json.dumps({"i": "a00000000001", "n": "Aý", "t": "salam", "id": "g1"}))
sb.ntfy_pub(GT, body); wait_pool()
fm = fcm_msgs()
row = json.loads(fm[0]["data"]["r"]) if fm and "r" in fm[0]["data"] else {}
check("FCM topic = chat konusy, k=gr", len(fm) == 1 and fm[0]["topic"] == GT and fm[0]["data"]["k"] == "gr")
check("setir: relay id + time + message + sq", row.get("id", "").startswith("r") and row.get("message") == body and row.get("sq") == sb.GC["sq"] and row.get("time", 0) > 1700000000)
check("FCM: normal ileri tutma, TTL 60s", fm and fm[0]["android"] == {"priority": "normal", "ttl": "60s"})
# 4) başga konu (m, d…) — FCM ýok
REQ.clear(); sb.ntfy_pub(sb.app_topic(FID) + "d" + "a00000000001", "x"); sb.ntfy_pub(sb.app_topic(FID) + "m", "x"); wait_pool()
check("başga konular FCM-e gitmeýär", not fcm_msgs())
# 5) uly setir — diňe sq
REQ.clear(); sb.ntfy_pub(GT, "v1." + "A" * 5000); wait_pool()
fm = fcm_msgs()
check("uly setir: FCM-de diňe sq (≤4KB)", len(fm) == 1 and "r" not in fm[0]["data"] and fm[0]["data"]["sq"] == str(sb.GC["sq"]))
# 6) pozmak setiri hem gidýär
REQ.clear(); sb.ntfy_pub(GT, sb.app_enc(FID, json.dumps({"del": "g1"}))); wait_pool()
check("del setiri hem FCM-e", len(fcm_msgs()) == 1)
# 7) gs/last
sb.GC["snap_at"] = 0; sb.gc_snap_once()
d = json.loads(DOCS.get("gs/last", "{}"))
check("gs/last: sq + soňky setirler", d.get("sq") == sb.GC["sq"] and len(d.get("l", [])) == min(len(sb.GC["rows"]), sb.GC_SNAP_N) and d["l"][-1]["sq"] == sb.GC["sq"])
check("gs/last: aýry sq meýdany (telefon mask bilen okaýar)", SQF.get("gs/last") == sb.GC["sq"])
check("gs/last: pozulanlar (d) — g1", d.get("d") == ["g1"])
n0 = sum(1 for m, u, b, h in REQ if "gs/last" in b); sb.gc_snap_once()
check("gs/last: üýtgeme ýok bolsa ýazylmaýar", sum(1 for m, u, b, h in REQ if "gs/last" in b) == n0)
sb.ntfy_pub(GT, body); sb.gc_snap_once()
check("gs/last: 3 sn-dan öň gaýtadan ýazylmaýar", sum(1 for m, u, b, h in REQ if "gs/last" in b) == n0)
check("gc_rows.json saklandy (gs/last bilen)", json.load(open(sb.GC_ROWS_FILE))["sq"] == d["sq"])
# 8) gq/ → bot (gp) → pozulýar
got = []
async def fake_safe(app, fid, o): got.append(o)
sb.app_on_msg_safe = fake_safe
async def t8():
    sb.GC["loop"] = asyncio.get_running_loop(); sb.GC["app"] = None
    env = {"k": "gp", "r": {"i": "a00000000001", "n": "Aý", "t": "salam", "id": "abcdefabcdefabcdefab"}, "dev": "a00000000001", "ver": "1.47.95", "ts": int(time.time())}
    DOCS["gq/q1"] = sb.app_enc(FID, json.dumps(env)); DOCS["gq/q2"] = sb.app_enc(FID, json.dumps({"k": "ping", "dev": "a00000000001"})); DOCS["gq/q3"] = "v1.zibil"
    n = await asyncio.to_thread(sb.gc_poll_once, sb.app_cfg(sb.load_db_ro())["gc"], FID)
    await asyncio.sleep(0.2)
    return n
n = asyncio.run(t8())
check("gq: 3 resminama okaldy", n == 3)
check("gq: diňe gp bota berildi (_src=google, _rt)", len(got) == 1 and got[0]["k"] == "gp" and got[0]["_src"] == "google" and got[0]["_rt"] > 0)
check("gq: hemmesi pozuldy (ýalňyşlar hem)", not [p for p in DOCS if p.startswith("gq/")])
check("gq: ret sanalýar", sb.GC["st"]["q_bad"] == 2)
got.clear(); sb.GC["loop"] = None
async def t8b():
    sb.GC["loop"] = asyncio.get_running_loop()
    env = {"k": "gp", "r": {"i": "a00000000001", "t": "köne", "id": "bbbbbbbbbbbbbbbbbbbb"}, "dev": "a00000000001"}
    await asyncio.to_thread(sb.gc_take, FID, "gq/old1", sb.app_enc(FID, json.dumps(env)), time.time() - 3600)
    await asyncio.sleep(0.2)
asyncio.run(t8b())
check("gq: 10 minutdan köne habar goýulmaýar", not got and sb.GC["st"].get("old") == 1)
check("gündelik hasap: telefon ýazgylary + gs/last + pozmak", sb.GC["day"].get("q", 0) >= 4 and sb.GC["day"].get("snap", 0) >= 1 and sb.GC["day"].get("del", 0) >= 4)
# 9) kapat — #tvgc ýok, FCM ýok
sb.app_mut(lambda x: x["gc"].__setitem__("on", False)); REQ.clear(); sb.ntfy_pub(GT, body); wait_pool()
check("kapat: FCM ýok, #tvgc ýok", not fcm_msgs() and not any(l.startswith("#tvgc") for l in sb.app_meta(sb.app_cfg(sb.load_db_ro()))))
# 10) fcm_push (bir telefon) — Google chat taslamasy
sb.app_mut(lambda x: (x["gc"].__setitem__("on", True), x.__setitem__("fcm", {"a00000000001": "t" * 80})))
REQ.clear(); sb.fcm_push("a00000000001", {"k": "dm"})
check("fcm_push: gc taslamasy ulanylýar", any("/projects/tvchat-1/messages:send" in u for _, u, _, _ in REQ))
# 11) baza ady «default» (Firebase käwagt şeýle döredýär) — barlag özi tapýar, #tvgc-de 4-nji meýdan
DBN[0] = "default"; DOCS.clear()
g2 = dict(G, db="(default)"); res = sb.gc_check(g2)
check("gc_check: «default» bazasy tapyldy", all(r[1] for r in res) and g2["db"] == "default")
sb.app_mut(lambda x: x["gc"].update({"db": "default", "ok": True, "on": True}))
check("#tvgc: 4-nji meýdan baza ady", any(l.endswith(" default") and l.startswith("#tvgc:") for l in sb.app_meta(sb.app_cfg(sb.load_db_ro()))))
DBN[0] = ""
# 12) /gfire buýrugy (sahte Telegram) — HTML ýalňyşsyz, açarly habar pozulýar
import html.parser
SENT = []; DELD = []
class Bot:
    async def send_message(self, uid, t, parse_mode=None, **k): SENT.append(t)
class Msg_:
    async def delete(self): DELD.append(1)
class U: effective_user = type("X", (), {"id": 111})(); effective_message = Msg_()
class C:
    def __init__(s, a): s.args = a; s.bot = Bot()
sb.ORIG_ADMINS.add(111); sb.audit = lambda *a: None
def html_ok(t):
    allowed = {"b", "i", "code", "pre", "blockquote", "a", "u", "s"}; st = []
    class P(html.parser.HTMLParser):
        def handle_starttag(s, tag, a): assert tag in allowed, tag; st.append(tag)
        def handle_endtag(s, tag): assert st and st.pop() == tag, tag
    P().feed(t); return not st
asyncio.run(sb.cmd_gfire(U(), C([])))
check("/gfire ýagdaý: HTML dogry", SENT and html_ok(SENT[-1]) and "Global chat Google" in SENT[-1])
sb.app_mut(lambda x: x.pop("gc", None)); DOCS.clear()
asyncio.run(sb.cmd_gfire(U(), C(["tvchat-2", "AIza" + "y" * 35, "1:123456789:android:abcdef12"])))
a_ = sb.app_cfg(sb.load_db_ro())
check("/gfire taslama açar app: saklandy, barlag geçdi, habar pozuldy", a_["gc"]["proj"] == "tvchat-2" and a_["gc"]["ok"] and DELD and html_ok(SENT[-1]) and "Barlag" in SENT[-1])
sb.app_mut(lambda x: x["gc"].__setitem__("ok", False))
asyncio.run(sb.cmd_gfire(U(), C([])))
check("/gfire sazlanmadyk: gurnamak + düzgünler görünýär, HTML dogry", "Gurnamak" in SENT[-1] and "match /gq/" in SENT[-1] and html_ok(SENT[-1]))
asyncio.run(sb.cmd_gfire(U(), C(["kapat"])))
check("/gfire kapat", not sb.app_cfg(sb.load_db_ro())["gc"]["on"])
# /gfire eski — öňki Firestore taslamasy (fs_proj / fs_key / fcm_app / fs_db)
sb.app_mut(lambda x: (x.pop("gc", None), x.update({"fs_proj": "tv"})))
asyncio.run(sb.cmd_gfire(U(), C(["eski"])))
check("/gfire eski: taslama «tv» (VPS belgisi) — kabul edilmeýär", "doly ýatda däl" in SENT[-1] and not sb.app_cfg(sb.load_db_ro()).get("gc"))
sb.app_mut(lambda x: x.update({"fs_proj": "old-proj-1", "fs_key": "AIza" + "z" * 35, "fcm_app": "1:351476140662:android:145cad3e", "fs_db": "default"}))
DBN[0] = "default"; DOCS.clear()
asyncio.run(sb.cmd_gfire(U(), C(["eski", "1:351476140662:android:99aa99aa"])))
g_ = sb.app_cfg(sb.load_db_ro())["gc"]
check("/gfire eski <app>: öňki taslama + açar + baza, täze app-id, barlag geçdi", g_["proj"] == "old-proj-1" and g_["db"] == "default" and g_["app"] == "1:351476140662:android:99aa99aa" and g_["ok"] and html_ok(SENT[-1]))
DBN[0] = ""
asyncio.run(sb.cmd_gfire(U(), C(["yanlis"])))
check("/gfire ýalňyş argument — kömek", "/gfire test" in SENT[-1])
# 13.12.2026: baza diňleýjini goldamaýar («Listen queries are not supported») — diňleýji derrew düşýär → sorag bilen okamaly
CLK = [time.time()]
class FT:
    def __getattr__(s, n): return getattr(time, n)
    def time(s): return CLK[0]
_rs = asyncio.sleep
async def fsleep(d, *a): CLK[0] += d; await _rs(0)
class DeadW:
    is_active = False
    def unsubscribe(s): pass
NW = [0]
def fws(g, fid): NW[0] += 1; return DeadW()
sb.app_mut(lambda x: x.__setitem__("gc", {**G, "ok": True, "on": True}))
DOCS.clear(); DOCS["gq/q1"] = sb.app_enc(FID, json.dumps({"k": "gp"}))
sb.GC.update(watch=None, mode="", wkey=None, wstart=0, wfast=0, nolisten=False); sb.GC["st"]["lerr"] = ""; q0 = sb.GC["st"]["q"]
sb.time, sb.asyncio.sleep, sb.gc_watch_start = FT(), fsleep, fws
async def run_loop():
    t = asyncio.ensure_future(sb.gc_loop(None))
    for _ in range(400):
        await _rs(0.01)
        if sb.GC["mode"] == "poll" and sb.GC["st"]["q"] > q0: break
    t.cancel()
asyncio.run(run_loop()); wait_pool()
sb.time, sb.asyncio.sleep = time, _rs
check("diňleýji derrew düşýär → 2 synanyşykdan soň sorag bilen, gq/ okaldy", sb.GC["mode"] == "poll" and sb.GC.get("nolisten") and NW[0] == 2 and sb.GC["st"]["q"] > q0 and "gq/q1" not in DOCS)
# 13.12.2026: admin paneli VPN-siz — haýyş gq/ arkaly (k=adm), jogap gs/a<telefon> (hemmä okalýar, şifrli)
got.clear(); DOCS.clear(); sb.GC_ADM.clear()
async def t_adm():
    sb.GC["loop"] = asyncio.get_running_loop()
    env = {"k": "adm", "aid": "0123456789abcdef", "x": "v1.zzz", "aq": "get", "dev": "a00000000002", "ts": int(time.time())}
    await asyncio.to_thread(sb.gc_take, FID, "gq/ad1", sb.app_enc(FID, json.dumps(env)), time.time())
    await asyncio.sleep(0.2)
asyncio.run(t_adm())
check("adm: gq/ arkaly bota berildi we bellendi", len(got) == 1 and got[0]["k"] == "adm" and "a00000000002" in sb.GC_ADM and "gq/ad1" not in DOCS)
sb.app_adm_out("a00000000002", "PAROL123", {"ok": True, "me": {"n": "x"}})
b_ = DOCS.get("gs/aa00000000002"); j_ = json.loads(sb.app_dec(FID, b_) or "{}") if b_ else {}
check("adm: jogap gs/a<telefon>-a ýazyldy, admin açary bilen açylýar", j_.get("k") == "adm" and json.loads(sb.app_dec("adm|" + sb.apw_norm("PAROL123"), j_.get("x", "")) or "{}").get("ok") is True)
DOCS.clear(); sb.app_adm_out("a00000000003", None, {"err": "bad"})
check("adm: Google arkaly gelmedik telefona gs/a ýazylmaýar", not [p for p in DOCS if p.startswith("gs/a")])
# 23.12.2026: «Bu adamyň ähli habarlaryny poz» — admin haýyşynyň ÖZI bilen (ýalňyş çagyrylýan ýerdedi: iki app_g_purge)
import ast, collections
nm_ = collections.Counter(n.name for n in ast.parse(open(sb.__file__, encoding="utf-8").read()).body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)))
check("bot kodunda bir atly iki funksiýa ýok", not [k for k, v in nm_.items() if v > 1])
LOG = []; BAD, GOOD = "a0000000000b", "a0000000000c"
def rl(o): LOG.append({"id": f"r{len(LOG) + 1}", "time": int(time.time()), "message": sb.app_enc(FID, json.dumps(o))})
for i_ in range(5): rl({"i": BAD, "t": f"b{i_}", "id": f"b{i_}"}); rl({"i": GOOD, "t": f"g{i_}", "id": f"g{i_}"})
rl({"del": "b0"}); rl({"i": BAD, "t": "id-siz"}); idless = LOG[-1]["id"]
sb.ntfy_poll = lambda tp, since, wait=0: list(LOG) if tp == GT else []
PUB = []
def fpub(tp, body): PUB.append((tp, json.loads(sb.app_dec(FID, body) or "null"))); LOG.append({"id": f"r{len(LOG) + 1}", "time": 0, "message": body}); return True
sb.ntfy_pub = fpub; ADMO = []; sb.app_adm_out = lambda dev, pw, resp: ADMO.append(resp)
sb.app_mut(lambda x: x.update({"fs_ok": False, "fs_proj": "", "apw": {"c" * 16: {"pw": "CHATPW", "uid": 111, "name": "c", "role": "h", "perm": "chat"}, "s" * 16: {"pw": "SELPW", "uid": 111, "name": "s", "role": "h", "perm": "sel"}}}))
TS = [int(time.time() * 1000)]
def adm(aid, pw, r):
    TS[0] += 1; PUB.clear(); ADMO.clear(); r["ts"] = TS[0]
    asyncio.run(sb.app_adm(None, "a0000000000d", {"aid": aid * 16, "x": sb.app_enc("adm|" + sb.apw_norm(pw), json.dumps(r))}))
    return [o["del"] for tp, o in PUB if tp == GT and isinstance(o, dict) and "del" in o]
d_ = adm("c", "CHATPW", {"a": "gdelall", "dev": BAD})
check("gdelall (chat admin): diňe şol adamyň habarlary, öň pozulany gaýtalanmaýar, id-siz setir hem", d_ == ["b1", "b2", "b3", "b4", idless] and not any(r_.get("err") for r_ in ADMO))
check("gdelall ýene bir gezek: pozara zat ýok", adm("c", "CHATPW", {"a": "gdelall", "dev": BAD}) == [])
check("gdelall: satyjynyň hukugy ýok", adm("s", "SELPW", {"a": "gdelall", "dev": GOOD}) == [])
for i_ in range(400): rl({"i": BAD, "t": "x", "id": f"n{i_}"})
d_ = adm("c", "CHATPW", {"a": "gdelall", "dev": BAD})
check("gdelall: iň köp 300, iň täzeleri", len(d_) == 300 and d_[-1] == "n399" and d_[0] == "n100")
sb.RUN["g_purge_ids"] = {BAD: [("n1", time.time()), ("n2", time.time() - 9999)]}; PUB.clear()
check("ses öçürilendäki 3 minutlyk pozmak öňküsi ýaly", sb.app_g_purge(sb.app_cfg(sb.load_db_ro()), BAD) == 1 and [o["del"] for _, o in PUB] == ["n1"])
print(f"\n{ok[0]} ✅ · {ok[1]} ❌"); sys.exit(1 if ok[1] else 0)
