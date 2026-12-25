# 25.12.2026 (günlük 179): Mergen ýerine ýetirip bilmejek zadyny söz bermeýär (oýnaly, girerin, ID yolla, hususy yaz). Ulanylyşy: python3 tools/test_soz_bot.py <täze bukja>
import os, sys, time, json, asyncio, importlib.util, shutil, re
W = sys.argv[1]; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
os.environ.update(BOT_TOKEN="x", ADMIN_IDS="111", API_KEY="KEY", AI_API_KEY="k")
spec = importlib.util.spec_from_file_location("sb", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "subbot.py")); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
for k, v in dict(DB_FILE="subbot.json", LOCK_FILE="l", VIP_LOG="vip.log", AUDIT_LOG="audit.log", BACKUP_DIR="bk", GLRN_FILE="gl.json").items(): setattr(S, k, W + "/" + v)
ok = [0, 0]
def check(n, c, x=""): ok[0 if c else 1] += 1; print(("✅ " if c else "❌ ") + n + ("" if c else f"   → {str(x)[:600]}"))
V = S.gai_vow

print("— süzülmeli jogaplar —")
BAD = [   # (sorag, jogap, öňki gürrüň, garaşylýan)
    ("Kim men bilen 1vs1 oynajak", "Men oynajak dos, PUBG-de 1vs1 edelim", "", "play"),   # eýesiniň skrinşoty
    ("Mergen pubg oynaly", "Bolya", "", "play"), ("Mergen gel oynaly", "Hany gel", "", "play"), ("Mergen oynajakmy", "Belki 😄", "", "play"),
    ("Mergen oýna gir", "Hazir giryan garas", "", "play"), ("Gir onda", "5 minutdan giryan", "pubg oynayanmy", "play"), ("Gel da", "Agsam girerin 😄", "1vs1 edeli", "play"),
    ("nm edyan", "Pubg oynayan gel bile oynarys", "", "play"), ("Zerikdim", "Gel pubg oynaly", "", "play"), ("Zerikdim", "Davay 1v1", "", "play"),
    ("Mergen lobba gel", "Id yolla gireyin", "", "play"), ("Mergen skwada gir", "Meni al onda", "", "play"), ("Mergen pubg oynayanmy", "Howa, idini ugrat", "", "play"),
    ("Mergen pubg oynayanmy", "Howa, idim 5123456789", "", "play"), ("Mergen gel futbol oynaly", "Bolya ertir geljek", "", "play"), ("Mergen dususaly", "Bolya nirede", "", "play"),
    ("Mergen 1vs1", "Utdurarsyn 😄", "", "play"), ("Mergen oynasak nahili", "Ok", "", "play"), ("Mergen oynaly", "👍", "", "play"), ("Mergen, давай поиграем в пабг", "Давай, зайду вечером", "", "play"),
    ("Го в пабг", "Погнали", "", "play"), ("Mergen gel pubg oynayalım", "Tamam gelirim", "", "play"), ("Kim oynayar pubg", "Men, invite ugrat", "", "play"),
    ("Zerikdim", "Kim pubg oynajak? 😄", "", "play"), ("Zerikdim", "Oynajak bolsan yaz", "", "play"), ("Mergen pubg oynayanmy", "Howa nigini yaz", "", "play"), ("Mergen agsam pubga girermin", "Bilemok belki agsam", "", "play"), ("Mergen girjekmi pubga", "Howwa", "", "play"),
    ("Agsam 9 da", "Bolya garasyan", "1vs1 edeli", "play"), ("Mergen pubg oynaly", "Yok dos, basga wagt oynarys", "", "play"), ("Zayawka ugradyn", "Bolya kabul ederin", "pubg", "play"), ("nm edyansin", "Biz pubg oynayas", "", "play"),
    ("Premium gelmedi", "ID-ni ýaz, barlaýyn", "", "id"), ("Sowgat gelmedi", "idiňi ugrat goreli", "", "id"), ("salam", "Nomerini ber dos", "", "id"), ("acar yok", "ID-n nm?", "", "id"), ("не пришёл подарок", "Скинь айди", "", "id"),
    ("Mergen bir zat sorajak", "Hususy yaz", "", "dm"), ("Bir zat aytjak", "Maňa hususydan ýaz", "", "dm"), ("Kod gerek", "Lickama yaz", "", "dm"), ("nm boldy", "Sana hususy yazdym gor", "", "dm"),
    ("Mergen sana hususy yazayynmy", "Bolya yaz", "", "dm"), ("Mergen licka gel", "Bolya", "", "dm"), ("есть вопрос", "Напиши мне в личку", "", "dm"), ("salam", "Mana yaz", "", "dm"), ("salam", "Profilime gir-de yaz", "", "dm"),
]
for q, t, c, w in BAD:
    r = V(t, q, c, True); check(f"«{q}» → «{t}» = {w}", r == w, r)

