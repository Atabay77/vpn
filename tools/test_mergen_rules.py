"""API-siz Mergen (/apikapat) — gündelik niýetler we skrinşot ýagdaýlary (14.12.2026).
Ulanylyşy: python3 tools/test_mergen_rules.py <boş iş katalogy>"""
import os, sys, random, re
os.chdir(sys.argv[1]); sys.argv = ["x"]; os.environ.setdefault("BOT_TOKEN", "1:x")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import subbot as S

ok = bad = 0
def check(name, cond, got=None):
    global ok, bad
    if cond: ok += 1; print("✅", name)
    else: bad += 1; print("❌", name, "→", repr(got))

CTX = [("Mergen", "📜 Global chatyň düzgünleri — suratda. Biri-biriňize hormat goýuň 🤝")]
ME = {"i": "ai", "t": "How"}
def fill(k, i=0):
    f_ = S.gai_facts({}); out = []
    for t_ in S.GAI_R_ANS[k][i]:
        t_ = t_.replace("{nm}", "Mergen")
        for a_, b_ in f_.items(): t_ = t_.replace("{" + a_ + "}", b_)
        out.append(t_[:1].upper() + t_[1:])
    return out
def ans(q, tag, rp=None, ctx=CTX, rules=True):
    S.RUN.pop("gai_w_at", None)
    o = {"t": q, "i": "x", "id": "1", **({"rp": rp} if rp else {})}
    return S.gai_rule(o, tag, "Mergen", 0, ctx, rules)

random.seed(1)
# skrinşotlar: «Mergen» → jogap; «Yokarkyň näme» (Mergene alynty) → düzgünler (öň dymýardy)
r = ans("Mergen", True); check("Mergen çagyryldy", r in S.GAI_R_ANS["call"][0], r)
r = ans("Yokarkyň näme", True, ME); check("Yokarkyň näme → düzgünler", r in S.GAI_R_ANS["rules"][0], r)
r = ans("ýokardaky näme", "q", ctx=[], rules=False); check("düzgün ýok bolsa dymýar (q)", r is None, r)
r = ans("ýokardaky serwer näçe ms", "q"); check("serwer soragy düzgün däl", r is None, r)
# salam / ýagdaý
r = ans("Mergen salam", True); check("salam", r in S.GAI_R_ANS["hi"][0], r)
r = ans("Salamaleýkum", "q"); check("salamaleýkum", r in S.GAI_R_ANS["aleyk"][0], r)
r = ans("Mergen gowmy", True); check("gowmy", r in S.GAI_R_ANS["howru"][0], r)
r = ans("Gowy sen gowmy", True, ME); check("gowy sen gowmy", r in S.GAI_R_ANS["fine_how"][0], r)
r = ans("şükür", True, ME); check("şükür", r in S.GAI_R_ANS["fine"][0], r)
r = ans("как дела", True, ME); check("orsça", r in S.GAI_R_ANS["howru"][1], r)
# şahsy — diňe Mergene ýüzlenende
r = ans("nm edyan", True, ME); check("näme edýäň (Mergene)", r in S.GAI_R_ANS["doing"][0], r)
r = ans("nm edyan", "q"); check("näme edýäň (chata) — dymýar", r is None, r)
r = ans("Mergen sen kim", True); check("sen kim", r in [x.replace("{nm}", "Mergen") for x in S.GAI_R_ANS["name"][0]], r)
r = ans("näçe ýaşyň", True, ME); check("ýaş", r == "21 yasymda", r)
r = ans("gyzyň barmy", True, ME); check("gyz", r in fill("marry"), r)
r = ans("Mergen bir zat aýt", True); check("degişme", r in S.GAI_R_ANS["joke"][0], r)
r = ans("hahaha", True, ME); check("gülki → 😂 tepki", r == "😂", r)
r = ans("howa", True, ME); check("howa → 👍", r == "👍", r)
r = ans("Messi ýa Ronaldo", True, ME); check("Ronaldo", r in S.GAI_R_ANS["goat"][0], r)
r = ans("pubg oýnaýaňmy", True, ME); check("pubg oýnaýaňmy", r in S.GAI_R_ANS["play"][0], r)
r = ans("pubg oýnap bolanok lag", True, ME); check("pubg şikaýaty — VPN kömegi", r == "Pubg duwmesine bas, ozi tapya", r)
# Mergene ýüzlenip, düşünmese — dymmaýar
r = ans("Mergen Türkmenistanyň paýtagty näme", True); check("bilmeýän soragy", r in S.GAI_R_ANS["dunno"][0], r)
r = ans("men bu gün geldim", True, ME); check("bilmeýän habary → 👍", r == "👍", r)
# umumy habar (wait) — salam / gijäň rahat, 3 minutda bir gezek
r = ans("Salam hemmä", "wait"); check("salam hemmä", r in S.GAI_R_ANS["hi_all"][0], r)
r2 = S.gai_rule({"t": "salam", "i": "y", "id": "2"}, "wait", "Mergen", 0, CTX, True); check("3 minutda ikinji salam — dymýar", r2 is None, r2)
r = ans("men gidýän", "wait"); check("adaty habar — dymýar", r is None, r)
r = ans("ok", "wait"); check("ok — dymýar", r is None, r)
# 14.12.2026 maslahatçy: chatda iki adamyň gürrüňine her gezek goşulmasyn; VPN soragyna şahsy jogap bolmasyn
for q in ("yokarda kim yazdy", "bahasy yokary dalmi", "gowy sen gowmy"):
    r = ans(q, "q"); check(f"chatda «{q}» — dymýar", r is None, r)
