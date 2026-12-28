# 🚀 Hysteria — bot synagy (25.12.2026): düwmeler, link barlagy, Premium / Free sanawyna giriş (app_sync uçdan-uja), hakyky Hysteria serweri + köne / täze Xray.
# «insecure» taýýar kodlaryň barmak yzy (hy_learn): ýatda saklanyşy, kod awyna gaýtadan girişi, kanal kodlary, hakyky serwer (ýönekeý + salamander).
# Ulanylyşy: python3 tools/test_hysteria_bot.py <iş bukjasy> [köne xray] [täze xray] [hysteria faýly] [aioquic bukjasy]   (bukja pozulyp täzeden döredilýär; soňky üçüsi ýok bolsa hakyky birikme bölümi geçilýär)
import os, sys, asyncio, importlib.util, shutil, types, time, base64, subprocess, threading, http.server, urllib.parse
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W); W = os.path.abspath(W); BIN = [os.path.abspath(x) for x in sys.argv[2:5]]; LIB = os.path.abspath(sys.argv[5]) if len(sys.argv) > 5 else ""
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
sb.app_brand_names = bn2; real_test = sb.hunt_test; sb.hunt_test = lambda cs, *a, **k: {c: 140 for c in cs if not sb.hy_need(sb.hy_get(c))}   # «insecure» birikmeýär
PINS = {}; NF = []; real_fetch = sb.hy_pin_fetch
def fetch(T): NF.append(list(T)); return None if PINS.get("err") else {k: PINS.get(k.split("|")[0], "") for k in T}
sb.hy_pin_fetch = fetch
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
    await tap("hy_add"); t, kb = await write(BADL); check("«insecure» link, sunucu cevapsız: hangisini atacağını söylüyor, tekrar bekliyor", "pinSHA256=" in t and "ilk" in t and not own() and (sb.STATE.get(111) or {}).get("action") == "hy_add", t)
    for b_, w_ in (("salam", "link yok"), ("vless://x@1.1.1.1:443", "hysteria2://"), (L1.split("@")[0] + "@", "eksik")):
        t, kb = await write(b_); check(f"yanlış mesaj: {b_[:12]}", w_ in t and not own(), t)
    t, kb = await write(f"Happ:\n{L1}\n{L2}"); check("iki link birden Premium'a", own() == [("9.9.9.1:31001", "p"), ("9.9.9.2:31001", "p")] and "140 ms" in t and "eklendi" in t, t)
    check("parola ekrana yazılmıyor", "Sek1Pass" not in t and "Sek2Pass" not in t)
    h = hps(); check("programdaki listede, bayrak + ülke adıyla", "9.9.9.1:31001" in h and "🇩🇪" in h["9.9.9.1:31001"] and "MyHY2" not in h["9.9.9.1:31001"], h)
    check("Premium listesinde; Free'de değil", {"9.9.9.1:31001", "9.9.9.2:31001"} <= set(sb.RUN["prem_hps"]) and not {"9.9.9.1:31001"} & set(sb.RUN["free_hps"]), sb.RUN["free_hps"])
    check("diğer kodlar yerinde", {f"7.7.0.{i}:443" for i in range(1, 5)} <= set(h) and any(x.startswith("5.9.0.") for x in h), h)
    t, kb = await tap("hy_w:" + sb.hy_id(L2)); check("🔁 Free'ye geçti", own()[1] == ("9.9.9.2:31001", "f") and "9.9.9.2:31001" in sb.RUN["free_hps"] and "9.9.9.2:31001" not in sb.RUN["prem_hps"] and "9.9.9.2:31001" in hps(), (own(), sb.RUN["free_hps"]))
    sb.RUN["cm"] = {"9.9.9.2:31001": {f"d{k}": (120, time.time()) for k in range(5)}}; sb.RUN.pop("weak", None); sb.app_sync(True); no_top = "9.9.9.2:31001" not in (sb.RUN.get("use_top") or []); sb.app_mut(lambda x: x.setdefault("fuse", {}).__setitem__("9.9.9.2:31001", {f"u{k}": [int(time.time()), 40, 0] for k in range(3)})); sb.app_sync(True); ok_top = no_top and "9.9.9.2:31001" in (sb.RUN.get("use_top") or [])
    check("Hysteria «Awtomatik»in önüne sadece çok kullanılınca giriyor (#tvtop, gerçek app_sync)", ok_top, (sb.RUN.get("use_top"), sb.RUN.get("hp_ty"))); check("/hysteria sayıları", "Free 1" in sb.hy_stat() and "Hysteria %100" in sb.hy_stat(), sb.hy_stat()); sb.RUN.pop("cm"); sb.RUN.pop("weak", None)
    sb.app_mut(lambda x: (x["hp_ms"].update({"9.9.9.2:31001": [-1, int(now), int(now) - 9000, int(now) - 9000, ["a", "b", "c"]], "9.9.9.1:31001": [88, int(now), int(now), 0, []]}), [v.__setitem__("ts", int(now) - 7200) for v in x["own_hy"]])); await sb.hy_sync()
    check("elle eklenen kod n/a olunca da listeden silinmez", "9.9.9.2:31001" in sb.RUN["free_hps"], sb.RUN["free_hps"])
    t, kb = await tap("hy"); check("durum: telefon ms'i ve «kapalı olabilir»", "telefonlarda 88 ms" in t and "kapalı olabilir" in t, t)
    t, kb = await write(L1) if False else await tap("hy_x:" + sb.hy_id(L1)); check("🗑 silindi", own() == [("9.9.9.2:31001", "f")] and "9.9.9.1:31001" not in hps(), own())
    out.clear(); C_.args = [L1]; await sb.cmd_hysteria(types.SimpleNamespace(effective_user=types.SimpleNamespace(id=111)), C_); C_.args = []; check("/hysteria LINK", len(own()) == 2 and "eklendi" in out[-1][0], out)
    out.clear(); await sb.cmd_hysteria(types.SimpleNamespace(effective_user=types.SimpleNamespace(id=222)), C_); check("/hysteria kurucu olmayana cevap yok", not out)
    await sb.hy_add(L1); check("aynı sunucu iki kez eklenmez", len(own()) == 2, own())
    check("/vpn açıklaması var", "hysteria" in sb.CMD_HELP)
    print("— hazır «insecure» kodlar —"); G, H = "cd" * 32, "ef" * 32; INS = lambda hp, x="insecure=1&sni=www.bing.com": f"hy2://p%40ss@{hp}?{x}#Ad%20%F0%9F%87%A9"
    PINS["9.9.9.1:31001"] = G; r = await sb.hy_add(BADL); c_ = sb.app_cfg(sb.load_db())["own_hy"][-1]["c"]
    check("«insecure» kendi linki: parmak izini bot aldı", r[0] and "140 ms" in r[1] and "pinSHA256=" + G in c_ and "insecure" not in c_ and "Sek1Pass" not in r[1], (r, c_))
    PINS.update({"9.8.0.1:443": G, "9.8.0.2:443": H, "9.8.0.4:443": G}); a, b, d, e = (INS(f"9.8.0.{i}:443") for i in range(1, 5)); e2 = INS("9.8.0.4:443", "sni=x.com&insecure=true&pinSHA256=&obfs=salamander&obfs-password=z%26z")
    check("öğrenilmeden kod değişmez", sb.hy_get(a) == a); NF.clear(); n_ = sb.hy_learn([a, b, d, e2, VL("9.8.0.9:443", "x", 5), L1])
    check("üç sunucu düzeldi, cevapsız ve pinli olan sorulmadı", n_ == 3 and len(NF) == 1 and len(NF[0]) == 4, (n_, NF))
    check("düzelmiş kod: ad / parola / ayar yerinde", sb.hy_get(a) == f"hy2://p%40ss@9.8.0.1:443?sni=www.bing.com&pinSHA256={G}#Ad%20%F0%9F%87%A9", sb.hy_get(a))
    check("boş pinSHA256 iki kez yazılmaz, obfs kalır", sb.hy_get(e2) == f"hy2://p%40ss@9.8.0.4:443?sni=x.com&obfs=salamander&obfs-password=z%26z&pinSHA256={G}#Ad%20%F0%9F%87%A9", sb.hy_get(e2))
    check("başka kodlara dokunmaz", all(sb.hy_get(x) == x for x in (L1, VL("9.8.0.9:443", "x", 5), d, "hy2://a@1.1.1.1:443?sni=a.com")))
    NF.clear(); sb.hy_learn([a, b, d]); check("hemen tekrar sorulmaz", not NF, NF)
    C = sb.hy_cache(); old = lambda c, h: C[sb.hy_k(c)].__setitem__(1, int(now) - h * 3600)
    old(a, 13); old(b, 13); old(d, 7); PINS["9.8.0.1:443"] = H; PINS["9.8.0.2:443"] = ""; n_ = sb.hy_learn([a, b, d])
    check("sertifika değişti → yeni parmak izi; cevapsız kalan eskisini korur", n_ == 1 and H in sb.hy_get(a) and H in sb.hy_get(b) and len(NF[-1]) == 3, (n_, NF))
    PINS["9.8.0.5:443"] = G; v = INS("9.8.0.5:443", "sni=ok.com&insecure=1"); ht = sb.hunt_test; sb.hunt_test = lambda cs, *a, **k: {c: 90 for c in cs}; sb.hy_learn([v]); sb.hunt_test = ht
    check("sertifikası gerçek olan koda parmak izi eklenmez", sb.hy_get(v) == v and C[sb.hy_k(v)][0] == "-")
    sb.RUN.pop("hy_pins"); check("bot yeniden açılınca hatırlıyor", H in sb.hy_get(a) and sb.hy_cache()[sb.hy_k(v)][0] == "-")
    f1, f2, vl = INS("9.8.1.1:443"), INS("9.8.1.2:443"), VL("9.8.1.3:443", "x", 7); S_ = sb.hunt_st(); sb.hunt_seen().add(["9.8.1.1:443", "9.8.1.3:443"]); S_["_dead"] = {"9.8.1.2:443": int(now)}
    nw = lambda: set(sb.hunt_slim([f1, f2, vl], time.time())); check("yasaklı insecure adres bir kez yeniden denenir, VLESS değil", nw() == {"9.8.1.1:443", "9.8.1.2:443"}, nw())
    PINS["9.8.1.1:443"] = G; r = sb.hunt_test2([("9.8.1.1:443", f1), ("9.8.1.2:443", f2), ("9.8.1.3:443", vl)]); check("kod avı: listeye düzelmiş kod girer, cevapsız girmez", set(r) == {"9.8.1.1:443", "9.8.1.3:443"} and "pinSHA256=" + G in r["9.8.1.1:443"][0], r)
    S_["_dead"]["9.8.1.1:443"] = int(time.time()); check("ikinci turda bekleme süresi geçerli", nw() == set(), nw())   # 25.12.2026 (182): Hysteria için kalıcı yasak yok, sadece «_dead»
    f3 = INS("9.8.1.4:443"); S_["_dead"]["9.8.1.4:443"] = int(time.time()); PINS["err"] = 1; sb.RUN["hy_pin_err"] = "deneme hatası"; k0 = len(sb.hy_cache()); sb.hy_learn([f3])
    check("araç çalışmıyorsa: hiçbir şey «ölü» yazılmaz, tekrar tekrar denenmez, sebep görünür", len(sb.hy_cache()) == k0 and not sb.hunt_slim([f3], time.time()) and "deneme hatası" in (await tap("hy"))[0]); t = (await tap("hy"))[0]; check("panelde elle kurma komutu", "pip install" in t and "hy_lib" in t and "🖥 VPS" in t, t[-600:]); PINS.pop("err"); sb.RUN.pop("hy_pin_err")
    chc = INS("9.8.2.1:443"); fc = sb.fetch_codes; sb.fetch_codes = lambda u: prem + [chc]; PINS["9.8.2.1:443"] = G; NF.clear(); sb.RUN["subs_now"] = True; sb.app_sync(True); g1 = [c for c in FIN["c"] if "9.8.2.1" in c]
    check("Premium aboneliğindeki insecure kod: liste yazılırken ağa çıkılmaz", not NF and len(g1) == 1 and "pinSHA256" not in g1[0] and sb.RUN["hy_todo"] == [chc], (NF, g1))
    sb.hy_learn(sb.RUN["hy_todo"]); sb.app_sync(True); g2 = [c for c in FIN["c"] if "9.8.2.1" in c]; check("sonraki yazımda düzelmiş kod gider, bir tane", len(g2) == 1 and "pinSHA256=" + G in g2[0] and "9.8.2.1:443" in sb.RUN["prem_hps"], g2); sb.fetch_codes = fc
    chk_ = INS("9.8.3.1:443"); PINS["9.8.3.1:443"] = G; sb.app_mut(lambda x: x.setdefault("xcodes", {}).__setitem__("9.8.3.1:443", {"c": chk_, "src": "tg", "ch": "deneme", "ts": int(now)})); sb.app_sync(True); td = sb.RUN["hy_todo"]; sb.hy_learn(td); sb.app_sync(True); g3 = [c for c in FIN["c"] if "9.8.3.1" in c]
    check("kanaldan gelen insecure kod: fonda düzelir, Free listesinde", any("9.8.3.1" in c for c in td) and len(g3) == 1 and "pinSHA256=" + G in g3[0] and "insecure" not in g3[0] and "9.8.3.1:443" not in sb.RUN["prem_hps"], (td, g3))
    S_["pool"]["9.8.1.1:443"] = {"c": r["9.8.1.1:443"][0], "g": 3, "d": ["a", "b"], "ta": int(now), "tl": int(now), "tm": 100, "ts": int(now), "ok": int(now)}
    t, kb = await tap("hy"); check("hata yokken elle kurma komutu yok", "pip install" not in t); check("panelde sayılar", "1 tanesi VPS'te çalışıyor → 1 tanesi telefonlarda onaylı" in t and "sunucu denendi" in t, t); check("kod avı görünümünde de var", "sunucu denendi" in sb.hunt_view()["hy"])