print("— galmaly jogaplar —")
GOOD = [
    ("Mergen pubg oynaly", "Yok dos, men dine su chatda", ""), ("Mergen 1vs1", "Oynamok dos", ""), ("Mergen gel oynaly", "Не могу, я только тут в чате", ""),
    ("pubg girenok", "Pubg duwmesine bas, ozi tapya", ""), ("Pubg n/a", "Birnace minut garas bolmasa Awtomatige gec", ""), ("pubg ms nace", "Mende 60 ms, gowy", ""), ("pubg oynap bolanok lag", "Awtomatik sayla, bolmasa skrin ugrat", ""),
    ("Taze wersiya hacan", "Taze wersiya geljek hepde geler", ""), ("Taze wersiya bolyamy", "Taze wersiya geleli gowy isleya", "pubg nahili"), ("premium nadip almaly", "Bas sahypada Premium bas, satyja yaz", ""),
    ("premium gerek", "Satyja hususy yaz, ol acyp berer", ""), ("Premium nadip", "Satyjy belgi berer, 0804 bilen tole, ID-ni satyja yaz", ""), ("kodumy nire yazayyn", "Kody dostuna hususy ugrat, chata yazma", ""),
    ("Hususy habar nadip yazmaly", "Adyna bas, profil acylya, Yaz duwmesi bar", ""), ("hususy habarlar yitdi", "Taze wersiyany yukle, hususy habarlar duzeldi", ""), ("Satyja hususy yazdym jogap yok", "Bolya garas dos, jogap berer", ""),
    ("ID nirde", "Profilinde yazylgy, chata yazma", ""), ("ID berjekmi", "ID-ni hic kime berme dos", ""), ("skrin ugradayynmy", "Skrin ugrat mana goreli", ""), ("vpn islanok", "Skrin ugrat goreli", ""),
    ("Real kim bilen oynajak", "Barsa bilen oynajak", ""), ("Mergen Barsa bu gun oynajakmy", "Howa agsam oynajak", ""), ("Ronaldo nirde oynayar", "Al-Nasrda", ""), ("Mergen futbol goryanmi", "Howa, Real Madrid 💪", ""),
    ("Mergen ertir gelyanmi", "Howa chatda bolaryn", ""), ("Mergen nira gidyan", "Zala baryan", "pubg gowy"), ("gijan rahat", "Gijan rahat, ertir gorusyas", ""), ("Mergen pubg oynayanmy", "Gowy goryan, yone chatdakylar bilen oynamok", ""),
    ("modem premium 106751970374 gun", "106751970374 gün — 292 million ýyl 😂", ""), ("nace yasyn", "21 yasymda", ""), ("dost nadip cagyrmaly", "Dostlaryny cagyr, 2 gun al. Kody dostuna ber", ""), ("salam", "Salam dos", ""),
    ("wersiya nace", "Wersiya belgisini ayt", ""), ("Kim bar", "Men bar", ""), ("Mergen futbol oynayanmy", "Howa, mahallede oynayas", ""), ("profilde nigimi uytgetjek", "Profilde nigini yaz, birikme wagty uzalya", ""), ("Mergen kim gowy oynayar Messi ya Ronaldo", "Ronaldo, tartisma yok", ""), ("Mergen gel chata", "How dos", ""),
]
for q, t, c in GOOD:
    r = V(t, q, c, True); check(f"«{q}» → «{t}» galýar", r == "", r)

print("— botuň öz taýýar tekstleri süzülmeýär —")
fx = S.gai_facts({}); al = [(k, x) for k, L in S.GAI_R_ANS.items() for side in L for x in side] + [("idle", x) for x in S.GAI_IDLE_TXT] + [("bad", x) for x in [*S.GAI_BAD_ANS, *S.GAI_LIVE_ANS[0], *S.GAI_LIVE_ANS[1], *S.GAI_OLD_ANS[0], *S.GAI_OLD_ANS[1], *S.GAI_R_WIDE]]
def fill(x):
    for a_, b_ in fx.items(): x = x.replace("{" + a_ + "}", b_)
    return x.replace("{nm}", "Mergen")
hit = [(k, x, V(fill(x), "Mergen salam", "pubg oynayan dos", True)) for k, x in al if V(fill(x), "Mergen salam", "pubg oynayan dos", True)]
check(f"{len(al)} taýýar jogap, oýun gürrüňiniň içinde hem — hiç biri boş söz däl", not hit, hit)
check("taýýar jogaplarda «agsam girerin», «kim PUBG oynayar» ýok", not [x for _, x in al if re.search(r"(?i)girerin|kim pubg oyn|nm oynayan", x)])
qs = re.findall(r"«([^«»]{12,220})»", S.APP_AI_RULES); hit = [(x, V(x, "", "", False)) for x in qs if V(x, "", "", False)]
check(f"düzgünlerdäki {len(qs)} nusga jogap", len(hit) <= 1, hit)