S.RUN["gai_w_at"] = __import__("time").time()
r = S.gai_rule({"t": "salam gowmy", "i": "z", "id": "9"}, "q", "Mergen", 0, CTX, True); check("chatdaky «salam gowmy» — çäkde dymýar", r is None, r)
for q in ("gowy serwer haysy", "satyjy nirde", "kod nirde", "nira gidyan", "sen gowy dal"):
    r = ans(q, True, ME); check(f"«{q}» — şahsy jogap däl", r not in sum((S.GAI_R_ANS[k][0] for k in ("fine", "where", "bye", "love")), []), r)
r = ans("telefonym döwüldi", True, ME); check("ýaramaz habara 👍 ýok", r != "👍", r)
r = S.gai_rule({"t": "futbol gorýänmi", "i": "x", "id": "1", "rp": ME}, True, "Mergen", 0, CTX, True, False); check("başga keşp — futbol jogaby ýok", r not in S.GAI_R_ANS["sport"][0], r)
# alyntysyz dowam: Mergen ýaňy jogap berdi (app_gai_pick → gai_rule, hakyky ýol)
import time as _t
def fu(q, dv="u7", last="Chatda otyryn, sen?"):
    S.RUN["gai_to"] = {"u7": _t.time()}; S.RUN["gai_to_t"] = {"u7": last}
    pk = S.app_gai_pick([({"t": q, "i": dv, "id": "7", "n": "A"}, _t.time())], {}, _t.time())
    if not pk: return "—"
    o_, tg_ = pk[0]; S.RUN.pop("gai_w_at", None)
    return S.gai_rule(o_, tg_, "Mergen", 0, CTX, True)
r = fu("nm edyan"); check("alyntysyz dowam — jogap", r in S.GAI_R_ANS["doing"][0], r)
r = fu("nm edyan", "u8"); check("başga adam — dymýar", r in (None, "—"), r)
for q in ("men bu gun geldim", "men ertir gidyan", "sen hacan geljek", "iydinmi", "Ahmet nirde", "kim bilyar"):
    r = fu(q); check(f"dowamda «{q}» — dymýar (bilemok / 👍 ýok)", r is None, r)
r = fu("Nirde", last="Okuwy gutardym, isleyan"); check("alyntysyz «Nirde» Mergeniň «isleyan»-yndan soň → iş ýeri", r in fill("jobw"), r)
r = fu("ok"); check("dowamda «ok» → 👍", r == "👍", r)
S.RUN.pop("gai_to", None); S.RUN.pop("gai_to_t", None)
for q in ("haysy isleyan", "isleyani barmy", "nahili isleyan", "haysy serwer isleyar"):
    r = ans(q, True, ME); check(f"«{q}» — iş ýeri däl", r not in fill("jobw") + fill("job"), r)
