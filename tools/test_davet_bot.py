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
asyncio.run(main()); asyncio.run(hile()); print(ok); sys.exit(1 if ok[1] else 0)
