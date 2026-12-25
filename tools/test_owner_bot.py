# 24.12.2026 (günlük 173): surat barlagy, içerdäkiler sany, eýesiniň bildirişleri, şübheli çagyryşlar. Ulanylyşy: python3 tools/test_owner_bot.py <täze bukja>
import os, sys, time, json, asyncio, importlib.util, shutil
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k")
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk").items(): setattr(sb, k, W + "/" + v)
ok = [0, 0]
def check(n, c, x=""): ok[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n + ("" if c else f"   → {x}"))
now = int(time.time()); dv = lambda i: f"c{i:011x}"
OW, ST, A1, A2, A3 = "a00000000001", "a00000000002", "a00000000003", "a00000000004", "a00000000005"
sb.mutate(lambda d: d.setdefault("app", {}).update({"fid": "F" * 20, "gai_api": True, "devs": {x: {"nick": n, "f": now - 90 * 86400, "l": now} for x, n in ((OW, "Eye"), (ST, "Adm"), (A1, "Aman"), (A2, "Bagt"), (A3, "Jeren"))},
    "apw": {"own": {"pw": "P" * 16, "role": "f", "name": "Eyesi", "dev": OW, "uid": 111}, "adm": {"pw": "Q" * 16, "role": "a", "perm": "all", "name": "Adm", "dev": ST, "uid": 111}}}))
A = lambda: sb.app_cfg(sb.load_db())
sent, posts, dele, ran = [], [], [], []
sb.app_send = lambda d, o: sent.append((d, dict(o))); sb.app_g_del = lambda a, m: dele.append(m); sb.app_gai_post = lambda a, t, o, pi=None: posts.append(t) or "x"
sb.ntfy_pub = lambda *a, **k: None; sb.fs_write = lambda *a, **k: None; sb.fs_delete = lambda *a, **k: None; sb.time.sleep = lambda s: None
sb.app_founder_devs = lambda a=None: [OW]; sb.gm_staff = lambda a: {ST}; sb.gai_on = lambda a: bool(a.get("gai_api")); sb.ai_ready = lambda: True

print("— surat —")
KIND = {}; sb.app_gi_img = lambda pi: b"\xff\xd8" + pi.encode(); CALLS = []
def call(system, msgs, mt, to, mdl):
    import base64
    pi = base64.b64decode(msgs[0]["content"][1]["source"]["data"])[2:].decode(); CALLS.append((mdl, pi)); r = KIND[pi]
    if isinstance(r, dict): r = r[mdl]
    if isinstance(r, Exception): raise r
    return r