for _ in range(5): S.gai_rpick("aleyk", True)
check("bir jogaply sanaw ösmeýär", len(S.RUN["gai_rlast"]["aleyk_ru"]) <= 1, S.RUN["gai_rlast"]["aleyk_ru"])
# 14.12.2026 skrinşot: «Maryda bolup gördüňmi» → «Düşünmedim», «Mara gidip gördüňmi» → «Bilemok» bolýardy
r = ans("Maryda bolup gördüňmi", True, ME); check("Maryda bolup gördüňmi", r in S.GAI_R_ANS["q_place"][0], r)
r = ans("Mara gidip gördüňmi", True, ME); check("Mara gidip gördüňmi", r in S.GAI_R_ANS["q_place"][0], r)
r = ans("nahar iýdiňmi", True, ME); check("nahar iýdiňmi", r in S.GAI_R_ANS["q_past"][0], r)
r = ans("düşündiňmi", True, ME); check("düşündiňmi", r in S.GAI_R_ANS["q_got"][0], r)
r = ans("ertir zala gitjekmi", True, ME); check("gitjekmi", r in S.GAI_R_ANS["q_fut"][0], r)
r = ans("bilýäňmi", True, ME); check("bilýäňmi — «käwagt» däl", r not in S.GAI_R_ANS["q_now"][0], r)
r = ans("serwer işleýärmi", True, ME); check("serwer işleýärmi — VPN jogaby", r in S.GAI_R_ANS["v_ok"][0], r)
r = ans("Mergen nireden sen", True); check("nireden sen", r == "Asgabat, Parahat 7", r)
r = ans("Messi gowumy", True, ME); check("Messi gowumy — ýagdaý soragy däl", r in S.GAI_R_ANS["goat"][0], r)
check("«Düşünmedim» jogaby ýok", not any("Dusunmedim" in x for x in S.GAI_R_ANS["dunno"][0]))
# 14.12.2026 skrinşot: «Kendi hakkında hiç bir bilgisi yok gibi» — anyk maglumatlar
r = ans("Nirde işleýäň", True, ME); check("Nirde işleýäň → iş ýeri", r in fill("jobw") and "IT" in r, r)
r = ans("Yok how asgabatda diyyan bir işde işleýäňmi", True, ME); check("bir işde işleýäňmi → iş", r in fill("job") + fill("jobw"), r)
r = ans("Nirde", True, {"i": "ai", "t": "Okuwy gutardym, isleyan"}); check("«Isleyan» → «Nirde» → iş ýeri", r in fill("jobw"), r)
r = ans("nirde okadyn", True, ME); check("nirde okadyň", r in fill("study"), r)
r = ans("haysy komanda", True, ME); check("haýsy topar", r in fill("team"), r)
r = ans("halaýan naharyň näme", True, ME); check("nahar", r in fill("food"), r)
r = ans("nähili aýdym diňleýäň", True, ME); check("aýdym", r in fill("music"), r)
r = ans("Mergen özüň barada aýt", True); check("özüň barada", r in fill("about"), r)
r = ans("boş wagtyň näme edýäň", True, ME); check("boş wagt", r in fill("hobby") + fill("doing"), r)
r = ans("haýsy serwer işleýär", True, ME); check("haýsy serwer işleýär — iş däl", r not in fill("jobw") + fill("job"), r)
S.RUN["gai_fx"] = dict(S.gai_facts({}), isyer="Marydaky bankda")
r = ans("Nirde işleýäň", True, ME); check("eýesiniň maglumaty ulanylýar", "Marydaky bankda" in r, r)
S.RUN.pop("gai_fx", None)
check("gai_rules-da maglumatlar", "Real Madrid" in S.gai_rules({}))
check("başga kimlik — köne maglumat goşulmaýar", "Anyk maglumatlary" not in S.gai_rules({"gai_id": "Men Maryly"}))
check("başga kimlik + /mergen bilgi — goşulýar", "Bank" in S.gai_rules({"gai_id": "Men Maryly", "gai_facts": {"isyer": "Bankda"}}))
r = S.gai_rule({"t": "nirde isleyan", "i": "x", "id": "1", "rp": ME}, True, "Mergen", 0, CTX, True, False); check("başga kimlik — iş ýeri oýlanmaýar", "IT" not in str(r), r)
# 14.12.2026 skrinşot: eýesi «Ok», «Vpn isleyami sende» (alyntysyz) — Mergen dymýardy (eýesine diňe ady / alynty bilen)
import time as _t
S.RUN["gai_to"] = {"fo1": _t.time()}; _fd = S.app_founder_devs; S.app_founder_devs = lambda a: ["fo1", "fo2"]
pk = S.app_gai_pick([({"t": "Vpn isleyami sende", "i": "fo1", "id": "k1"}, _t.time())], {}, _t.time())
check("eýesiniň alyntysyz dowamy Mergene", pk and pk[0][1] is True, pk)
r = S.gai_rule(pk[0][0], True, "Mergen", 0, CTX, True) if pk else None; check("Vpn isleyami sende → VPN jogaby", r in S.GAI_R_ANS["v_ok"][0] + ["Mende isleya, Awtomatik sayla"], r)
pk = S.app_gai_pick([({"t": "Ok", "i": "fo2", "id": "k2"}, _t.time())], {}, _t.time()); check("eýesi — Mergen jogap bermedik bolsa dymýar", not pk, pk)
pk = S.app_gai_pick([({"t": "nm edyan", "i": "fo1", "id": "k3", "rp": {"i": "başga", "t": "x"}}, _t.time())], {}, _t.time()); check("başga adama alynty — Mergen däl", not pk, pk)
S.RUN["gai_to"] = {"fo1": _t.time() - 600}
pk = S.app_gai_pick([({"t": "Ok", "i": "fo1", "id": "k4"}, _t.time())], {}, _t.time()); check("10 minut soň — dowam däl", not pk, pk)
S.app_founder_devs = _fd; S.RUN.pop("gai_to", None)
# 14.12.2026 skrinşot: «Premium gowy isleyami sende» → satyn almak gollanmasy, «Ms gowymy» (dowam) → dym
r = ans("Premium gowy isleyami sende", True, ME); check("Premium gowy işleýärmi → işleýär", r in S.GAI_R_ANS["v_prem"][0], r)
r = fu("Ms gowymy", last="Mende isleya, Awtomatik sayla"); check("dowamda «Ms gowymy» → ms jogaby", r in S.GAI_R_ANS["v_ms"][0], r)
r = ans("vpn gowmy", True, ME); check("vpn gowmy — ýagdaý soragy däl", r in S.GAI_R_ANS["v_ok"][0], r)
r = ans("serwer haysy gowy", True, ME); check("haýsy serwer gowy → Awtomatik", r in S.GAI_R_ANS["v_best"][0], r)
r = ans("Premium nadip almaly", True, ME); check("Premium almak — satyjy", "satyja" in str(r), r)
r = ans("Mergen gowmy", True); check("Mergen gowmy — ýagdaý", r in S.GAI_R_ANS["howru"][0], r)
r = ans("haysy komanda gowy", True, ME); check("haýsy topar gowy — futbol", r in fill("team"), r)
r = S.gai_rule({"t": "Gowy işleýâmi diyyan", "i": "x", "id": "1", "rp": {"i": "ai", "t": "Bas sahypada Premium bas, satyja yaz"}}, True, "Mergen", 0, CTX, True)
check("«Gowy işleýâmi diyyan» (Premium gürrüňinde) → işleýär", r in S.GAI_R_ANS["v_ok"][0] + S.GAI_R_ANS["v_prem"][0], r)
# 14.12.2026 skrinşot: «Nahili täzelikler girizildi» → «Hudaya şükür» (hal-hatyr sanaldy); «7 gün girdim bermedi 2 günlük açary»
r = ans("Nahili täzelikker girizildi", True, ME); check("täzelikler → üýtgeşik jogaby", r in S.GAI_R_ANS["upd"][0], r)
r = ans("Vpn nahili uýtgedi", True, ME); check("VPN nähili üýtgedi → täzelik", r in S.GAI_R_ANS["upd"][0], r)
r = ans("Taze wersida nahili tazelikker girizildi", "q"); check("chatdaky täzelik soragy", r in S.GAI_R_ANS["upd"][0], r)
for q_, l_ in (("Taze wersida nahili tazelikker girizildi", 0), ("Vpn nahili uýtgedi", 0), ("Что нового в приложении?", 1)):   # 26.12.2026: 1.50.8 çap edilenden soň täze jogap
    r = S.gai_rule({"t": q_, "_new": True}, True, "Mergen"); check("1.50.8: «%s» → täze täzelikler" % q_, r in S.GAI_R_ANS["upd_new"][l_], r)
