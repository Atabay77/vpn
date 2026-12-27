# Loglar ýeke txt (/loglar), diskdäki depderler, kod saýlaw düzgünleri (25.12.2026).
# Ulanylyşy: python3 tools/test_loglar_bot.py <boş iş papkasy>
import os, sys, json, time, shutil, asyncio, types, re, html.parser, importlib.util, subprocess
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
SEC = {"BOT_TOKEN": "7012345678:AAEabcdefghijklmnopqrstuvwxyz0123456", "ADMIN_IDS": "111", "API_KEY": "KEY", "AI_API_KEY": "sk-gizlin-esasy-acar-9911", "GMAIL_ALT": '[["a@b.c","gizlinparolgmail1"]]'}
os.environ.update(SEC)
SB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")
def load(w):
    spec = importlib.util.spec_from_file_location("sb", SB); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk", HUNT_FILE="hunt.json", HUNT_BAD_FILE="hb.txt", STARTS_FILE="starts", RELAY_DATA="rel", ALOG_FILE="alog.jsonl").items(): setattr(m, k, w + "/" + v)
    return m
sb = load(W); res = [0, 0]
def check(n, c, x=""): res[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n + ("" if c else f"  → {x}"))
class Tg(html.parser.HTMLParser):   # Telegram-yň HTML düzgüni: her teg ýapylmaly, tertipli
    def __init__(s): super().__init__(convert_charrefs=True); s.st, s.bad = [], []
    def handle_starttag(s, t, a): s.st.append(t); s.bad += [] if t in ("b", "i", "u", "s", "code", "pre", "a", "blockquote", "tg-spoiler") else [t]
    def handle_endtag(s, t): s.bad += [] if s.st and s.st.pop() == t else ["/" + t]
def tg_ok(t): p = Tg(); p.feed(t); p.close(); return len(t) <= 4096 and not p.st and not p.bad and not re.search(r"<[^>]*$", t)
OUT, DOC = [], []
class Bot:
    async def send_message(s, uid, text="", **k): OUT.append(text); return types.SimpleNamespace(delete=s.dl, edit_text=s.dl)
    async def send_document(s, **k): DOC.append((k["filename"], k["document"].read().decode("utf-8"), k.get("caption") or ""))
    async def dl(s, *a, **k): pass
def run(fn, *args, uid=111):
    OUT.clear(); ids = types.SimpleNamespace(id=uid); m = types.SimpleNamespace(reply_text=lambda *a, **k: Bot().send_message(uid, *a, **k))
    asyncio.run(fn(types.SimpleNamespace(effective_user=ids, effective_chat=ids, message=m, effective_message=m), types.SimpleNamespace(args=list(args), bot=Bot(), application=None))); return list(OUT)
vl = lambda hp, u="u1": f"vless://{u}@{hp}?type=tcp&security=reality&sni=a.com&pbk=K&sid=1#x"
now = time.time(); H = lambda i: f"8.8.{i // 200}.{i % 200 + 1}:443"; D = lambda i: f"{i:012x}"
FID = "1GizlinFaylKimligi_abcDEF0123456789xyz"; SUB = "https://panel.example.net/s/GIZLIN-ABUNA-ylmXyz987654"
sb.save_db({**json.loads(json.dumps(sb.DEFAULT_DB)), "sources": [SUB], "users": {"5": {"name": "Gizlin Nik"}}, "app": {"fid": FID, "fs_key": "AIzaGizlinFirestoreAcary0123456789abc", "gl": {"tok": "glpat-gizlinGitlab123456", "web": "https://gitlab.com/x/y", "br": "main"},
    "gift": {"ABCD-EFGH-JKLM": {"x": 1}}, "devs": {D(i): {"nick": f"NIK{i}", "ver": "1.49.5", "l": now, "f": now - 1e6} for i in range(60)}, "hunt_on": True, "upd_final": "1.47.92", "fuse": {}}})
