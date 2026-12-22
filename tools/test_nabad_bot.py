# n/a kodlary gizlemek (app_cm_bad) — bot synagy. Ulanylyşy: python3 tools/test_nabad_bot.py /tmp/w_na  (bukja pozulyp täzeden döredilýär)
import os, sys, time, importlib.util, shutil
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k")
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk", HUNT_FILE="hunt.json", HUNT_BAD_FILE="hb.txt").items(): setattr(sb, k, W + "/" + v)
sb.geo_lookup = lambda hs: {}; sb.exit_country = lambda c, geo: ("de", 0)
ok = [0, 0]
def check(n, c): ok[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n)
now = time.time(); hp = lambda i: f"5.9.{i // 250}.{i % 250 + 1}:443"
code = lambda i: f"vless://11111111-1111-4111-8111-111111111111@{hp(i)}?type=tcp&security=none#x"
def cm(rows, t=None):   # {i: (ms beren, n/a)}
    sb.RUN["cm"] = {hp(i): {f"d{k}": ((90 if k < a else -1), t or now) for k in range(a + b)} for i, (a, b) in rows.items()}
S = sb.hunt_st()
S["pool"] = {hp(i): {"c": code(i), "g": 3, "d": ["a", "b"], "ta": int(now), "tl": int(now), "tm": 50 + i, "ts": int(now), "ok": int(now)} for i in range(200)}
lst = lambda: {sb.app_x_hp(c) for c in sb.hunt_codes({})}
check("maglumat ýok — 150 iň çalt kod (öňki ýaly)", lst() == {hp(i) for i in range(150)})
good = {i: (150, 50) for i in range(120)}
cm({**good, **{i: (4, 234) for i in range(120, 150)}})
L = lst()
check("30 erbet kod gizlendi", not L & {hp(i) for i in range(120, 150)})
check("ýerine indiki tassyklanan 30 kod girdi (jemi 150)", len(L) == 150 and {hp(i) for i in range(150, 180)} <= L)
check("howuzdan pozulmady", len(S["pool"]) == 200)
cm(good); check("ölçeg gelmese hem 2 sagat gizlin galýar (ýanyp-öçmeýär)", hp(120) not in lst())
check("2 sagatdan soň ýene synanyşylýar", hp(120) not in sb.app_cm_bad(now + sb.CM_BAD_SEC + 1))
sb.RUN["cm_bad"] = {}; cm({**good, 130: (92, 114), 131: (3, 4), 132: (10, 90), 133: (9, 91)}); b = sb.app_cm_bad(now)
check("45% ms / az telefon (7) / hut 10% — galýar; 9% — gizlenýär", b == {hp(133)})
sb.RUN["cm_bad"] = {}; cm({**{i: (2, 200) for i in range(80)}, **{i: (150, 50) for i in range(80, 150)}})
check("ýarysyndan köpüsi erbet (internet özi ýok) — hiç zat gizlenmeýär", not sb.app_cm_bad(now))
sb.RUN["cm_bad"] = {}; cm({**good, 5: (1, 200)}, now - sb.APP_CM_WIN - 5)
check("20 minutdan köne ölçeg hasaba alynmaýar", not sb.app_cm_bad(now))
print(ok); sys.exit(1 if ok[1] else 0)