sb.app_ai_call = call; sb.ai_models_live = lambda: ["m1", "m2"]; bad = []; sb.ai_mark_bad = lambda m, e: bad.append(m)
J = lambda k, see="a picture": json.dumps({"see": see, "k": k}); P = lambda i, pi, dev=A1, n="Aman", **k: {"id": i, "pi": pi, "i": dev, "n": n, "t": "", **k}
def one(o): return sb.app_gpic_one(A(), o, [("Aman", "hey")])
def left(d): return round((float((A().get("gmutes") or {}).get(d) or 0) - time.time()) / 3600, 1)
KIND.update(ok01=J("ok"), gross=J("gross", "shirtless man meme"), mock1=J("mock"), pers1=J("person"), pers2=J("person"), blind=J("ok", "I cannot see any image"), junk1="bilemok", err01=RuntimeError("HTTP 429"))
check("adaty surat (skrinşot) — degilmeýär", not one(P("g1", "ok01")) and not dele and left(A1) < 0)
check("gelşiksiz surat — pozulýar + 6 sagat", one(P("g2", "gross")) and "g2" in dele and left(A1) == 6.0, (dele, left(A1)))
check("ulanyja «mute» gitdi, sebäbi surat", any(d == A1 and o["k"] == "mute" for d, o in sent), sent)
n0 = left(A1); L0 = len(A().get("gmlog") or [])
check("şol toparyň 2-nji suraty — diňe pozulýar (täze ýazgy ýok)", one(P("g3", "mock1")) and "g3" in dele and len(A().get("gmlog") or []) == L0)
sb.app_mut_flush(); own = sb.own_list(A(), True)
check("eýesiniň sanawynda: kim, sebäbi, AI näme gördi, surat, profil", own and own[0]["mu"]["n"] == "Aman" and "shirtless" in own[0]["mu"]["o"] and own[0]["d"] == A1 and own[0]["pi"] == "gross" and own[0]["mu"]["k"] == "pic", own)
check("1.49.3 programma — adaty at + tekst", "Aman" in sb.own_list(A())[0]["t"] and "Sebep" in sb.own_list(A())[0]["x"])
check("surat üçin telefon jyňlamaýar (push ýok)", not sb.RUN.get("own_push"))
check("/aiban-da görünýär", "fotoğraf" in sb.aiban_view(A())[0].lower() and "Aman" in sb.aiban_view(A())[0])
check("masgara — 6 sagat", one(P("g4", "mock1", A2, "Bagt")) and left(A2) == 6.0)
posts.clear(); check("adam suraty: 1-nji gezek duýduryş, pozulýar, ses öçmeýär", one(P("g5", "pers1", A3, "Jeren")) and "g5" in dele and left(A3) < 0 and "Jeren" in posts[0], posts)
check("adam suraty: 2-nji gezek — 6 sagat", one(P("g6", "pers2", A3, "Jeren")) and left(A3) == 6.0)
sb.app_mut(lambda x: x["gmutes"].clear())
n = len(dele); check("AI suraty görmedi / düşnüksiz jogap / ýalňyşlyk — jeza ýok", not one(P("g7", "blind")) and not one(P("g8", "junk1")) and not one(P("g9", "err01")) and len(dele) == n)
KIND["alt01"] = {"m1": J("ok", "no image"), "m2": J("gross")}; check("1-nji model görmese — 2-nji", one(P("g10", "alt01")) and left(A1) == 6.0)
check("limit ýalňyşlygy — model bellige alyndy", bad == ["m1", "m2"], bad)
t = time.time(); kept = [(P("1", "ok01"), t), (P("2", "ok01", ST), t), (P("3", "ok01", OW), t), (P("4", "ok01", sty=1), t), (P("5", "ok01"), t - 900), ({"id": "6", "i": A1, "t": "salam"}, t), (P("7", "ok01", rp={"i": A2}), t)]
check("barlanýan: täze, admin / eýesi / hekaýa / köne däl; jogap edip goýlany hem", [o["id"] for o in sb.app_gpic_want(A(), kept, t)] == ["1", "7"])
sb.app_mut(lambda x: x.__setitem__("gai_api", False)); check("API-siz wagtda barlag ýok", not sb.app_gpic_want(A(), kept, t)); sb.app_mut(lambda x: x.__setitem__("gai_api", True))
async def grun(a, picks, ctx): ran.extend(p[0]["id"] for p in picks)
sb.app_gai_run = grun; sb.app_mut(lambda x: x["gmutes"].clear())
asyncio.run(sb.app_gpic_run(A(), [P("h1", "gross"), P("h2", "ok01", A2)], [(P("h1", "gross"), 1), (P("h2", "ok01", A2), 1)], []))
check("Mergen pozulan surata jogap bermeýär, beýlekisine berýär", ran == ["h2"], ran)

print("— hakyky ýol: gözegçilikden soň (app_gmod_after) —")
batch = []
async def grun2(a, picks, ctx): batch.append([p[0]["id"] for p in picks])
sb.app_gai_run = grun2; sb.app_gai_queue = lambda kept, a, now: [(o, 1) for o, _ in kept]
async def after(rows):
    batch.clear(); t_ = time.time(); await sb.app_gmod_after(A(), [(o, t_) for o in rows], [], {}, {}, t_); await asyncio.sleep(0)
    first = list(batch); await asyncio.gather(*[x for x in asyncio.all_tasks() if x is not asyncio.current_task()]); return first