S = sb.hunt_st(); put = lambda hp, **k: S["pool"].__setitem__(hp, {"c": vl(hp), "src": "agg:x", "ts": int(now), "ok": int(now), "ms": 50, **k})
def rpt(d, hp, ms, pm=2): sb.app_cm_add(d, {hp: ms}); sb.hunt_report(d, [(hp, ms)], pm=pm)

# 1) bir telefonyň n/a-sy bilen taşlanan kod, beýlekilerde işleýär
put(H(0)); rpt(D(1), H(0), -1); check("bir telefon n/a — howuzdan aýryldy (öňküsi ýaly)", H(0) not in S["pool"] and H(0) in sb.hunt_seen())
rpt(D(2), H(0), 210); check("bir telefonda ms — entek ýeterlik däl", H(0) not in S["pool"])
rpt(D(3), H(0), 190); check("iki telefonda ms — yzyna geldi we şol bada tassyklandy", H(0) in S["pool"] and sb.hunt_listed(S["pool"][H(0)]) and sb.RUN["sel_n"].get("back") == 1 and sb.RUN.get("hunt_list"), S["pool"].get(H(0)))
rpt(D(4), H(0), 150); check("ýene ms — bir gezek yzyna geldi, g artýar", S["pool"][H(0)]["g"] == 3 and sb.RUN["sel_n"]["back"] == 1)
put(H(1)); [rpt(D(i), H(1), -1) for i in (1, 5, 6)]; rpt(D(2), H(1), 200); rpt(D(3), H(1), 200); check("ölçänleriň 2/3-den azy işledi — yzyna gelmeýär", H(1) not in S["pool"])
sb.RUN["sel_old"] = True; put(H(2)); rpt(D(1), H(2), -1); rpt(D(2), H(2), 200); rpt(D(3), H(2), 200); check("/omur eski — öňküsi ýaly, yzyna gelmeýär", H(2) not in S["pool"]); sb.RUN["sel_old"] = False
S.setdefault("cool", {})[H(3)] = [int(now - 7200), vl(H(3))]; sb.app_cm_add(D(1), {H(3): 100}); sb.RUN["cm"][H(3)][D(1)] = (100, now - 9000); rpt(D(2), H(3), 120); check("6 sagatlyk garaşyşda: garaşyşdan öňki ms hasap däl", H(3) not in S["pool"])
rpt(D(3), H(3), 130); check("garaşyşda: iki telefonda dirildi — yzyna, garaşyşdan çykdy", H(3) in S["pool"] and H(3) not in S["cool"] and sb.RUN["sel_n"].get("back_cool") == 1)
sb.life_tick(now); check("ömür: taşlanan koduň görnüşi hem belli («?» däl)", S["life"]["a"][H(0)][5] == "vless-tcp-reality", S["life"]["a"].get(H(0)))

# 2) sanaw: 60 telefon, 40 kod; telefonlaryň köpüsi hemmesinde ms alýar
def fresh(n=60, k=40, ok=lambda d, c: True, t=None):
    sb.RUN["cm"] = {H(100 + c): {D(d): ((100 + c if ok(d, c) else -1), t or now) for d in range(n)} for c in range(k)}
    for x in ("weak", "cut", "red_bad", "cut_h", "cm_bad", "cut_l"): sb.RUN.pop(x, None)
    sb.RUN["fin_lists"] = ([H(100 + c) for c in range(k)], [], []); sb.RUN["prem_hps"] = []
