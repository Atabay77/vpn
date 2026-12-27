# 🌉 Köpriler — bot synagy: düwme bilen goşmak / öňe almak / aýyrmak, çägi dolan köpriden derrew indikä geçmek. Ulanylyşy: python3 tools/test_kopri_bot.py /tmp/w_kopri
import os, sys, asyncio, importlib.util, shutil, urllib.error, types
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k"); os.environ.pop("RELAY_URL", None)
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk", RELAY_DATA=W).items(): setattr(sb, k, W + "/" + v if k != "RELAY_DATA" else W)
ok = [0, 0]
def check(n, c, x=""): ok[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n + ("" if c else f"   → {x!r}"[:400]))
BASE, A, B, C, X = "http://1.2.3.4:8090", "https://a.srv.us", "https://b.lhr.life", "https://c.share.zrok.io", "https://basga.srv.us"
ST = {BASE: "S1", A: "S1", B: "S1", C: "S1", X: "S9"}
def health(u):
    v = ST.get(u, OSError("ýok"))
    if isinstance(v, int): raise urllib.error.HTTPError(u, v, "x", {}, None)
    if isinstance(v, Exception): raise v
    return (True, "1.42", True, v) if v else (False, "", False, "")
sb.relay_health = health; syncs = []; sb.app_sync = lambda *a, **k: syncs.append(a)
sb.mutate(lambda d: d.setdefault("app", {}).update({"relay": BASE, "fid": "f"}))
out = []
class Msg:
    text = ""; photo = None; caption = None; forward_origin = None; document = None
    async def reply_text(self, t, **k): out.append((t, k.get("reply_markup"))); return self
class Bot:
    async def send_message(self, uid, t, **k): out.append((t, k.get("reply_markup")))
class Q:
    def __init__(s, d): s.data = d; s.from_user = types.SimpleNamespace(id=111, username="o", first_name="o"); s.message = Msg()
    async def answer(s, *a, **k): pass
async def _edit(q, t, kb=None, **k): out.append((t, kb))
sb.safe_edit = _edit
def btns(kb): return [(b.text, b.callback_data) for r in kb.inline_keyboard for b in r]
C_ = types.SimpleNamespace(bot=Bot(), args=[], user_data={}, application=None)
async def tap(d): out.clear(); await sb.cb(types.SimpleNamespace(callback_query=Q(d), effective_user=Q(d).from_user), C_); return out[-1]
async def write(t):
    out.clear(); m = Msg(); m.text = t; u = types.SimpleNamespace(message=m, effective_message=m, effective_user=types.SimpleNamespace(id=111, username="o", first_name="o", language_code="tr"), effective_chat=types.SimpleNamespace(id=111, type="private"))
    await sb.msg_handler(u, C_); return out[-1] if out else ("", None)
cfg = lambda: sb.app_cfg(sb.load_db())
async def main():
    check("ana menüde «Köprüler» düğmesi", ("🌉 Köprüler", "kop") in btns(sb.home(111)[1]))
    t, kb = await tap("kop"); check("boş liste + «Köprü ekle»", "Köprü yok" in t and ("➕ Köprü ekle", "kop_add") in btns(kb), t)
    await tap("kop_add"); t, kb = await write("https://a.srv.us/health"); check("ilk köprü ana köprü oldu (fazla yazı temizlendi)", cfg().get("relay_pub") == A and "eklendi" in t and "şu an kullanılan" in t, t); check("telefonlara gönderildi", bool(syncs))
    await tap("kop_add"); t, kb = await write("salam"); check("yanlış adres — tekrar soruyor", "böyle olmalı" in t and sb.STATE.get(111, {}).get("action") == "kop_add", t)
    t, kb = await write(X); check("başka bazanın tüneli kabul edilmez", "eklenmedi" in t and X not in sb.kopri_all(), t)
    t, kb = await write(f"{B}\n{C}"); check("iki köprü birden", sb.kopri_all() == [A, B, C], sb.kopri_all())
    check("düğmeler: öne al + sil", [x[0] for x in btns(kb)][2:7] == ["🗑 1. sil", "⭐ 2. öne al", "🗑 2. sil", "⭐ 3. öne al", "🗑 3. sil"], btns(kb))
    ST[A] = 429; ch = sb.kopri_check(); check("limiti dolan köprüden HEMEN sonrakine", ch and sb.app_relay_pub() == B and sb.RUN["kopri_ok"] == [B, C], sb.RUN.get("kopri_ok"))
    t, kb = await tap("kop"); check("sebep görünüyor", "limiti dolmuş (HTTP 429)" in t and "🔴" in t, t)
    ST[A] = "S1"; sb.kopri_check(); check("limit açılınca birinciye geri", sb.app_relay_pub() == A)
    ST[A] = OSError("x"); r = [sb.kopri_check() for _ in range(3)]; check("cevapsız köprü 3 kontrolden sonra çıkar", r == [False, False, True] and sb.app_relay_pub() == B, r); ST[A] = "S1"; sb.kopri_check()
    t, kb = await tap("kop_1:" + sb.kopri_id(C)); check("öne al: 3. köprü ana oldu, eskisi yedek", sb.kopri_all() == [C, A, B] and sb.app_relay_pub() == C, sb.kopri_all())
    t, kb = await tap("kop_x:" + sb.kopri_id(C)); check("ana köprü silindi — sıradaki ana oldu", sb.kopri_all() == [A, B] and sb.app_relay_pub() == A, sb.kopri_all())
    C_.args = ["sil", B]; await sb.cmd_kopri(types.SimpleNamespace(effective_user=types.SimpleNamespace(id=111)), C_); check("/kopri sil", sb.kopri_all() == [A]); C_.args = ["ekle", B]; await sb.cmd_kopri(types.SimpleNamespace(effective_user=types.SimpleNamespace(id=111)), C_); check("/kopri ekle", sb.kopri_all() == [A, B])
    C_.args = ["off"]; await sb.cmd_kopri(types.SimpleNamespace(effective_user=types.SimpleNamespace(id=111)), C_); check("/kopri off — doğrudan baza", sb.app_relay_pub() == BASE and not sb.kopri_all()); C_.args = []
    await tap("kop_add"); await write(A); await tap("kop_x:" + sb.kopri_id(A)); check("son köprü silinince baza", sb.app_relay_pub() == BASE, sb.app_relay_pub())