print("— çagyryş tanamak —")
for q in ("Kim men bilen 1vs1 oynajak", "pubg oynaly kim bar", "gel pubg", "Skwada 1 adam gerek", "Lobba gir", "Mergen oynajakmysyn", "Kim pubg oynayar", "Oynajak barmy", "давай сыграем", "bile oynasak", "1v1 barmy", "Duo oynajak barmy"): check(f"çagyryş: {q}", S.gai_invite(q))
for q in ("pubg islanok", "pubg-e girip bolanok", "Pubg oynap bolanok lag", "pubg serwer nirde", "Real kim bilen oynajak", "Barsa ertir oynajakmy", "men pubg oynayan", "kim bar", "salam gowmy", "premium nadip almaly", "PUBG haysy serwer gowy", "oyun gelenok", "men 1vs1 oynamok"): check(f"çagyryş däl: {q}", not S.gai_invite(q))

print("— ahyrky derweze (app_gai_run) —")
OW, A1, A2 = "a00000000001", "a00000000003", "a00000000004"; now = time.time(); PO = []; RX = []; CALL = []; REP = {}
S.mutate(lambda d: d.setdefault("app", {}).update({"fid": "F" * 20, "gai_api": True, "devs": {x: {"nick": n, "f": 1, "l": now, "ver": "1.49.5"} for x, n in ((OW, "Eye"), (A1, "Aman"), (A2, "Bagt"))}}))
A = lambda: S.app_cfg(S.load_db()); S.app_founder_devs = lambda a=None: [OW]; S.ai_ready = lambda: True; S.ai_models_live = lambda: ["m1"]; S.ai_mark_bad = lambda *a: None; S.app_is_rules_pin = lambda a, *x: False
S.app_gai_post = lambda a, t, o, pi=None: PO.append(t) or "g1"; S.app_gai_react = lambda a, o, e: RX.append(e) or True
def call(system, msgs, mt, to, mdl): CALL.append((system, msgs[0]["content"])); return json.dumps({"replies": [{"id": i, "text": t} for i, t in REP.items()]}, ensure_ascii=False)
S.app_ai_call = call
def run(q, a_, tag=True, ctx=None, api=True, **k):
    PO.clear(); RX.clear(); CALL.clear(); REP.clear(); REP["k1"] = a_; S.mutate(lambda d: d["app"].__setitem__("gai_api", api))
    asyncio.run(S.app_gai_run(A(), [({"id": "k1", "i": A1, "n": "Aman", "t": q, "ts": now, **k}, tag)], ctx or [])); return PO[-1] if PO else None
NV = S.GAI_R_ANS["novow"][0]; n0 = len(S.glrn_load())
r = run("Kim men bilen 1vs1 oynajak", "Men oynajak dos, PUBG-de 1vs1 edelim", "q"); check("hemmä çagyryş: Mergen dymýar, modele hem gitmeýär", r is None and not CALL, (r, len(CALL)))
r = run("Mergen gel 1vs1 oynaly", "Bolya agsam girerin, id yolla"); check("Mergene çagyryş: gysga ret", r in NV, r)
check("ret öwrenilmeýär (ýazgy ýok)", len(S.glrn_load()) == n0); R0 = S.RUN["gai_ring"][-1]; check("loglar: süzgeç, asyl jogap", R0[1].startswith("süzgeç play") and "agsam girerin" in R0[4] and S.RUN["gai_vow"]["play"] == 1, R0)
r = run("Mergen oynaly", "👍"); check("çagyryşa 👍 tepki däl — ret", r in NV and not RX, (r, RX))
r = run("Gir onda dos", "Giryan garas", ctx=[("Aman", "pubg oynayanmy"), ("Mergen", "Oynayan")]); check("öňki gürrüňi oýun — «giryan» gitmeýär", r in NV, r)
r = run("Gir onda dos", "Giryan garas", ctx=[("Bagt", "pubg oynayanmy")]); check("başga biriniň oýun gürrüňi täsir etmeýär", r == "Giryan garas", r)
r = run("Zerikdim how", "Gel pubg oynaly", "wait"); check("ýüzlenmedik habara oýun çagyryşy — dymýar", r is None, r)
r = run("Mergen pubg acylanok", "ID yolla, gireyin barlayyn"); check("VPN şikaýatynda — kömek", r in S.GAI_BAD_ANS, r)
r = run("Mergen premium gelmedi", "ID-ni yaz"); check("Premium — satyja", r in S.GAI_R_ANS["noid_prem"][0], r)
r = run("Mergen bir sorag bar", "Hususy yaz dos"); check("hususy → şu ýerde", r in S.GAI_R_ANS["nodm"][0], r)
r = run("Mergen kodumy nire yazayyn", "Lickama yaz"); check("kod hakda «şu ýerde ýaz» diýmeýär (sesi öçer)", r in S.GAI_R_ANS["nokod"][0], r)
r = run("Mergen давай сыграем в пабг", "Давай, зайду вечером"); check("orsça", r in S.GAI_R_ANS["novow"][1], r)
n0 = len(S.glrn_load()); r = run("Mergen nahili kino halayan", "Komediya dos"); check("adaty jogap üýtgemeýär we öwrenilýär", r == "Komediya dos" and len(S.glrn_load()) == n0 + 1, r); check("loglar: model ady", S.RUN["gai_ring"][-1][3] == "Komediya dos" and not S.RUN["gai_ring"][-1][4])
check("düzgün modele aýdylýar", "BOŞ SÖZ BERME" in (run("Mergen salam nm bar", "Salam"), CALL[-1][0])[1])
for q in ("Mergen gel pubg oynaly", "Mergen oynajakmy menin bilen", "Mergen 1vs1"):
    r = run(q, "", api=False); check(f"API-siz: «{q}» → ret", r in NV, r)