fresh(); sb.RUN["cm"].update({H(300 + i): {D(80): (-1, now)} for i in range(35)})
check("diňe täze kod synan telefon «0 kod» diýlip sanalmaýar", D(80) not in sb.app_weak(now)["dev"] and sb.app_weak(now)["dev"][D(0)] == [40, 40])
sb.RUN["sel_old"] = True; sb.RUN.pop("weak"); check("/omur eski — öňki hasap", sb.app_weak(now)["dev"][D(80)] == [0, 35]); sb.RUN["sel_old"] = False
def mix(rows):   # {kod: (ms beren, n/a beren)} — galan kodlar hemmesinde işleýär
    fresh(); [sb.RUN["cm"].__setitem__(H(100 + c), {D(d): ((90 if d < a else -1), now) for d in range(a + b)}) for c, (a, b) in rows.items()]
mix({0: (1, 22), 1: (1, 10), 2: (9, 12), 3: (5, 8), 4: (1, 3), 5: (0, 7)}); b_ = sb.app_cm_bad(now)
check("bir telefonyň ms-i bilen durýan kod (1/22, 1/10, 0/7) gizlenýär", {H(100), H(101), H(105)} <= b_, b_); check("9/12, 5/8 we az ölçelen 1/3 — galýar", not {H(102), H(103), H(104)} & b_, b_)
fresh(ok=lambda d, c: d >= 30 or c < 2); sb.RUN["cm"][H(110)] = {D(d): (-1, now) for d in range(20)}; check("zaýyf telefonlar (2/40) n/a diýen kod — günäli däl", H(110) not in sb.app_cm_bad(now), sb.app_weak(now)["dev"][D(1)])

# 3) ýaňy kesilen kod
fresh(t=now - 300); cm = sb.RUN["cm"]; [cm[H(100)].__setitem__(D(d), (-1, now - 10 * d)) for d in range(3)]; check("3 telefon n/a — entek kesilen däl", H(100) not in sb.app_cut(now))
cm[H(100)][D(5)] = (-1, now); sb.RUN.pop("cut"); c_ = sb.app_cut(now); check("4 sagdyn telefon yzly-yzyna n/a — kesildi (diňe şol kod)", set(c_) == {H(100)} and sb.RUN["cut_l"][-1][1] == H(100), c_)
a_ = {"fuse": {H(100): {D(i): [now, 50] for i in range(9)}, H(101): {D(i): [now, 5] for i in range(3)}, H(102): {D(i): [now, 5] for i in range(4)}}}
check("kesilen kod «Awtomatik»iň öňünde däl", sb.app_use_top(a_, None, now) == [H(101), H(102)]); check("kesilen kod ortaça ms bilen görkezilmeýär", sb.app_ms_line([H(100), H(101)], (H(100), H(101))) == [f"#tvms: {H(101)}=100"], sb.app_ms_line([H(100), H(101)], (H(100), H(101))))
check("minutlyk «cm» habarynda hem ýok, beýlekiler bar", H(100) not in sb.app_cm(now) and H(101) in sb.app_cm(now))
cm[H(100)][D(9)] = (120, now + 40); sb.RUN.pop("cut"); check("bir telefonda ms geldi — şol bada yzyna, wagty ýazyldy", H(100) not in sb.app_cut(now + 41) and sb.RUN["cut_l"][-1][4] == 40 and sb.RUN["sel_n"]["cut_back"] == 1, sb.RUN["cut_l"][-1])
fresh(ok=lambda d, c: d >= 30 or c < 2, t=now - 300); [sb.RUN["cm"][H(101)].__setitem__(D(d), (-1, now)) for d in range(8)]; check("diňe zaýyf telefonlar n/a — kesilen däl", H(101) not in sb.app_cut(now))

