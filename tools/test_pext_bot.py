# ⏫ Toplu Premium uzaltmak — bot synagy (topar bölünişi, bir gezeklik, satuw sany üýtgemeýär, düwmeler, programma admin haýyşy). Ulanylyşy: python3 tools/test_pext_bot.py /tmp/w_pext
import os, sys, time, asyncio, importlib.util, shutil, types, json
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k")
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk").items(): setattr(sb, k, W + "/" + v)
ok = [0, 0]
def check(n, c, x=""): ok[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n + ("" if c else f"   → {x!r}"[:400]))
D = lambda i: f"d{i:011d}"; now = int(time.time()); day = 86400; order = []
sb.app_sync = lambda *a, **k: order.append("sync"); sb.app_send = lambda d, o: order.append((d, dict(o)))
def key(i, exp, **k): return {"exp": exp, "ts": now - 3 * day, "by": "prem:Satyjy", "dev": D(i), "prem": 1, **k}
W1, W2, M1, OWN, YR, TR, EXP, INF, OLD, TWO, MW = range(1, 12)
KEYS = {"W1": key(W1, now + 4 * day), "W2": key(W2, now + 2 * day), "M1": key(M1, now + 20 * day), "OWN": key(OWN, now + 5 * day, by="prem:Eyesi"), "YR": key(YR, now + 300 * day),
        "TR": key(TR, now + 600, trial=1), "EXP": key(EXP, now - 60), "INF": key(INF, 0), "OLD": key(OLD, now + 4 * day), "TWOa": key(TWO, now + 1 * day), "TWOb": key(TWO, now + 6 * day), "MW": key(MW, now + 9 * day),
        "GIFT": {"exp": now + 2 * day, "ts": now, "by": "gift", "dev": D(W1)}}
SALE = [[now - 3 * day, D(W1), 7, "Satyjy"], [now - 3 * day, D(W2), 7, "Satyjy"], [now - 3 * day, D(M1), 30, "Satyjy"], [now - 3 * day, D(YR), 365, "Satyjy"], [now - 3 * day, D(TR), 7, "S"], [now - 9 * day, D(EXP), 7, "S"],
        [now - 3 * day, D(TWO), 7, "S"], [now - 20 * day, D(MW), 30, "S"], [now - 3 * day, D(MW), 7, "S"]]
sb.mutate(lambda d: d.setdefault("app", {}).update({"fid": "f", "keys": KEYS, "psale": SALE, "prem_log": [{"dev": D(OWN), "d": 7, "by": "Eyesi", "ts": now - 2 * day}],
    "devs": {D(i): {"nick": f"N{i}", "f": now - 30 * day, "l": now} for i in range(1, 12)}, "apw": {"o1": {"pw": "AAAA-BBBB-CCCC", "role": "f", "name": "Eyesi", "dev": D(90), "perm": "all"}}}))
cfg = lambda: sb.app_cfg(sb.load_db()); exp = lambda k: cfg()["keys"][k]["exp"]
out = []
class Msg:
    text = ""; photo = None; caption = None; forward_origin = None; document = None
    async def reply_text(self, t, **k): out.append((t, k.get("reply_markup"))); return self
class Q:
    def __init__(s, d): s.data = d; s.from_user = types.SimpleNamespace(id=111, username="o", first_name="Eyesi"); s.message = Msg()
    async def answer(s, *a, **k): pass
async def _edit(q, t, kb=None, **k): out.append((t, kb))
sb.safe_edit = _edit
C_ = types.SimpleNamespace(bot=types.SimpleNamespace(), args=[], user_data={}, application=None)
btns = lambda kb: [(b.text, b.callback_data) for r in kb.inline_keyboard for b in r]
async def tap(d): out.clear(); await sb.cb(types.SimpleNamespace(callback_query=Q(d), effective_user=Q(d).from_user), C_); await asyncio.sleep(1.2 if d.startswith("pxy") else 0); return out[-1]
async def write(t):
    out.clear(); m = Msg(); m.text = t; await sb.msg_handler(types.SimpleNamespace(message=m, effective_message=m, effective_user=types.SimpleNamespace(id=111, username="o", first_name="o", language_code="tr"), effective_chat=types.SimpleNamespace(id=111, type="private")), C_); return out[-1]