sb.app_mut(lambda x: x["gmutes"].clear()); dele.clear()
f1 = asyncio.run(after([P("k1", "gross"), {"id": "k2", "i": A2, "n": "Bagt", "t": "salam"}, P("k3", "ok01", A3, "Jeren")]))
check("tekst habar suraty garaşmaýar; gelşiksiz surat pozuldy, adaty surata soň jogap", f1 == [["k2"]] and batch == [["k2"], ["k3"]] and dele == ["k1"] and left(A1) == 6.0, (f1, batch, dele))
old_ = sb.app_gpic_one
def boom(*a): raise RuntimeError("x")
sb.app_gpic_one = boom; asyncio.run(after([P("k4", "gross", A2)])); check("barlag ýykylsa hem Mergen işleýär", batch == [["k4"]], batch); sb.app_gpic_one = old_

print("— içerde näçe adam —")
M = lambda d, **k: sb.app_in_mark({"dev": d, "ts": now, **k}); C = sb.app_in_count; sb.RUN["in_app"] = {}
check("hiç kim — 0; diňe VPN — VPN sany", C(set()) == 0 and C({"s1", "s2"}) == 2)
M(dv(1), k="on", s="s1"); M(dv(2), k="on", s="s9"); check("VPN-siz hem sanalýar, iki gezek sanalmaýar", C({"s1", "s2"}) == 3, C({"s1", "s2"}))
M(dv(3), k="pr"); check("köne programma (sid näbelli) — iki gezek sanalmasyn", C({"s1", "s2"}) == 3 and C({"s1"}) == 3, C({"s1", "s2"}))
M(dv(1), k="pr"); check("başga habar sid-i pozmaýar", sb.RUN["in_app"][dv(1)][1] == "s1")
M(dv(4), k="tk", ts=now - 3600); check("nobatda duran köne habar sanalmaýar", dv(4) not in sb.RUN["in_app"]); M("x' OR 1", k="on"); check("nädogry telefon belgisi sanalmaýar", len(sb.RUN["in_app"]) == 3)
check("10 minutdan soň — ýok", C(set(), time.time() + 601) == 0 and not sb.RUN["in_app"])
sb.RUN["app_on"], sb.RUN["app_in"] = 5, 9; meta = sb.app_meta(A()); check("#tvon — VPN, #tvin — içerde; sanaw işareti (sv) üýtgemeýär", "#tvon: 5" in meta and "#tvin: 9" in meta and any(x == "#tvin:" for x in sb.SV_SOFT))
n1 = len(sent); asyncio.run(sb.app_on_msg(None, "F", {"dev": A1, "k": "on", "s": "zz", "ts": now})); check("«on» diňe sanalýar, jogap gitmeýär", len(sent) == n1 and sb.RUN["in_app"][A1][1] == "zz")

print("— eýesiniň bildirişleri —")
class Bot:
    out = []
    async def send_message(self, chat_id=None, text="", **k): Bot.out.append(text)
