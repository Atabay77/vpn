# Dost kody (ref) — bot synagy. Ulanylyşy: python3 tools/test_davet_bot.py /tmp/w_ref  (baza şol bukjada döredilýär)
import os, sys, time, asyncio, importlib.util, shutil
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k")
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk").items(): setattr(sb, k, W + "/" + v)
ok = [0, 0]
def check(n, c): ok[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n)
I, I2, U, U2, C1, M, B, MV = "a00000000001", "a00000000002", "c00000000001", "c00000000002", "c00000000003", "c00000000004", "c00000000005", "c00000000006"
now = int(time.time())
sb.mutate(lambda d: d.setdefault("app", {}).update({
    "devs": {I: {"nick": "I", "f": now - 9000, "l": now}, I2: {"nick": "I2", "f": now - 9000, "l": now},
             M: {"nick": "M", "f": now - 9000, "l": now, "hw": "HW1", "bt": "1000"}, MV: {"nick": "MV", "f": now - 9000, "l": now, "mvto": "x"}},
    "codes": {"TM-AAAAA": I, "TM-BBBBB": I2}, "ubans": [B]}))
sent = []
sb.app_send = lambda d, o: sent.append((d, dict(o)))
def to(d, k=None): return [o for d_, o in sent if d_ == d and (k is None or o.get("k") == k)]
def msg(dev, c, **k): return sb.app_on_msg(None, "f", {"dev": dev, "k": "ref", "c": c, "ver": "1.48.9", "sg": sb.APP_CERT[:8] + ".0.0", **k})   # 1.47.88: çagyryş diňe sg / täze wersiýaly telefondan
async def main():
    # 1) aýny wagtda iki haýyş (iki gezek basdy) — ikisine hem «kabul», baýrak 1 gezek
    await asyncio.gather(msg(U, "TM-AAAAA"), msg(U, "TM-AAAAA"))
    a = sb.app_cfg(sb.load_db_ro())
    check("iki haýyş — ikisine-de refok", [o["k"] for o in to(U)].count("refok") == 2 and not to(U, "refbad"))
    check("iki haýyş — dosta 1 gezek açar (1 gün)", len(to(I, "key")) == 1 and sum(1 for v in a["ref_devs"].values() if v == I) == 1)
    k1 = a["keys"][a["refkey"][I]]["exp"]
    # 2) soň şol kod ýene — refok, baýrak ýok
    sent.clear(); await msg(U, "TM-AAAAA")
    a = sb.app_cfg(sb.load_db_ro())
    check("şol kod gaýtadan — refok, täze baýrak ýok", to(U, "refok") and not to(I, "key") and a["keys"][a["refkey"][I]]["exp"] == k1)
    # 3) başga kod — refbad used
    sent.clear(); await msg(U, "TM-BBBBB")
    check("başga kod — refbad used", [o.get("why") for o in to(U, "refbad")] == ["used"] and not to(I2, "key"))
    # 4) nädogry kod / öz kody
    sent.clear(); await msg(U2, "TM-ZZZZZ")
    check("ýok kod — refbad bad", [o.get("why") for o in to(U2, "refbad")] == ["bad"])
    # 5) klon (şol enjam, şol açylyş wagty) — jogap bar
    sent.clear(); await msg(C1, "TM-AAAAA", hw="HW1", bt=1000)
    check("klon — refbad (asylyp galmaýar)", to(C1, "refbad") and to(C1, "clone") and not to(I, "key"))
    sent.clear(); await msg(C1, "TM-AAAAA", hw="HW1", bt=1000)
    check("klon 2-nji gezek (10 min içinde) — ýene refbad", to(C1, "refbad"))
    # 6) ban
    sent.clear(); await msg(B, "TM-AAAAA")
    check("ban — refbad", to(B, "refbad") and not to(I, "key"))
    # 7) göçürilen köne programma — iki gezek (10 minutlyk çäk) hem jogap
    for n_ in (1, 2):
        sent.clear(); await msg(MV, "TM-AAAAA")
        check(f"göçürilen programma {n_}-nji gezek — refbad", to(MV, "refbad") and not to(I, "key"))
