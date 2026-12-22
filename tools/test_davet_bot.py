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
asyncio.run(main()); print(ok); sys.exit(1 if ok[1] else 0)
