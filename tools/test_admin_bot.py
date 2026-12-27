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

P_ = {x["dev"]: x for x in s["prem"]}; B_ = {x["dev"]: x for x in reversed(s["buys"])}
check("tarif: aýlyk / hepdelik / çäksiz", (P_[LIVE]["d"], P_[BACK]["d"], P_[UNL]["d"]) == (30, 7, 0))
check("alan wagty we gutarýan wagty", P_[LIVE]["ts"] == now - 25 * D and P_[LIVE]["exp"] == now + 5 * D and B_[BACK]["ts"] == now - 6 * D and B_[BACK]["exp"] == now + D and B_[UNL]["exp"] == 0)

print("— 23.12.2026: «👑 Satılan Premium» düwmesi (ana menýu) —")
SELL2 = "a00000000009"; F0 = 111
sb.mutate(lambda d: d["app"]["devs"].__setitem__(SELL2, {"nick": "Aman <b>", "f": now, "l": now}))
sb.mutate(lambda d: d["app"]["prem_log"].extend([{"dev": LIVE, "d": 30, "by": "Eyesi", "ts": now - 50}, {"dev": LIVE, "d": 7, "by": "Dereje", "ts": now - 40}, {"dev": LIVE, "d": -1, "by": "Satyjy", "ts": now - 30}]))
A = lambda: sb.app_cfg(sb.load_db())
check("köne ýazgylardan: diňe satyjynyň satanlary (eýesi, dereje, aýyrmak — ýok)", len(sb.app_psale(A())) == 7)
btn = lambda: [b.text for r in sb.home(F0)[1].inline_keyboard for b in r if (b.callback_data or "") == "psale"]
check("ana menýuda düwme bar, hiç bakylmadyk — 7 yeni", btn() == ["👑 Satılan Premium · 7 yeni"]); print("   ", btn())
t1, s1 = sb.psale_text(F0); print(t1[:900])
check("ilkinji bakyş: 7", "İlk bakış" in t1 and "<b>7</b>" in t1)
check("bakylandan soň düwmede san ýok", btn() == ["👑 Satılan Premium"])
time.sleep(1.1)
sb.app_prem_give(SELL2, 30, "Satyjy", True); sb.app_prem_give(GIFT, 365, "Eyesi", False); sb.app_prem_give(DEAD, 7, "Dereje")
check("satyjy 1 satdy, eýesi 1 berdi, dereje 1 — düwmede 1 yeni", btn() == ["👑 Satılan Premium · 1 yeni"])
sb.app_prem_give(SELL2, 30, "Satyjy", True)
check("programma şol bir satuwy gaýtadan iberdi — iki sanalmaýar", len(sb.app_psale(A())) == 8)
t2, s2 = sb.psale_text(F0); check("«son bakışından beri: 1»", "Son bakışından beri" in t2 and "</i>): <b>1</b>" in t2 and "Aman &lt;b&gt;" in t2)
t3, s3 = sb.psale_text(F0, s2); check("Yenile — şol bir «son bakış» galýar (1 ýitmeýär)", s3 == s2 and "</i>): <b>1</b>" in t3)
check("beýleki eýesiniň hasaby aýratyn", len(sb.psale_new(A(), 222)) == 8)
sb.app_mut(lambda x: x.__setitem__("prem_log", [{"dev": LIVE, "d": 1, "by": "Eyesi", "ts": now}] * 300))
check("prem_log dolup köne ýazgylar düşse-de jemi ýitmeýär", len(sb.app_psale(A())) == 8)
check("Telegram çägi (4096)", len(t3) < 4096)
import re
h_, a_ = t3.split("Haftalık alanlar")[1].split("Aylık alanlar"); check("bot: hepdelik we aýlyk aýry", sb.app_ref_code(BACK) in h_ and sb.app_ref_code(BACK) not in a_ and sb.app_ref_code(LIVE) in a_ and "→" in a_ and "süresiz" in a_)
check("bot: gutaran adamda «bitti»", "bitti" in t3); print(t3[-1500:])
sb.app_mut(lambda x: (x["devs"].update({f"b{i:011d}": {"nick": "Uzyn_nik_ady_<&>_%d" % i} for i in range(900)}), x["keys"].update({f"Z{i}": key(f"b{i:011d}", now + (i % 29 + 1) * D) for i in range(900)}),
    x.__setitem__("psale", [[now - i * 900, f"b{i:011d}", (7, 30, 365)[i % 3], "Uzyn satyjy ady %d" % (i % 30)] for i in range(900)][::-1])))
