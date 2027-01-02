# 02.01.2027 — «Chat bazadan» düwmesi (/baza), chaty wagtlaýyn öçürmek, Premium-dan gün aýyrmak, Free PUBG → Premium PUBG, Ýeni ýyl ýok.
# Ulanylyşy: python3 tools/test_chat_gun_bot.py /tmp/w_cg   (bukja pozulyp täzeden döredilýär; internet gerek däl)
import os, sys, time, asyncio, importlib.util, shutil, types, json, base64
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k"); os.environ.pop("RELAY_URL", None)
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk", HUNT_FILE="hunt.json", HUNT_BAD_FILE="hb.txt").items(): setattr(sb, k, W + "/" + v)
ok = [0, 0]
def check(n, c, x=""): ok[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n + ("" if c else f"   → {x!r}"[:400]))
D = lambda i: f"d{i:011d}"; now = int(time.time()); day = 86400; order = []
sb.app_sync = lambda *a, **k: order.append("sync"); sb.app_send = lambda d, o: order.append((d, dict(o)))
def key(i, exp, **k): return {"exp": exp, "ts": now - 3 * day, "by": "prem:S", "dev": D(i), "prem": 1, **k}
A1, B1, INF, TR, NO, PZ, OWN, OWN2 = 1, 2, 3, 4, 5, 6, 90, 91
SALE = [[now - 3 * day, D(A1), 30, "S"]]
sb.mutate(lambda d: d.setdefault("app", {}).update({"fid": "F" * 33, "fs_proj": "", "relay": "http://127.0.0.1:1", "psale": SALE,
    "keys": {"KA": key(A1, now + 20 * day), "KB": key(B1, now + 2 * day), "KB2": key(B1, now + day), "KI": key(INF, 0), "KT": key(TR, now + 600, trial=1), "KP": key(PZ, now + 10 * day), "GIFT": {"exp": now + 15 * day, "pz": 10 * day, "ts": now, "by": "gift", "dev": D(PZ)}, "KO": key(OWN, now + 9 * day)},
    "gpin": {"id": "m77", "n": "Chat düzgünleri", "t": "Gadagan: söğünç"},
    "devs": {D(i): {"nick": f"N{i}", "f": now - 30 * day, "l": now, "ver": "1.50.14"} for i in (1, 2, 3, 4, 5, 6, 90, 91)}, "codes": {sb.app_ref_code(D(A1)): D(A1)},
    "apw": {"o" * 16: {"pw": "AAAABBBBCCCC", "role": "f", "uid": 111, "name": "Eyesi", "dev": D(OWN), "perm": "all"}, "p" * 16: {"pw": "DDDDEEEEFFFF", "role": "h", "uid": 111, "name": "Iki", "dev": D(OWN2), "perm": "own2"},
            "s" * 16: {"pw": "SSSSSSSSSSSS", "role": "h", "perm": "sel", "name": "Satyjy", "uid": 111, "dev": D(80)}}}))
cfg = lambda: sb.app_cfg(sb.load_db()); exp = lambda k: (cfg()["keys"].get(k) or {}).get("exp")
def meta(): L = sb.app_meta(cfg()); return L if isinstance(L, list) else str(L).split("\n")
has = lambda p: [l for l in meta() if l.startswith(p)]
pin = lambda: (lambda x: json.loads(base64.urlsafe_b64decode(x + "=" * (-len(x) % 4))))(has("#tvpin:")[0].split()[1])
out = []; ANS = []
class Msg:
    text = ""; photo = None; caption = None; forward_origin = None; document = None
    async def reply_text(self, t, **k): out.append((t, k.get("reply_markup"))); return self
class Q:
    def __init__(s, d, uid=111): s.data = d; s.from_user = types.SimpleNamespace(id=uid, username="o", first_name="E"); s.message = Msg()
    async def answer(s, *a, **k): ANS.append(a)
