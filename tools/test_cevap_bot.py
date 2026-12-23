#!/usr/bin/env python3
"""Eýesiniň buýrugy jogapsyz galmaýarmy (23.12.2026, günlük 170). Hakyky main() + ýasama Telegram: haýal jogap, ret edilen habar, saklanan döwre, /pubgms, /yer.
  python3 tools/test_cevap_bot.py <iş klasörü> [subbot.py]      ~40 sn"""
import os, sys, time, json, re, threading, http.server, importlib.util, shutil, urllib.parse, html.parser
W = os.path.abspath(sys.argv[1]); BOT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), "..", "subbot.py"))
shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
Q, OUT, LK, uid, SLOW, BAD, R = [], [], threading.Condition(), [1], [0], [""], [0, 0]

class Tg(html.parser.HTMLParser):   # Telegram ýaly: diňe belli bellikler, dogry ýapylan, okalýan tekst ≤ 4096
    OK = {"b", "i", "u", "s", "a", "code", "pre", "blockquote", "tg-spoiler", "tg-emoji"}
    def __init__(s): super().__init__(); s.st, s.err, s.n = [], "", 0
    def handle_starttag(s, t, a): s.st.append(t); s.err = s.err or ("" if t in s.OK else f"Unsupported start tag {t}")
    def handle_endtag(s, t): s.err = s.err or ("" if s.st and s.st.pop() == t else f"Unmatched end tag {t}")
    def handle_data(s, d): s.n += len(d.encode("utf-16-le")) // 2
def tg_err(t):
    p = Tg(); p.feed(t); p.close(); return p.err or (f"Can't find end tag {p.st[-1]}" if p.st else "message is too long" if p.n > 4096 else "")

class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(s, *a): pass
    def rep(s, o, c=200):
        b = json.dumps(o).encode(); s.send_response(c); s.send_header("Content-Type", "application/json"); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s.go({})
    def do_POST(s):
        b = s.rfile.read(int(s.headers.get("Content-Length") or 0)); s.go(json.loads(b) if "json" in s.headers.get("Content-Type", "") else dict(urllib.parse.parse_qsl(b.decode("utf8", "ignore"))))
    def go(s, p):
        me = s.path.split("/")[-1].split("?")[0]
        try:
            if me == "getUpdates":
                off = int(p.get("offset") or 0)
                with LK:
                    if not [u for u in Q if u["update_id"] >= off]: LK.wait(3)
                    return s.rep({"ok": True, "result": [u for u in Q if u["update_id"] >= off]})
            if me == "getMe": return s.rep({"ok": True, "result": {"id": 999, "is_bot": True, "first_name": "b", "username": "b_bot"}})
            if me == "sendMessage":
                t = p.get("text", ""); e = tg_err(t) if p.get("parse_mode") == "HTML" else ""
                if BAD[0] and BAD[0] in t: e = "can't parse entities: synag"
                if SLOW[0]: time.sleep(SLOW[0])
                if e: OUT.append(("RET", t, e)); return s.rep({"ok": False, "error_code": 400, "description": "Bad Request: " + e}, 400)
                s.rep({"ok": True, "result": {"message_id": len(OUT) + 100, "date": int(time.time()), "chat": {"id": 111, "type": "private", "first_name": "K"}, "text": "x"}}); OUT.append(("OK", t, "")); return
            s.rep({"ok": True, "result": True})
        except (BrokenPipeError, ConnectionResetError): OUT.append(("BOT GARAŞMADY", p.get("text", ""), ""))
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); srv.daemon_threads = True; threading.Thread(target=srv.serve_forever, daemon=True).start(); B = f"http://127.0.0.1:{srv.server_port}"
for k in list(os.environ):
    if "proxy" in k.lower(): os.environ.pop(k)
os.environ.update(BOT_TOKEN="123:abc", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="", XRAY_BIN="/bin/true"); os.chdir(W)
import telegram.ext as te
_A = te.ApplicationBuilder
class AB(_A):
    def __init__(s): super().__init__(); s.base_url(B + "/bot")
te.ApplicationBuilder = AB
spec = importlib.util.spec_from_file_location("sb", BOT); sb = importlib.util.module_from_spec(spec); sys.modules["sb"] = sb; spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk", HUNT_FILE="hunt.json", HUNT_BAD_FILE="hb.txt", GEO_FILE="geo.json", RETIRED_FLAG="ret", UPDATE_NOTE="un").items(): setattr(sb, k, W + "/" + v)

