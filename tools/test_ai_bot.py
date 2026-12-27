# AI limiti → awtomatik API-siz → yzyna; başga saýtdan API (/aikey). Ulanylyşy: python3 tools/test_ai_bot.py <täze bukja>
# 23.12.2026. Iki sany ýasama AI saýty (Anthropic we OpenAI görnüşli) şu programmanyň içinde işleýär — daşary hiç zat gitmeýär.
import os, sys, time, json, re, shutil, threading, asyncio, types, importlib.util
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
ST = {"main_paid": 200, "main_free": 200, "o_paid": 200, "log": [], "maxtok": set(), "bad401": False}
MK, OK_, = "mainkey-1234567890abcd", "sk-or-v1-abcdef1234567890WXYZ"
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def out(self, code, j):
        b = json.dumps(j).encode(); self.send_response(code); self.send_header("content-type", "application/json"); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path == "/v1/models": return self.out(200, {"data": [
            {"id": "qwen/qwen4-max", "modality": "chat", "access_tier": "premium", "pricing": {"input": 1.425, "output": 4.275}, "capabilities": {"vision": True}},
            {"id": "big/opus-9", "modality": "chat", "access_tier": "paid", "pricing": {"input": 5, "output": 25}, "capabilities": {"vision": True}},
            {"id": "tiny/blind-1", "modality": "chat", "access_tier": "paid", "pricing": {"input": 0.02, "output": 0.1}, "capabilities": {"vision": True}},
            {"id": "ok/flash-2", "modality": "chat", "access_tier": "paid", "pricing": {"input": 0.1, "output": 0.5}, "capabilities": {"vision": True}},
            {"id": "ok/flash-3", "modality": "chat", "access_tier": "paid", "pricing": {"input": 0.2, "output": 0.5}, "capabilities": {"vision": True}}]})
        if self.path == "/oai/v1/models": return self.out(200, {"data": [
            {"id": "x/ultra", "pricing": {"prompt": "0.00001", "completion": "0.00005"}, "architecture": {"input_modalities": ["text", "image"], "output_modalities": ["text"]}},
            {"id": "x/huge", "pricing": {"prompt": "0.000009", "completion": "0.00005"}, "architecture": {"input_modalities": ["text", "image"], "output_modalities": ["text"]}},
            {"id": "x/mid", "pricing": {"prompt": "0.000001", "completion": "0.000004"}, "architecture": {"input_modalities": ["text", "image"], "output_modalities": ["text"]}},
            {"id": "x/cheap-stupid", "pricing": {"prompt": "0.00000001", "completion": "0.0000001"}, "architecture": {"input_modalities": ["text", "image"], "output_modalities": ["text"]}},
            {"id": "x/cheap-good", "pricing": {"prompt": "0.0000001", "completion": "0.0000004"}, "architecture": {"input_modalities": ["text", "image"], "output_modalities": ["text"]}},
            {"id": "x/cheap-text", "pricing": {"prompt": "0.00000005", "completion": "0.0000004"}, "architecture": {"input_modalities": ["text"], "output_modalities": ["text"]}},
            {"id": "x/tts-1", "pricing": {"prompt": "0.00000001", "completion": "0"}}, {"id": "x/free-1:free", "pricing": {"prompt": "0", "completion": "0"}, "architecture": {"input_modalities": ["text", "image"], "output_modalities": ["text"]}}]})
        if self.path == "/plain/v1/models": return self.out(200, {"data": [{"id": i, "created": n} for n, i in enumerate(["models/zeta-4-pro", "models/zeta-3-flash", "models/zeta-4-flash", "models/zeta-4-flash-lite", "models/zeta-embedding-1", "models/zeta-4-ultra", "models/zeta-image-2"])]})
        self.out(404, {"error": {"message": "not found"}})
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["content-length"]))); m = b["model"]; anth = self.path == "/v1/messages"
        key = self.headers.get("x-api-key") or (self.headers.get("Authorization") or "").replace("Bearer ", "")
        ST["log"].append((self.path, m, key[-4:], "image" in json.dumps(b["messages"])))
        time.sleep(ST.get("slow", 0))
        if anth:
            c = ST["main_free"] if ":free" in m else ST["main_paid"]
            if c != 200: return self.out(c, {"error": {"message": f"usage limit reached for {key}"}})
        elif self.path in ("/oai/v1/chat/completions", "/plain/v1/chat/completions"):
            if ST["bad401"]: return self.out(401, {"error": {"message": f"Incorrect API key provided: {key}"}})
            if ST["o_paid"] != 200: return self.out(ST["o_paid"], {"error": {"message": f"Insufficient credits {key}"}})
            if m == "x/cheap-good" and "max_tokens" in b: return self.out(400, {"error": {"message": "Unsupported parameter: 'max_tokens'. Use 'max_completion_tokens' instead."}})
        else: return self.out(404, {"error": {"message": "not found"}})
        sys_ = b.get("system") or next((x["content"] for x in b["messages"] if x["role"] == "system"), ""); img = "image" in json.dumps(b["messages"])
        if "Premium 1 aýy — 50 manat" in sys_:
            san = "" if not img or "blind" in m else "7391"
            t = "Hello" if "stupid" in m else "<think>hmm</think>" + json.dumps({"answer": "Premium 1 aýy 50 manat", "san": san})
        elif "is a swear" in sys_: t = '{"bad":[]}'
        else:
            ids = re.findall(r"\[(g\d+)\]", json.dumps(b["messages"])); t = json.dumps({"replies": [] if ST.get("silent") else [{"id": i, "text": "API jogaby"} for i in dict.fromkeys(ids)]})
        if anth: return self.out(200, {"content": [{"type": "text", "text": t}]})
        self.out(200, {"choices": [{"message": {"content": t}}]})