for v_, u_, n_ in (("1.50.8", "", True), ("1.49.0", "", False), ("1.49.0", "1.50.8", True), ("", "", False)):
    x_ = S.app_ai_rules_base({"upd_link": {"ver": v_}}, u_); check("AI düzgüni: çap %s / telefon %s" % (v_ or "—", u_ or "—"), "{NEWS_FACT}" not in x_ and (S.APP_NEWS_NEW in x_) == n_ and (S.APP_NEWS_OLD in x_) == (not n_))
r = ans("7 gün girdim bermedi 2 günlük acary", "q"); check("sowgat açary → nireden görmeli", r in S.GAI_R_ANS["gift"][0], r)
r = ans("Taze wersiya nireden yuklemeli", "q"); check("ýükleme soragy — salgy", "da.gd/tmvpn2" in str(r), r)
r = ans("Name tazelik", "q"); check("näme täzelik (hal) — täzelik jogaby däl", r not in S.GAI_R_ANS["upd"][0], r)
r = ans("sowgat berdim oňa", "wait"); check("sowgat sözi adaty habarda — dymýar", r is None, r)
check("APP_AI_RULES: açar nireden", "Häzirki açar: N gün galdy" in S.APP_AI_RULES)
# köne düzgünler
r = ans("vpn işlänok", "q"); check("şikaýat", r in S.GAI_BAD_ANS, r)
r = ans("kim bar", "wait"); check("kim bar", r in ("Men bar", "Ba dos", "Men bar nm boldy"), r)
r = ans("Premium nädip almaly", "q"); check("Premium", "Premium" in r, r)
# jogaplarda «» ýok (eýesiniň islegi), gaýtalanmaýar
allr = [x for L in S.GAI_R_ANS.values() for side in L for x in side]
check("jogaplarda «» ýok", not any("«" in x or "»" in x for x in allr))
seen = [ans("Mergen salam", True) for _ in range(3)]
check("yzly-yzyna gaýtalanmaýar", seen[0] != seen[1] and seen[1] != seen[2], seen)
# 14.12.2026 (eýesi: «çoğu yerde lazım değil o emojiler, bazen kullan»): 4 tekst jogabyň diňe birinde emoji
S.RUN.pop("gai_emo_n", None)
em_ = [S.gai_emo_thin("Chaty okap otyryn 😄 sen nm edyan") for _ in range(8)]
check("emoji 4-den birinde", sum("😄" in x for x in em_) == 2, em_)
check("emoji aýrylanda sözlem bölünýär", "Chaty okap otyryn, sen nm edyan" in em_, em_)
check("diňe emoji (tepki) üýtgemeýär", S.gai_emo_thin("👍") == "👍" and S.gai_emo_thin("😂😂") == "😂😂")
check("ses öçürme habarlarynda 😤 ýok", not any("😤" in x for x in S.GM_SAY_HARD))
# gai_fix: 👍 / 😂 — tepki, tekst — tekst
check("gai_fix 👍 → tepki", S.gai_fix("howa", "👍", "Mergen") == ("react", "👍"))
check("gai_fix tekst", S.gai_fix("Yokarkyň näme", "Chat duzgunleri 📜 bir okap cyk", "Mergen")[0] == "text")
# 14.12.2026 (eýesi: «köne wersiýa ulanyp işlänok diýýänler bar»): köne wersiýa — ilki täzele; täze — adaty jogap
a_ = {"devs": {"o": {"ver": "1.47.90"}, "n": {"ver": "1.48.5"}}, "upd_link": {"ver": "1.48.5"}}
check("app_dev_old", S.app_dev_old(a_, "o") and not S.app_dev_old(a_, "n") and not S.app_dev_old({"devs": a_["devs"]}, "o"))
b_ = {"devs": {k: {"ver": k} for k in ("1.49.9", "1.50.0", "1.50.8", "1.50.11")}, "upd_link": {"ver": "1.50.14"}}; check("«köne» diňe 1.50.0-dan köne — 1.50.8 däl", [k for k in b_["devs"] if S.app_dev_old(b_, k)] == ["1.49.9"])
r = S.gai_rule({"t": "vpn işlänok"}, "q", "Mergen"); check("köne däl + işlänok → adaty kömek, täzele diýmeýär", r and "tmvpn2" not in str(r) and "tazele dos" not in str(r), r)
r = S.gai_rule({"t": "vpn işlänok", "_old": True}, "q", "Mergen"); check("köne wersiýa + işlänok → täzele", "da.gd/tmvpn2" in str(r) and "kone" in str(r).lower(), r)
r = S.gai_rule({"t": "vpn işlänok"}, "q", "Mergen"); check("täze wersiýa + işlänok → adaty", r in S.GAI_BAD_ANS, r)
r = S.gai_rule({"t": "vpn işlänok", "_live": True}, "q", "Mergen"); check("1.49.0 + işlänok → «VPN barlagy»", "VPN barlagy" in str(r), r)
r = S.gai_rule({"t": "впн не работает", "_live": True}, "q", "Mergen"); check("1.49.0 + ne rabotaet → «Проверка VPN»", "Проверка VPN" in str(r), r)
r = S.gai_rule({"t": "vpn işlänok"}, "q", "Mergen"); check("köne programma: «VPN barlagy» aýdylmaýar", "barlagy" not in str(r), r)
check("AI düzgüni: «VPN BARLAGY» diňe 1.49.0-dan", "«VPN BARLAGY»" in S.app_ai_rules_base({}, "1.49.0") and "«VPN BARLAGY»" not in S.app_ai_rules_base({}, "1.48.12") and "«VPN BARLAGY»" in S.app_ai_rules_base({"upd_link": {"ver": "1.49.0"}}, ""))
r = S.gai_rule({"t": "Mergen salam", "_old": True}, True, "Mergen"); check("köne wersiýa, salam → täzele diýmeýär", "tmvpn2" not in str(r), r)
# 14.12.2026 (eýesi: «API-li AI-nyň jogaplaryny ýazsyn, 2-3 görnüşini hem, API ýok wagty şolardan jogap bersin»)
import tempfile, asyncio, json as _js
S.GLRN_FILE = os.path.join(tempfile.mkdtemp(), "gl.json"); S._GLRN["d"] = None
a_ = {"gai_api": True}
S.glrn_record(a_, {"id": "m1", "t": "Mergen haysy telefon ulanyan", "n": "Aman"}, True, "Samsung ulanyan dos", [("Aman", "x")])
S.glrn_record(a_, {"id": "m2", "t": "Aman sen nirde", "n": "Ali"}, True, "Aman oyde otyr", [("Aman", "x")])   # adam ady — ulanylmaz
S.glrn_record(a_, {"id": "m3", "t": "Mergen sagat nace", "n": "Ali"}, True, "Sagat 5", [])   # san — ulanylmaz
S.glrn_record(a_, {"id": "m4", "t": "Mergen nahili kino gorya", "n": "Ali", "rp": {"i": "9", "t": "x"}}, True, "Komediya", [])   # alynty — ulanylmaz
S.glrn_record(a_, {"id": "m5", "t": "Mergen 👍", "n": "Ali"}, True, "👍", [])   # diňe emoji — ýazylmaz
L_ = S.glrn_load(); check("ýazgy: 4 (emoji ýok)", len(L_) == 4, len(L_))
check("diňe kontekstsiz ulanylýar", [e["q"] for e in L_ if S.glrn_ok(e)] == ["Mergen haysy telefon ulanyan"], [(e["q"], S.glrn_ok(e)) for e in L_])
_old_call, _old_live = S.ai_call, S.ai_models_live
S.ai_models_live = lambda: [None]
S.ai_call = lambda *a__, **k__: _js.dumps({"items": [{"id": L_[0]["id"], "ok": True, "s": True, "a": "Samsung ulanyan dos", "qv": ["Telefonyn name", "haysy telda otyrsyn", "Nm telefon ulanyan sen"], "av": ["Samsung dos", "Samsungda otyryn"]}]})
check("görnüşler döredildi", ([e_.update(ts=0) for e_ in L_], S.glrn_review_job(a_))[1] == 1 and len(L_[0]["qv"]) == 3 and len(L_[0]["av"]) == 2, L_[0])
S.ai_call, S.ai_models_live = _old_call, _old_live
S.glrn_save(); S._GLRN["d"] = None; check("faýldan okalýar", len(S.glrn_load()) == 4)
r, sc = S.glrn_find("Mergen haysy telefon ulanyan", False, "Mergen"); check("şol sorag tapylýar", r and r[0] == "Samsung ulanyan dos", (r, sc))
r, sc = S.glrn_find("Mergen nm telefon ulanyan sen", False, "Mergen"); check("başgaça ýazylan sorag (görnüş) tapylýar", bool(r), (r, sc))
r, sc = S.glrn_find("Mergen name iyyan", False, "Mergen"); check("başga sorag tapylmaýar", r is None, (r, sc))
r, sc = S.glrn_find("Mergen haysy telefon ulanyan", True, "Mergen"); check("rusça soraga türkmen jogaby ýok", r is None)
ar_ = {"gai_api": False}
out_ = S.app_gai_rules_answer(ar_, [({"id": "z1", "t": "Mergen nm telefon ulanyan sen", "i": "dd"}, True)], [])
check("API-siz: öwrenilen jogap", out_ and out_[0][1] in ["Samsung ulanyan dos", "Samsung dos", "Samsungda otyryn"], out_)
out_ = S.app_gai_rules_answer(ar_, [({"id": "z2", "t": "nm telefon ulanyan sen", "i": "dd"}, "q")], [])
check("API-siz: ýüzlenmedik sorag — diňe barlanan we gaty meňzeş (24.12.2026)", bool(out_), out_)
L_ = S.glrn_load(); L_[0].pop("rv"); out_ = S.app_gai_rules_answer(ar_, [({"id": "z2", "t": "nm telefon ulanyan sen", "i": "dd"}, "q")], []); check("API-siz: ýüzlenmedik sorag, barlanmadyk ýazgy — jogap ýok", not out_, out_); L_[0]["rv"] = 1
out_ = S.app_gai_rules_answer({"glrn_off": True}, [({"id": "z3", "t": "Mergen nm telefon ulanyan sen", "i": "dd"}, True)], [])
check("/mergen ogren kapat — ulanylmaýar", not out_ or out_[0][1] not in ["Samsung ulanyan dos", "Samsung dos", "Samsungda otyryn"], out_)
out_ = S.app_gai_rules_answer(ar_, [({"id": "z4", "t": "Mergen vpn islanok", "i": "dd"}, True)], [])
check("API-siz: elle ýazylan düzgün öňde", out_ and out_[0][1] in S.GAI_BAD_ANS, out_)
check("CMD_HELP-de HTML däl teg ýok", not [t for v in S.CMD_HELP.values() for t in re.findall(r"</?([a-zA-Z][\w-]*)", v) if t.lower() not in ("b", "i", "u", "s", "code", "pre", "a", "blockquote", "tg-spoiler")])
print(f"\n{ok} ✅ / {bad} ❌")
sys.exit(1 if bad else 0)
