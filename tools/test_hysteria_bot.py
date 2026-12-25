# 🚀 Hysteria — bot synagy (25.12.2026): düwmeler, link barlagy, Premium / Free sanawyna giriş (app_sync uçdan-uja), hakyky Hysteria serweri + köne / täze Xray.
# Ulanylyşy: python3 tools/test_hysteria_bot.py <iş bukjasy> [köne xray] [täze xray] [hysteria faýly]   (bukja pozulyp täzeden döredilýär; soňky üçüsi ýok bolsa hakyky birikme bölümi geçilýär)
import os, sys, asyncio, importlib.util, shutil, types, time, base64, subprocess, threading, http.server, urllib.parse
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W); W = os.path.abspath(W); BIN = [os.path.abspath(x) for x in sys.argv[2:5]]
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k", **({"XRAY_BIN": BIN[0]} if len(BIN) == 3 else {})); os.environ.pop("RELAY_URL", None)
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk", HUNT_FILE="hunt.json", HUNT_BAD_FILE="hb.txt", GEO_FILE="geo.json").items(): setattr(sb, k, W + "/" + v)
ok = [0, 0]; now = time.time()
def check(n, c, x=""): ok[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n + ("" if c else f"   → {x!r}"[:600]))
sb.fs_write = lambda *a, **k: None; sb.new_service = lambda: object(); sb.sync_file = lambda *a, **k: True; sb.app_tg_refresh = lambda *a, **k: None
sb.app_quota_check = lambda: None; sb.app_news_fs = lambda *a: None; sb.geo_lookup = lambda hs: {h: "de" for h in hs}; sb.vlog = lambda *a: None
PIN = "AB" * 32; L1 = f"hysteria2://Sek1Pass@9.9.9.1:31001?security=tls&sni=www.google.com&pinSHA256={PIN}#MyHY2"; L2 = L1.replace("9.9.9.1", "9.9.9.2").replace("Sek1Pass", "Sek2Pass")
BADL = "hysteria2://Sek1Pass@9.9.9.1:31001?insecure=1&sni=www.google.com#MyHY2"
REAL = f"type=tcp&security=reality&sni=www.example.com&fp=chrome&pbk={'A' * 43}&sid=0123abcd&flow=xtls-rprx-vision"
VL = lambda hp, nm, i: f"vless://11111111-1111-4111-8111-{i:012d}@{hp}?{REAL}#{urllib.parse.quote(nm)}"
prem = [VL(f"7.7.0.{i}:443", f"🇩🇪 Germany {i}", i) for i in range(1, 5)]; sb.fetch_codes = lambda u: list(prem)
S = sb.hunt_st(); S["pool"] = {f"5.9.0.{i}:443": {"c": VL(f"5.9.0.{i}:443", "x", 100 + i), "g": 3, "d": ["a", "b"], "ta": int(now), "tl": int(now), "tm": 100, "ts": int(now), "ok": int(now)} for i in range(1, 9)}
sb.app_mut(lambda x: x.update({"fid": "F" * 33, "fs_ok": True, "fs_proj": "x", "psubs": ["http://prem"], "subs": [], "hp_ms": {f"5.9.0.{i}:443": [100, int(now), int(now), 0, []] for i in range(1, 9)}}))
FIN = {}; bn = sb.app_brand_names
def bn2(cs): r = bn(cs); FIN["c"] = r; return r
sb.app_brand_names = bn2; real_test = sb.hunt_test; sb.hunt_test = lambda cs, *a, **k: {c: 140 for c in cs}
hps = lambda: {sb.app_x_hp(c): sb.orig_name(c) for c in FIN.get("c") or []}
out = []
class Msg:
    text = ""; photo = None; caption = None; forward_origin = None; document = None
    async def reply_text(self, t, **k): out.append((t, k.get("reply_markup"))); return self
class Bot:
    async def send_message(self, uid, t, **k): out.append((t, k.get("reply_markup")))
class Q:
    def __init__(s, d, uid=111): s.data = d; s.from_user = types.SimpleNamespace(id=uid, username="o", first_name="o"); s.message = Msg()
    async def answer(s, *a, **k): pass