async def main():
    G = sb.app_pext_groups(cfg()); check("haftalık grup", set(G["w"]) == {D(W1), D(W2), D(OWN), D(OLD), D(TWO), D(MW)}, G["w"]); check("aylık grup", set(G["m"]) == {D(M1)}, G["m"])
    check("yıllık + süresiz ayrı; deneme / biten yok", G["o"] == 2, G["o"]); check("iki Premium anahtarı varsa uzun olan", G["w"][D(TWO)] == "TWOb")
    check("ana menüde düğme", ("⏫ Premium uzat", "pxt") in btns(sb.home(111)[1]))
    t, kb = await tap("pxt"); check("ilk ekran sayıları", "<b>6</b> kişi" in t and "<b>1</b> kişi" in t and [x[1] for x in btns(kb)][:2] == ["pxt:w", "pxt:m"], t)
    t, kb = await tap("pxt:w"); check("hazır gün düğmeleri + elle", [x[1] for x in btns(kb)][:10] == [f"pxt:w:{d}" for d in (1, 2, 3, 5, 7, 10, 15, 20, 30)] + ["pxt:w:e"], btns(kb))
    b0 = {k: exp(k) for k in KEYS}; t, kb = await tap("pxt:w:3"); go = btns(kb)[0][1]; check("önizleme değiştirmiyor", {k: exp(k) for k in KEYS} == b0 and "6</b> kişinin" in t and "+3 gün" in t and go.startswith("pxy:w:3:"), t)
    order.clear(); t, kb = await tap(go); check("haftalıkların hepsi +3 gün", all(exp(k) == b0[k] + 3 * day for k in ("W1", "W2", "OWN", "OLD", "TWOb", "MW")), {k: (exp(k) - b0[k]) / day for k in KEYS}); check("diğerlerine dokunulmadı", all(exp(k) == b0[k] for k in ("M1", "YR", "TR", "EXP", "INF", "TWOa")))
    check("duran sıradan anahtar da 3 gün bekler", exp("GIFT") == b0["GIFT"] + 3 * day); check("önce liste, sonra mesajlar; tek liste yazımı", order[0] == "sync" and order.count("sync") == 1 and len(order) == 7, order[:3])
    check("mesaj: prem + x + yeni süre", [o for o in order if o != "sync" and o[0] == D(W1)][0][1] == {"k": "prem", "key": "W1", "d": 3, "exp": exp("W1"), "x": 1}); check("sonuç yazısı", "6</b> kişiye +3" in t and "Haftalık: 6 kişi, +3 gün" in t, t)
    b1 = {k: exp(k) for k in KEYS}; t, _ = await tap(go); check("aynı düğmeye ikinci basış — tekrar eklemez", {k: exp(k) for k in KEYS} == b1 and "zaten yapıldı" in t, t)
    G = sb.app_pext_groups(cfg()); check("uzatınca grup değişmez", set(G["w"]) == {D(W1), D(W2), D(OWN), D(OLD), D(TWO), D(MW)} and set(G["m"]) == {D(M1)}, G)
    check("satış sayısı değişmez", cfg()["psale"] == SALE and len(cfg()["prem_log"]) == 1)
    await tap("pxt:m:e"); t, _ = await write("abc"); check("elle: yanlış yazı", "1 ile 365" in t and sb.STATE.get(111, {}).get("action") == "pext"); t, kb = await write("12 gün"); check("elle 12 gün → önizleme", "1</b> kişinin" in t and "+12 gün" in t and btns(kb)[0][1].startswith("pxy:m:12:"), t)
    await tap(btns(kb)[0][1]); check("aylık +12 gün", exp("M1") == b0["M1"] + 12 * day and exp("W1") == b1["W1"])
    sent = []; sb.app_adm_out = lambda dev, pw, resp: resp
    # programma: eýesiniň admin haýyşy (iki gezek gelse — bir gezek goşulýar)
    r1 = await sb.app_pext_run("w", 1, "Eyesi", "a777"); r2 = await sb.app_pext_run("w", 1, "Eyesi", "a777"); check("programdan tekrar gelen istek bir kez", r1 == 6 and r2 is None and exp("W2") == b1["W2"] + day)
    check("hatalı değer", await sb.app_pext_run("x", 5, "E", "q1") == 0 and await sb.app_pext_run("w", 999, "E", "q2") == 0)
    sn = sb.app_adm_snap(cfg(), dict(cfg()["apw"]["o1"]), D(90)); check("panel: kişi sayıları", sn.get("pxt") == {"w": 6, "m": 1}, sn.get("pxt")); check("panel listesinde tarif aynı", {x["dev"]: x["d"] for x in sn["prem"]}[D(OLD)] == 7, [x["d"] for x in sn["prem"]])
    sn = sb.app_adm_snap(cfg(), {"pw": "SSSS-SSSS-SSSS", "role": "a", "perm": "sel", "name": "Satyjy"}, D(80)); check("satıcı görmez", "pxt" not in sn)
asyncio.run(main()); print(f"{ok[0]} ✅ / {ok[1]} ❌"); sys.exit(1 if ok[1] else 0)