async def hile():
    print("— 24.12.2026: «verileri silip kendi kodunu yazıyor» —")
    P, N1, N2, N3, FR = "e00000000001", "e00000000002", "e00000000003", "e00000000004", "e00000000005"; code = sb.app_ref_code(P); bt = now - 50000
    base = dict(hw="HWP", bt=bt, model="Samsung A14", nick="P")
    await sb.app_on_msg(None, "f", {"dev": P, "k": "hi", "ver": "1.49.1", "sg": sb.APP_CERT[:8] + ".0.0", **base}); sb.app_mut(lambda x: None)
    keys = lambda: sum(1 for v in sb.app_cfg(sb.load_db())["keys"].values() if P in sb.app_key_devs(v))
    for i in range(3): sent.clear(); await msg(P, code, ack=0, **base)
    check("maglumat pozuldy (kimlik şol), öz kody 3 gezek — ret, açar ýok", [o.get("why") for o in to(P, "refbad")] == ["own"] and keys() == 0)
    sent.clear(); await msg(N1, code, **{**base, "nick": "N1"}); check("kimlik çalşylan (root), şol wagt — ret", to(N1, "refbad") and keys() == 0)
    sent.clear(); await msg(N2, code, **{**base, "nick": "N2", "bt": now - 100}); check("telefon doly arassalanan (täze ID, täze açylyş) — şol enjam, ret", to(N2, "refbad") and keys() == 0)
    sent.clear(); await msg(N3, code, **{**base, "nick": "N3", "hw": "HWX", "bt": bt + 3}); check("kimlik + ekran ululygy üýtgedilen — açylyş wagty şol, ret", to(N3, "refbad") and keys() == 0)
    sent.clear(); await msg(FR, code, hw="HWF", bt=bt + 4000, model="Samsung A14", nick="FR"); check("hakyky dost (şol model, başga telefon) — kabul, 1 gün", to(FR, "refok") and keys() == 1)
    # sesi öçürilen adam maglumatlary pozsa
    sb.app_mut(lambda x: x.setdefault("gmutes", {}).__setitem__(P, now + 7200)); sent.clear()
    for i in range(2): await sb.app_on_msg(None, "f", {"dev": P, "k": "hi", "ack": 0, "ver": "1.49.1", **base})
    check("ses öçürilen + maglumat pozuldy — «mute» täzeden (10 min-da bir)", [o["until"] for o in to(P, "mute")] == [now + 7200])
    sent.clear(); sb.RUN["mute_at"].clear(); await sb.app_on_msg(None, "f", {"dev": P, "k": "hi", "ack": 5, "ver": "1.49.1", **base}); check("maglumaty duran telefona gaýtalanmaýar", not to(P, "mute"))
    # /davetler
    H, G = "f00000000001", "f00000000002"; day = 86400
    def f(x):
        x["devs"].update({H: {"nick": "Hile <b>", "model": "M1", "f": now - 40 * day, "l": now}, G: {"nick": "Gowy", "model": "M2", "f": now - 40 * day, "l": now}})
        for i in range(30):
            h_, g_ = f"1{i:011d}", f"2{i:011d}"; x["devs"][h_] = {"nick": "<&> uzyn at %d" % i, "model": "M1", "hw": "HH%d" % (i % 3), "f": now - 5 * day, "l": now - 5 * day + 300}; x["devs"][g_] = {"nick": "g", "model": "Q%d" % i, "hw": "G%d" % i, "f": now - 9 * day, "l": now, "vd": 6}
            x["ref_devs"][h_] = H; x["ref_devs"][g_] = G
        for i_, d_ in ((H, 5), (G, 40)): x["keys"]["KEY-%s" % i_] = {"exp": now + d_ * day, "dev": i_, "by": "ref"}; x.setdefault("refkey", {})[i_] = "KEY-%s" % i_
        x["codes"].update({sb.app_ref_code(H): H, sb.app_ref_code(G): G})
    sb.app_mut(f); a = sb.app_cfg(sb.load_db_ro()); t = sb.davetler_text(a); print(t); s_ = t.split("En çok çağıranlar")
    check("/davetler: hile ⚠️, gowy adam däl", sb.app_ref_code(H) in s_[0] and sb.app_ref_code(G) in s_[1] and "kalan" in s_[0] and "kalan" in s_[1] and "<b>1</b></blockquote>" in s_[0] and len(t) < 4096)
    t = sb.davetler_text(a, sb.app_ref_code(H)); print(t[:400]); check("/davetler TM-kod", "<b>30</b>" in t and "aynı model" in t and len(t) < 6000 and "&lt;&amp;&gt;" in t)