srv = ThreadingHTTPServer(("127.0.0.1", 0), H); P = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f"http://127.0.0.1:{P}"
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY=MK, AI_BASE_URL=B, no_proxy="127.0.0.1", NO_PROXY="127.0.0.1")
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk").items(): setattr(sb, k, W + "/" + v)
ok = [0, 0]
def check(n, c, got=None): ok[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n + ("" if c or got is None else f"  → {got!r}"))
sb.PROV_PRICE = "http://127.0.0.1:1/ýok"   # synagda daşary çykmaýar
sb.PROV_PFX.insert(0, ("sk-or-", B + "/oai/v1")); sb.PROV_HOST = {"saytym.com": B + "/oai/v1", "plain.com": B + "/plain/v1"}
A = lambda: sb.app_cfg(sb.load_db())

print("— ýalňyşlyk görnüşi —")
check("429 / 402 — limit", sb.ai_is_limit("HTTP 429 x") and sb.ai_is_limit("HTTP 402 y"))
check("403 «insufficient balance» — limit", sb.ai_is_limit("HTTP 403 insufficient balance"))
check("400 «context length limit exceeded» — limit däl", not sb.ai_is_limit("HTTP 400 context length limit exceeded"))
check("timeout — limit däl", not sb.ai_is_limit("TimeoutError: timed out"))

print("— model saýlamak —")
r = sb.prov_find("saytym.com", OK_)
check("iň arzany akmak — geçildi, indiki arzan suratly saýlandy", r["models"][0] == {"id": "x/cheap-good", "v": True}, r["models"])
check("iň güýçli / gymmat modeller asla synalmady", not {"x/ultra", "x/huge"} & {l[1] for l in ST["log"]})
check("ses modeli synalmady", not any("tts" in l[1] for l in ST["log"]))
ST["log"].clear(); r2 = sb.prov_find("plain.com", "plainkey-1234567890")
check("bahasy ýok saýt: «flash» täzesi öňde, pro / ultra / embedding / image ýok", r2["models"][0]["id"] == "models/zeta-4-flash" and not any(re.search("pro|ultra|embed|image", l[1]) for l in ST["log"]), [l[1] for l in ST["log"]])
rr = [{"id": i, "v": None, "c": None, "free": False, "ts": 0} for i in ("ultra", "mid", "cheap-good", "näbelli")]; sb.PROV_PRICE = B + "/oai/v1/models"; rr = sb.prov_fill(rr); sb.PROV_PRICE = "http://127.0.0.1:1/x"
check("bahasy ýok saýt: baha we «surat» açyk sanawdan, gymmady düşýär", rr[2]["c"] and rr[2]["v"] is True and rr[3]["c"] is None and sb.prov_order(rr)[0] == "cheap-good" and "ultra" not in sb.prov_order(rr), sb.prov_order(rr))
r3 = sb.prov_find("", MK, lambda t: None, B + "/v1", "ant")
check("baş saýt (Anthropic görnüşi): «görýär» diýip görmeýän model birinji däl", r3["models"][0]["id"] == "ok/flash-2" and r3["fmt"] == "ant", r3["models"])
ST["o_paid"] = 402; r4 = sb.prov_find("saytym.com", OK_); ST["o_paid"] = 200
check("balans boş — ýazga alynýar (lim)", r4["lim"] == 1 and r4["models"])
ST["bad401"] = True
try: sb.prov_find("saytym.com", OK_); e_ = ""
except RuntimeError as e: e_ = str(e)
ST["bad401"] = False
check("ýalňyş açar — sebäbi aýdylýar, açar tekstde ýok", "anahtar yanlış" in e_ and OK_ not in e_ and OK_[-12:] not in e_, e_)
try: sb.prov_find("http://127.0.0.1:1", "k" * 20); e_ = ""
except RuntimeError as e: e_ = str(e)
check("işlemeýän salgy — düşnükli ýalňyşlyk", "bulunamadı" in e_, e_)