async def _edit(q, t, kb=None, **k): out.append((t, kb))
sb.safe_edit = _edit
def btns(kb): return [(b.text, b.callback_data) for r in kb.inline_keyboard for b in r] if kb else []
C_ = types.SimpleNamespace(bot=Bot(), args=[], user_data={}, application=None)
async def tap(d, uid=111): out.clear(); await sb.cb(types.SimpleNamespace(callback_query=Q(d, uid), effective_user=Q(d, uid).from_user), C_); return out[-1] if out else ("", None)
async def write(t):
    out.clear(); m = Msg(); m.text = t; u = types.SimpleNamespace(message=m, effective_message=m, effective_user=types.SimpleNamespace(id=111, username="o", first_name="o", language_code="tr"), effective_chat=types.SimpleNamespace(id=111, type="private"))
    await sb.msg_handler(u, C_); return out[-1] if out else ("", None)
own = lambda: [(sb.app_x_hp(v["c"]), v["w"]) for v in sb.app_cfg(sb.load_db()).get("own_hy") or []]
async def main():
    check("ana menüde «Hysteria» düğmesi", ("🚀 Hysteria", "hy") in btns(sb.home(111)[1]))
    t, kb = await tap("hy"); check("boş liste + kurma komutu + «Link ekle»", "Henüz yok" in t and "hysteria_kur.sh" in t and ("➕ Link ekle", "hy_add") in btns(kb), t)
    sb.STATE.pop(222, None); await tap("hy_add", 222); check("kurucu olmayan açamaz", not sb.STATE.get(222), sb.STATE.get(222))
    await tap("hy_add"); t, kb = await write(BADL); check("«insecure» link: hangisini atacağını söylüyor, tekrar bekliyor", "pinSHA256=" in t and "ilk" in t and not own() and (sb.STATE.get(111) or {}).get("action") == "hy_add", t)
    for b_, w_ in (("salam", "link yok"), ("vless://x@1.1.1.1:443", "hysteria2://"), (L1.split("@")[0] + "@", "eksik")):
        t, kb = await write(b_); check(f"yanlış mesaj: {b_[:12]}", w_ in t and not own(), t)
    t, kb = await write(f"Happ:\n{L1}\n{L2}"); check("iki link birden Premium'a", own() == [("9.9.9.1:31001", "p"), ("9.9.9.2:31001", "p")] and "140 ms" in t and "eklendi" in t, t)
    check("parola ekrana yazılmıyor", "Sek1Pass" not in t and "Sek2Pass" not in t)
    h = hps(); check("programdaki listede, bayrak + ülke adıyla", "9.9.9.1:31001" in h and "🇩🇪" in h["9.9.9.1:31001"] and "MyHY2" not in h["9.9.9.1:31001"], h)
    check("Premium listesinde; Free'de değil", {"9.9.9.1:31001", "9.9.9.2:31001"} <= set(sb.RUN["prem_hps"]) and not {"9.9.9.1:31001"} & set(sb.RUN["free_hps"]), sb.RUN["free_hps"])
    check("diğer kodlar yerinde", {f"7.7.0.{i}:443" for i in range(1, 5)} <= set(h) and any(x.startswith("5.9.0.") for x in h), h)
    t, kb = await tap("hy_w:" + sb.hy_id(L2)); check("🔁 Free'ye geçti", own()[1] == ("9.9.9.2:31001", "f") and "9.9.9.2:31001" in sb.RUN["free_hps"] and "9.9.9.2:31001" not in sb.RUN["prem_hps"] and "9.9.9.2:31001" in hps(), (own(), sb.RUN["free_hps"]))
    sb.app_mut(lambda x: (x["hp_ms"].update({"9.9.9.2:31001": [-1, int(now), int(now) - 9000, int(now) - 9000, ["a", "b", "c"]], "9.9.9.1:31001": [88, int(now), int(now), 0, []]}), [v.__setitem__("ts", int(now) - 7200) for v in x["own_hy"]])); await sb.hy_sync()
    check("elle eklenen kod n/a olunca da listeden silinmez", "9.9.9.2:31001" in sb.RUN["free_hps"], sb.RUN["free_hps"])
    t, kb = await tap("hy"); check("durum: telefon ms'i ve «kapalı olabilir»", "telefonlarda 88 ms" in t and "kapalı olabilir" in t, t)
    t, kb = await write(L1) if False else await tap("hy_x:" + sb.hy_id(L1)); check("🗑 silindi", own() == [("9.9.9.2:31001", "f")] and "9.9.9.1:31001" not in hps(), own())
    out.clear(); C_.args = [L1]; await sb.cmd_hysteria(types.SimpleNamespace(effective_user=types.SimpleNamespace(id=111)), C_); C_.args = []; check("/hysteria LINK", len(own()) == 2 and "eklendi" in out[-1][0], out)
    out.clear(); await sb.cmd_hysteria(types.SimpleNamespace(effective_user=types.SimpleNamespace(id=222)), C_); check("/hysteria kurucu olmayana cevap yok", not out)
    await sb.hy_add(L1); check("aynı sunucu iki kez eklenmez", len(own()) == 2, own())
    check("/vpn açıklaması var", "hysteria" in sb.CMD_HELP)