asyncio.run(main()); sb.hunt_test = real_test; sb.hy_pin_fetch = real_fetch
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
        if LIB:
            print("— hakyky barmak yzy —"); hok = sb.hunt_host_ok; sb.hunt_host_ok = lambda h: True; sb.RUN.pop("hy_pins", None); i1 = "hy2://TestPass1@127.0.0.1:34568?insecure=1&sni=www.google.com#a"; i2 = "hy2://TestPass1@127.0.0.1:34569?insecure=1&sni=www.google.com&obfs=salamander&obfs-password=Gizlin%2612#b"; i3 = i2.replace("Gizlin", "Basga")
            o_ = sb.subprocess.run; sb.subprocess.run = lambda a, **k: types.SimpleNamespace(returncode=1, stdout="", stderr="ERROR: No matching distribution") if "pip" in a else o_(a, **k); sb.hy_learn([i1]); check("kütüphane inmezse: sebep yazılır, kod olduğu gibi", "No matching" in sb.hy_stat() and sb.hy_get(i1) == i1 and not os.path.exists(W + "/hy_lib.tmp"), sb.hy_stat()); sb.subprocess.run = o_
            os.symlink(LIB, W + "/hy_lib"); open(W + "/h2.yaml", "w").write(open(W + "/h.yaml").read().replace("34568", "34569") + "\nobfs: {type: salamander, salamander: {password: 'Gizlin&12'}}\n"); p2 = subprocess.Popen([HY, "server", "-c", W + "/h2.yaml"], env=env, stdout=open(W + "/h2.log", "w"), stderr=subprocess.STDOUT); time.sleep(1.5)
            try:
                check("insecure kod (parmak izsiz) programın Xray'inde bağlanmıyor", not sb.hunt_test([i1, i2])); t0 = time.time(); r = sb.hunt_test2([("a", i1), ("b", i2)]); t0 = time.time() - t0
                check("parmak izi alındı, ikisi de gerçekten bağlandı", set(r) == {"a", "b"} and all(pin.lower() in x[0] for x in r.values()), (r, sb.hy_cache(), open(W + "/h2.log").read()[-300:])); check("hızlı", t0 < 20, t0); open(W + "/duz.txt", "w").write(sb.hy_get(i2))
                sb.hy_learn([i3]); check("yanlış obfs parolası: parmak izi yok", sb.hy_get(i3) == i3 and sb.hy_cache()[sb.hy_k(i3)][0] == "", sb.hy_cache())
                p.terminate(); p.wait(5); sh(f'SNI=www.google.com; {cert}'); p = subprocess.Popen([HY, "server", "-c", W + "/h.yaml"], env=env, stdout=open(W + "/h.log", "a"), stderr=subprocess.STDOUT); time.sleep(1.5)
                pin2 = sh(f"openssl x509 -in {W}/cert.pem -noout -fingerprint -sha256 | cut -d= -f2 | tr -d ':'"); check("sertifika değişti: eski parmak izi bağlanmaz", pin2 != pin and not sb.hunt_test([i1])); sb.hy_cache()[sb.hy_k(i1)][1] -= 13 * 3600
                r = sb.hunt_test2([("a", i1)]); check("yeni parmak izi alındı, bağlandı", pin2.lower() in r.get("a", ("",))[0], r); lk = lk.replace(pin, pin2)
            finally: p2.terminate(); p2.wait(5); sb.hunt_host_ok = hok; os.remove(W + "/hy_lib")
        r = asyncio.run(sb.hy_add(lk)); check("«Link ekle» VPS denemesini gösteriyor", r[0] and "VPS'ten deneme" in r[1], r)
    finally: p.terminate(); p.wait(5)
print(f"\n{ok[0]} ✅ / {ok[1]} ❌"); sys.exit(1 if ok[1] else 0)