print("— /aikey buýrugy —")
SENT = []
class Msg:
    def __init__(s, t=""): s.t = t; s.deleted = False
    async def edit_text(s, t, **k): SENT.append(t)
    async def delete(s): s.deleted = True
    async def reply_text(s, t, **k): SENT.append(t); return Msg()
class Bot:
    async def send_message(s, chat_id=None, text=None, *a, **k): SENT.append(text if text is not None else a[0]); return Msg()
async def bsend(chat, t, **k): SENT.append(t); return Msg()
bot = Bot(); app = types.SimpleNamespace(bot=bot)
def run(cmd, *args):
    SENT.clear(); m = Msg(); u = types.SimpleNamespace(effective_user=types.SimpleNamespace(id=111), effective_chat=types.SimpleNamespace(id=111), message=m)
    asyncio.run(cmd(u, types.SimpleNamespace(args=list(args), bot=bot, application=app))); return m, "\n".join(SENT)
m, t = run(sb.cmd_aikey, "saytym.com", OK_)
check("başga saýt goşuldy, açarly habar pozuldy", m.deleted and "eklendi" in t and len(sb.ai_provs()) == 1, t[:300])
check("açar hiç ýerde doly görünmeýär", OK_ not in t and MK not in t)
print("   ", re.sub(r"<[^>]+>", "", SENT[-1]).replace("\n", "\n    ")[:900])
m, t = run(sb.cmd_aikey, OK_); check("saýtsyz, belli açar (sk-or-) — saýty özi tapdy, iki gezek goşulmady", len(sb.ai_provs()) == 1 and "eklendi" in t, t[:200])
m, t = run(sb.cmd_aikey, OK_, "saytym.com"); check("ters ýazylsa hem (açar, saýt)", len(sb.ai_provs()) == 1 and "eklendi" in t, t[:200])
m, t = run(sb.cmd_aikey, "ikinjiacar-000011112222"); check("saýtsyz adaty açar — baş saýta", (sb.load_db().get("ai_keys") or []) == ["ikinjiacar-000011112222"], t[:200])
m, t = run(sb.cmd_aikey, "yenile", "3"); check("yenile 3", "Kaydedildi" in t and sb.ai_provs()[0]["models"][0]["id"] == "x/cheap-good", t[:200])
m, t = run(sb.cmd_aikey, "model", "3", "x/mid"); check("model 3 x/mid — öňe geçdi", sb.ai_provs()[0]["models"][0]["id"] == "x/mid" and len(sb.ai_provs()[0]["models"]) >= 2, sb.ai_provs()[0]["models"])
m, t = run(sb.cmd_aikey, "sil", "1"); check(".env açary pozulmaýar", ".env" in t and len(sb.ai_rows()) == 3)
m, t = run(sb.cmd_aikey, "sil", "2"); check("2-nji açar pozuldy, saýt durýar", not sb.load_db().get("ai_keys") and len(sb.ai_provs()) == 1)
m, t = run(sb.cmd_aikey, "yalnys", "zat", "köp"); check("ýalňyş ýazuw — düşündiriş", "Yazılışı yanlış" in t)
m, t = run(sb.cmd_aikey); check("sanaw < 4096", len(SENT[-1]) < 4096 and "saytym" not in SENT[-1] and "127.0.0.1" in SENT[-1])

print("— tertip we geçiş —")
def reset():
    for k in ("ai_bad", "ai_key_off", "prov_bad", "gai_noimg"): sb.RUN.get(k, {}).clear()
    for k in ("ai_auto", "ai_auto_msg", "ai_main_off", "ai_auto_nt", "ai_auto_q"): sb.RUN.pop(k, None)
    sb.AI_PAID_OFF["until"] = 0.0; ST["log"].clear(); ST.update(main_paid=200, main_free=200, o_paid=200, silent=False)