asyncio.run(main()); sb.hunt_test = real_test
if len(BIN) == 3:
    print("— hakyky birikme (senin kurulum ayarın) —"); OLD, NEW, HY = BIN
    sh = lambda c: subprocess.run(["bash", "-c", c], capture_output=True, text=True).stdout.strip(); env = {k: v for k, v in os.environ.items() if "proxy" not in k.lower()}
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hysteria_kur.sh")).read(); cert = src[src.index("openssl req -x509"):src.index("chown hysteria")].replace("/etc/hysteria", W); yml = src[src.index("listen: :$PORT"):src.index("\nYML\n")].replace("/etc/hysteria", W)
    sh(f'SNI=www.google.com; {cert}'); open(W + "/h.yaml", "w").write(yml.replace("$PORT", "34568").replace("$PASS", "TestPass1").replace("$SNI", "www.google.com"))
    pin = sh(f"openssl x509 -in {W}/cert.pem -noout -fingerprint -sha256 | cut -d= -f2 | tr -d ':'"); lk = f"hysteria2://TestPass1@127.0.0.1:34568?security=tls&sni=www.google.com&pinSHA256={pin}#MyHY2"
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(s): s.send_response(204); s.end_headers()
        def log_message(s, *a): pass
    threading.Thread(target=http.server.HTTPServer(("127.0.0.1", 18889), H).serve_forever, daemon=True).start(); sb.HUNT_URL = "http://127.0.0.1:18889/"
    p = subprocess.Popen([HY, "server", "-c", W + "/h.yaml"], env=env, stdout=open(W + "/h.log", "w"), stderr=subprocess.STDOUT); time.sleep(1.5)
    try:
        check("kurulum scriptinin sertifikası ve ayarı ile sunucu açıldı", p.poll() is None and len(pin) == 64, open(W + "/h.log").read()[-300:])
        check("eski Xray Hysteria bilmiyor, yeni biliyor", not sb.xray_can_hy(OLD) and sb.xray_can_hy(NEW))
        sb.urllib.request.urlopen = lambda *a, **k: (_ for _ in ()).throw(OSError("tor ýok")); r = sb.hunt_test([lk]); check("indirilemezse: sonuç yok, hata da yok", r == {} and sb.xray_hy_bin() == "", r)
        shutil.copy(NEW, W + "/xray_hy"); os.chmod(W + "/xray_hy", 0o755); r = sb.hunt_test([lk]); check("yeni Xray ile gerçekten bağlandı", r.get(lk, 0) > 0, r)
        bad = lk.replace(pin, "AB" * 32); check("yanlış parmak izi bağlanmaz", bad not in sb.hunt_test([bad]))
        r = asyncio.run(sb.hy_add(lk)); check("«Link ekle» VPS denemesini gösteriyor", r[0] and "VPS'ten deneme" in r[1], r)
    finally: p.terminate(); p.wait(5)
print(f"\n{ok[0]} ✅ / {ok[1]} ❌"); sys.exit(1 if ok[1] else 0)