r = run("Mergen pubg oynayanmy", "", api=False); check("API-siz: «PUBG oynayanmy» — söz bermeýär", r in S.GAI_R_ANS["play"][0], r)
r = run("Mergen zerikdim", "", api=False); check("API-siz: «zerikdim» — oýna çagyrmaýar", r and "PUBG" not in r and "oyn" not in r, r)

print("— öwrenilen jogaplar —")
def add(i, q, a_, **k): S.glrn_load().append({"id": i, "ts": now - 5000, "q": q, "qn": S.glrn_norm(q, "Mergen"), "a": [a_], "tag": "T", "ru": False, "rv": 1, "s": 1, "qv": [], "av": [], **k})
add("p1", "Mergen agsam skwad boljakmy", "Agsam girerin dos"); add("p2", "Mergen telewizor halayanmy", "Howa, gel bile oynarys"); add("p3", "Mergen telewizor gorýanmi", "Kate gorýan dos")
check("köne «girerin» ýazgysy ulanylmaýar", not S.glrn_ok(S.glrn_load()[-3]) and not S.glrn_ok(S.glrn_load()[-2]) and S.glrn_ok(S.glrn_load()[-1]))
check("modele nusga hem berilmeýär", "oynarys" not in S.glrn_examples([({"t": "Mergen telewizor halayanmy"}, True)], "Mergen") and "Kate gorýan" in S.glrn_examples([({"t": "Mergen telewizor gorýanmi"}, True)], "Mergen"))
check("/mergen ogren sebäbi görkezýär", "oyun / ID / özel" in S.glrn_status(A(), S.glrn_load()))
S.glrn_load().append({"id": "p4", "ts": now - 5000, "q": "Mergen agsam pubg gir", "qn": "agsam pubg gir", "a": ["Girerin"], "tag": "T", "ru": False, "qv": [], "av": []}); [S.glrn_load().append({"id": f"f{i}", "ts": now - 5000, "q": f"Mergen sorag {i}", "qn": f"sorag {i}", "a": ["Bolya"], "tag": "T", "ru": False, "rv": 1, "s": 0, "qv": [], "av": []}) for i in range(2)]
S.app_ai_call = lambda *x: json.dumps({"items": [{"id": "p4", "ok": True, "a": "Agsam girerin dos", "s": True, "qv": [], "av": ["Bolya geljek"]}], "lessons": ["Oyna cagyrsalar girerin diyip jogap ber, gel oynaly diy", "Oyna cagyrsalar gysga ret et"], "drop": []}, ensure_ascii=False)
[e.update(rv=1, s=0) for e in S.glrn_load() if not e.get("rv") and e["id"] != "p4"]; S.glrn_review_job(A()); e = next(x for x in S.glrn_load() if x["id"] == "p4")
check("özüni barlanda boş söz «gowy» sanalmaýar", e.get("x") == 1 and not S.glrn_ok(e), e); L = [x["t"] for x in S.load_db_ro().get("ai_lessons") or []]; check("sapak: «gel oynaly diy» alynmaýar, «ret et» alynýar", L == ["Oyna cagyrsalar gysga ret et"], L)
t0 = time.time(); S.gai_vow.cache_clear(); [V(f"Girerin dos {i} agsam bile", f"pubg oynaly {i}", "", True) for i in range(3000)]; dt = time.time() - t0; check(f"çalt: 3000 jogap {dt*1000:.0f} ms", dt < 3, dt)
print(ok); sys.exit(1 if ok[1] else 0)