FID = "f" * 20; POSTS, REACT = [], []
sb.app_mut(lambda x: x.update({"fid": FID, "gai_api": True, "devs": {"a" * 12: {"nick": "Aman", "ver": "1.49.0", "f": 1, "l": time.time()}}}))
sb.app_gai_post = lambda a, t, o, pi=None: POSTS.append(t) or True
sb.app_gai_react = lambda a, o, e: REACT.append(e)
sb.glrn_review_safe = lambda: asyncio.sleep(0); REC = []; sb.glrn_record = lambda *a: REC.append(1)
N = [0]
def chat(text, tag=True):
    N[0] += 1; o = {"id": f"g{N[0]}", "i": "a" * 12, "n": "Aman", "t": text, "ts": time.time()}
    POSTS.clear(); REACT.clear(); REC.clear(); asyncio.run(sb.app_gai_run(A(), [(o, tag)], [])); return list(POSTS)
tell = lambda: (SENT.clear(), asyncio.run(sb.ai_auto_tell(app)), "\n".join(SENT))[2]
reset(); p = chat("Mergen vpn işlänok"); check("hemme zat açyk — baş model jogap berýär", p == ["API jogaby"] and ST["log"][0][1] == "qwen/qwen4-max" and REC, (p, ST["log"][:2]))
reset(); ST["main_paid"] = 429; p = chat("Mergen vpn işlänok"); check("tölegli dolan → mugt model (baş saýt), başga saýt degilmedi", p == ["API jogaby"] and ":free" in ST["log"][-1][1] and not any("/oai" in l[0] for l in ST["log"]) and not sb.RUN.get("ai_auto"), ST["log"])
reset(); ST.update(main_paid=429, main_free=429); p = chat("Mergen vpn işlänok"); check("tölegli hem mugt dolan → goşulan saýt", p == ["API jogaby"] and ST["log"][-1][0].startswith("/oai") and not sb.RUN.get("ai_auto"), ST["log"][-3:])
check("mugt modeller her baş model üçin gaýtadan synalmaýar", sum(":free" in l[1] for l in ST["log"]) <= 3, [l[1] for l in ST["log"]])

print("— hemmesi dolan: awtomatik API-siz —")
reset(); ST.update(main_paid=429, main_free=429, o_paid=402); p = chat("Mergen vpn işlänok")
check("şol habara derrew taýýar jogap berildi", len(p) == 1 and p[0] != "API jogaby", p)
check("API-siz ýagdaýa geçdi, eýesiniň açary (gai_api) üýtgemedi", not sb.gai_on(A()) and A().get("gai_api") is True and not REC)
t = tell(); check("eýesine bir habar: limiti doldu", "limiti doldu" in t and MK not in t and OK_ not in t, t); print("   ", re.sub(r"<[^>]+>", "", t)[:260])
check("gaýtalanmaýar", tell() == "")
n0 = len(ST["log"]); p = chat("Mergen salam"); check("garaşýan wagty AI-a hiç sorag gitmeýär, taýýar jogap", len(ST["log"]) == n0 and p and p[0] != "API jogaby", p)
m, t = run(sb.cmd_apikapat, "durum"); check("/apikapat durum görkezýär", "otomatik API'siz" in t and "limit doldu" in t, t); print("   ", re.sub(r"<[^>]+>", "", t))
m, t = run(sb.cmd_aikey); check("/aikey-de hem görünýär", "otomatik API'siz" in SENT[-1])
u1 = sb.RUN["ai_auto"]["until"]; sb.RUN["ai_auto"]["until"] = time.time() - 1; p = chat("Mergen salam")
check("heniz dolan — ýene API-siz, garaşma uzaldy (10 min)", p and p[0] != "API jogaby" and 580 < sb.RUN["ai_auto"]["until"] - time.time() < 610 and tell() == "")
sb.RUN["ai_auto"]["until"] = time.time() - 1; ST["main_paid"] = 200; p = chat("Mergen vpn işlänok")
check("tölegli açyldy — özi yzyna API (baş model)", p == ["API jogaby"] and ST["log"][-1][1] == "qwen/qwen4-max" and sb.gai_on(A()) and not sb.RUN.get("ai_auto"), (p, ST["log"][-1]))
t = tell(); check("eýesine: geri açıldı", "geri açıldı" in t, t); print("   ", re.sub(r"<[^>]+>", "", t))
sb.RUN["ai_auto_nt"] = time.time(); ST.update(main_paid=429, main_free=429, o_paid=402); sb.RUN.pop("ai_main_off", None); chat("Mergen salam"); a1 = tell(); sb.RUN["ai_auto"]["until"] = 0; ST["main_paid"] = 200; chat("Mergen salam"); a2 = tell()
check("sagatda bir jübütden köp habar ýok", a1 == "" and a2 == "", (a1, a2))
reset(); ST["silent"] = True; p = chat("ok", "wait"); check("model özi dymmagy saýlasa ([]) — taýýar jogap goşulmaýar", p == [] and not REACT and not sb.RUN.get("ai_auto"), (p, REACT))
reset(); m, t = run(sb.cmd_apikapat); check("elde ýapylan: AI-a sorag ýok", not A().get("gai_api") and (chat("Mergen salam") or True) and not ST["log"])
m, t = run(sb.cmd_apikapat, "ac"); check("elde açylan", A().get("gai_api") is True and sb.gai_on(A()))

