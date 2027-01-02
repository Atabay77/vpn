# 02.01.2027 — «her şey bazadan» düwmesi, chaty wagtlaýyn öçürmek, Premium-dan gün aýyrmak, Free PUBG → Premium PUBG, Ýeni ýyl ýok.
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
    sb.relay_health = lambda u, *a, **k: (True, "x"); sb.RUN["kopri_ok"] = None; t, kb = await tap("bz:1"); check("açyldy — #tvgc ýok, beýleki setirler öňki ýaly", cfg().get("bz_on") and not has("#tvgc") and "AÇIK" in t and ("⚪️ Kapat — eski haline dön", "bz:0") in btns(kb), t)
    sb.RUN["kopri_ok"] = ["https://a"]; m1 = meta(); check("köpri işleýär — bazada galýar", not has("#tvgc"))
    sb.RUN["kopri_ok"] = []; check("ähli köpri öçse — Google wagtlaýyn gaýdýar", has("#tvgc") == g0); t, _ = await tap("bz"); check("ýagdaý dogry aýdylýar", "çalışan köprü yok" in t, t)
    sb.RUN["kopri_ok"] = ["https://a"]; check("köpri açylsa — ýene baza", not has("#tvgc")); t, kb = await tap("app_v"); check("Programma sahypasynda iki düwme", ("🗄 Her şey bazadan: 🟢", "bz") in btns(kb) and ("💬 Chat: 🟢 açık", "gco") in btns(kb), btns(kb))
    t, _ = await tap("bz:0"); check("öçürildi — edil öňki ýaly", has("#tvgc") == g0 and "bz_on" not in cfg() and sorted(set(meta()) - set(m1)) == g0, sorted(set(meta()) ^ set(m1)))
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
    r = await adm("s", "SSSSSSSSSSSS", D(80), {"a": "premcut", "dev": D(A1), "d": 3, "id": 8}); check("satyjy aýryp bilmeýär", exp("KA") == e1 - 3 * day)
    r = await adm("p", "DDDDEEEEFFFF", D(OWN2), {"a": "premcut", "dev": D(OWN), "d": 3, "id": 9}); check("Owner 2 esasy eýesine degip bilmeýär", exp("KO") == now + 9 * day, r)
    r = await adm("o", "AAAABBBBCCCC", D(OWN), {"a": "premcut", "dev": D(INF), "d": 3, "id": 10}); check("programma: möhletsiz — düşündiriş", "möhletsiz" in (r.get("err") or ""), r)
    r = await adm("o", "AAAABBBBCCCC", D(OWN), {"a": "premcut", "dev": D(A1), "d": 0, "id": 11}); check("programma: 0 gün — ýalňyş", bool(r.get("err")) and exp("KA") == e1 - 3 * day, r)
    t, kb = await tap("pxt"); check("Premium uzat sahypasynda düwme", ("➖ Bir kişiden gün eksilt", "pcut") in btns(kb)); t, _ = await cmd(sb.cmd_premeksi, "N1", "1"); check("/premeksi nik gün → önizleme", exp("KA") == e1 - 3 * day and "N1" in t, t)

    print("— Free PUBG → Premium PUBG, Ýeni ýyl —")
    plt = {"h1:1": [[now - 60, D(i), 1500, 1] for i in range(4)], "h2:1": [[now - 60, D(i), 1500, 1] for i in range(9)], "h3:1": [[now - 60, D(1), 1500, 1]], "h4:1": [[now - 60, D(i), 1500, 1] for i in range(20)]}
    sb.app_play = lambda a, n=None: {h: (1500, len(v), len(v)) for h, v in plt.items()}; sb.app_play_k = lambda p: 1.0
    check("iň köp oýunçyly öňde, 1 adamly ýok, mugt däl ýok", sb.app_pg_shared(cfg(), {"h1:1", "h2:1", "h3:1"}) == ["h2:1", "h1:1"], sb.app_pg_shared(cfg(), {"h1:1", "h2:1", "h3:1"}))
    sb.app_play_k = lambda p: 2.0 if p[1] == 9 else 1.0; check("derrew taşlanýan serwer ýok", sb.app_pg_shared(cfg(), {"h1:1", "h2:1"}) == ["h1:1"]); check("açyk meta-da #tvpgp ýok", not has("#tvpgp"))
    check("Ýeni ýyl hemişe öçük", has("#tvny") == ["#tvny: 0"] and not hasattr(sb, "cmd_yeniyil") and "yeniyil" not in sb.CMD_HELP)
    R_ = sb.app_ai_rules_base(cfg()); check("AI düzgünlerinde gar / ❄ düwmesi ýok", "ak gar ýagýar" not in R_ and "gar üýşýär" not in R_ and "aýryldy" in R_)
    for c in ("baza", "chatkapat", "premeksi"): check("/vpn sanawynda /" + c, c in sb.CMD_HELP)
asyncio.run(main()); print(f"{ok[0]} ✅ / {ok[1]} ❌"); sys.exit(1 if ok[1] else 0)