class App: bot = Bot(); bot_data = {}
sb.app_mut(lambda x: x.pop("own_ntf", None))
async def nt(*a, **k): await sb.notify_founders(App, *a, **k)
asyncio.run(nt("👑 <b>Niýaz</b>: Premium &lt;sattı&gt;\n<blockquote>Leýla · 30 gün</blockquote>")); asyncio.run(nt("sessiz iş", silent=True)); asyncio.run(nt("⚠️ Hata A")); asyncio.run(nt("⚠️ Hata A")); sb.app_mut_flush()
o = A()["own_ntf"]; check("sesli gelýär (HTML arassa), sessiz gelmeýär, gaýtalanýan — bir setir ×2", [q["t"] for q in o] == ["⚠️ Hata A", "👑 Niýaz: Premium <sattı>"] and o[0]["n"] == 2 and o[1]["x"] == "Leýla · 30 gün", o)
sent.clear(); sb.RUN["ref_al_at"] = time.time(); asyncio.run(sb.own_tick(App)); check("telefona diňe boş belgi (mazmunsyz), bir gezek", sent == [(OW, {"k": "own"})], sent); asyncio.run(sb.own_tick(App)); check("täze zat ýok — belgi ýok", len(sent) == 1)
sent.clear(); sb.RUN.pop("own_push", None); sb.app_gm_mute(A(), A2, "Bagt", "sögünç", "bad"); asyncio.run(sb.own_tick(App)); check("ses öçürme sanawda bar, telefon jyňlamaýar", not any(q[0] == OW for q in sent) and any(q.get("d") == A2 and q.get("mu") for q in sb.own_list(A(), True)), sent); sb.app_mut(lambda x: (x["gmlog"].pop(), x["gmutes"].pop(A2, None)))
for i in range(80): sb.own_add(f"n{i}")
sb.app_mut_flush(); o = A()["own_ntf"]; check("iň köp 60, id-ler artýar", len(o) == 60 and all(a_["id"] > b_["id"] for a_, b_ in zip(o, o[1:])), len(o))
out = []; sb.app_adm_out = lambda d, pw, r: out.append((d, pw, r)); snap = []; sb.app_adm_snap = lambda *a, **k: snap.append(1) or {}
def adm(aid, pw, dev): asyncio.run(sb.app_adm(App, dev, {"aid": aid, "x": sb.app_enc("adm|" + pw, json.dumps({"a": "own", "ts": int(time.time() * 1000) + (200000 if aid == "adm" else 0)}))}))
adm("own", "P" * 16, OW); print("   ", str(out[-1:])[:200]); check("eýesi: ýeňil jogap (doly panel däl)", out and out[-1][2].get("a") == "own" and sum(q["t"].startswith("n") for q in out[-1][2]["own"]) == 60 and any("susturuldu" in q["t"] for q in out[-1][2]["own"]) and "st" not in out[-1][2] and not snap, out[-1:])

print("— 1.49.4: bildiriş / profil düwmeleri —")
TS = [int(time.time() * 1000) + 100000]
def do(aid, pw, who_, **r):
    TS[0] += 5; asyncio.run(sb.app_adm(App, who_, {"aid": aid, "x": sb.app_enc("adm|" + pw, json.dumps({"ts": TS[0], **r}))})); return out[-1][2]