async def yzyna():
    print("— 25.12.2026: ýalan çagyryşlary yzyna almak —")
    H, G, day = "f00000000001", "f00000000002", 86400; A = lambda: sb.app_cfg(sb.load_db_ro()); Q = []; dm = []
    class U: id = 111
    class CQ:
        from_user = U()
        async def edit_message_text(self, t, parse_mode=None, reply_markup=None): Q.append((t, reply_markup))
    async def fake_dm(dev, t): dm.append((dev, t)); return "✅"
    sb.aidm_reply_core = fake_dm; sb.app_sync = lambda *a, **k: ev.append("sync"); ev = []; old = sb.app_send
    sb.app_send = lambda d, o: (ev.append(o.get("k")), old(d, o))
    def f(x):
        x["ref_devs"].update({"300000000001": H, "300000000002": H, "300000000003": H, "300000000004": H})
        F = lambda **k: {"nick": "r", "model": "M1", "f": now - 5 * day, "l": now - 5 * day + 300, **k}
        x["devs"].update({"300000000001": F(model="Z9"), "300000000002": F(vd=2), "300000000003": F(l=now), "300000000004": F(f=now - 3600, l=now - 3500)})   # başga model / VPN açan / galan / şu gün gelen
        x["keys"]["KEY-%s" % H]["exp"] = now + 20 * day; x["devs"][H].update(lang="ru", ad=10, lv=6, lgm=6); x["ref_al"] = {H: 34}
    sb.app_mut(f); kb = lambda m: [b.callback_data for r in m.inline_keyboard for b in r] if m else []
    check("diňe hakyky ýalanlar saýlanýar (başga model, VPN açan, galan, täze — ýok)", len(sb.app_ref_fakes(A(), H)) == 30 and not sb.app_ref_fakes(A(), G))
    check("düwme: sanawda we adamda bar, gowy adamda ýok", kb(sb.davetler_kb(A())) == ["rfv:" + H] and kb(sb.davetler_kb(A(), H)) == ["rfv:" + H] and sb.davetler_kb(A(), G) is None and sb.davetler_kb(A(), "-") is None)
    xg = sb.app_xp(A(), G); x0 = sb.app_xp(A(), H)[0]; await sb.refvoid_cb(CQ(), "rfv:" + H); print(Q[-1][0])
    check("öňünden görkezilýär, hiç zat üýtgemeýär, duýduryş gitmeýär", kb(Q[-1][1]) == ["rfy:" + H, "rfn"] and sb.app_xp(A(), H)[0] == x0 and not dm and "16 gün" in Q[-1][0])
    sent.clear(); ev.clear(); await sb.refvoid_cb(CQ(), "rfy:" + H); print(Q[-1][0]); print(dm)
    a = A(); check("bal aýryldy, hakyky dostlar galdy", x0 - sb.app_xp(a, H)[0] == 1500 and sum(1 for v in a["ref_devs"].values() if v == H) == 4 and sb.app_xp(a, G) == xg)
    check("ýalan günler aýryldy, hakyky 4 dostuň 4 güni galdy", abs(a["keys"]["KEY-" + H]["exp"] - now - 4 * day) < 60 and a["keys"]["KEY-" + G]["exp"] == now + 40 * day)
    check("ilki sanaw, soň telefona habar; dereje hem", ev.index("sync") < ev.index("keyupd") and to(H, "lvl") and not to(H, "lvl")[0]["up"] and "key" not in to(H, "lvl")[0])
    check("duýduryş 1 gezek, öz dilinde", len(dm) == 1 and dm[0][0] == H and "заблокированы" in dm[0][1] and "1500" in dm[0][1] and "(16)" in dm[0][1])
    await sb.refvoid_cb(CQ(), "rfy:" + H); check("ikinji gezek basylsa — hiç zat", len(dm) == 1 and "zaten" in Q[-1][0] and A()["ref_warn"][H]["n"] == 1)
    sent.clear(); fk = next(iter(A()["ref_void"])); await msg(fk, sb.app_ref_code(H)); check("aýrylan telefon kody gaýtadan ulanyp bilmeýär", [o.get("why") for o in to(fk, "refbad")] == ["used"] and fk not in A()["ref_devs"])
    def again(x):
        for i in range(5): d_ = f"4{i:011d}"; x["devs"][d_] = {"nick": "n", "model": "M1", "f": now - 2 * day, "l": now - 2 * day + 100}; x["ref_devs"][d_] = H
    sb.app_mut(again); r = sb.app_ref_alert(now); check("gaýtalasa — habarda «DAHA ÖNCE UYARILDI»", any(d_ == H and "DAHA ÖNCE UYARILDI" in t_ for t_, d_ in r))
    check("/davetler TM-kod: uyarıldı", "Uyarıldı" in sb.davetler_text(A(), sb.app_ref_code(H)))
    def many(x):   # 40 hakyky dost + 5 ýalan: şübhe baly pes, ýöne duýduryş alan adam
        for i in range(40): d_ = f"5{i:011d}"; x["devs"][d_] = {"nick": "n", "model": "Q%d" % i, "f": now - 5 * day, "l": now, "vd": 4}; x["ref_devs"][d_] = H
        x["ref_al"][H] = 60; x["ref_warn"][H]["al"] = 0
    sb.app_mut(many); sc = next(z[0] for z in sb.app_ref_scan(A(), now) if z[1] == H); r = sb.app_ref_alert(now)
    check("köp hakyky dostuň arasynda az ýalan — duýduryş alana habar we düwme bar", sc < 50 and any(d_ == H and "tekrar yaptı" in t_ for t_, d_ in r) and "rfv:" + H in kb(sb.davetler_kb(A())))
    check("şol habar gaýtalanmaýar", not any(d_ == H for t_, d_ in sb.app_ref_alert(now)))
    sb.app_mut(lambda x: [x["ref_devs"].pop(f"5{i:011d}") for i in range(40)])
    # Premium wagtynda duran açar: Premium galan wagty hasaba alynmaýar, Premium-a degilmeýär; DM bolmasa — goldaw söhbeti
    def prem(x): x["keys"]["PR"] = {"exp": now + 30 * day, "dev": H, "by": "buy", "prem": 1}; x["keys"]["KEY-" + H]["exp"] = now + 32 * day; x["ref_devs"].pop("300000000001"); x["ref_devs"].pop("300000000002"); x["ref_devs"].pop("300000000003"); x["ref_devs"].pop("300000000004"); x["devs"][H]["lang"] = "tk"
    sb.app_mut(prem)
    async def no_dm(dev, t): return "⚠️ Gönderilemedi"
    sb.aidm_reply_core = no_dm; sent.clear(); await sb.refvoid_cb(CQ(), "rfy:" + H); a = A()
    check("Premium: Premium açar üýtgemedi, duran 2 gün aýryldy", a["keys"]["PR"]["exp"] == now + 30 * day and abs(a["keys"]["KEY-" + H]["exp"] - now - 30 * day) < 60)
    check("hususy habar gitmese — goldaw söhbetine", len(to(H, "tk")) == 1 and "banlanarsyňyz" in to(H, "tk")[0]["t"] and "destek" in Q[-1][0])
asyncio.run(main()); asyncio.run(hile()); asyncio.run(yzyna()); print(ok); sys.exit(1 if ok[1] else 0)