# ---- 25.12.2026: «0 serwer» — GitLab-daky köpri salgysy (seed.txt) we /sifir ----
def seed():
    import time
    calls = []; now = time.time(); st = {"file": False}
    def api(cfg_, path, data=None, method=None, timeout=60):
        calls.append((method, path, data))
        if method == "PUT" and not st["file"]: raise urllib.error.HTTPError(path, 400, "x", {}, None)
        if method == "POST": st["file"] = True
        return {}
    sb.gl_api = api; sb.RUN.update(kopri_ok=[A, "http://1.2.3.4:8090", B], kopri_sid="S1"); sb.RUN.pop("gl_seed_at", None)
    sb.mutate(lambda d: d["app"].pop("gl", None)); check("GitLab sazlanmadyk — hiç zat ýazylmaýar", sb.gl_seed(now) is False and not calls)
    sb.mutate(lambda d: d["app"].update({"gl": {"tok": "T", "pid": 7, "br": "main"}}))
    check("faýl ýok — döredildi (PUT 400 → POST)", sb.gl_seed(now) is True and [c[0] for c in calls] == ["PUT", "POST"] and calls[-1][1].endswith("/files/seed.txt"), calls)
    c_ = calls[-1][2]["content"]; check("mazmuny şifrli, içinde diňe https köpriler", c_.startswith("v1.") and "srv.us" not in c_ and sb.app_dec("f", c_) == f"#tvrels: S1 {A} {B}", c_)
    calls.clear(); check("üýtgeşme ýok — commit ýok", sb.gl_seed(now + 9999) is False and not calls)
    sb.RUN["kopri_ok"] = [B]; check("üýtgedi, ýöne ýarym sagat geçmedi — garaşýar", sb.gl_seed(now + 60) is False and not calls)
    check("ýarym sagatdan soň täzelendi", sb.gl_seed(now + 1900) is True and [c[0] for c in calls] == ["PUT"] and sb.app_dec("f", calls[0][2]["content"]) == f"#tvrels: S1 {B}", calls)
    calls.clear(); sb.RUN["kopri_ok"] = []; check("işleýän köpri ýok — öňki salgy galýar", sb.gl_seed(now + 9999) is False and not calls)
    sb.RUN["zero"] = []; check("/sifir boş", "gelmedi" in sb.sifir_txt(now))
    sb.RUN["zero"] = [[int(now) - 50, "ab" * 6, "1.50.0", "24/32", "LG <K10>", "NET", 95, "drive"], [int(now) - 40, "cd" * 6, "1.50.0", "29", "Tecno", "SYR 128", 22, "vps"]]
    t_ = sb.sifir_txt(now); check("/sifir: sebäp, Android, garaşma", "internet yok / zayıf <b>1</b>" in t_ and "liste geldi ama açılmadı <b>1</b>" in t_ and "Android 7.0 32-bit" in t_ and "LG &lt;K10&gt;" in t_ and "en uzun 95 sn" in t_, t_)
async def fds():
    # 26.12.2026: açyk birikme çägi — hyzmatyň cgroup-yndan tapylan programmada işläp durka galdyrylýar
    import subprocess, resource, builtins
    p = subprocess.Popen([sys.executable, "-c", "import resource,time;h=resource.getrlimit(resource.RLIMIT_NOFILE)[1];resource.setrlimit(resource.RLIMIT_NOFILE,(1024,h));print(1,flush=True);time.sleep(60)"], stdout=subprocess.PIPE)
    try:
        p.stdout.readline(); op = builtins.open; real = lambda f, *a, **k: (__import__("io").StringIO(f"{p.pid}\n999999999\n") if str(f).endswith("/tmkopri.service/cgroup.procs") else op(f, *a, **k))
        sb.RUN.pop("fds", None); sb.open = real
        try: r = sb.srv_fds()
        finally: del sb.open
        so, ha = resource.prlimit(p.pid, resource.RLIMIT_NOFILE); want = min(sb.FD_WANT, ha) if ha != resource.RLIM_INFINITY else sb.FD_WANT
        check("açyk birikme çägi 1024 → galdyryldy, ýok hyzmat / ölen pid — sessiz", so == want > 1024 and r["tmkopri"][0] > 0 and r["tmkopri"][2] == want and "tvrelay" not in r, (so, ha, r))
    finally: p.kill(); p.wait()
asyncio.run(main()); asyncio.run(fds()); seed(); print(f"{ok[0]} ✅ / {ok[1]} ❌"); sys.exit(1 if ok[1] else 0)