me = lambda **r: do("own", "P" * 16, OW, **r); ad2 = lambda **r: do("adm", "Q" * 16, ST, **r)
sb.app_mut(lambda x: (x["gmutes"].clear(), x["gmlog"].clear())); sb.RUN["g_recent"] = {"q1": {"i": A1, "t": "köne", "ts": 1}, "q2": {"i": A1, "t": "näme boldy", "ts": 2}}
sb.app_gm_mute(A(), A1, "Aman", "sen <b>samsyk</b> 31", "3169"); r = me(a="own", v=2)
check("sanaw: ses öçürme + ýagdaý (galan wagt, gadagan, Premium)", any(q.get("mu", {}).get("x") == "sen <b>samsyk</b> 31" for q in r["own"]) and r["st"][A1]["u"] > time.time() and r["st"][A1]["ban"] is False and r["st"][A1]["n"] == "Aman" and r["api"] in (0, 1, 2), r.get("st"))
u0 = A()["gmutes"][A1]; sent.clear(); r = me(a="gmute", dev=A1, m=360, add=1, lt="own")
check("wagtyny uzalt: galan wagtyň üstüne +6 sagat, ýeňil jogap, telefona gitdi", A()["gmutes"][A1] == u0 + 21600 and r["a"] == "own" and r["act"] == "gmute" and not snap and sent[-1][1]["until"] == u0 + 21600, (r.get("a"), sent[-1:]))
check("uzaldylanda täze ýazgy ýok — şol ýazgynyň möhleti", len(A()["gmlog"]) == 1 and A()["gmlog"][0]["u"] == u0 + 21600)
r = ad2(a="minfo", dev=A1); mi = r["mi"]; check("admin profilde: galan wagt, sebäbi, ýazany, soňky habary", mi["u"] == u0 + 21600 and mi["L"][0]["k"] == "3169" and "samsyk" in mi["L"][0]["x"] and mi["last"] == "näme boldy", mi)
check("admin panel ýagdaýy iberilmedi (ýeňil)", r["a"] == "minfo" and not snap); r = ad2(a="gmute", dev=A1, m=0, lt="mi"); check("admin sesini açdy — profil täzelenýär", not A()["gmutes"].get(A1) and r["mi"]["u"] == 0 and r["mi"]["L"], r)
check("sesi açylana «admin tarapyndan» bildirişi", sent[-1][1] == {"k": "mute", "until": 0, "by": "a"}, sent[-1:])
r = me(a="gmute", dev=A1, m=30, lt="own"); check("ses öçürende bildiriş belgisi ýok", "by" not in sent[-1][1], sent[-1:]); me(a="gmute", dev=A1, m=0, lt="own"); check("eýesi açanda «Owner tarapyndan»", sent[-1][1] == {"k": "mute", "until": 0, "by": "o"}, sent[-1:])
me(a="gmute", dev=A1, m=0, lt="own"); check("sesi öň hem açyk bolsa bildiriş ýok", "by" not in sent[-1][1], sent[-1:])
r = ad2(a="gmute", dev=A2, m=60, lt="mi"); check("adminiň öçüreni hem ýazylýar (kim)", A()["gmlog"][-1]["s"] == "Adm" and A()["gmlog"][-1]["k"] == "adm" and r["mi"]["u"] > 0, r)
snap.clear(); r = ad2(a="gmute", dev=A2, m=0, lt="own"); check("lt=own diňe eýesine — admine sanaw gitmeýär", "own" not in r and r.get("a") != "own", str(r)[:200])
snap.clear(); r = me(a="ban", dev=A2, on=True, lt="own"); check("doly gadagan (bildirişden)", A2 in A()["ubans"] and r["st"].get(A2, {}).get("ban") is True and not snap, r.get("st")); r = me(a="ban", dev=A2, on=False, lt="own"); check("gadagany aýyr", A2 not in A()["ubans"])
r = me(a="gaiapi", on=False, lt="own"); sb.RUN["ai_auto_msg"] = "on"; check("AI: API-siz et / API aç", not A().get("gai_api") and r["api"] == 0 and me(a="gaiapi", on=True, lt="own")["api"] == 2 and A()["gai_api"])
r = ad2(a="gaiapi", on=False, lt="own"); check("AI açary diňe eýesinde", A()["gai_api"] is True)
sb.app_mut(lambda x: x["apw"].update({"sel": {"pw": "S" * 16, "role": "h", "perm": "sel", "name": "Sat", "dev": A3, "uid": 111}})); r = do("sel", "S" * 16, A3, a="minfo", dev=A1); check("satyjy sebäbi / habary görmeýär", r.get("a") == "minfo" and r["mi"] is None, r)
sb.app_mut(lambda x: x["apw"].pop("sel")); sb.RUN["gm_at"], sb.RUN["gm_last"] = {}, {}
base_ = A(); sb.app_mut(lambda x: x["gmutes"].update({A1: int(time.time()) + 999, A2: int(time.time()) + 50}) or None); old = A(); old = json.loads(json.dumps(old)); sb.app_mut(lambda x: (x["gmutes"].pop(A1), x["gmutes"].__setitem__(A2, int(time.time()) + 90000)))
sb.app_gai_queue = lambda *a: []; asyncio.run(sb.app_gmod_after(old, [], [], dict(old["gmutes"], **{A3: time.time() + 500}), {}, time.time()))
check("gözegçilik aýlawy eýesiniň ýaňy açanyny / uzaldanyny pozmaýar", A1 not in A()["gmutes"] and A()["gmutes"][A2] > time.time() + 80000 and A3 in A()["gmutes"], A()["gmutes"])
sb.app_mut(lambda x: x["gmutes"].clear())
adm("adm", "Q" * 16, ST); check("beýleki admin — boş sanaw", out[-1][2].get("own") == [], out[-1:])

pub = []; sb.ntfy_pub = lambda t, b, *x, **k: pub.append((t, b)); sb.app_relay = lambda *x: "http://r"; sb.app_online_now = lambda fid, sids=False: {"s1", "s2"}; sb.app_out_flush = lambda *x: None; sb.life_tick = lambda *x: None
sb.RUN["in_app"] = {}; sb.RUN["relq"] = {"user": None}; sb.app_lane_put("F" * 20, {"dev": A1, "k": "on", "s": "q", "ts": now}, now)
check("nobat: «on» derrew sanaldy", A1 in sb.RUN["in_app"], sb.RUN["in_app"])
sb.own_add("täze"); sent.clear(); real = asyncio.sleep
async def loop1():
    n_ = [0]
    async def sl(s_):
        n_[0] += 1
        if n_[0] > 1: raise asyncio.CancelledError
    sb.asyncio.sleep = sl
    try: await sb.app_online_loop(App)
    except asyncio.CancelledError: pass
    finally: sb.asyncio.sleep = real
