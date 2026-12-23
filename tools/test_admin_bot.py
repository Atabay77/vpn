# Admin paneli jogaby (app_adm_snap) — bot synagy. Ulanylyşy: python3 tools/test_admin_bot.py <täze bukja>
# 23.12.2026: «Premium alanlar» (Satuw) — Premium möhleti gutaran ulanyjy görünmeýär (eýesiniň islegi).
import os, sys, time, importlib.util, shutil
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k")
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk").items(): setattr(sb, k, W + "/" + v)
ok = [0, 0]
def check(n, c): ok[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n)
now = int(time.time()); D = 86400
OW, SEL, LIVE, DEAD, BACK, UNL, GIFT, GONE = ("a0000000000%d" % i for i in range(8))
def key(dev, exp, **k): return {"dev": dev, "devs": [dev], "exp": exp, "ts": now - 40 * D, "prem": 1, "by": "prem:Satyjy", "sold": 1, **k}
def log(dev, d, ago, by="Satyjy"): return {"dev": dev, "d": d, "by": by, "ts": now - ago * D, "sold": 1}
sb.mutate(lambda d: d.setdefault("app", {}).update({
    "devs": {x: {"nick": x[-1], "f": now - 90 * D, "l": now, "ver": "1.48.12"} for x in (OW, SEL, LIVE, DEAD, BACK, UNL, GIFT, GONE)},
    "apw": {"own": {"pw": "P" * 16, "role": "f", "name": "Eyesi", "dev": OW}, "sel": {"pw": "Q" * 16, "role": "a", "perm": "sel", "name": "Satyjy", "dev": SEL}},
    "keys": {"K1": key(LIVE, now + 5 * D), "K2": key(DEAD, now - 60), "K3": key(BACK, now - 30 * D), "K4": key(BACK, now + D), "K5": key(UNL, 0),
             "K6": {"dev": GIFT, "devs": [GIFT], "exp": now + 9 * D, "ts": now, "by": "ref"}},   # sowgat açary — Premium däl
    "prem_log": [log(GONE, 7, 80), log(BACK, 30, 60), log(DEAD, 30, 31), log(GIFT, 30, 50), log(LIVE, 30, 25), log(UNL, 0, 20), log(BACK, 7, 6)]}))
a = sb.app_cfg(sb.load_db())
s = sb.app_adm_snap(a, a["apw"]["own"], OW)
b = [x["dev"] for x in s["buys"]]
check("möhleti dowam edýän görünýär", LIVE in b)
check("möhleti gutaran görünmeýär", DEAD not in b)
check("açary asla ýok (öçürilen) görünmeýär", GONE not in b)
check("Premium gutardy, diňe sowgat açary bar — görünmeýär", GIFT not in b)
check("täzeden alan görünýär (iki ýazgysy hem)", b.count(BACK) == 2)
check("çäksiz Premium görünýär", UNL in b)
check("iň täzesi ýokarda", b[0] == BACK and b[1] == UNL)
check("satuw sany üýtgemeýär (geçmiş hasaplanýar)", [x["t"] for x in s["sales"]] == [7])
check("Premium-lylar sanawy — diňe dowam edýänler", {x["dev"] for x in s["prem"]} == {LIVE, BACK, UNL})
check("baş sahypadaky «Premium alanlar» — gutaranlar ýok", not ({DEAD, GONE, GIFT} & {x["d"] for x in sb.app_prem_buyers(a)}))
print("Jemi:", ok[0], "/", ok[1]); sys.exit(1 if ok[1] else 0)