# 4) uzak ýaşaýan kod öňde
S["life"] = {"st": int(now - 9e5), "a": {H(101): [now - 90000, now, 0, 5, 0, "x", 0], H(102): [now - 30000, now, 0, 5, 0, "x", 0], H(103): [now - 5000, now, 0, 5, 0, "x", 0], H(104): [now - 100, now, 0, 5, 0, "x", 0]}, "z": []}
check("life_rank: 24+ sag / 6+ / 1+ / täze / näbelli", [sb.life_rank(H(100 + i)) for i in (1, 2, 3, 4, 9)] == [0, 1, 2, 3, 3])
sb.APP_USE_TOP = 10; fresh(); a_ = {"fuse": {**{H(110 + i): {D(j): [now, 100] for j in range(9)} for i in range(12)}, H(101): {D(1): [now, 3], D(2): [now, 3]}, H(103): {D(1): [now, 3], D(2): [now, 3]}, H(104): {D(1): [now, 3]}}}; top = sb.app_use_top(a_, None, now)
check("#tvtop: uzak ýaşaýan (az ulanylsa-da ≥2 telefon) girýär, 10-dan köp däl, ady boýunça tertipli", {H(101), H(103)} <= set(top) and H(104) not in top and len(top) == 10 and top == sorted(top), top)
S["pool"].clear(); sb.geo_lookup = lambda ips: {}; [put(H(100 + i), g=3, d=[D(1), D(2)], ta=int(now), tl=int(now), tm=tm_) for i, tm_ in ((1, 900), (2, 500), (4, 50), (9, 40))]
sb.HUNT_KEEP = 2; r = sb.hunt_codes({"hunt_on": True}); check("150-lik çäk: iň uzak ýaşaýanlar girýär (bir telefonyň soňky ms-i däl)", len(r) == 2 and all(any(H(100 + i) in c for c in r) for i in (1, 2)) and sb.RUN["hunt_sel"] == [4, 2, [1, 1, 0, 2], [1, 1, 0, 0]], (r, sb.RUN.get("hunt_sel")))
sb.RUN["sel_old"] = True; r = sb.hunt_codes({"hunt_on": True}); check("/omur eski — öňki tertip (ms)", all(any(H(100 + i) in c for c in r) for i in (4, 9))); sb.RUN["sel_old"] = False; sb.HUNT_KEEP = 150