asyncio.run(loop1()); d_ = json.loads(sb.app_dec("F" * 20, pub[0][1])) if pub and hasattr(sb, "app_dec") else {}
check("minutlyk aýlaw: «on» 2, «in» 3 çap edildi, eýesine belgi gitdi", d_.get("on") == 2 and d_.get("in") == 3 and sent == [(OW, {"k": "own"})], (d_, sent))

print("— şübheli çagyryşlar —")
def inv(a_, i0, n_, f): 
    for i in range(i0, i0 + n_): a_["devs"][dv(i)] = {"nick": f"u{i}", "f": f, "l": f + 60, "m": "X"}; a_["ref_devs"][dv(i)] = A1
sb.IN_FILE = W + "/in_app.json"; old_ = sb.RUN.get("in_app"); sb.RUN["in_app"] = {"a%011d" % i: (time.time() - (700 if i > 7 else 60), "") for i in range(10)}; sb.app_in_keep(); sb.RUN["in_app"] = {}
sb.app_in_keep(True); check("bot täzeden açyldy — içerdäkiler ýitmeýär, 10 minutdan köneler sanalmaýar", sb.app_in_count([]) == 8); sb.RUN["in_app"] = old_ or {}
ev_ = "⬇️ <b>Mail ile Türkmen VPN linki</b>\n<blockquote>x@y.z · 1.49.4</blockquote>"; sb.app_mut_flush(); sb.RUN.pop("own_push", None); n0 = len(A().get("own_ntf") or [])
sb.own_add(*sb.own_html(ev_)); sb.app_mut_flush(); check("Gmail-e giden APK — möhüm bildirişe düşmeýär, telefona sesi ýok", len(A().get("own_ntf") or []) == n0 and not sb.RUN.get("own_push"))
sb.own_add(*sb.own_html("⚠️ <b>Gmail okunamadı</b>")); sb.app_mut_flush(); check("Gmail ýalňyşlygy — düşýär", (A().get("own_ntf") or [{}])[0].get("t") == "⚠️ Gmail okunamadı")
check("öňki Gmail setirleri hem görünmeýär", [q["t"] for q in sb.own_list({"own_ntf": [{"id": 2, "ts": 2, "t": "⬇️ Mail ile Türkmen VPN linki"}, {"id": 1, "ts": 1, "t": "Başga"}]})] == ["Başga"])
sb.mutate(lambda d: d["app"].update({"ref_devs": {}})); check("çagyryş ýok — habar ýok, başlangyç bellenildi", sb.app_ref_alert(now) == [] and A().get("ref_al") == {})
sb.mutate(lambda d: inv(d["app"], 100, 9, now - 3000)); r = sb.app_ref_alert(now); check("24 sagatda 9 täze — habar (profili bilen)", len(r) == 1 and r[0][1] == A1 and "Aman" in r[0][0] and "+9" in r[0][0], r)
check("gaýtalanmaýar", sb.app_ref_alert(now) == []); sb.mutate(lambda d: inv(d["app"], 200, 2, now - 100)); check("+2 — heniz ýok", sb.app_ref_alert(now) == []); sb.mutate(lambda d: inv(d["app"], 300, 1, now - 100)); r = sb.app_ref_alert(now); check("+3 — ýene habar, öňki san bilen", len(r) == 1 and "önceki uyarıda 9" in r[0][0], r)
sb.app_mut(lambda x: x.pop("ref_al")); r = sb.app_ref_alert(now); check("ilkinji gezek — bir jemi habar", len(r) == 1 and r[0][1] == "" and "1 kişi" in r[0][0], r)
print(ok); sys.exit(1 if ok[1] else 0)