def check(n, ok, info=""): R[0 if ok else 1] += 1; print(("✅ " if ok else "❌ ") + n + ("" if ok else f"  → {str(info)[:400]}"), flush=True)
def say(t, wait=12, want=None):
    """Buýruk iber, jogaba garaş. Dönüş: (ýagdaý, tekst, sekunt)."""
    n = len(OUT); t0 = time.time()
    with LK:
        uid[0] += 1; Q.append({"update_id": uid[0], "message": {"message_id": uid[0], "date": int(time.time()), "chat": {"id": 111, "type": "private", "first_name": "K"}, "from": {"id": 111, "is_bot": False, "first_name": "K"}, "text": t, "entities": [{"type": "bot_command", "offset": 0, "length": len(t.split()[0])}]}}); LK.notify_all()
    while time.time() - t0 < wait:
        for o in OUT[n:]:
            if want is None or want in o[1]: return o[0], o[1], round(time.time() - t0, 1)
        time.sleep(0.05)
    return "JOGAP ÝOK", str(OUT[n:]), wait

def drive():
    try:
        time.sleep(6); now = int(time.time()); q = urllib.parse.quote
        r = say("/pubgms", want="PUBG"); check("/pubgms — sanaw entek taýýar däl wagty hem jogap bar", r[0] == "OK" and "hazırlanmadı" in r[1], r)
        for nf, npr, nd, hl in ((3, 3, 0, 1), (12, 8, 3, 12), (12, 40, 12, 34)):   # gysga / adaty / iň uzyn
            f, p, d = [[f"{x * hl}{i}.example.com:443" for i in range(n_)] for x, n_ in (("h", nf), ("p", npr), ("d", nd))]
            C = {h: f"vless://11111111-1111-4111-8111-111111111111@{h}?security=reality#" + q("🇩🇪 A&B <x> PUBG") for h in f + p + d}
            sb.RUN.update(pg_cand=C, pg_sel={h: now for h in f + p}, prem_hps=p + d, pg_st=dict(n=300, live=200, udp=90, no=80, unk=30, slow=5, lf=150, lp=50, free=nf, prem=npr, dem=d, over=2, at=now), pg_run=dict(at=now, n=240, ok=90, reach=170, broken=nf == 12))
            sb.app_mut(lambda a: a.update(hp_ms={h: [150, now, now, 0, []] for h in C}, pg={h: [1, 3, 5, 20, now] for h in C}))
            r = say("/pubgms", want="PUBG"); check(f"/pubgms — mugt {nf}, Premium {npr}, uzyn salgy {hl}: Telegram kabul edýär, 3 sn-dan çalt", r[0] == "OK" and r[2] < 3 and f"Free <b>{nf}</b>" in r[1], (r[0], r[2], [o[2] for o in OUT if o[2]], len(r[1])))
        r = say("/pubgms 200", want="sınır 200 ms"); check("/pubgms 200 — çäk üýtgeýär", r[0] == "OK", r)
        SLOW[0] = 8; r = say("/pubgms", 14, "PUBG"); SLOW[0] = 0; check("Telegram 8 sn haýal jogap berse-de habar ýitmeýär (öň 5 sn-da taşlanýardy)", r[0] == "OK" and not [o for o in OUT if o[0] == "BOT GARAŞMADY"], (r[0], r[2]))
        lost = say("/start", 6); check("şondan soň /start derrew", lost[0] == "OK" and lost[2] < 3, lost)
        BAD[0] = "PUBG sunucuları"; r = say("/pubgms", 8, "cevap gönderilemedi"); BAD[0] = ""
        check("Telegram habary ret etse eýesine sebäbi ýazylýar (öň sessiz)", r[0] == "OK" and "/pubgms" in r[1] and "synag" in r[1], r)
        if hasattr(sb, "HB"):
            r = say("/yer", want="Sunucuda yer"); check("/yer — RAM, saklanma ýok", r[0] == "OK" and "uzun takılma yok" in r[1] and "Bot RAM" in r[1], r)
            sb.STATE["_loop"].call_soon_threadsafe(sb._synag_agyr); time.sleep(7.5)
            r = say("/yer", want="Bot takıldı"); check("döwre 5 sn saklansa — /yer wagtyny we ýerini görkezýär", r[0] == "OK" and "_synag_agyr" in r[1] and "main:" not in r[1], r[1][:600] if r[0] == "OK" else r)
    except Exception as e: import traceback; traceback.print_exc(); R[1] += 1
    print(f"Jemi: {R[0]} / {R[1]}", flush=True); os._exit(1 if R[1] else 0)
# saklanýan iş: subbot.py-yň içindäki ýaly görünsin (hb_watch diňe şol faýlyň setirlerini ýazýar)
exec(compile("def _synag_agyr():\n    import time; time.sleep(5)\n", BOT, "exec"), sb.__dict__)
_pi = sb.post_init
async def pi(app):
    import asyncio; sb.STATE["_loop"] = asyncio.get_running_loop(); await _pi(app)
sb.post_init = pi
threading.Thread(target=drive, daemon=True).start()
sb.main()