async def _edit(q, t, kb=None, **k): out.append((t, kb))
sb.safe_edit = _edit
async def _send(uid, t, **k): out.append((t, k.get("reply_markup")))
C_ = types.SimpleNamespace(bot=types.SimpleNamespace(send_message=_send), args=[], user_data={}, application=None)
btns = lambda kb: [(b.text, b.callback_data) for r in kb.inline_keyboard for b in r] if kb else []
async def tap(d, uid=111): out.clear(); q = Q(d, uid); await sb.cb(types.SimpleNamespace(callback_query=q, effective_user=q.from_user), C_); return out[-1] if out else ("", None)
async def write(t):
    out.clear(); m = Msg(); m.text = t; await sb.msg_handler(types.SimpleNamespace(message=m, effective_message=m, effective_user=types.SimpleNamespace(id=111, username="o", first_name="o", language_code="tr"), effective_chat=types.SimpleNamespace(id=111, type="private")), C_); return list(out)
async def cmd(f, *a): out.clear(); C_.args = list(a); await f(types.SimpleNamespace(effective_user=types.SimpleNamespace(id=111), message=Msg(), effective_message=Msg(), effective_chat=types.SimpleNamespace(id=111)), C_); C_.args = []; return out[-1]
ADMO = []; sb.app_adm_out = lambda dev, pw, resp: ADMO.append(resp); TS = [int(time.time() * 1000)]
async def adm(aid, pw, dev, r):
    TS[0] += 1; ADMO.clear(); await sb.app_adm(types.SimpleNamespace(bot=C_.bot), dev, {"aid": aid * 16, "x": sb.app_enc("adm|" + sb.apw_norm(pw), json.dumps({**r, "ts": TS[0]}))}); return ADMO[-1] if ADMO else {}