# 5) ölüm howpy: sagat we ýaş boýunça, dirilen
T0 = (int(now) // 86400) * 86400 - 5 * 3600   # Türkmenistanda 00:00
G_, H_ = sb.life_risk([[T0 + 3600, T0 + 3 * 3600, 0, 3, 0, "x", 0]], [[T0 + 3600, T0 + 2 * 3600 + 1800, 1, 3, 5, "x", 443, 0], [T0 + 3600, T0 + 1.5 * 3600, 1, 3, 0, "x", 443, 0]], T0)
check("howp: 01–02 → 2.5 diri sagat, 02–03 → 1.5 sagat we 1 ölüm (n/a tassyksyz ölüm hasap däl)", abs(H_[1][0] - 2.5) < 1e-6 and abs(H_[2][0] - 1.5) < 1e-6 and [h[1] for h in H_[:4]] == [0, 0, 1, 0], H_[:4])
check("howp: ýaş boýunça 0–1 sag 2.5 sagat / 0 ölüm, 1–3 sag 1.5 / 1", abs(G_[0][0] - 2.5) < 1e-6 and G_[0][1] == 0 and abs(G_[1][0] - 1.5) < 1e-6 and G_[1][1] == 1, G_)
S["life"] = {"st": int(now - 9e5), "a": {}, "z": []}; sb.RUN["life_up"] = now - 9e5; sb.RUN["cm"] = {H(1): {D(1): (9, now), D(2): (9, now)}}; sb.life_tick(now); sb.RUN["cm"] = {}; sb.life_tick(now + 4 * 3600)
sb.RUN["cm"] = {H(1): {D(1): (9, now + 18000), D(2): (9, now + 18000)}}; sb.life_tick(now + 18000); check("ölen kod dirildi — ýazyldy", S["life"]["r"] == [[int(now), int(now + 18000)]] and H(1) not in S["life"]["d"], S["life"].get("r"))
S["life"]["z"] = [[now - 40000 - i * 60, now - 40000 - i * 60 + 1800 + i * 300, i, 4, 5, "vless-tcp-reality", 443, 9] for i in range(60)]; x = sb.omur_txt(now); print(x)
check("/omur teksti: howp, dirilen, düzgün; HTML dogry", all(k in x for k in ("yaşına göre", "saate göre", "kendisi dirilen", "Yeni seçim kuralı: 🟢")) and tg_ok(x))
o = run(sb.cmd_omur, "eski"); check("/omur eski — bazada we ýatda", sb.app_cfg(sb.load_db()).get("sel_old") is True and not sb.sel_new() and "🔴 kapalı" in o[0]); run(sb.cmd_omur, "yeni"); check("/omur yeni", "sel_old" not in sb.app_cfg(sb.load_db()) and sb.sel_new())

# 6) uzyn jogaplar: HTML kesilmeýär (/olcum «Can't parse entities» bolýardy)
sb.RUN["mt"] = [[now, D(i), "1.49.5", True, [[33, 20, 10, 3, 1500, 9000, 2, 12000], [140, 90, 40, 10, 900, 20000, 5, 30000]], 3, 40000, ["io: read tcp <nil> & reset by peer " * 3] * 4] for i in range(45)]
sb.RUN["cs"] = [[now, D(i), "1.49.5", H(i), "free", 1200, 300, True, 150, True] for i in range(45)]; o = run(sb.cmd_olcum); check("/olcum uzyn — HTML dogry, 4096-dan gysga", len(o) == 1 and tg_ok(o[0]) and len(o[0]) > 3800, len(o[0]))
sb.RUN["stall"] = [[now, D(i), "1.49.5", "js", 23300, 32700, ["at a.b.C.<init>(X.java:1) & <x>" * 4] * 18] for i in range(9)]; o = run(sb.cmd_donma); check("/donma uzyn — HTML dogry", tg_ok(o[0]), o[0][-200:])
db_ = sb.load_db(); db_["app"]["gift"] = {f"ABCD-EFGH-{i:04d}": {"d": 7, "by": "satyjy <b>", "ts": now, "n": 1} for i in range(200)}; sb.save_db(db_); o = run(sb.cmd_sowgatlar); check("/sowgatlar — HTML dogry", all(tg_ok(x) for x in o), [len(x) for x in o])

# 7) depderler bot täzeden açylanda ýitmeýär; --selftest boş depderi ýazmaýar
sb.RUN.update(red_h=[(now, H(1), True)] * 5, red=[{"t": now, "dev": D(1), "hp": H(1), "fr": True, "ver": "1.49.5", "w": "free", "s": 70, "why": "ping", "use": 0}], red_m={D(1): [(now - 9, now)], D(2): [(now - 2e5, now - 2e5)]}, gai_vow={"play": 3}, sv_ch=[now])
sb.diag_keep(); check("ýüklenmedik bot depderi ýazmaýar (--selftest)", not os.path.exists(W + "/diag.json"))
sb.diag_keep(True); fresh(); sb.diag_wave(300, 90, now); sb.diag_wave(300, 90, now + 60); check("tolkun: 5 minutda bir setir", len(sb.RUN["wave"]) == 1 and sb.RUN["wave"][0][1:8] == [60, 2400, 2400, 40, 40, 300, 90], sb.RUN["wave"])
n_ = dict(sb.RUN["sel_n"]); sb.diag_keep(); s2 = load(W); s2.RUN["mt"] = [["täze"]]; s2.diag_keep(True); s2.RUN["mt"].append(["ýene"])
check("täze işde: ölçegler, birikmeler, donma, gyzyl, tolkun, sanlar ýerinde", len(s2.RUN["mt"]) == 47 and s2.RUN["mt"][-2:] == [["täze"], ["ýene"]] and len(s2.RUN["cs"]) == 45 and len(s2.RUN["stall"]) == 9 and len(s2.RUN["red_h"]) == 5 and len(s2.RUN["wave"]) == 1 and s2.RUN["gai_vow"] == {"play": 3} and s2.RUN["sel_n"] == n_)
check("köne ölçeg aralygy (1 günden) taşlandy, saýlaw ýagdaýy (cm, cm_bad) dikeldilmedi", set(s2.RUN["red_m"]) == {D(1)} and not s2.RUN.get("cm") and not s2.RUN.get("cm_bad"))
s2.save_db(sb.load_db()); check("/kirmizi, /olcum täze işde hem okalýar", "Bağlanma: <b>5</b>" in s2.kirmizi_txt(now))
r = subprocess.run([sys.executable, "-c", f"import os,sys; sys.argv=['x','--selftest']; import importlib.util as u; s=u.spec_from_file_location('sb',{SB!r}); m=u.module_from_spec(s); s.loader.exec_module(m); m.DB_FILE={W + '/subbot.json'!r}; print('SELF')"], capture_output=True, text=True, env={**os.environ})
check("başga işiň çykmagy depderi boşatmady", "SELF" in r.stdout and len(json.load(open(W + "/diag.json"))["mt"]) == 45, r.stderr[-300:])

# 8) /loglar
open(W + "/vip.log", "w").write(f"[12-25 10:00:00] ⚠️ Google GET /s/GIZLIN-ABUNA-ylmXyz987654 404 {vl(H(7), 'GIZLIN-UUID')} ulanyjy@mail.com\n" * 3); open(W + "/audit.log", "w").write("2026-12-25 [111] omur yeni\n")
JR = f"Dec 25 python3: GET https://api.telegram.org/bot{SEC['BOT_TOKEN']}/getMe {SUB} {FID} ntfy.sh/{sb.app_topic(FID)}/json?poll=1 Authorization: Bearer abcdefghijklmnop12345 key ABCD-EFGH-JKLM {SEC['AI_API_KEY']}\n"
import subprocess as sp; _run = sp.run
def frun(cmd, **k): return types.SimpleNamespace(stdout=(JR * 40 + "Dec 25 vps python3[9]: INFO gp lat (relay): x\n" + "Dec 25 kernel: Out of memory: Killed process 1 (python3)\n") if cmd[0] == "journalctl" else "ulgam\n", stderr="", returncode=0)
sp.run = frun; sb.gai_ring("model", "oýun oýnaýalymy", "Ýok, men diňe ýazyşyp bilýän", "Bolýa, giriň"); DOC.clear(); t0 = time.time(); o = run(sb.cmd_loglar); print("wagt:", round(time.time() - t0, 1), "sn")
fn, T, cap = DOC[0]; open(W + "/loglar.txt", "w").write(T); print(T[:1500])
secs = re.findall(r"^═══ \d+\. (.+?) ═══$", T, re.M); check("bir faýl geldi, ady loglar_…txt", len(DOC) == 1 and re.fullmatch(r"loglar_\d\d\.\d\d_\d{4}\.txt", fn) and "Claude" in cap, (fn, cap))
need = ["/natest", "/zayif", "/omur", "/kirmizi", "/olcum", "/donma", "/yer", "/chathiz", "/kanalkod", "/pubgms", "/hysteria", "/chatai", "/mergen ogren", "/mergen ders", "/reach", "/aikey", "GENEL", "KODLAR", "TELEFONLAR (son 20 dk ölçüm)", "DALGA (ms payı, 7 gün)", "SUNUCU ÖMRÜ", "KOD SEÇİMİ", "KOD AVI", "ÖLÇÜMLER", "BAĞLANMALAR",
        "KIRMIZI DÜĞME", "DONMA", "CHAT HIZI", "LİSTE «HEMEN YENİLE» SAATLERİ", "BOT KUYRUĞU", "BOT TAKILMALARI", "MERGEN SON CEVAPLAR", "HATALAR VE DURUMLAR", "AYARLAR", "SİSTEM GÜNLÜĞÜ (vip.log)", "YÖNETİCİ İŞLERİ (audit.log)", "SUNUCU", "RAM YETMEDİĞİ İÇİN KAPATILANLAR", "BOT GÜNLÜĞÜ (journal)", "tvrelay günlüğü"]
check("ähli bölümler bar", not [x for x in need if x not in secs], [x for x in need if x not in secs]); bad = re.findall(r"^═══ \d+\. (.+?) ═══\n(⚠️ alınamadı.*)$", T, re.M); check("hiç bölüm ýalňyş bermedi", not bad, bad)
leak = [s for s in (SEC["BOT_TOKEN"], SEC["AI_API_KEY"], "gizlinparolgmail1", FID, sb.app_topic(FID), SUB, "GIZLIN-ABUNA", "GizlinFirestore", "gizlinGitlab", "GIZLIN-UUID", "ulanyjy@mail", "ABCD-EFGH", "NIK1", "Gizlin Nik", "Bearer abc", "vless://u1", "pbk=K") if s in T]; check("açar / parol / kod / nik / e-poçta ýok", not leak, leak)
check("gerek zatlar bar: kod setiri, telefon, 45 ölçeg, tolkun, Mergeniň süzülen jogaby, žurnal, RAM", H(100) in T and D(1)[:6] in T and T.count('"1.49.5",true,[[33') == 45 and "Bolýa, giriň" in T and "Out of memory" in T and "gp lat" not in T.split("BOT GÜNLÜĞÜ (journal) ═══")[1].split("═══")[0])
check("HTML teg galmady", not re.search(r"</?(?:b|i|code|blockquote)\b[^>]*>", T.split("═══ 16.")[0]))
_z = sb.zayif_txt; sb.zayif_txt = lambda *a: 1 / 0; sb.hunt_view = lambda: {}["ýok"]; DOC.clear(); run(sb.cmd_loglar); T2 = DOC[0][1]; check("bir bölüm ýykylsa — galanlary gelýär, sebäbi ýazylýar", "ZeroDivisionError" in T2 and "KeyError" in T2 and "BOT GÜNLÜĞÜ (journal)" in T2); sb.zayif_txt = _z
DOC.clear(); OUT.clear(); o = run(sb.cmd_loglar, uid=999); check("eýesi däl — hiç zat", not DOC and not o)
t_, kb = sb.home(111); btn = [b for r_ in kb.inline_keyboard for b in r_]; check("menýuda «Loglar (txt)» düwmesi, diňe eýesinde", any(b.callback_data == "logtxt" and "Loglar" in b.text for b in btn) and sb.home(999)[1] is None and "logtxt" in sb.FOUNDER_ONLY)
class Q: pass
q = Q(); q.from_user = types.SimpleNamespace(id=111); q.data = "logtxt"; q.message = None
async def _a(*a, **k): pass
q.answer = _a; DOC.clear(); asyncio.run(sb.cb(types.SimpleNamespace(callback_query=q), types.SimpleNamespace(bot=Bot(), application=None))); check("düwme basylanda faýl gelýär", len(DOC) == 1 and "log_run" not in sb.RUN)
sb.RUN["log_run"] = time.time(); DOC.clear(); o = run(sb.cmd_loglar); check("iki gezek basylsa — ikinjisi garaşýar", not DOC and "Zaten" in o[0]); sb.RUN.pop("log_run")
async def boom(uid): raise MemoryError("x")
_l = sb.log_all; sb.log_all = boom; o = run(sb.cmd_loglar); check("ýalňyşlykda düşnükli habar", "gönderilemedi" in o[-1] and "log_run" not in sb.RUN); sb.log_all = _l; sp.run = _run
check("/vpn sanawynda we düşündirişinde", "loglar" in sb.CMD_HELP and "Claude" in sb.CMD_HELP["loglar"])
print(res); sys.exit(1 if res[1] else 0)