t4, _ = sb.psale_text(F0, 1); vis = len(re.sub(r"<[^>]+>", "", t4).encode("utf-16-le")) // 2; check(f"900 satuw, uzyn atlar — Telegram çägine sygýar ({vis})", vis < 4096 and len(t4) < 9000)
check("başgalara ýapyk (FOUNDER_ONLY)", "psale" in sb.FOUNDER_ONLY)

print("— 27.12.2026: «🔗 Premium aboneliği» düwmesi —")
import hashlib
U1, U2 = "https://panel.example/sub/AAA?k=1&z=<2>", "https://bos.example/sub"; hx = lambda u: hashlib.md5(u.encode()).hexdigest()[:8]
C_ = ["vless://u@1.1.1.%d:443?security=tls#%s Srv %d" % (i, "🇩🇪" if i < 4 else "🇳🇱", i) for i in range(1, 6)] + ["hy2://p@2.2.2.2:443?sni=x#🇫🇮 Hy"]
check("ana menýuda düwme bar, başgalara ýapyk", any(b.callback_data == "psub" for r in sb.home(F0)[1].inline_keyboard for b in r) and "psub" in sb.FOUNDER_ONLY)
sb.app_mut(lambda x: x.update({"psubs": []})); check("abuna ýok — düşnükli ýazgy", "Ekli abonelik yok" in sb.psub_text())
sb.app_mut(lambda x: x.update({"psubs": [U1, U2], "plast": {hx(U1): C_}, "errs": ["👑 bos.example: HTTP 500"], "ts": now - 120,
    "hp_ms": {sb.app_x_hp(C_[0]): [150, now - 60, now - 60], sb.app_x_hp(C_[5]): [210, now - 60, now - 60], sb.app_x_hp(C_[1]): [-1, now, now - 60], sb.app_x_hp(C_[2]): [90, now - 9 * 3600, now - 9 * 3600]}}))
check("«Türkmen VPN programy» sahypasynda hem düwme bar", any(b.callback_data == "psub" for r in sb.app_view(sb.load_db())[1].inline_keyboard for b in r))
sb.sub_limits = lambda u: {"total": 100 * 1024 ** 3, "download": 90 * 1024 ** 3, "upload": 0, "expire": now + 5 * D + 60} if u == U1 else {}
p_ = sb.psub_text(); print(p_)
check("salgy doly we HTML howpsuz", "sub/AAA?k=1&amp;z=&lt;2&gt;" in p_)
check("kod sany we işleýäni", "Kod: <b>6</b>" in p_ and "çalışan: <b>2</b>" in p_)
check("ýurt we protokol", "🇩🇪 3 · 🇳🇱 2 · 🇫🇮 1" in p_ and "vless: 5 · hysteria: 1" in p_)
check("kota we möhlet", "🔴 Kota: 90%" in p_ and "5 gün kaldı" in p_)
check("ikinji abuna: boş, ýalňyşy we paneli bildirmeýär", "Kod: <b>0</b>" in p_ and "HTTP 500" in p_ and "panel bildirmiyor" in p_)
sb.app_mut(lambda x: x.update({"psubs": ["https://p%d.example/" % i + "a" * 480 for i in range(5)]})); check("5 uzyn salgy — Telegram çägine sygýar", len(sb.psub_text()) < 4096)
print("Jemi:", ok[0], "/", ok[1]); sys.exit(1 if ok[1] else 0)