async def main():
    print("— hemme zat bazadan —")
    sb.gc_cfg = lambda a: {"ok": True, "proj": "proj-abcd", "key": "AIza" + "a" * 35, "app": "1:1234567:android:" + "a" * 16, "db": ""}
    g0 = has("#tvgc"); check("öçük: telefonlar Google-dan (öňki ýaly)", len(g0) == 1, meta())
    sb.relay_health = lambda u, *a, **k: (False, "x"); t, kb = await tap("bz:1"); check("bazanyň habar serweri işlemese açylmaýar", "değiştirilmedi" in t and not cfg().get("bz_on") and has("#tvgc") == g0, t)
    sb.relay_health = lambda u, *a, **k: (True, "x"); sb.RUN["kopri_ok"] = None; t, kb = await tap("bz:1"); check("açyldy — #tvgc ýok, beýleki setirler öňki ýaly", cfg().get("bz_on") and not has("#tvgc") and "AÇIK" in t and ("⚪️ Kapat — chat Google'a dönsün", "bz:0") in btns(kb), t)
    sb.RUN["kopri_ok"] = ["https://a"]; m1 = meta(); check("köpri işleýär — bazada galýar", not has("#tvgc"))
    sb.RUN["kopri_ok"] = []; check("ähli köpri öçse — Google wagtlaýyn gaýdýar", has("#tvgc") == g0); t, _ = await tap("bz"); check("ýagdaý dogry aýdylýar", "çalışan köprü yok" in t, t)
    sb.RUN["kopri_ok"] = ["https://a"]; check("köpri açylsa — ýene baza", not has("#tvgc")); t, kb = await tap("app_v"); check("Programma sahypasynda iki düwme", ("⚡ Chat bazadan: 🟢", "bz") in btns(kb) and ("💬 Chat: 🟢 açık", "gco") in btns(kb), btns(kb))
    t, _ = await tap("bz:0"); check("öçürildi — edil öňki ýaly", has("#tvgc") == g0 and "bz_on" not in cfg() and sorted(set(meta()) - set(m1)) == g0, sorted(set(meta()) ^ set(m1)))
    # bildiriş belgisi: VPS bazasy (#tvdb) bolanda #tvgc-siz hem telefon şol bir Google taslamasyny görmeli (täze gurlan programma)
    old_ = {k: cfg().get(k) for k in ("fs_mode", "fs_ok", "fcm_app")}; rp_ = sb.app_relay_pub; sb.app_relay_pub = lambda a: "https://a"
    sb.app_mut(lambda x: x.update({"fs_mode": "vps", "fs_ok": True, "fcm_app": "1:7654321:android:" + "b" * 16})); m0 = meta()
    check("öçük: #tvfs ýok, öňki #tvfcm", not has("#tvfs") and len(has("#tvfcm")) == 1 and has("#tvdb"))
    sb.app_mut(lambda x: x.__setitem__("bz_on", 1)); last = lambda k: [l for l in meta() if l.startswith(k + ":")][-1]
    check("açyk: Push şol bir taslama, baza #tvdb-de", last("#tvfcm") == "#tvfcm: 1:1234567:android:" + "a" * 16 and last("#tvfs") == "#tvfs: proj-abcd AIza" + "a" * 35 and has("#tvdb") and not has("#tvgc"), meta())
    check("başga hiç setir üýtgemeýär", {l.split(":")[0] for l in set(meta()) ^ set(m0)} == {"#tvgc", "#tvfcm", "#tvfs"}, set(meta()) ^ set(m0))
    sb.app_mut(lambda x: x.pop("bz_on", None)); check("öçse — edil öňki", meta() == m0)
    sb.app_mut(lambda x: [x.__setitem__(k, v) if v is not None else x.pop(k, None) for k, v in old_.items()]); sb.app_relay_pub = rp_
    now_ = int(time.time()); row = lambda src, tot, ago=60: [now_ - ago, 1, 1, 0, 0, 0, 0, "1.50.14", True, 0, "", src, "abcdef", False, tot, "", 0, 0]
    sb.RUN["gp_lat"] = [row("relay", x) for x in (1, 2, 2.4, 9, 60)] + [row("google", x) for x in (5, 6, 6.3, 7, 8)] + [row("google", 99, 90000)] * 9 + [row("relay", None)] * 3
    t, _ = await tap("bz"); check("tizlik: ortanca, 24 sagat", "baza 2.4 sn (5 mesaj) · Google 6.3 sn (5 mesaj)" in t, t)
    sb.RUN["gp_lat"] = []; t, _ = await tap("bz"); check("ölçeg ýok — san oýlanyp tapylmaýar", "baza ölçüm az · Google ölçüm az" in t, t)
    for w in (("ac",), ("kapat",)): t, _ = await cmd(sb.cmd_baza, *w); check("/baza " + w[0], bool(cfg().get("bz_on")) == (w[0] == "ac"), t)
    b0 = sb.load_db()["app"].copy(); await tap("bz:1", 999); await tap("gco:0", 999); await tap("pcut", 999); check("başga adam basyp bilmeýär", not cfg().get("bz_on") and not cfg().get("gch_off") and 999 not in sb.STATE)

    print("— chat wagtlaýyn öçük —")
    PUB = []; sb.ntfy_pub = lambda *a, **k: PUB.append(a) or True
    gp = lambda dev, i, **r: sb.app_gpost(dev, {"id": f"gm{i:010d}", "n": "N", "t": "salam dostlar", **r}, cfg())
    check("açykda öçük belgisi ýok", not has("#tvgoff") and pin()["id"] == "m77")
    t, kb = await tap("gco:0"); check("öçürildi: #tvgoff we berkidilen ýazgy", has("#tvgoff") == ["#tvgoff: 1"] and pin()["t"] == "Chat wagtlaýynça öçürilen" and pin()["id"].startswith("goff") and ("🟢 Chati aç", "gco:1") in btns(kb), (meta(), t))
    r = gp(D(A1), 1); check("ulanyjynyň habary goýulmaýar («srv» — ceza däl)", r[:2] == (False, "srv") and not cfg().get("gmutes"), r)
    t0_ = cfg()["gch_off"]; await tap("gco:0"); check("iki gezek öçürmek — wagty üýtgemeýär", cfg()["gch_off"] == t0_)
    check("Mergen dymýar", sb.app_gai_post(cfg(), "salam", {"i": D(A1)}) is False and sb.app_gai_react(cfg(), {"id": "x"}, "👍") is False and sb.app_gai_pick([{"i": D(A1), "t": "Mergen salam", "id": "q"}], cfg(), now) == [])
    check("AI bilýär", "ÖÇÜRILEN" in sb.app_ai_rules_base(cfg())); t, kb = await tap("app_v"); check("sahypada gyzyl", ("💬 Chat: 🔴 kapalı", "gco") in btns(kb))
    r = gp(D(OWN), 2); check("eýesi ýazyp bilýär (öçük sebäpli ret edilmeýär)", r[1] != "srv" or r[0], r)
    for i_, nm_, x_ in ((11, "tepki", {"re": "gm1", "e": "👍", "t": ""}), (12, "stiker", {"st": "🔥", "t": ""}), (13, "surat", {"pi": "abcd1234", "t": ""}), (14, "hekaýa", {"sty": 1, "pi": "abcd1234", "t": ""}), (15, "üýtgetmek", {"ed": "gm0000000099", "t": "täze"})):
        n_ = len(PUB); r = gp(D(A1), i_, **x_); check("öçükde köne programmadan hem geçmeýär: " + nm_, r[:2] == (False, "srv") and len(PUB) == n_, r)
    sb.GAUTH["gm0000000098"] = D(A1); n_ = len(PUB); r = gp(D(A1), 16, dl="gm0000000098", t=""); check("öz habaryňy pozmak öçükde hem işleýär", r[0] and len(PUB) == n_ + 1, r)
    sb.fs_query = lambda *a, **k: [(f"g/old{i:07d}", sb.app_enc("F" * 33, json.dumps(o_)), f"2027-01-02T00:00:0{i}Z") for i, o_ in enumerate(({"i": D(A1), "t": "köne wersiýadan"}, {"i": D(OWN), "t": "eýesi"}, {"i": D(A1), "dl": "gm0000000098"}))]; BR = []; sb.app_g_bridge = lambda f, rows, dels: BR.append([q[1].get("t") or "dl" for q in rows])
    sb.app_mut(lambda x: x.update({"fs_ok": True, "fs_proj": "p"})); await sb.app_gmod(types.SimpleNamespace(bot=C_.bot)); check("gaty köne wersiýa (Google-a göni ýazýan) — diňe eýesi we pozmak geçýär", BR == [["eýesi", "dl"]], BR); sb.app_mut(lambda x: x.update({"fs_ok": False, "fs_proj": ""}))
    t, _ = await tap("gco:1"); check("açyldy — hemme zat öňki ýaly", not has("#tvgoff") and pin()["id"] == "m77" and "gch_off" not in cfg() and "ÖÇÜRILEN" not in sb.app_ai_rules_base(cfg()))
    r = gp(D(A1), 3); check("açylandan soň ulanyjy ýazýar", r[0] or r[1] != "srv", r)
    t, kb = await cmd(sb.cmd_chatkapat); check("/chatkapat — düwmeli sahypa", ("🔴 Chati kapat", "gco:0") in btns(kb) and not cfg().get("gch_off"), t)

    print("— Premium-dan gün aýyrmak —")
    e0 = exp("KA"); order.clear(); await tap("pcut"); L = await write("N1 5"); t, kb = L[-1]; go = [x[1] for x in btns(kb) if x[1].startswith("pcy:")]; check("nik + gün → bir jogap, önizleme, entek üýtgemedi", len(L) == 1 and len(go) == 1 and exp("KA") == e0, L)
    t, _ = await tap(go[0]); check("5 gün aýryldy", exp("KA") == e0 - 5 * day, t); check("öň sanaw, soň habar; «key» ýok (telefon açar diýip ýatlamasyn)", order[0] == "sync" and order[1] == (D(A1), {"k": "premcut", "d": 5, "exp": e0 - 5 * day}) and len(order) == 2, order)
    t, _ = await tap(go[0]); check("şol düwmä ikinji basyş — ýene aýrylmaýar", exp("KA") == e0 - 5 * day, t); check("satuw sany üýtgemeýär", cfg()["psale"] == SALE and not cfg().get("prem_log"))
    await tap("pcut"); L = await write(sb.app_ref_code(D(A1)) + " 2"); check("TM-kod bilen", any(x[1].startswith("pcy:" + D(A1) + ":2:") for x in btns(L[-1][1])), L)
    for w in ("N1", "N1 0", "ýok-adam 5", "N1 99999"):
        sb.STATE.pop(111, None); await tap("pcut"); L = await write(w); check("ýalňyş ýazgy: " + w, not any(x[1].startswith("pcy:") for x in btns(L[-1][1])), L)
    sb.STATE.pop(111, None)
    R = lambda d, n, i: sb.app_prem_cut_run(D(d), n, "E", i)
    r = await R(INF, 5, "1"); check("möhletsiz — degilmeýär", r["st"] == "inf" and "KI" in cfg()["keys"]); r = await R(NO, 5, "2"); check("Premium ýok", r["st"] == "none"); r = await R(TR, 5, "3"); check("synag Premium — sanalmaýar", r["st"] == "none")
    order.clear(); r = await R(B1, 50, "4"); check("galan günden köp — Premium gutarýar (iki açar hem)", r["st"] == "end" and not {"KB", "KB2"} & set(cfg()["keys"]) and order[-1] == (D(B1), {"k": "punprem"}), order)
    g0_ = exp("GIFT"); r = await R(PZ, 4, "5"); check("duran adaty açaryň garaşmasy hem gysgalýar", exp("GIFT") == g0_ - 4 * day and cfg()["keys"]["GIFT"]["pz"] == 6 * day)
    r = await R(PZ, 30, "6"); check("gutaranda — galan garaşma doly yzyna", abs(exp("GIFT") - g0_ + 10 * day) < 5 and "KP" not in cfg()["keys"], (exp("GIFT") - g0_) / day)
    e1 = exp("KA"); r = await adm("o", "AAAABBBBCCCC", D(OWN), {"a": "premcut", "dev": D(A1), "d": 3, "id": 7}); check("programma: eýesi aýyrýar", r.get("msg") == f"premcut:{D(A1)}:3:{e1 - 3 * day}" and exp("KA") == e1 - 3 * day, r)
    r = await adm("o", "AAAABBBBCCCC", D(OWN), {"a": "premcut", "dev": D(A1), "d": 3, "id": 7}); check("programma: gaýtalanan haýyş — bir gezek", exp("KA") == e1 - 3 * day and not r.get("err"), r)
    NT = []; sb.bg_notify = lambda app, t, **k: NT.append((t, k))
    SE = lambda d, n, i: adm("s", "SSSSSSSSSSSS", D(80), {"a": "premcut", "dev": D(d), "d": n, "id": i})
    r = await SE(A1, 3, 8); check("satyjy: başganyň beren Premium-yndan aýryp bilmeýär", exp("KA") == e1 - 3 * day and "siz bermediňiz" in (r.get("err") or "") and not NT, r)
    sb.app_mut(lambda x: x["keys"].update({"KS": {**key(7, now + 20 * day), "by": "prem:Satyjy"}, "KSI": {**key(8, 0), "by": "prem:Satyjy"}, "KSO": {**key(OWN2, now + 9 * day), "by": "prem:Satyjy"}, "KSS": {**key(80, now + 9 * day), "by": "prem:Satyjy"}}) or x["devs"].update({D(i): {"nick": f"N{i}", "f": now, "l": now, "ver": "1.50.16"} for i in (7, 8, 80)}))
    es = exp("KS"); order.clear(); r = await SE(7, 4, 20); check("satyjy: öz müşderisinden aýyrýar", r.get("msg") == f"premcut:{D(7)}:4:{es - 4 * day}" and exp("KS") == es - 4 * day, r)
    check("satyjy: eýesine habar (sessiz, telefon belgisi bilen), müşderi hem bilýär", len(NT) == 1 and "gün eksiltti" in NT[0][0] and "Satyjy" in NT[0][0] and NT[0][1].get("own", {}).get("d") == D(7) and (D(7), {"k": "premcut", "d": 4, "exp": es - 4 * day}) in order, (NT, order))
    check("satyjynyň sanawynda täze möhlet", next(q for q in r["prem"] if q["dev"] == D(7))["exp"] == es - 4 * day and {q["dev"] for q in r["prem"]} == {D(7), D(8), D(OWN2), D(80)}, r.get("prem"))
    r = await SE(7, 4, 20); check("satyjy: gaýtalanan haýyş — bir gezek, ikinji habar ýok", exp("KS") == es - 4 * day and len(NT) == 1, NT)
    r = await SE(8, 4, 21); check("satyjy: möhletsiz — degilmeýär", "möhletsiz" in (r.get("err") or "") and "KSI" in cfg()["keys"], r)
    r = await SE(1, 1, 23); e7 = exp("KA"); sb.app_prem_give(D(A1), 7, "Satyjy", sold=True); r = await SE(A1, 2, 24); check("satyjy: başganyň açanyny uzaldan bolsa — onuň müşderisi, sanawda hem bar", exp("KA") == e7 + 5 * day and not r.get("err") and D(A1) in {q["dev"] for q in r["prem"]}, r)
    sb.app_mut(lambda x: x["psale"].append([now + 5, D(A1), 7, "Başga"])); r = await SE(A1, 2, 25); check("soň başga satyjy satan bolsa — indi onuňky däl", exp("KA") == e7 + 5 * day and bool(r.get("err")), r); e1 = exp("KA") + 3 * day
    for who_, k_ in ((OWN2, "KSO"), (80, "KSS"), (OWN, "KO")): e9 = exp(k_); r = await SE(who_, 2, 30 + who_); check("satyjy: admin / eýesi / özi — bolmaýar " + k_, exp(k_) == e9 and bool(r.get("err")), r)
    r = await SE(7, 99, 22); check("satyjy: galan günden köp — gutarýar", r.get("msg") == f"premcut:{D(7)}:99:0" and "KS" not in cfg()["keys"] and "Premium bitti" in NT[-1][0], (r, NT))
    r = await adm("p", "DDDDEEEEFFFF", D(OWN2), {"a": "premcut", "dev": D(OWN), "d": 3, "id": 9}); check("Owner 2 esasy eýesine degip bilmeýär", exp("KO") == now + 9 * day, r)
    r = await adm("o", "AAAABBBBCCCC", D(OWN), {"a": "premcut", "dev": D(INF), "d": 3, "id": 10}); check("programma: möhletsiz — düşündiriş", "möhletsiz" in (r.get("err") or ""), r)
    r = await adm("o", "AAAABBBBCCCC", D(OWN), {"a": "premcut", "dev": D(A1), "d": 0, "id": 11}); check("programma: 0 gün — ýalňyş", bool(r.get("err")) and exp("KA") == e1 - 3 * day, r)
    t, kb = await tap("pxt"); check("Premium uzat sahypasynda düwme", ("➖ Bir kişiden gün eksilt", "pcut") in btns(kb)); t, _ = await cmd(sb.cmd_premeksi, "N1", "1"); check("/premeksi nik gün → önizleme", exp("KA") == e1 - 3 * day and "N1" in t, t)

    print("— Premium-a gün goşmak —")
    SA = lambda d, n, i, **k: adm("s", "SSSSSSSSSSSS", D(80), {"a": "premadd", "dev": D(d), "d": n, "id": i, **k}); OA = lambda d, n, i: adm("o", "AAAABBBBCCCC", D(OWN), {"a": "premadd", "dev": D(d), "d": n, "id": i})
    sb.app_mut(lambda x: x["keys"].update({"KT7": {**key(7, now + 20 * day), "by": "prem:Satyjy"}, "G7": {"exp": now + 15 * day, "ts": now, "by": "gift", "dev": D(7)}})); NT.clear(); order.clear(); s0 = list(cfg()["psale"]); l0 = list(cfg().get("prem_log") or []); e_ = exp("KT7"); g_ = exp("G7")
    pl0 = sb.app_prem_plan(cfg()["keys"]["KT7"], D(7), sb.app_prem_last(cfg()))[1]
    r = await SA(7, 5, 50); check("satyjy: öz müşderisine gün goşýar", r.get("msg") == f"premadd:{D(7)}:5:{e_ + 5 * day}" and exp("KT7") == e_ + 5 * day, r); check("müşderä «uzaldyldy» habary, eýesine bildiriş", (D(7), {"k": "prem", "key": "KT7", "d": 5, "exp": e_ + 5 * day, "x": 1}) in order and len(NT) == 1 and "gün ekledi" in NT[0][0] and "5 gün" in NT[0][0], (order, NT))
    check("satuw sany we tarif üýtgemeýär, duran açar garaşýar", cfg()["psale"] == s0 and (cfg().get("prem_log") or []) == l0 and sb.app_prem_plan(cfg()["keys"]["KT7"], D(7), sb.app_prem_last(cfg()))[1] == pl0 and exp("G7") == g_ + 5 * day, (pl0, exp("G7") - g_))
    r = await SA(7, 5, 50); check("gaýtalanan haýyş — bir gezek", exp("KT7") == e_ + 5 * day and len(NT) == 1)
    r = await SE(7, 5, 51); check("goşup, soň aýyrsaň — öňki ýaly", exp("KT7") == e_ and exp("G7") == g_, (exp("KT7") - e_, exp("G7") - g_))
    r = await SA(7, 31, 52); check("satyjy: 30 günden köp bolmaýar", exp("KT7") == e_ and "30" in (r.get("err") or ""), r); e3 = exp("KB3") if "KB3" in cfg()["keys"] else None
    for who_, k_ in ((PZ, None), (80, "KSS"), (OWN, "KO"), (8, "KSI")): e9 = exp(k_) if k_ else None; r = await SA(who_, 2, 60 + who_); check(f"satyjy: goşup bolmaýan {who_}", bool(r.get("err")) and (not k_ or exp(k_) == e9), r)
    r = await OA(7, 40, 53); check("eýesi: islendik adama, 30-dan köp hem", exp("KT7") == e_ + 40 * day and r.get("msg", "").startswith("premadd:"), r)
    r = await adm("p", "DDDDEEEEFFFF", D(OWN2), {"a": "premadd", "dev": D(OWN), "d": 3, "id": 54}); check("Owner 2 esasy eýesine — bolmaýar", bool(r.get("err")), r)
    e_ = exp("KT7"); await tap("padd"); L = await write("N7 6"); go = [x[1] for x in btns(L[-1][1]) if x[1].startswith("pay:")]; check("botda: nik + gün → önizleme", len(go) == 1 and exp("KT7") == e_ and "ekle" in L[-1][0], L); t, _ = await tap(go[0]); check("botda: goşuldy", exp("KT7") == e_ + 6 * day and "6 gün eklendi" in t, t); await tap(go[0]); check("botda: ikinji basyş — ýok", exp("KT7") == e_ + 6 * day)
    await tap("padd", 999); check("başga adam basyp bilmeýär (goşmak)", 999 not in sb.STATE); t, kb = await tap("pxt"); check("iki düwme ýanaşyk", [("➕ Bir kişiye gün ekle", "padd"), ("➖ Bir kişiden gün eksilt", "pcut")] == [x for x in btns(kb) if x[1] in ("padd", "pcut")])

    print("— berkidilen habar bir gezek, hemişelik —")
    FS = {}; WR = []
    def fw(pr, path, b, key=None, create=True):
        if create and path in FS: raise RuntimeError("HTTP 409 Document already exists")
        FS[path] = b; WR.append(path)
    sb.fs_write = fw; sb.fs_get = lambda pr, path: FS.get(path); sb.fs_delete = lambda pr, L: [FS.pop(q, None) for q in L]; sb.app_mut(lambda x: x.update({"fs_ok": True, "fs_proj": "p"}))
    PO = []; sb.ntfy_pub = lambda *a, **k: PO.append(a) or True; sb.app_relay = lambda *a, **k: "http://x"
    long_ = "Dostlar! " + "Uzyn düşündiriş sözleri " * 20; sb.RUN["g_recent"] = {"gm0000000500": {"i": D(OWN), "n": "Eyesi", "t": long_, "id": "gm0000000500", "ts": now}}
    G_ = lambda i, **r: adm("o", "AAAABBBBCCCC", D(OWN), {"a": "gpin", "id": i, "n": "Eyesi", **r})
    await G_("gm0000000500", t=long_[:200]); check("köne programma: doly tekst botuň ýadyndan", pin().get("f") == long_[:1500] and pin()["t"] == long_[:200], pin())
    await G_("gm0000000501", t=long_[:200], f=long_ + "SOŇY"); check("täze programma: doly tekst özi bilen", pin()["f"].endswith("SOŇY"), pin())
    await G_("gm0000000502", t="gysga", f="gysga"); check("gysga habarda artyk f ýok", "f" not in pin(), pin()); check("suratsyz — saklamak gerek däl", sb.app_pin_keep() is False)
    FS["gi/ph77"] = "v1.surat"; WR.clear(); await G_("gm0000000503", t="📷", f="📷", pi="ph77"); check("suratly: ilki täzelenýär", sb.app_pin_keep() is True and WR == ["gi/ph77"] and FS["gi/ph77"] == "v1.surat", WR)
    check("5 günüň içinde gaýtalanmaýar, soň gaýtalanýar", not sb.app_pin_keep(now + 4 * day) and sb.app_pin_keep(now + 6 * day) and len(WR) == 2, WR)
    FS.clear(); check("surat ýok bolsa — ýalňyş «täzelendi» diýmeýär", not sb.app_pin_keep(now + 20 * day) and not FS)
    sb.RUN.pop("pin_keep_try", None); await G_(""); check("aýrylsa — setir ýok, saklamak ýok", not has("#tvpin") and not sb.app_pin_keep())
    for n_ in (1, 2): gid = sb.app_rules_pin(cfg()); check(f"/kurallar {n_}-nji gezek — suraty bilen", bool(gid) and pin()["id"] == gid and str(pin().get("pi") or "").startswith("airules"), pin())
    k_ = "gi/" + pin()["pi"]; FS.pop(k_); check("düzgün suraty pozulan bolsa — bot özi gaýtarýar", sb.app_pin_keep(now + 40 * day) and k_ in FS)
    check("gollanma suraty bot täzeden açylanda hem bar (409 ýok)", all((sb.RUN.pop("gai_guide", None), sb.app_gai_guide_pi(cfg()))[1] for _ in (1, 2)))
    src = open(sb.__file__, encoding="utf-8").read(); check("bot düzgünleri wagtal-wagtal täzeden ýazmaýar", "rules repin" not in src and not hasattr(sb, "GCHAT_RULES_EVERY"))
    p0 = pin(); sb.app_mut(lambda x: x.update({"gai_off": True})); check("AI öçük — berkidilen habar durýar", pin() == p0)

    print("— Free PUBG → Premium PUBG, Ýeni ýyl —")
    plt = {"h1:1": [[now - 60, D(i), 1500, 1] for i in range(4)], "h2:1": [[now - 60, D(i), 1500, 1] for i in range(9)], "h3:1": [[now - 60, D(1), 1500, 1]], "h4:1": [[now - 60, D(i), 1500, 1] for i in range(20)]}
    sb.app_play = lambda a, n=None: {h: (1500, len(v), len(v)) for h, v in plt.items()}; sb.app_play_k = lambda p: 1.0
    check("iň köp oýunçyly öňde, 1 adamly ýok, mugt däl ýok", sb.app_pg_shared(cfg(), {"h1:1", "h2:1", "h3:1"}) == ["h2:1", "h1:1"], sb.app_pg_shared(cfg(), {"h1:1", "h2:1", "h3:1"}))
    sb.app_play_k = lambda p: 2.0 if p[1] == 9 else 1.0; check("derrew taşlanýan serwer ýok", sb.app_pg_shared(cfg(), {"h1:1", "h2:1"}) == ["h1:1"]); check("açyk meta-da #tvpgp ýok", not has("#tvpgp"))
    check("Ýeni ýyl hemişe öçük", has("#tvny") == ["#tvny: 0"] and not hasattr(sb, "cmd_yeniyil") and "yeniyil" not in sb.CMD_HELP)
    R_ = sb.app_ai_rules_base(cfg()); check("AI düzgünlerinde gar / ❄ düwmesi ýok", "ak gar ýagýar" not in R_ and "gar üýşýär" not in R_ and "aýryldy" in R_)
    for c in ("baza", "chatkapat", "premeksi"): check("/vpn sanawynda /" + c, c in sb.CMD_HELP)
asyncio.run(main()); print(f"{ok[0]} ✅ / {ok[1]} ❌"); sys.exit(1 if ok[1] else 0)