reset(); _c, _p, _k = [], sb.ai_provs, sb.app_ai_call; sb.ai_provs = lambda: []; sb.app_ai_call = lambda *a_: _c.append(a_[4]) or '{"bad": []}'
sb.RUN["ai_main_off"] = time.time() + 300; sb.gmod_ai([(1, "salam")]); n1 = len(_c); sb.RUN.pop("ai_main_off"); sb.gmod_ai([(1, "salam")]); sb.ai_provs, sb.app_ai_call = _p, _k
check("chat barlagy: baş saýtyň kwotasy dolan — boş ýere sorag ýok; açylanda ýene barlaýar", n1 == 0 and len(_c) == 1, _c)

print("— surat —")
reset(); ST.update(main_paid=429, main_free=429)
IMG = [{"role": "user", "content": [{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": sb.PROV_T_PNG}}, {"type": "text", "text": "[g900] näme bu?"}]}]
x = sb.app_ai_call("sys", IMG, 100, 20, "@" + str(sb.ai_provs()[0]["id"])); check("surat başga saýta OpenAI görnüşinde gitdi", "API jogaby" in x and ST["log"][-1][3] is True)
sb.mutate(lambda d: [p.update(models=[{"id": "x/cheap-text", "v": False}]) for p in d["ai_prov"]])
try: sb.app_ai_call("sys", IMG, 100, 20, "@1"); e_ = ""
except RuntimeError as e: e_ = str(e)
check("surat görýän model ýok — HTTP 400 (çagyryjy tekst bilen dowam edýär)", "HTTP 400" in e_, e_)

print("— baş saýtda arzan model (/aimodel ucuz) —")
reset(); m, t = run(sb.cmd_aimodel, "ucuz"); check("arzan suratly model saýlandy", sb.ai_main_model() == "ok/flash-2", t)
m, t = run(sb.cmd_aimodel, "0"); check("/aimodel 0 — öňki", sb.ai_main_model() == "qwen/qwen4-max")
ST["main_paid"] = 429; m, t = run(sb.cmd_aimodel, "ucuz"); check("tölegli kwota dolan (mugtlar işleýär) — hakyky sebäbi aýdylýar, model üýtgemeýär", "kotası dolu" in str(t) and "bulunamadı" not in str(t) and sb.ai_main_model() == "qwen/qwen4-max", t); ST["main_paid"] = 200
sb.PROV_MAX_T, ST["slow"] = 0.5, 0.4; ST["main_paid"] = ST["main_free"] = 500; t0_ = time.time(); m, t = run(sb.cmd_aimodel, "ucuz"); check("saýt haýal / jogapsyz — gözleg wagtynda gutarýar we sebäbi ýazylýar", time.time() - t0_ < 3 and "çok yavaş" in str(t), (round(time.time() - t0_, 1), t)); sb.PROV_MAX_T, ST["slow"], ST["main_paid"], ST["main_free"] = 200, 0, 200, 200
log_ = open(W + "/audit.log", encoding="utf8").read() if os.path.exists(W + "/audit.log") else ""; check("žurnalda açar ýok", OK_ not in log_ and MK not in log_)
print("Jemi:", ok[0], "/", ok[1]); sys.exit(1 if ok[1] else 0)
